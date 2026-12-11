"""Explicit, preflighted migration from a read-only SQLite source to an empty cloud ledger."""

from contextlib import closing
import hashlib
import io
import json
import sqlite3
import uuid
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from .database import DEFAULTS, get_db, init_local
from .storage import IMAGE_TYPES, MAX_CLOUD_IMAGE, get_storage, validate_image
from .validation import MAX_ROWS, ValidationError, client_name, identifier, number, rule_values, trade_values, valid_date


def inspect_local(database_path, upload_directory):
    database_path = Path(database_path).resolve(strict=True)
    upload_directory = Path(upload_directory).resolve()
    # Upgrade an in-memory backup so legacy fund links, column defaults and password
    # cleanup use the same migrations as a normal startup without altering the source.
    with closing(sqlite3.connect(":memory:")) as connection:
        with closing(sqlite3.connect(database_path.as_uri() + "?mode=ro", uri=True)) as original:
            original.backup(connection)
        existing = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if not {"clients", "trades", "payments", "uploads", "settings"} <= existing:
            raise ValidationError("Choose a Commission SQLite ledger with clients, trades, payments, uploads and settings.")
        connection.execute("PRAGMA foreign_keys=ON")
        init_local(connection)
        if connection.execute("PRAGMA foreign_key_check").fetchone():
            raise ValidationError("The local ledger contains broken references. Repair them before migrating.")
        connection.row_factory = sqlite3.Row
        source = {
            table: [dict(row) for row in connection.execute(f"SELECT {','.join(columns)} FROM {table} ORDER BY {columns[0]}")]
            for table, columns in COLUMNS.items()
        }
        claimed_paths = {row["path"]: row["upload_id"] for row in connection.execute(
            "SELECT path,upload_id FROM upload_assets WHERE upload_id IS NOT NULL"
        )}
        keys = (*DEFAULTS, "dismissed_holding_mismatches", "dismissed_holding_reconciliations")
        settings = {
            row["key"]: row["value"] for row in connection.execute(
                f"SELECT key,value FROM settings WHERE key IN ({','.join('?' for _ in keys)})", keys
            )
        }
    rule_values(
        settings.get("default_commission_type", DEFAULTS["default_commission_type"]),
        settings.get("default_commission_rate", DEFAULTS["default_commission_rate"]),
    )
    client_ids, phones, usernames = set(), set(), set()
    for client in source["clients"]:
        cid = identifier(client["id"])
        client_ids.add(cid)
        client["name"] = client_name(client["name"])
        client["phone"] = client["phone"] or None
        client["username"] = client["username"] or None
        if client["phone"] and client["phone"] in phones:
            raise ValidationError(f"Client {cid} shares a phone number with another record. Resolve it before migration.")
        username = (client["username"] or "").lower()
        if username and username in usernames:
            raise ValidationError(f"Client {cid} shares a username with another record. Resolve it before migration.")
        phones.add(client["phone"])
        usernames.add(username)
        client["commission_type"], client["commission_rate"] = rule_values(
            client["commission_type"], client["commission_rate"], allow_default=True
        )
    upload_ids = {upload["id"] for upload in source["uploads"]}
    for trade in source["trades"]:
        try:
            for side in ("buy", "sell"):
                if (trade[f"{side}_price"] is None) != (not trade[f"{side}_date"]):
                    raise ValidationError(f"Set both the {side} price and date, or clear both.")
            values = trade_values(trade)
            if trade["client_id"] not in client_ids:
                raise ValidationError("The referenced user is missing.")
            if trade["upload_id"] is not None and trade["upload_id"] not in upload_ids:
                raise ValidationError("The referenced submission is missing.")
            snapshot_type, snapshot_rate = rule_values(
                trade.get("commission_type_snapshot"), trade.get("commission_rate_snapshot"), allow_default=True
            )
        except ValidationError as exc:
            raise ValidationError(f"Trade {trade['id']}: {exc} Correct the source entry before migrating.") from exc
        trade.update(values, commission_type_snapshot=snapshot_type, commission_rate_snapshot=snapshot_rate)
    for payment in source["payments"]:
        try:
            if payment["client_id"] not in client_ids:
                raise ValidationError("The referenced user is missing.")
            payment["amount"] = number(payment["amount"], "Payment amount", required=True, positive=True, places=2)
            payment["paid_on"] = valid_date(payment["paid_on"], "Payment date", required=True)
        except ValidationError as exc:
            raise ValidationError(f"Payment {payment['id']}: {exc}") from exc
    assets = []
    seen_files = set()
    for upload in source["uploads"]:
        if upload["client_id"] is not None and upload["client_id"] not in client_ids:
            raise ValidationError(f"Submission {upload['id']} references a missing user.")
        if upload["review_status"] == "pending":
            try:
                pending = json.loads(upload["review_rows"] or "")
                if not isinstance(pending, list) or not 1 <= len(pending) <= MAX_ROWS:
                    raise ValueError("Invalid review rows")
                for draft in pending:
                    trade_values(draft)
            except (ValueError, TypeError) as exc:
                raise ValidationError(f"Submission {upload['id']} contains invalid pending trade rows.") from exc
        paths = []
        for filename in (upload["filename"] or "").split(","):
            if not filename:
                continue
            if claimed_paths.pop(filename, upload["id"]) != upload["id"]:
                raise ValidationError(f"Submission {upload['id']} contains evidence assigned to another user.")
            original = (upload_directory / filename).resolve()
            if not original.is_relative_to(upload_directory) or original in seen_files:
                raise ValidationError(f"Submission {upload['id']} contains an unsafe or duplicated evidence path.")
            seen_files.add(original)
            try:
                with original.open("rb") as handle:
                    content = handle.read(MAX_CLOUD_IMAGE + 1)
                if len(content) > MAX_CLOUD_IMAGE:
                    raise ValidationError("An evidence image exceeds the 10 MB cloud limit.")
                with Image.open(io.BytesIO(content)) as image:
                    mime = next((mime for mime, (format_name, _) in IMAGE_TYPES.items() if format_name == image.format), None)
                if mime is None:
                    raise ValidationError("Legacy evidence must be PNG, JPEG, or WebP before migration.")
                validate_image(content, mime)
            except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
                raise ValidationError(f"Submission {upload['id']} has missing or unreadable evidence.") from exc
            path = "evidence/" + uuid.uuid4().hex + IMAGE_TYPES[mime][1]
            paths.append(path)
            assets.append({
                "path": path, "original": original, "content_type": mime, "byte_size": len(content),
                "digest": hashlib.sha256(content).digest(), "upload_id": upload["id"],
            })
        upload["filename"] = ",".join(paths)
    if claimed_paths:
        raise ValidationError("Some attached evidence is missing from the submission records. Reconcile it before migration.")
    return {**source, "settings": settings, "assets": assets}


COLUMNS = {
    "clients": ("id", "name", "phone", "email", "commission_type", "commission_rate", "notes", "active",
                "portfolio_amount", "username", "password_hash", "password_changed", "created_at"),
    "uploads": ("id", "client_name", "client_id", "filename", "platform", "ocr_text", "trade_count",
                "submission_id", "submission_hash", "submission_owner", "created_at",
                "review_status", "review_rows", "submitted_phone"),
    "trades": ("id", "client_id", "stock", "quantity", "buy_price", "sell_price", "buy_date", "sell_date",
               "commission_override", "commission_type_snapshot", "commission_rate_snapshot", "source",
               "upload_id", "notes", "deduct_from_funds", "created_at"),
    "payments": ("id", "client_id", "amount", "paid_on", "mode", "notes", "created_at"),
    "funds": ("id", "client_id", "trade_id", "amount", "added_on", "notes", "created_at"),
    "client_shares": ("id", "client_id", "stock", "quantity", "buy_price", "deduct_from_funds", "added_on"),
    "client_alerts": ("id", "client_id", "action", "stock", "price", "target_price", "stop_loss",
                      "message", "active", "created_at"),
    "client_alert_views": ("id", "alert_id", "client_id", "viewed_at", "dismissed", "acknowledged", "acknowledged_at"),
    "stock_aliases": ("id", "canonical_name", "alias", "created_at"),
    "stock_price_targets": ("id", "stock", "label", "target_price", "notes", "created_at"),
    "stock_prices": ("stock", "current_price", "previous_close", "change", "change_pct", "updated_at"),
    "payment_reports": ("id", "client_id", "amount", "reported_at"),
    "trade_edit_history": ("id", "trade_id", "client_id", "edited_by_role", "edited_by_label",
                           "field_name", "old_value", "new_value", "reason", "edited_at"),
}

CLOUD_TABLES = (*COLUMNS, "settings", "upload_assets", "login_attempts", "auth_sessions", "client_push_subscriptions")


def migrate_local(snapshot):
    database, storage = get_db(), get_storage()
    if not database.postgres:
        raise ValidationError("Configure Supabase before migration. Local preflight works with --dry-run.")
    storage.check_bucket()
    uploaded_paths = []
    try:
        ledger_tables = (*COLUMNS, "upload_assets", "client_push_subscriptions")
        database.execute("LOCK TABLE " + ",".join(ledger_tables) + " IN ACCESS EXCLUSIVE MODE")
        for table in ledger_tables:
            if database.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone():
                raise ValidationError("The cloud ledger must be empty. Migration never overwrites an existing ledger.")
        for table, columns in COLUMNS.items():
            sql = f"INSERT INTO {table}({','.join(columns)}) VALUES ({','.join('?' for _ in columns)})"
            for row in snapshot[table]:
                database.execute(sql, [row[key] for key in columns])
        for key, value in snapshot["settings"].items():
            database.execute(
                "INSERT INTO settings(key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value),
            )
        for asset in snapshot["assets"]:
            with asset["original"].open("rb") as handle:
                content = handle.read(MAX_CLOUD_IMAGE + 1)
            if hashlib.sha256(content).digest() != asset["digest"]:
                raise ValidationError("Source evidence changed during migration. Stop local edits and retry.")
            storage.upload_bytes(asset["path"], content, asset["content_type"])
            uploaded_paths.append(asset["path"])
            database.execute(
                """INSERT INTO upload_assets(path,owner_hash,scope_hash,content_type,byte_size,expires_at,upload_id)
                VALUES (?, 'migration', 'migration', ?, ?, 0, ?)""",
                (asset["path"], asset["content_type"], asset["byte_size"], asset["upload_id"]),
            )
        for table in COLUMNS:
            if table in ("stock_prices", "payment_reports"):
                continue
            database.execute(
                f"SELECT setval(pg_get_serial_sequence('{table}','id'),COALESCE(MAX(id),1),MAX(id) IS NOT NULL) FROM {table}"
            )
    except Exception:
        database.rollback()
        if uploaded_paths:
            storage.remove(uploaded_paths)
        raise
    # Never remove evidence on an ambiguous commit failure: PostgreSQL may have committed successfully.
    database.commit()

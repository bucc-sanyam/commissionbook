import re
import sqlite3
import threading
from datetime import date, datetime
from decimal import Decimal

try:
    import psycopg
    from psycopg.rows import dict_row
except ImportError:
    psycopg = None
    dict_row = None
from flask import current_app, g


DEFAULTS = {
    "default_commission_type": "profit_pct",
    "default_commission_rate": "10",
    "upload_code": "",
    "currency": "\u20b9",
    "business_name": "",
}

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS analysis_portal_state (
    id INTEGER PRIMARY KEY CHECK (id = 1), payload TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS analysis_market_snapshots (
    asset_id TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS analysis_daily_briefings (
    briefing_id TEXT PRIMARY KEY, slot TEXT NOT NULL, status TEXT NOT NULL,
    payload TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS analysis_refresh_runs (
    run_id TEXT PRIMARY KEY, trigger TEXT NOT NULL, slot TEXT NOT NULL,
    created_at TEXT NOT NULL, updated_at TEXT NOT NULL, publication TEXT NOT NULL,
    lease_until INTEGER NOT NULL DEFAULT 0, claim TEXT, payload TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS analysis_refresh_runs_created_idx ON analysis_refresh_runs (created_at);
CREATE TABLE IF NOT EXISTS imported_stock_stories (
    asset_id TEXT PRIMARY KEY,
    stock_name TEXT NOT NULL,
    normalized_name TEXT NOT NULL,
    listing TEXT,
    asset_type TEXT NOT NULL DEFAULT 'equity',
    instrument TEXT DEFAULT 'equity',
    currency TEXT DEFAULT 'INR',
    quote_unit TEXT DEFAULT '₹ / share',
    chapter_count INTEGER NOT NULL DEFAULT 12,
    identity_key TEXT UNIQUE,
    publication_state TEXT NOT NULL DEFAULT 'published',
    raw_markdown TEXT NOT NULL,
    story_payload TEXT NOT NULL,
    summary_payload TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    published_at TEXT
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE,
    phone TEXT UNIQUE, email TEXT, commission_type TEXT, commission_rate NUMERIC,
    notes TEXT, active INTEGER NOT NULL DEFAULT 1,
    portfolio_amount NUMERIC DEFAULT 0,
    password_hash TEXT,
    password_plain TEXT,
    username TEXT UNIQUE,
    password_changed INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS login_attempts (
    bucket TEXT PRIMARY KEY, expires_at INTEGER NOT NULL, attempts INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_login_attempts_expiry ON login_attempts(expires_at);
CREATE TABLE IF NOT EXISTS auth_sessions (token_hash TEXT PRIMARY KEY, expires_at INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS idx_auth_sessions_expiry ON auth_sessions(expires_at);
CREATE TABLE IF NOT EXISTS payment_reports (
    id TEXT PRIMARY KEY, client_id INTEGER NOT NULL UNIQUE REFERENCES clients(id) ON DELETE CASCADE,
    amount NUMERIC NOT NULL CHECK(amount > 0), reported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_name TEXT NOT NULL,
    client_id INTEGER REFERENCES clients(id) ON DELETE SET NULL,
    filename TEXT, platform TEXT, ocr_text TEXT,
    trade_count INTEGER NOT NULL DEFAULT 0,
    submission_id TEXT UNIQUE, submission_hash TEXT, submission_owner TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    stock TEXT NOT NULL, quantity NUMERIC NOT NULL DEFAULT 1,
    buy_price NUMERIC, sell_price NUMERIC, buy_date TEXT, sell_date TEXT,
    commission_override NUMERIC,
    commission_type_snapshot TEXT, commission_rate_snapshot NUMERIC,
    source TEXT NOT NULL DEFAULT 'manual',
    upload_id INTEGER REFERENCES uploads(id) ON DELETE SET NULL,
    notes TEXT, deduct_from_funds INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    amount NUMERIC NOT NULL, paid_on TEXT NOT NULL,
    mode TEXT, notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS funds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    amount NUMERIC NOT NULL, added_on TEXT NOT NULL,
    notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS client_shares (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    stock TEXT NOT NULL, quantity NUMERIC, buy_price NUMERIC,
    deduct_from_funds INTEGER NOT NULL DEFAULT 0,
    added_on TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS client_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    action TEXT NOT NULL,
    stock TEXT NOT NULL,
    price NUMERIC,
    target_price NUMERIC,
    stop_loss NUMERIC,
    message TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS client_alert_views (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    alert_id INTEGER NOT NULL REFERENCES client_alerts(id) ON DELETE CASCADE,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    viewed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    dismissed INTEGER NOT NULL DEFAULT 0,
    acknowledged INTEGER NOT NULL DEFAULT 0,
    acknowledged_at TEXT,
    UNIQUE(alert_id, client_id)
);
CREATE TABLE IF NOT EXISTS stock_prices (
    stock TEXT PRIMARY KEY,
    current_price NUMERIC NOT NULL,
    previous_close NUMERIC,
    change NUMERIC,
    change_pct NUMERIC,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS upload_assets (
    path TEXT PRIMARY KEY,
    owner_hash TEXT NOT NULL, scope_hash TEXT NOT NULL,
    content_type TEXT NOT NULL, byte_size INTEGER NOT NULL,
    expires_at INTEGER NOT NULL,
    upload_id INTEGER REFERENCES uploads(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS stock_aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_name TEXT NOT NULL,
    alias TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_stock_aliases_canonical ON stock_aliases(canonical_name);
CREATE INDEX IF NOT EXISTS idx_stock_aliases_alias ON stock_aliases(alias);
CREATE INDEX IF NOT EXISTS idx_trades_client ON trades(client_id);
CREATE INDEX IF NOT EXISTS idx_payments_client ON payments(client_id);
CREATE INDEX IF NOT EXISTS idx_trades_dates ON trades(sell_date, buy_date);
CREATE INDEX IF NOT EXISTS idx_payments_date ON payments(paid_on);
CREATE INDEX IF NOT EXISTS idx_assets_upload ON upload_assets(upload_id);
CREATE INDEX IF NOT EXISTS idx_assets_owner ON upload_assets(owner_hash, expires_at);
CREATE INDEX IF NOT EXISTS idx_client_alerts_client ON client_alerts(client_id, active);
CREATE TABLE IF NOT EXISTS client_push_subscriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
    endpoint TEXT NOT NULL UNIQUE,
    p256dh TEXT NOT NULL,
    auth TEXT NOT NULL,
    user_agent TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_push_client ON client_push_subscriptions(client_id);
CREATE TABLE IF NOT EXISTS stock_price_targets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock TEXT NOT NULL,
    label TEXT NOT NULL DEFAULT 'T1',
    target_price NUMERIC NOT NULL,
    notes TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_spt_stock ON stock_price_targets(stock);
CREATE TABLE IF NOT EXISTS trade_edit_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trade_id INTEGER NOT NULL REFERENCES trades(id) ON DELETE CASCADE,
    client_id INTEGER NOT NULL REFERENCES clients(id) ON DELETE CASCADE,
    edited_by_role TEXT NOT NULL CHECK(edited_by_role IN ('client', 'admin')),
    edited_by_label TEXT NOT NULL,
    field_name TEXT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    reason TEXT,
    edited_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_trade_edit_history_trade ON trade_edit_history(trade_id, id DESC);
CREATE INDEX IF NOT EXISTS idx_trade_edit_history_client ON trade_edit_history(client_id, id DESC);
"""


def _params(parameters):
    return tuple(str(p) if isinstance(p, Decimal) else p for p in parameters)


def _row(row):
    if row is None:
        return None
    result = dict(row)
    for key, value in result.items():
        if isinstance(value, (date, datetime)):
            result[key] = value.isoformat()
    return result


class Result:
    def __init__(self, cursor):
        self.cursor = cursor

    @property
    def rowcount(self):
        return self.cursor.rowcount

    def fetchone(self):
        return _row(self.cursor.fetchone())

    def fetchall(self):
        return [_row(row) for row in self.cursor.fetchall()]


class Database:
    def __init__(self, connection, postgres=False):
        self.connection = connection
        self.postgres = postgres

    def execute(self, sql, parameters=()):
        # All application SQL uses positional placeholders and no literal question marks.
        if self.postgres:
            if not parameters:
                return Result(self.connection.execute(sql))
            query = sql.replace("%", "%%").replace("?", "%s")
            return Result(self.connection.execute(query, tuple(parameters)))
        return Result(self.connection.execute(sql, _params(parameters)))

    def commit(self):
        self.connection.commit()

    def rollback(self):
        # PostgreSQL has already aborted any open transaction when its connection is gone.
        if self.postgres and self.connection.closed:
            return
        self.connection.rollback()

    def close(self):
        self.connection.close()


def init_local(connection):
    connection.executescript(SQLITE_SCHEMA)
    connection.execute("BEGIN IMMEDIATE")
    backfill_upload_clients = False
    backfill_funds = False
    additions = {
        "funds": {"trade_id": "INTEGER REFERENCES trades(id) ON DELETE CASCADE"},
        "uploads": {
            "client_id": "INTEGER REFERENCES clients(id) ON DELETE SET NULL",
            "submission_id": "TEXT",
            "submission_hash": "TEXT",
            "submission_owner": "TEXT",
            "review_status": "TEXT NOT NULL DEFAULT 'posted'",
            "review_rows": "TEXT",
            "submitted_phone": "TEXT",
        },
        "trades": {
            "commission_type_snapshot": "TEXT",
            "commission_rate_snapshot": "NUMERIC",
            "deduct_from_funds": "INTEGER DEFAULT 0",
        },
        "client_shares": {
            "deduct_from_funds": "INTEGER DEFAULT 0",
        },
        "clients": {
            "portfolio_amount": "NUMERIC DEFAULT 0",
            "password_hash": "TEXT",
            "password_plain": "TEXT",
            "username": "TEXT",
            "password_changed": "INTEGER DEFAULT 0",
        },
        "client_alert_views": {
            "acknowledged": "INTEGER DEFAULT 0",
            "acknowledged_at": "TEXT",
        },
    }
    for table, columns in additions.items():
        existing = {row[1] for row in connection.execute(f"PRAGMA table_info({table})")}
        for name, definition in columns.items():
            if name not in existing:
                connection.execute(f"ALTER TABLE {table} ADD COLUMN {name} {definition}")
                if table == "funds" and name == "trade_id":
                    backfill_funds = True
                if table == "uploads" and name == "client_id":
                    backfill_upload_clients = True
    if backfill_funds:
        legacy_note = re.compile(r"\[Realized (?:Profit|Loss)\] .+ \([^()]+ sh\) \[Trade #(\d{1,19})\]")
        for fund_id, cid, note in connection.execute("SELECT id, client_id, notes FROM funds ORDER BY id"):
            match = legacy_note.fullmatch(note or "")
            if match:
                connection.execute(
                    """UPDATE funds SET trade_id=(SELECT id FROM trades WHERE id=? AND client_id=?)
                       WHERE id=? AND NOT EXISTS (SELECT 1 FROM funds WHERE trade_id=?)""",
                    (match[1], cid, fund_id, match[1]),
                )
    connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_funds_trade ON funds(trade_id)")
    if connection.execute(
        "INSERT INTO settings(key,value) VALUES ('access_schema_v1','1') ON CONFLICT(key) DO NOTHING"
    ).rowcount:
        # The previous login page exposed the shared upload link and new clients
        # received the same password. Revoke those capabilities during upgrade.
        connection.execute("DELETE FROM settings WHERE key IN ('upload_token','upload_short_url')")
        connection.execute("UPDATE clients SET password_hash=NULL WHERE password_plain=?", ("Client@1234",))
        connection.execute("UPDATE clients SET password_plain=NULL WHERE password_plain IS NOT NULL")
    connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_uploads_submission ON uploads(submission_id)")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_uploads_client ON uploads(client_id)")
    connection.execute("CREATE INDEX IF NOT EXISTS idx_clients_name_ci ON clients(lower(name))")
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS stock_price_targets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock TEXT NOT NULL,
                label TEXT NOT NULL DEFAULT 'T1',
                target_price NUMERIC NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_spt_stock ON stock_price_targets(stock)")
    except Exception:
        pass
    if backfill_upload_clients:
        connection.execute(
            """UPDATE uploads SET client_id=(
                SELECT MIN(c.id) FROM clients c WHERE lower(c.name)=lower(uploads.client_name)
                HAVING COUNT(*)=1
            ) WHERE client_id IS NULL"""
        )
    for key, value in DEFAULTS.items():
        connection.execute(
            "INSERT INTO settings(key,value) VALUES (?,?) ON CONFLICT(key) DO NOTHING",
            (key, value),
        )
    connection.commit()


def get_db():
    if "db" not in g:
        config = current_app.config
        if config["BACKEND_MODE"] == "supabase":
            if psycopg is None:
                raise RuntimeError("The PostgreSQL driver is required for Supabase mode.")
            # Supabase pools connections upstream. Each request owns its transaction.
            from psycopg.conninfo import conninfo_to_dict
            params = conninfo_to_dict(config["DATABASE_URL"])
            if params.get("sslmode") not in ("verify-ca", "verify-full"):
                params["sslmode"] = "require"
            params.setdefault("connect_timeout", 8)
            connection = psycopg.connect(**params, prepare_threshold=None, row_factory=dict_row)
            g.db = Database(connection, postgres=True)
        else:
            connection = sqlite3.connect(config["DATABASE"], timeout=15)
            g.db = Database(connection)
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 15000")
            state = current_app.extensions["commission_database"]
            with state["lock"]:
                if not state["initialized"]:
                    init_local(connection)
                    state["initialized"] = True
    return g.db


def complete_request(response):
    database = g.get("db")
    if database is not None:
        if response.status_code < 400:
            database.commit()
        else:
            database.rollback()
    return response


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        try:
            database.rollback()
        finally:
            database.close()


def install_database(app):
    app.extensions["commission_database"] = {"lock": threading.Lock(), "initialized": False}
    app.after_request(complete_request)
    app.teardown_appcontext(close_db)

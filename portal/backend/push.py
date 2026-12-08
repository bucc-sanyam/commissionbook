"""Validate browser subscriptions before storage and again before delivery."""

import base64
import json
import logging
import re
from urllib.parse import urlsplit

from cryptography.hazmat.primitives.asymmetric import ec
from pywebpush import WebPushException, webpush
from requests import RequestException, Session

from .validation import ValidationError


logger = logging.getLogger(__name__)
MAX_DEVICES = 12


def push_endpoint(value):
    if not isinstance(value, str) or not 0 < len(value) <= 4096 or not re.fullmatch(r"[!-~]+", value):
        raise ValidationError("Invalid browser push endpoint.")
    try:
        url = urlsplit(value)
        host = url.hostname or ""
        valid_authority = url.netloc == host or url.netloc == host + ":443"
    except ValueError:
        raise ValidationError("Invalid browser push endpoint.") from None
    provider = host in {"fcm.googleapis.com", "updates.push.services.mozilla.com"} or host.endswith(
        (".push.apple.com", ".notify.windows.com", ".push.services.mozilla.com")
    )
    if (not provider or not re.fullmatch(r"[a-z0-9-]+(?:\.[a-z0-9-]+)+", host)
            or not valid_authority or url.scheme != "https" or url.fragment or "\\" in value or len(url.path) < 2):
        raise ValidationError("A supported HTTPS browser push endpoint is required.")
    return value


def _decode_key(keys, name, length):
    value = keys.get(name)
    if not isinstance(value, str) or len(value) > 100 or not re.fullmatch(r"[A-Za-z0-9_-]+={0,2}", value):
        raise ValidationError("The browser subscription keys are invalid.")
    try:
        raw = base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)
    except ValueError:
        raise ValidationError("The browser subscription keys are invalid.") from None
    if len(raw) != length:
        raise ValidationError("The browser subscription keys have an invalid length.")
    return raw


def subscription_info(data):
    endpoint = push_endpoint(data.get("endpoint"))
    keys = data.get("keys")
    if not isinstance(keys, dict):
        raise ValidationError("The browser subscription requires encryption keys.")
    public_key = _decode_key(keys, "p256dh", 65)
    _decode_key(keys, "auth", 16)
    try:
        ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), public_key)
    except ValueError:
        raise ValidationError("The browser subscription public key is invalid.") from None
    return {"endpoint": endpoint, "keys": {"auth": keys["auth"], "p256dh": keys["p256dh"]}}


class PushSession(Session):
    def post(self, url, **kwargs):
        # Endpoint capabilities and VAPID headers are valid only at the registered provider.
        return super().post(push_endpoint(url), allow_redirects=False, **kwargs)


def send_notifications(db, config, client_id=None):
    if not config.get("VAPID_PRIVATE_KEY") or not config.get("VAPID_PUBLIC_KEY"):
        return 0
    query = """SELECT s.id, s.endpoint, s.p256dh, s.auth FROM client_push_subscriptions s
               JOIN clients c ON c.id=s.client_id WHERE c.active=1"""
    recipients = db.execute(query + (" AND c.id=?" if client_id is not None else ""),
                            (client_id,) if client_id is not None else ()).fetchall()
    # Devices may display notifications on a lock screen or after a user signs out.
    payload = json.dumps({"title": "Alder & Vane", "body": "Open your portal to view your notification.", "url": "/portal"})
    sent = 0
    with PushSession() as sender:
        for sub in recipients:
            try:
                details = subscription_info({"endpoint": sub["endpoint"], "keys": sub})
                webpush(
                    subscription_info=details, data=payload, vapid_private_key=config["VAPID_PRIVATE_KEY"],
                    vapid_claims={"sub": config["VAPID_CLAIM_EMAIL"]}, ttl=86400, timeout=4,
                    headers={"Urgency": "high"}, requests_session=sender,
                )
                sent += 1
                continue
            except ValidationError:
                pass  # Retire invalid subscriptions from earlier versions.
            except WebPushException as exc:
                status = exc.response.status_code if exc.response is not None else None
                logger.warning("Push provider rejected a notification (HTTP %s).", status)
                if status not in (404, 410):
                    continue
            except (RequestException, ValueError, OSError):
                logger.warning("Push delivery unavailable. Check the network and VAPID configuration.")
                continue
            db.execute("DELETE FROM client_push_subscriptions WHERE id=? AND p256dh=? AND auth=?",
                       (sub["id"], sub["p256dh"], sub["auth"]))
    return sent

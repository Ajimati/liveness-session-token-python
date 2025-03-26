"""HMAC signed, expiring liveness-session tokens with nonce replay protection."""
import base64
import hashlib
import hmac
import json
import re
import secrets

__all__ = ["issue_token", "verify_token"]

_RESERVED = ("sid", "iat", "exp", "nonce")


def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def _sig(secret, body):
    return _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())


def issue_token(session_id, secret, now, ttl=120, nonce=None, claims=None):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", session_id):
        raise ValueError("session_id may only contain letters, digits, _ and -, up to 64 characters")
    payload = {k: v for k, v in (claims or {}).items() if k not in _RESERVED}
    for k, v in payload.items():
        if not (isinstance(v, int) and not isinstance(v, bool)) and not (isinstance(v, str) and v.isascii()):
            raise ValueError("claim %r must be an integer or an ASCII string" % k)
    payload.update({"sid": session_id, "iat": now, "exp": now + ttl, "nonce": nonce or secrets.token_hex(8)})
    body = _b64(_canon(payload).encode())
    return body + "." + _sig(secret, body)


def verify_token(token, secret, now, seen_nonces=None):
    parts = token.split(".")
    if len(parts) != 2 or not all(parts):
        return {"valid": False, "reason": "malformed token", "claims": None}
    body, sig = parts
    if not hmac.compare_digest(_sig(secret, body), sig):
        return {"valid": False, "reason": "signature mismatch", "claims": None}
    try:
        claims = json.loads(_unb64(body))
    except ValueError:
        return {"valid": False, "reason": "malformed token", "claims": None}
    if now >= claims["exp"]:
        return {"valid": False, "reason": "expired", "claims": claims}
    if seen_nonces is not None and claims["nonce"] in seen_nonces:
        return {"valid": False, "reason": "nonce already used", "claims": claims}
    return {"valid": True, "reason": None, "claims": claims}

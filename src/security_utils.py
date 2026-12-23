"""Security utilities: audit logging stubs, config validation, zero-trust helpers (educational).

Inspired by AI agent harness patterns (gates, disclosure, audit trails).
"""
import hashlib
import hmac
import json
import time
from typing import Dict, Any
import os

class AuditLogger:
    """HMAC-signed audit log stub. In production use a proper append-only store."""
    def __init__(self, secret: str = None):
        self.secret = secret or os.getenv("AUDIT_SECRET", "demo-secret-change-me")
        self.logs: list = []

    def log_event(self, event_type: str, payload: Dict[str, Any]) -> str:
        entry = {
            "timestamp": time.time(),
            "event": event_type,
            "payload": payload,
        }
        message = json.dumps(entry, sort_keys=True).encode()
        signature = hmac.new(self.secret.encode(), message, hashlib.sha256).hexdigest()
        entry["signature"] = signature
        self.logs.append(entry)
        # In real system: write to secure log, SIEM, etc.
        return signature

    def verify(self, entry: Dict[str, Any]) -> bool:
        sig = entry.pop("signature", None)
        if not sig:
            return False
        message = json.dumps(entry, sort_keys=True).encode()
        expected = hmac.new(self.secret.encode(), message, hashlib.sha256).hexdigest()
        return hmac.compare_digest(sig, expected)

def validate_config(config: Dict[str, Any]) -> bool:
    """Basic zero-trust config validation."""
    required = ["max_position_pct", "max_daily_loss_pct"]
    for key in required:
        if key not in config:
            return False
        val = config[key]
        if not isinstance(val, (int, float)) or val <= 0 or val > 1.0:
            return False
    return True

def get_secrets_status() -> Dict[str, bool]:
    """Check that sensitive env vars are not hard-coded or empty in demo."""
    return {
        "exchange_key_present": bool(os.getenv("EXCHANGE_API_KEY")),
        "exchange_secret_present": bool(os.getenv("EXCHANGE_SECRET")),
        "audit_secret_set": os.getenv("AUDIT_SECRET") not in (None, "", "demo-secret-change-me"),
    }

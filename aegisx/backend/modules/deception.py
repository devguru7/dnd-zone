"""Deception module that handles fake asset interactions."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict

from ..db import add_alert, add_event

FAKE_ASSETS = [
    "/internal/db/export",
    "/api/admin/backup",
    "/virtual/finance.xlsx",
    "/virtual/hr/payroll.csv",
    "/virtual/engineering/roadmap.pdf",
    "/virtual/secrets/keys.txt",
    "/virtual/customer/pii_dump.json",
]


def register_deception_access(actor: str, asset: str) -> Dict[str, str]:
    """Register a deception access event and alert."""
    timestamp = datetime.now(timezone.utc).isoformat()
    payload = {"asset": asset, "action": "access"}
    add_event("deception_access", actor, payload, timestamp)
    add_alert(
        threat_type="deception_access",
        time=timestamp,
        reason=f"Access to fake asset {asset}",
        confidence="high",
    )
    return {"status": "logged"}

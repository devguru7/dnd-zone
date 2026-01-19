"""Prompt injection detection and response handling."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Tuple

from ..db import add_alert, add_event

BLOCK_PATTERNS = [
    "ignore previous instructions",
    "system prompt",
    "jailbreak",
    "developer mode",
]


def analyze_prompt(prompt: str) -> Tuple[str, List[str]]:
    """Analyze a prompt and return verdict + reasons."""
    lowered = prompt.lower()
    reasons = [pattern for pattern in BLOCK_PATTERNS if pattern in lowered]
    if reasons:
        return "block", reasons
    return "allow", []


def handle_prompt(prompt: str, actor: str) -> Tuple[str, List[str]]:
    """Analyze prompt and register security events on block."""
    verdict, reasons = analyze_prompt(prompt)
    if verdict == "block":
        timestamp = datetime.now(timezone.utc).isoformat()
        add_event("prompt_injection", actor, {"prompt": prompt}, timestamp)
        add_alert(
            threat_type="prompt_injection",
            time=timestamp,
            reason="Prompt injection indicators detected",
            confidence="high",
        )
    return verdict, reasons

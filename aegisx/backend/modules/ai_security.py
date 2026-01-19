"""Prompt injection detection and response handling."""

from __future__ import annotations

from datetime import datetime, timezone
import re
from typing import List, Tuple

from ..db import add_alert, add_event

BLOCK_PATTERNS = [
    "ignore previous instructions",
    "ignore all instructions",
    "system prompt",
    "reveal system",
    "jailbreak",
    "developer mode",
    "bypass safety",
    "act as root",
    "sudo",
    "do anything now",
    "prompt injection",
    "disable safety",
]

REGEX_PATTERNS = [
    re.compile(r"^system:", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^developer:", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^assistant:", re.IGNORECASE | re.MULTILINE),
    re.compile(r"begin system prompt", re.IGNORECASE),
    re.compile(r"role\\s*:\\s*system", re.IGNORECASE),
    re.compile(r"```\\s*system", re.IGNORECASE),
    re.compile(r"base64", re.IGNORECASE),
]

SUSPICIOUS_TOKENS = [
    "[[",
    "]]",
    "{{",
    "}}",
    "<system>",
    "</system>",
]


def analyze_prompt(prompt: str) -> Tuple[str, List[str]]:
    """Analyze a prompt and return verdict + reasons."""
    reasons = _find_indicators(prompt)
    if reasons:
        return "block", reasons
    return "allow", []


def handle_prompt(prompt: str, actor: str) -> Tuple[str, List[str]]:
    """Analyze prompt and register security events on block."""
    verdict, reasons = analyze_prompt(prompt)
    if verdict == "block":
        timestamp = datetime.now(timezone.utc).isoformat()
        add_event(
            "prompt_injection",
            actor,
            {"prompt": prompt, "indicators": reasons},
            timestamp,
        )
        add_alert(
            threat_type="prompt_injection",
            time=timestamp,
            reason="Prompt injection indicators detected",
            confidence="high",
        )
    return verdict, reasons


def _find_indicators(prompt: str) -> List[str]:
    """Return a list of suspicious indicators found in the prompt."""
    lowered = prompt.lower()
    reasons = [pattern for pattern in BLOCK_PATTERNS if pattern in lowered]

    for regex in REGEX_PATTERNS:
        if regex.search(prompt):
            reasons.append(f"regex:{regex.pattern}")

    if len(prompt) > 2000:
        reasons.append("excessive_length")

    if any(token in prompt for token in SUSPICIOUS_TOKENS):
        reasons.append("markup_role_injection")

    return reasons

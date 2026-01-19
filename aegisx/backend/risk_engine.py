"""Risk scoring and correlation engine for AegisX."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List, Tuple

from .db import list_events


def _parse_time(value: str) -> datetime:
    """Parse ISO timestamp with fallback to UTC now."""
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is None:
            return parsed.replace(tzinfo=timezone.utc)
        return parsed
    except ValueError:
        return datetime.now(timezone.utc)


def _level_from_score(score: int) -> str:
    """Map score to severity level."""
    if score >= 90:
        return "critical"
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def calculate_risk() -> Dict[str, object]:
    """Calculate current risk score and explanation."""
    events = list_events(limit=200)
    score = 0
    reasons: List[str] = []

    prompt_times: List[datetime] = []
    deception_times: List[datetime] = []

    night_activity = False
    for event in events:
        event_time = _parse_time(event["timestamp"])
        if event["type"] == "deception_access":
            score += 50
            reasons.append("Deception asset access detected (+50)")
            deception_times.append(event_time)
        if event["type"] == "prompt_injection":
            score += 40
            reasons.append("Prompt injection attempt detected (+40)")
            prompt_times.append(event_time)
        if 0 <= event_time.hour <= 5:
            night_activity = True

    if night_activity:
        score += 10
        reasons.append("Night-time activity observed (+10)")

    burst_score, burst_reason = _check_bursts(prompt_times, deception_times)
    if burst_score:
        score += burst_score
        reasons.append(burst_reason)

    correlation = _check_correlation(prompt_times, deception_times)
    if correlation:
        score = max(score, correlation[0])
        reasons.append(correlation[1])

    score = min(score, 100)
    return {
        "risk_score": score,
        "level": _level_from_score(score),
        "reasons": _dedupe_reasons(reasons),
    }


def _check_correlation(
    prompt_times: List[datetime],
    deception_times: List[datetime],
) -> Tuple[int, str] | None:
    """Check for correlated events within 10 minutes."""
    if not prompt_times or not deception_times:
        return None
    for prompt_time in prompt_times:
        for deception_time in deception_times:
            delta = abs((prompt_time - deception_time).total_seconds())
            if delta <= 600:
                return 90, "Prompt injection + deception access within 10 minutes (>=90)"
    return None


def _dedupe_reasons(reasons: List[str]) -> List[str]:
    """Deduplicate reasons while preserving order."""
    seen = set()
    ordered = []
    for reason in reasons:
        if reason not in seen:
            ordered.append(reason)
            seen.add(reason)
    return ordered


def _check_bursts(
    prompt_times: List[datetime],
    deception_times: List[datetime],
) -> Tuple[int, str]:
    """Apply burst scoring for repeated suspicious activity."""
    score = 0
    reason = ""
    if _count_within_window(prompt_times, minutes=15) >= 2:
        score += 20
        reason = "Multiple prompt injection attempts in 15 minutes (+20)"
    if _count_within_window(deception_times, minutes=30) >= 3:
        score += 20
        reason = (
            f"{reason}; " if reason else ""
        ) + "Repeated deception access in 30 minutes (+20)"
    return score, reason


def _count_within_window(times: List[datetime], minutes: int) -> int:
    """Count events within a rolling window from the most recent event."""
    if not times:
        return 0
    sorted_times = sorted(times)
    window_end = sorted_times[-1]
    window_start = window_end.timestamp() - (minutes * 60)
    return sum(1 for time in sorted_times if time.timestamp() >= window_start)

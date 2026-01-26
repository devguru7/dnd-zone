"""Pydantic models for API payloads."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from pydantic import BaseModel, Field


class EventIn(BaseModel):
    """Incoming event schema."""

    type: str = Field(..., description="Event type")
    actor: str = Field(..., description="User, IP, or service")
    payload: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(..., description="ISO timestamp")


class EventOut(BaseModel):
    """Outgoing event schema."""

    type: str
    actor: str
    payload: Dict[str, Any]
    timestamp: str


class AICheckRequest(BaseModel):
    """Prompt inspection request."""

    prompt: str = Field(..., description="User-supplied prompt")


class AICheckResponse(BaseModel):
    """Prompt inspection response."""

    verdict: str
    reasons: List[str]


class RiskResponse(BaseModel):
    """Risk engine response."""

    risk_score: int
    level: str
    reasons: List[str]


class AlertOut(BaseModel):
    """Alert record."""

    threat_type: str
    time: str
    reason: str
    confidence: str

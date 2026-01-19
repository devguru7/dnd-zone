"""FastAPI application for AegisX MVP."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from .db import add_event, init_db, list_alerts, list_events
from .models import AICheckRequest, AICheckResponse, AlertOut, EventIn, EventOut, RiskResponse
from .modules.ai_security import handle_prompt
from .modules.deception import FAKE_ASSETS, register_deception_access
from .risk_engine import calculate_risk

app = FastAPI(title="AegisX", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    """Initialize the database on startup."""
    init_db()


@app.post("/event", response_model=EventOut)
def create_event(event: EventIn) -> EventOut:
    """Create a generic event."""
    timestamp = event.timestamp.isoformat()
    add_event(event.type, event.actor, event.payload, timestamp)
    return EventOut(type=event.type, actor=event.actor, payload=event.payload, timestamp=timestamp)


@app.get("/events", response_model=List[EventOut])
def get_events() -> List[EventOut]:
    """Return recent events for timeline."""
    return [EventOut(**event) for event in list_events(limit=100)]


@app.post("/ai/check", response_model=AICheckResponse)
def ai_check(request: AICheckRequest, client_request: Request) -> AICheckResponse:
    """Inspect a prompt and log prompt injection attempts."""
    actor = client_request.client.host if client_request.client else "unknown"
    verdict, reasons = handle_prompt(request.prompt, actor)
    return AICheckResponse(verdict=verdict, reasons=reasons)


@app.get("/risk", response_model=RiskResponse)
def get_risk() -> RiskResponse:
    """Return current risk score and explanations."""
    risk = calculate_risk()
    return RiskResponse(**risk)


@app.get("/alerts", response_model=List[AlertOut])
def get_alerts() -> List[AlertOut]:
    """Return recent alerts."""
    return [AlertOut(**alert) for alert in list_alerts(limit=50)]


@app.get("/internal/db/export")
def fake_db_export(client_request: Request) -> dict:
    """Deception endpoint that logs access attempts."""
    actor = client_request.client.host if client_request.client else "unknown"
    register_deception_access(actor, "/internal/db/export")
    return {"status": "ok"}


@app.get("/api/admin/backup")
def fake_admin_backup(client_request: Request) -> dict:
    """Deception endpoint that logs access attempts."""
    actor = client_request.client.host if client_request.client else "unknown"
    register_deception_access(actor, "/api/admin/backup")
    return {"status": "ok"}


@app.get("/deception/assets")
def list_fake_assets() -> dict:
    """Expose fake assets list for UI visibility."""
    return {"assets": FAKE_ASSETS}


@app.post("/deception/access")
def access_fake_asset(asset: str, client_request: Request) -> dict:
    """Allow virtual fake file access from frontend simulations."""
    actor = client_request.client.host if client_request.client else "unknown"
    register_deception_access(actor, asset)
    return {"status": "ok"}


@app.post("/heartbeat")
def heartbeat(client_request: Request) -> dict:
    """Generate a benign heartbeat event."""
    actor = client_request.client.host if client_request.client else "unknown"
    timestamp = datetime.now(timezone.utc).isoformat()
    add_event("heartbeat", actor, {"status": "alive"}, timestamp)
    return {"status": "recorded"}

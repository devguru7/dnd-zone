# AegisX — Unified Adaptive Cyber Defense Platform

AegisX is an enterprise-style cybersecurity MVP focused on defensive telemetry, deception, AI prompt protection, and risk correlation. It is designed for safe blue-team simulations only.

## Architecture

```
aegisx/
 ├─ backend/
 │   ├─ app.py
 │   ├─ db.py
 │   ├─ risk_engine.py
 │   ├─ models.py
 │   ├─ modules/
 │   │   ├─ deception.py
 │   │   ├─ ai_security.py
 │   ├─ demo/
 │   │   └─ simulate.py
 │
 ├─ frontend/
 │   ├─ index.html
 │   ├─ app.js
 │
 └─ README.md
```

## Requirements

- Python 3.10+

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn requests
```

## Run Backend

```bash
cd aegisx
uvicorn backend.app:app --reload
```

The API is available at `http://localhost:8000`.

Optional: send an `X-Actor` header to tag events with a specific identity (service/user/IP).

## Open Frontend

Open `aegisx/frontend/index.html` in your browser.

> Tip: If your browser blocks local API calls due to CORS or file restrictions, serve the frontend:

```bash
cd aegisx/frontend
python -m http.server 8080
```

Then open `http://localhost:8080`.

## Run Simulation

In a separate terminal (with backend running):

```bash
python backend/demo/simulate.py
```

The script sends safe, simulated events and shows the risk score change.

## Safety Notes

- The project contains **no offensive functionality**.
- All modules are defensive or simulated.
- Deception endpoints log access without performing any data action.

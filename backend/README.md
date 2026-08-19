# Backend — AI Claims Triage API

FastAPI backend for the AI-Enabled Claims Triage and Settlement Support System.

## Architecture

- **Data Source**: Direct JSON file reading & writing (`../data/claims.json`)
- **AI Integration**: Connects to `../ai` engine dynamically with rule-based fallback
- **Dependencies**: Minimal (FastAPI + Uvicorn + Pydantic)

## Quick Start

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## Endpoints

| Method | Path                    | Description                                  |
|--------|-------------------------|----------------------------------------------|
| GET    | `/api/health`           | Health check                                 |
| GET    | `/api/claims`           | List all claims                              |
| GET    | `/api/claims/{id}`      | Get single claim by ID                       |
| POST   | `/api/claims/upload`    | Create/upload a new claim                    |
| POST   | `/api/claims/analyze`   | Run AI analysis on claim                     |
| GET    | `/api/dashboard/stats`  | Aggregated dashboard statistics              |

## API Docs

Interactive documentation available at: `http://localhost:8000/docs`

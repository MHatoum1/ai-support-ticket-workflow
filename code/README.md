# Codebase Guide

## Overview
This directory contains the complete implementation for the AI support ticket workflow.

Main capabilities implemented:
- Preprocessing and normalization
- Category and severity classification
- Field extraction and completeness checks
- Duplicate detection
- Response draft generation
- Routing and escalation
- Observability, governance, and rollout controls

## Structure
- `code/src/api/`: API entry points
- `code/src/models/`: shared dataclasses for requests/results/domain objects
- `code/src/core/`: core logic and rules
- `code/src/services/`: orchestration services for each workflow stage
- `code/tests/`: all automated tests (unit, integration, end-to-end)

## Storage Configuration
Storage backend is selected from `.env` in project root:

```env
STORAGE_BACKEND=inmemory
POSTGRES_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/support_ai
AUTO_CREATE_TABLES=true
```

Backends:
- `inmemory`: default local/dev mode
- `postgres`: persistent mode (uses `POSTGRES_URL`)

In `postgres` mode, application data (classification results, overrides, historical tickets, duplicate feedback, workflow runs) is persisted in PostgreSQL.

## Setup
From project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r code\requirements.txt
```

## Run Tests
From project root:

```powershell
# Full suite
$env:PYTHONPATH="code/src"
python -m pytest code/tests -q

# Targeted suites
python -m pytest code/tests/test_end_to_end_workflow.py -q
python -m pytest code/tests/test_routing_service.py -q
python -m pytest code/tests/test_observability_service.py -q
```

Or use task runner:

```powershell
.\run.ps1 -Task test
.\run.ps1 -Task test-e2e
.\run.ps1 -Task test-routing
.\run.ps1 -Task test-observability
```

## Run API
From project root:

```powershell
$env:PYTHONPATH="code/src"
uvicorn api.app:app --reload
```

Or:

```powershell
.\run.ps1 -Task api
```

## API Endpoints
- `GET /health`
- `POST /classify`
- `POST /override`
- `GET /overrides`
- `POST /workflow/index-historical`
- `POST /workflow/process`

Docs UI:
- `http://127.0.0.1:8000/docs`

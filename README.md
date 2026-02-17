# AI Support Ticket Processing Workflow

## Introduction
This project implements an end-to-end AI-powered support ticket workflow that automates:
- Ticket preprocessing and normalization
- Category and severity classification
- Field extraction and completeness checks
- Duplicate detection
- Response draft generation
- Intelligent routing and escalation
- Observability, governance, and rollout controls

The goal is to reduce manual triage effort, improve routing accuracy, and speed up support response times with traceable, testable services.

## Documentation
All project documentation is under `documentation/`:
- `documentation/plan.md`: master implementation plan with phase task tracking
- `documentation/requirement.txt`: concise requirement summary
- `documentation/better.txt`: detailed requirement specification
- `documentation/alignment/`: Phase 0 alignment artifacts (taxonomy, severity, routing, compliance, KPIs)
- `documentation/foundations/`: Phase 1 data/platform foundation artifacts
- `documentation/governance/`: retention/deletion governance docs
- `documentation/rollout/`: shadow mode, phased rollout, rollback, and model-review runbooks

## Solution Structure
Application code is in `code/` and follows a unified structure:
- `code/src/api/`: API entry points (FastAPI app)
- `code/src/models/`: shared domain/request/response dataclasses
- `code/src/core/`: core logic and rules (classification, extraction, routing, policy, utilities)
- `code/src/services/`: orchestration services across all workflow stages
- `code/tests/`: full automated test suite (unit + integration + end-to-end)

## Client Project (QA)
The QA client is now Streamlit-based.

### Start Streamlit client
```powershell
streamlit run client\streamlit_app.py
```

The Streamlit app lets QA choose actions interactively:
- List tickets
- Create new ticket (full workflow, ticket ID auto-generated)
- Get ticket details
- Get ticket classification
- Get duplicate candidates
- Get generated response draft
- Index historical tickets
- Health check

CLI scenario mode is still available as fallback:
```powershell
python client\main.py list
python client\main.py run workflow-e2e
python client\main.py run-all
```

## Storage Modes
Storage backend is controlled by `.env`:

```env
STORAGE_BACKEND=inmemory
POSTGRES_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/support_ai
AUTO_CREATE_TABLES=true
```

- `inmemory`: temporary runtime state
- `postgres`: persistent application data in PostgreSQL

## Install
From project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r code\requirements.txt
pip install -r client\requirements.txt
```

## Run Tests
### Option 1: PowerShell task runner
```powershell
.\run.ps1 -Task test
```

### Option 2: Direct pytest
```powershell
$env:PYTHONPATH="code/src"
python -m pytest code/tests -q
```

### Option 3: Targeted test sets
```powershell
.\run.ps1 -Task test-e2e
.\run.ps1 -Task test-routing
.\run.ps1 -Task test-observability
```

## Run the Solution
### Start API locally
```powershell
.\run.ps1 -Task api
```

Equivalent direct command:
```powershell
$env:PYTHONPATH="code/src"
uvicorn api.app:app --reload
```

After startup:
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health check: `GET /health`

## Main API Endpoints
Classification/override:
- `POST /classify`
- `POST /override`
- `GET /overrides`

Workflow:
- `POST /workflow/index-historical`
- `POST /workflow/process`

QA ticket actions:
- `POST /tickets` (create/process a new ticket)
- `GET /tickets` (list processed tickets)
- `GET /tickets/{ticket_id}` (full ticket details)
- `GET /tickets/{ticket_id}/classification`
- `GET /tickets/{ticket_id}/duplicates`
- `GET /tickets/{ticket_id}/response`

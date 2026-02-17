# Client Project (QA)

This client is intended for QA/end users to interact with the ticket workflow API.

## Primary UI (Streamlit)
Run the interactive QA app:

```powershell
streamlit run client\streamlit_app.py
```

In the app, QA can:
- Health check
- List tickets
- Create new ticket (full workflow, ticket ID auto-generated)
- Get ticket details
- Get classification
- Get duplicate candidates
- Get generated response draft
- Index historical tickets for duplicate testing

## Files
- `client/streamlit_app.py`: Streamlit QA interface (primary)
- `client/qa_client.py`: API client wrapper
- `client/main.py`: CLI fallback
- `client/scenarios.py`: scripted CLI scenarios

## Setup
From project root:

```powershell
pip install -r client\requirements.txt
```

## Start API first
```powershell
$env:PYTHONPATH="code/src"
uvicorn api.app:app --reload
```

## Optional CLI fallback
```powershell
python client\main.py qa
python client\main.py list
python client\main.py run workflow-e2e
python client\main.py run-all
```

## Custom API URL
- In Streamlit: set `API Base URL` in sidebar.
- In CLI:

```powershell
python client\main.py qa --base-url http://127.0.0.1:8000
```

## API paths used by client
- `GET /health`
- `POST /workflow/index-historical`
- `POST /tickets`
- `GET /tickets`
- `GET /tickets/{ticket_id}`
- `GET /tickets/{ticket_id}/classification`
- `GET /tickets/{ticket_id}/duplicates`
- `GET /tickets/{ticket_id}/response`
- `POST /classify` (CLI scenario mode)
- `POST /override` (CLI scenario mode)
- `GET /overrides` (CLI scenario mode)

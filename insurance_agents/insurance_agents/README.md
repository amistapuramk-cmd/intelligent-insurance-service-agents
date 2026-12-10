# Intelligent Insurance Service Agents

A simple base project: a multi-agent chatbot for insurance customer service.

## Architecture
```
Browser chat UI  ->  Flask /api/chat  ->  Router (intent scoring + sticky flows)
                                           ├─ Policy Agent  (policy details, premium, due date)
                                           ├─ Claims Agent  (file claim, track status)
                                           ├─ Quote Agent   (premium estimate, slot filling)
                                           ├─ FAQ Agent     (common questions)
                                           └─ LLM Fallback  (optional, Claude API)
                                      SQLite (insurance.db, auto-seeded)
```

## Run
```bash
pip install -r requirements.txt
python app.py          # open http://localhost:5000
pytest                 # run tests
```

## Demo data
Policies: POL1001 (Health), POL1002 (Motor), POL1003 (Life, lapsed)
Claims: CLM2001, CLM2002

## Try
- `Show policy POL1001`
- `File a claim` -> `POL1002` -> describe the incident
- `status of CLM2002`
- `Health insurance quote` -> `35` -> `10 lakh`
- `What is the waiting period?`

## Optional AI fallback
Set `ANTHROPIC_API_KEY` (and optionally `CLAUDE_MODEL`) so unrecognised questions are answered by Claude.

## Extending
Add a class in `agents/` extending `BaseAgent` (keywords + `handle`), then register it in `agents/router.py`.

# hello-temporal (PagerDuty + Slack)

Simple Temporal (Python) project with **two workflows**:

1. `FetchPagerDutyAlertsWorkflow`: fetch PagerDuty incidents
2. `SendSlackMessageWorkflow`: send a Slack message to you (channel or DM)

## Prereqs

- Docker + Docker Compose
- Python 3.11+ recommended

## 1) Start Temporal locally

From this folder:

```bash
docker compose up -d
```

Temporal frontend should be available at `localhost:7233`.
Temporal UI (web) at `http://localhost:8088`.

## 2) Install Python deps

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 3) Configure environment variables

### PagerDuty

- `PAGERDUTY_API_TOKEN` (required)
- `PAGERDUTY_FROM_EMAIL` (optional but recommended)
- `PAGERDUTY_STATUSES` (optional, default `triggered`; e.g. `triggered,acknowledged`)
- `PAGERDUTY_LIMIT` (optional, default `20`)

### Slack

- `SLACK_BOT_TOKEN` (required)
- Set **one**:
  - `SLACK_CHANNEL` to post to a channel (e.g. `C0123456789`)
  - `SLACK_USER_ID` to DM a user (e.g. your user id `U0123456789`)

## 4) Run the worker

```bash
python -m src.worker
```

## 5) Start workflows

### Fetch PagerDuty incidents

```bash
python -m src.starter fetch-pagerduty
```

### Send Slack message

```bash
python -m src.starter send-slack --text "Hello from Temporal"
```

## Notes

- Network calls happen in Activities (`src/activities.py`) to keep workflows deterministic.
- Task queue is `pagerduty-slack`.

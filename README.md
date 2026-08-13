# Lead Operations Copilot

A runnable operations layer between inbound channels and CRM. It normalizes requests, merges duplicate identities, produces an explainable qualification decision, assigns owner and SLA, and requires human approval before an idempotent CRM write.

This is not a response generator. It models the accountable business process around an AI-assisted decision.

## Capabilities

- website, Telegram, phone and email ingestion
- external event idempotency
- cross-channel merge by normalized phone or email
- explainable intent, score, priority and SLA calculation
- Sales, Solutions and Support routing
- Human-in-the-Loop approval and rejection
- CRM connector that refuses unapproved actions
- idempotent CRM write with stable record ID
- complete decision audit trail
- working operations UI with filters and new-lead form
- four ready-to-use scenarios on first start
- FastAPI, SQLite WAL, Docker and tests

## Workflow

```text
inbound event -> normalize identity -> deduplicate -> qualify and route
                                                    |
                                                    v
operator review -> approve/reject -> controlled CRM connector -> audit
```

The qualification engine is deterministic so the demo is reproducible and does not require an API key. In a production integration, an LLM may extract fields and summarize messages, but ownership, approval state, idempotency and the final connector boundary remain deterministic application logic.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
lead-copilot
```

Open <http://127.0.0.1:8090>. The first start contains four leads. Open one, inspect the decision, approve it and synchronize it to the mock CRM. Add another lead with an existing phone number to observe cross-channel merge.

## Docker

```bash
docker compose up --build
```

## Tests

```bash
pytest -q
```

Tests cover identity normalization, qualification, duplicate event delivery, cross-channel merge, approval enforcement, rejection, idempotent CRM sync and the complete API lifecycle. The release checklist also includes an automated Chromium flow for all primary UI actions and browser console errors.

## Production path

Replace the mock connector with amoCRM or Bitrix24 adapters, verify webhook signatures, add tenant-aware OAuth credentials, use PostgreSQL and a durable queue, ingest call transcripts asynchronously, configure scoring rules per client, export SLA metrics and connect the audit stream to observability tooling.

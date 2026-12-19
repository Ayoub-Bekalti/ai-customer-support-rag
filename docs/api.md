# API reference

OpenAPI / Swagger UI: `http://localhost:8000/docs`. All `/v1` endpoints require `Authorization: Bearer <SUPPORT_TOKEN>`. JSON bodies use content type application/json.

| Method | Path | Purpose / body |
|---|---|---|
| GET | /health | Dependency readiness |
| POST | /v1/documents | `{"source":"policy.md","text":"approved text"}` |
| POST | /v1/ingest-directory | `{}`: refresh mounted .md and .txt files |
| POST | /v1/tickets | `{"id":"unique","conversation_id":"conversation","message":"question"}` |
| GET | /v1/history/{conversation_id} | Ordered ticket records |
| GET | /v1/escalations | Open escalation queue |
| POST | /v1/tickets/{ticket_id}/resolve | `{"answer":"human-written response"}` |
| POST | /v1/email/poll | `{}`: process up to 25 unread messages, mark seen after successful persistence |
| POST | /v1/events | `{"id":"execution-id","detail":"sanitized error"}` |
| GET | /v1/metrics | Aggregate pipeline counts and average latency |

Ticket responses include category, sentiment, answer, status (drafted/escalated/resolved), citations with evidence IDs and sources, retrieval score, latency and timestamp. Identical repeat ID returns the existing result; same ID with different content returns HTTP 409. Invalid input returns HTTP 422; missing/wrong API token returns 401. Escalations resolve internally only.

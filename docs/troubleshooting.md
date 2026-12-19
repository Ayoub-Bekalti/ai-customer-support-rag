# Troubleshooting and operational hardening

- **API startup**: run `docker compose logs api db`; verify the database is healthy and password is URL-safe (use a hexadecimal generated password).
- **401 from API**: set header credential's name to Authorization, value to Bearer followed by SUPPORT_TOKEN. Select it in every HTTP Request node.
- **Webhook 401**: configure a separate n8n Header Auth credential, name X-Webhook-Key and a strong independent secret. Send that header in the webhook client.
- **404 from webhook**: activate/publish ticket workflow, use /webhook/support-ticket, not the editor-only /webhook-test route.
- **No evidence**: seed the directory using POST /v1/ingest-directory, verify mounted approved documents, check language and retrieval threshold.
- **No mail imported**: IMAP is intentionally disabled absent IMAP_HOST. Configure a test mailbox with TLS, IMAP enabled and provider-issued app password if supported. OAuth-only providers need a suitable IMAP adapter. Inspect n8n failure executions without exposing message content.
- **LLM unavailable**: run the optional Ollama service and pull the model; set OLLAMA_URL. If selection fails the ticket escalates. Leave URL blank to use deterministic retrieval.
- **Migration/backup**: take a PostgreSQL dump and n8n volume backup before changing version. Restore both on a separate test environment before upgrades.
- **Before public deployment**: terminate HTTPS at reverse proxy, enforce rate and payload limits, replace shared token with scoped identity, choose data retention and deletion policies, provision real monitoring/alerting and a production mail provider. Do not expose n8n or FastAPI directly.
- The system has structured outcome logging, health checks, workflow-error counts and retry for HTTP requests. Disable execution payload persistence; the ticket store still contains customer messages and must have governed access.

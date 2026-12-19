# System architecture

```mermaid
flowchart LR
  A[Authenticated webhook] --> N[n8n ticket intake]
  B[Mailbox] --> P[n8n scheduled poll]
  C[Approved Markdown and text] --> S[n8n scheduled sync]
  N --> API[Authenticated FastAPI]
  P --> API
  S --> API
  API --> V[(PostgreSQL + pgvector)]
  V --> R[Cosine retrieval]
  R --> L[Optional local Ollama selector]
  L --> G[Evidence-only response or escalation]
  G --> V
  V --> D[Human dashboard]
  E[n8n Error Trigger] --> API
```

## Boundary decisions
- n8n manages scheduling, HTTP intake, retry and workflow-failure handling.
- FastAPI holds deterministic business rules, normalization, authorization and idempotency.
- Source-scoped ingestion replaces current chunks in a single transaction. File deletions require explicit maintenance; removing a file does not delete already indexed material.
- Signed feature hashing is deterministic and multilingual at the token level, but not a pretrained semantic embedding. PostgreSQL computes actual cosine distance using pgvector; SQLite is a small local demo alternative. Evaluate recall before production.
- Local Ollama can select relevant IDs from retrieved evidence. It cannot emit arbitrary claims into the customer draft. Evidence text is returned verbatim with source citations.
- Risk terms, negative sentiment, low retrieval scores or model unavailability result in human escalation. Lexicon-based classification and sentiment require evaluation on customer-language data.
- Conversation context is scoped by conversation identifier; brief follow-ups include the previous question.
- This is a draft and human queue system, not an unattended autoresponder. Mail is received via IMAP and stored as a ticket; a human must send any external reply.
- API and editor bind to loopback by default. A single shared API token represents one trusted operator; deployment for multiple tenants requires OIDC/RBAC, identity-bound conversation authorization, audit retention and privacy review.

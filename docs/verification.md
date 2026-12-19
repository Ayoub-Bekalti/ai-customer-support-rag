# Verification evidence

- Local n8n CLI version: **2.49.9** (npm distribution, not the Compose stable version).
- Imported all **4** committed workflows with `n8n import:workflow --separate --input=...` into an isolated SQLite-backed n8n instance. The CLI reported success. Exported the combined 15-workflow catalog and verified the expected workflow names.
- Compose uses official n8n **3.6.8**, which was confirmed by the upstream changelog and Docker registry tag on 2026-12-19. Its container runtime could not be exercised in the local build environment, so CI is configured to perform a separate container integration test after publication.
- A workflow import/export confirms structural acceptance, not live end-to-end execution. See the repository's tests and integration instructions for feature-specific verification.
- Demo dashboards were captured against live synthetic-data service instances; the JSON-generated workflow topology is a documentation rendering, not evidence of live integration execution.

- Captured the actual imported workflow in the local n8n 2.49.9 editor (`n8n-editor.png`).

- Native n8n 2.49.9 webhook execution passed after binding synthetic HTTP Header Auth credentials and changing the Compose API hostname to localhost. The real webhook returned a grounded drafted shipping answer with a retrieved citation. No real mailbox, model, or customer data was used.

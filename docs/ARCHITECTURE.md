# Architecture

The same `creditlens.analysis.analyze` function powers the CLI and API. It accepts one manifest plus CSV text, validates the entire bundle, normalizes timestamps to UTC and calculates using a local decimal context with 50-digit precision. Reports are deterministic for the same supplied bundle.

```mermaid
flowchart LR
  E[Owner-approved metadata CSVs] --> V[Strict parsing and validation]
  V --> A[Decimal analysis]
  A --> R[Normalized report with source references]
  R --> S[Local SQLite store]
  R --> X[HTML / JSON / CSV]
  S --> U[React workbench on loopback]
```

Hourly reconciliation uses stable warehouse IDs and the metering view's own attributed-query column. A row contributes to the settled split only when attribution is non-null and its end is at least eight hours before the supplied export timestamp. Otherwise its entire compute amount remains unknown. Identical duplicate hours and query IDs count once; conflicting duplicates fail the complete import. No partial report is saved after validation failure.

Only complete one-hour UTC metering intervals are accepted. The selected analysis window is half-open, `[start, end)`. Metering outside it is excluded with a note. Query rankings require a positive interval within the window, before the settlement cutoff, and full coverage by exported metering intervals for the same warehouse. Crossing query boundaries are excluded rather than prorated by duration. Query-attributed totals are independent rankings; they are not subtracted from metering totals to derive idle.

Findings are review candidates: a settled idle ratio of at least 30% with at least one known compute credit; or a current standard warehouse auto-suspend snapshot disabled / above 300 seconds. These are explicit application heuristics, not Snowflake recommendations, proof of waste or savings estimates. Policies match names and may be ambiguous after renames; metering itself remains grouped by ID and name changes are flagged.

The API stores the normalized report and content-derived ID in SQLite using parameterized queries. Report count is checked inside an immediate write transaction. Duplicate imports are idempotent. Source file content exists in memory during parsing and is discarded; normalized evidence, query metadata and fingerprints persist. User-driven deletion removes the saved record. Browser reports have no external scripts, analytics, fonts or model/API calls.

The frontend is compiled React/TypeScript. FastAPI serves its static bundle and same-origin JSON/export routes. The launch script exposes only a loopback host. The browser test harness creates a temporary, independent report store and shuts down its own server after the run.

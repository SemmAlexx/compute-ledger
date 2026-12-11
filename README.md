# Compute Ledger

**Current release: [Compute Ledger 1.2.0](https://github.com/SemmAlexx/compute-ledger/releases/tag/v1.2.0).** Accounting worksheet: observed-credit reconciliation, actual source records and explicitly hypothetical scenarios. [Current product captures](https://semmalexx.github.io/compute-ledger/) · [Design checks](design-qa.md) · [Name and compatibility](docs/NAME_CHANGE.md).

The full application runs locally. Public pages contain actual captures and a clearly labelled historical 1.0 recording. Offline warehouse-compute exports only; no live Snowflake account or billing/customer dataset has been qualified. Hypothetical currency/recovery values are assumptions, not verified savings or invoices.


**Local product release 1.2** · [Watch the real product](https://semmalexx.github.io/compute-ledger/) · [Download release](https://github.com/SemmAlexx/compute-ledger/releases/tag/v1.2.0) · [User guide](docs/USER_GUIDE.md) · [Released scope](docs/RELEASE_SCOPE.md)

The public walkthrough contains actual screens and a real local recording. Install the full application on your own machine with the prerequisite check, installer and launcher in the user guide.

**An offline Snowflake compute evidence workbench.** Review warehouse credits, query attribution, incomplete telemetry and current auto-suspend settings without giving the application account credentials.

![Compute Ledger overview using synthetic data](docs/screenshots/overview.png)

Original portfolio reference application by [SemmAlexx](https://github.com/SemmAlexx). The screenshots show the running application and the included synthetic fixtures. This is a working local application; it has not been connected to a live Snowflake account or validated on client billing data.

## What works

- Import the documented UTF-8 CSV exports with a small manifest. Reject unexpected columns, malformed records, conflicting duplicates, impossible credit values and ambiguous timestamps.
- Reconcile compute into settled query execution, settled idle and unknown credits using decimal arithmetic and the **same hourly metering source**.
- Preserve null attribution, including Adaptive Warehouse metadata, as unknown. Withhold the idle split for hours within eight hours of the supplied export timestamp.
- Rank fully covered, settled query attribution by query ID and tag; keep it separate from hourly metering reconciliation.
- Review idle patterns and current auto-suspend snapshots with source record references and SHA-256 fingerprints. The application makes no account changes.
- Explore a clearly labeled hypothetical idle-recovery scenario. Currency values use the supplied rate and are not invoices or verified savings.
- Save reports locally, reopen them, delete them and export standalone HTML, JSON and spreadsheet-safe warehouse CSV. The CLI provides the same analysis without starting a web server.

## Run locally

Verified with Python **3.13.7**, Node **26.7.0**, npm **11**, and native Chromium. Start from the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip==26.3.1
.venv/bin/python -m pip install --require-hashes -r requirements.lock
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python scripts/serve.py
```

Open **http://127.0.0.1:8797** and select **Explore synthetic example**. No API key, model download, Snowflake account or external service is required for the included examples. The launch script binds only to loopback.

For a headless report, choose a fresh output directory:

```sh
.venv/bin/python -m creditlens examples/baseline --output .artifacts/my-report
```

This writes `report.html`, `report.json` and `warehouses.csv`. Open the HTML file directly or print it to PDF. The CLI refuses to overwrite those files.

## Bring your own export

Use [sql/export.sql](sql/export.sql) as a **documentation-reviewed, not live-tested** extraction recipe. An authorized account owner must run and verify the queries using an existing appropriately scoped role. No account-level grants are created by the recipe.

Select `manifest.json`, `metering.csv`, and optionally `queries.csv` and `policies.csv` together in the import panel. Copy the [example manifest](examples/baseline/manifest.json) and set the window, actual export timestamp, label and optional price. Do not use the synthetic dates as your actual collection timestamp.

The window must cover complete UTC hours, be at most 31 days, and end by the export timestamp. Each CSV supports at most 10,000 records and 1.5 MB; the API caps the complete JSON request at 6 MB. Headers are case-insensitive; the exact column sets are documented in the SQL recipe. UTF-8 BOM and CRLF are accepted. Null numeric fields use empty, `NULL`, or `\N`.

Exports can contain confidential warehouse names, query IDs and query tags. Review them before importing or sharing a report. SQL text, user names and unrelated columns are deliberately excluded by the import contract. Raw CSV content is processed in memory; the local SQLite store contains normalized report metadata, not the uploaded files. Files are not sent to a cloud service.

## Interpret the example

The baseline has **96 metered warehouse hours** across four synthetic warehouses:

| Observation | Credits |
| --- | ---: |
| Compute total | 360 |
| Settled query execution | 164 |
| Settled idle | 116 |
| Unknown split | 80 |

The partition reconciles exactly: **164 + 116 + 80 = 360**. The example rate of 3 USD/credit produces a hypothetical compute value of 1,080 USD. Recovering 25% of the observed idle amount would represent 29 credits / 87 USD **under that assumption**; no savings were achieved or measured. The second example deliberately contains recent telemetry and withholds additional idle estimates.

## Boundaries

This tool analyzes exported warehouse compute metadata. It does not cover storage, cloud-services billing adjustments, query acceleration, serverless features, AI token usage, Databricks, live provider authentication, invoice reconciliation or automatic optimization. Adaptive Warehouse query-level metering is not implemented; null hourly attribution stays unknown.

Source latency, filters and permissions may make an export incomplete. Missing hours do not prove zero cost. A current policy snapshot does not establish historical settings. Query rankings are not a full allocation of warehouse spend. Results require an account owner's review and a controlled workload test before any optimization claim.

The loopback workbench is a single-user reference app with no authentication or hosted deployment. It is not intended to be exposed on a network. See [SECURITY.md](SECURITY.md).

## Verification and design

- **26 Python checks**: exact reconciliation, null/freshness behavior, duplicates, timestamp/decimal validation, query coverage, safe exports, API boundaries, process-independent persistence, deletion and CLI operation.
- **14 Chromium checks**: real file imports, error recovery, evidence navigation, query filtering, scenario controls, all three downloads, persistence, deletion and layouts at 320 / 390 / 768 / 1440 pixels.
- TypeScript checks and production build pass. Both dependency audits report no known vulnerabilities in the inspected environment; this is a point-in-time result, not a security certification.

```sh
.venv/bin/python -m pytest -q
npm --prefix frontend run check
npm --prefix frontend run build
cd frontend
npx playwright install chromium
npm run test:e2e
```

See [verification](docs/VERIFICATION.md), [architecture](docs/ARCHITECTURE.md), [demo walkthrough](docs/DEMO.md), [market rationale](docs/MARKET_FIT.md) and [dependency notices](docs/THIRD_PARTY.md). The GitHub workflow also runs the Python checks, frontend build and real Chromium checks on Linux.

MIT for the original application. Third-party packages retain their own licenses. Snowflake is a third-party trademark; this project is independent and is not endorsed by Snowflake.

# Compute Ledger 1.0 — user guide

An offline compute-evidence workbench that reconciles exported warehouse credits into attributed, idle and unknown amounts, with portable reports.

## Install and start

Requirements: Node.js 26.7+ and npm 11+, Python 3.13. Use the source ZIP from the release, or clone the repository. Open a terminal in that project directory.

```sh
node scripts/product.mjs check
node scripts/product.mjs install
node scripts/product.mjs start
```

Open **http://127.0.0.1:8797**. The installer restores the committed dependency locks and builds the original frontend/backend; it does not replace the backend with a browser simulation. First installation needs internet access. No paid provider account or runtime API key is required for the included synthetic examples. The launcher does not install or modify system-wide PostgreSQL/.NET services. Existing occupied ports are refused by the owned stack.

Use PRODUCT_PYTHON to select an installed Python 3.13 executable. The original detailed setup route remains in the root README. Supported/verified operating-system conditions are described in [VERIFICATION.md](VERIFICATION.md).

## Access

No sign-in or provider credential is required. Keep the single-user workbench on loopback.

## Complete the workflow

1. Load the synthetic export or select the documented CSV files and manifest.
2. Reconcile settled attribution, settled idle and unknown compute exactly.
3. Inspect source references, query groups, current settings and hypothetical recovery controls.
4. Save/reopen the report and download standalone HTML, JSON or safe CSV.

## Stop, keep and recover work

Use Ctrl-C in the terminal that owns the app. Reports persist in the private .creditlens directory. Stop before copying the local SQLite state; use the actual HTML/JSON/CSV exports for portable review. Input exports may contain confidential metadata.

Retain private state outside Git and public releases. Do not delete or replace it to fix a startup error. Read the visible error, confirm required versions and free ports, then retry. The launcher never automatically resets a working database. After a crash, follow the existing recovery semantics in the root README and architecture record.

## Release boundary

Offline warehouse-compute exports only; no live Snowflake account or billing/customer dataset has been qualified. Hypothetical currency/recovery values are assumptions, not verified savings or invoices.

This is an original self-initiated product developed with AI assistance. Public examples are synthetic. No customer deployment, paid contract, customer usage or commercial outcome is claimed.

## Evidence and handover

[26 Python checks and 14 Chromium workflows](VERIFICATION.md) are described with their actual conditions and limits. The public release walkthrough presents actual captures and a real local recording. It is separate from the locally installed application.

Read [release scope](RELEASE_SCOPE.md), [architecture](ARCHITECTURE.md), the root README and SECURITY.md before adapting the product to other environments. Application code and original synthetic examples use MIT; third-party packages keep their upstream licenses and notices.

## Current 1.2 release

**Compute Ledger 1.2.0** uses a distinct working interface: Accounting worksheet: observed-credit reconciliation, actual source records and explicitly hypothetical scenarios. Current captures come from the actual local application. [Paired design QA](../design-qa.md) and [implementation CI](https://github.com/SemmAlexx/compute-ledger/actions/runs/48823439186) record the observations; the original verification below remains historical evidence. The retained 1.0 video shows the earlier name/interface.

26 domain/contract checks and 14 browser scenarios passed on the implementation commit. Offline warehouse-compute exports only; no live Snowflake account or billing/customer dataset has been qualified. Hypothetical currency/recovery values are assumptions, not verified savings or invoices.

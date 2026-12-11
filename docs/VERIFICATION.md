# Verification

Verified 2026-12-10 on macOS with Python 3.13.7, Node 26.7.0, npm 11 and native Chromium. A GitHub workflow repeats Python checks, frontend checks/build and real Chromium browser verification on Ubuntu 24.04.

| Check | Observed local result |
| --- | --- |
| Python engine/API/CLI suite | 26 passed |
| Native Chromium workflows | 14 passed, no retries |
| Responsive viewports | 320, 390, 768, 1440 px; no page overflow |
| TypeScript / production build | Passed |
| npm audit, full frontend dependency tree | 0 known vulnerabilities |
| Python environment audit after installer update | 0 known vulnerabilities |

Python checks cover the synthetic exact arithmetic oracle, null/Adaptive metadata, freshness cutoff, duplicate deduplication versus conflict rejection, nonfinite/negative/extreme decimals, UTC windows, missing metering coverage, cross-window query exclusion, extra private-column refusal, file limits, missing price/query data, deterministic fingerprints, name changes, escaped HTML and spreadsheet formula neutralization. API checks exercise import/export, idempotency, persisted reports from a second process, deletion, file permissions, origins/hosts/content types and body limits. CLI checks create actual output files and verify overwrite refusal.

Browser checks select actual four-file fixtures, navigate candidates and evidence, filter query rows, exercise the hypothetical slider, download and inspect HTML/JSON/CSV payloads, reload saved reports, handle invalid imports, delete reports, inspect partial data and capture actual screenshots.

The test client's dependency emits one upstream deprecation warning about its current HTTPX transport; tests pass. The initial virtual environment included pip 25.2 with known installer advisories. It was upgraded to 26.3.1 before the final environment audit. Application dependencies are hash-locked; the installer is a separate setup prerequisite.

No real Snowflake connection, execution of the extraction SQL, production metadata validation, performance/load benchmark, account security assessment or realized savings experiment was performed. Documentation review and synthetic fixtures do not establish provider conformance or production experience.

The initial GitHub Linux run could not launch Chromium because the runner's AppArmor policy blocks its user-namespace isolation. The test harness uses Playwright's default browser setting only when `GITHUB_ACTIONS=true` in that disposable runner; local runs retain Chromium isolation. No Mac or runner system policy is changed. See the [Playwright launch option](https://playwright.dev/docs/api/class-browsertype#browser-type-launch-option-chromium-sandbox).

## Current 1.2 release

**Compute Ledger 1.2.0** uses a distinct working interface: Accounting worksheet: observed-credit reconciliation, actual source records and explicitly hypothetical scenarios. Current captures come from the actual local application. [Paired design QA](../design-qa.md) and [implementation CI](https://github.com/SemmAlexx/compute-ledger/actions/runs/48823439186) record the observations; the original verification below remains historical evidence. The retained 1.0 video shows the earlier name/interface.

26 domain/contract checks and 14 browser scenarios passed on the implementation commit. Offline warehouse-compute exports only; no live Snowflake account or billing/customer dataset has been qualified. Hypothetical currency/recovery values are assumptions, not verified savings or invoices.

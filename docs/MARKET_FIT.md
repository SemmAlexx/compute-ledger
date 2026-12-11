# Why this reference project exists

Research snapshot: **2026-12-10**. The goal was a specialized portfolio project relevant to higher-value Upwork software work. This document distinguishes an observed posting from a market-wide opportunity claim.

The signed-in Upwork search returned **Principal Snowflake & Databricks FinOps Architect**, posted December 6, with a **7,500 USD fixed project budget**, **20–50 proposals**, and no recorded hires/offers in that snapshot. It requests read-only diagnostics and cost optimization, and explicitly limits candidates to the **US or Canada**. It is a scope reference, not a recommendation that this user is eligible to apply, a likely contract, or an estimate of this repository's value.

[Open the exact Upwork posting](https://www.upwork.com/jobs/~022129672672380719980?utm_campaign=LLM_chatgpt_MCP_jobpost&utm_content=jobpost&utm_medium=LLM&utm_source=chatgpt).

The account's newest keyword samples also contained multiple Snowflake engineering, migration and data-quality roles, plus costly NetSuite/Stripe integration roles. These are narrow first-page samples with duplicates, non-engineering work and different scopes; they are not estimates of total demand. Proposal tiers measure submitted applications, not the number of qualified or available freelancers. Low counts on very recent or low-budget posts do not establish talent scarcity. **Neither high volume for FinOps specifically nor a shortage of qualified providers was established.**

Upwork's [2026 skills report](https://www.upwork.com/research/in-demand-skills-2026) provides broader context for data and software work, using US-origin demand and prior-year marketplace earnings. It does not prove Snowflake FinOps scarcity in December or expected earnings for a new freelancer.

Compute Ledger implements a **smaller, demonstrable engineering slice**: exported Snowflake warehouse compute evidence, deterministic reconciliation, freshness/null handling, independent query rankings, review candidates, report persistence and export. It does not implement Databricks, automatic tuning, table clustering recommendations, Cortex usage analysis, verified savings or live account diagnostics. The job description is not copied into this project or used as a claim that its requirements were fulfilled.

A defensible portfolio description is: “Built an offline workbench that reconciles Snowflake-shaped metadata exports and preserves evidence and uncertainty for a compute review. Verified using synthetic fixtures and browser workflows.” Do not describe this as paid client experience, a production deployment, a provider certification or a demonstrated cost reduction.

Before selling a real optimization engagement, validate the extraction recipe in an owner-authorized environment, reconcile source completeness and pricing, measure a representative baseline, agree on workload latency constraints and verify changes with a controlled before/after experiment. The repository alone does not establish that expertise.

Technical source references, reviewed 2026-12-10:

- [Snowflake warehouse metering view](https://docs.snowflake.com/en/sql-reference/account-usage/warehouse_metering_history): hourly compute and same-view query attribution; source latency and null Adaptive attribution.
- [Snowflake query attribution view](https://docs.snowflake.com/en/sql-reference/account-usage/query_attribution_history): independent query credits, exclusions and up-to-eight-hour latency.
- [SHOW WAREHOUSES](https://docs.snowflake.com/en/sql-reference/sql/show-warehouses): current policy fields and snapshot scope.

The project treats documentation-derived behavior as an import contract, not evidence of a successful live Snowflake integration.

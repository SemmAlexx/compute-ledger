-- Read-only export recipe, reviewed against Snowflake documentation on 2026-12-10.
-- This recipe has NOT been executed against a live Snowflake account.
-- Ask the account owner to choose an existing role with appropriate view access.
-- Do not grant ACCOUNTADMIN or export SQL text, user names, or object contents.
-- Session variables/settings do not change account objects.
ALTER SESSION SET TIMEZONE = 'UTC';
SET window_start = '2026-12-01T00:00:00Z'::TIMESTAMP_TZ;
SET window_end = '2026-12-02T00:00:00Z'::TIMESTAMP_TZ;

-- Run this first. Record its UTC value as exported_at in manifest.json.
SELECT TO_CHAR(CURRENT_TIMESTAMP(), 'YYYY-MM-DD"T"HH24:MI:SS.FF3TZH:TZM') AS exported_at;

-- Export result as metering.csv, with exactly the following column headers.
SELECT
  TO_CHAR(start_time, 'YYYY-MM-DD"T"HH24:MI:SS.FF3TZH:TZM') AS START_TIME,
  TO_CHAR(end_time, 'YYYY-MM-DD"T"HH24:MI:SS.FF3TZH:TZM') AS END_TIME,
  warehouse_id AS WAREHOUSE_ID,
  warehouse_name AS WAREHOUSE_NAME,
  credits_used_compute AS CREDITS_USED_COMPUTE,
  credits_attributed_compute_queries AS CREDITS_ATTRIBUTED_COMPUTE_QUERIES
FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
WHERE start_time >= $window_start AND end_time <= $window_end
ORDER BY warehouse_id, start_time;

-- Optional queries.csv. Query tags can contain confidential application values:
-- inspect/anonymize them before sharing. NULL tags should export as empty fields.
-- Deliberately no query_text, user_name, or query acceleration estimate.
SELECT
  query_id AS QUERY_ID,
  warehouse_id AS WAREHOUSE_ID,
  warehouse_name AS WAREHOUSE_NAME,
  TO_CHAR(start_time, 'YYYY-MM-DD"T"HH24:MI:SS.FF3TZH:TZM') AS START_TIME,
  TO_CHAR(end_time, 'YYYY-MM-DD"T"HH24:MI:SS.FF3TZH:TZM') AS END_TIME,
  COALESCE(query_tag, '') AS QUERY_TAG,
  credits_attributed_compute AS CREDITS_ATTRIBUTED_COMPUTE
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_ATTRIBUTION_HISTORY
WHERE start_time >= $window_start AND end_time <= $window_end
ORDER BY warehouse_id, start_time;

-- Optional policies.csv. A current snapshot; not proof of historical settings.
SHOW WAREHOUSES
  ->> SELECT "name" AS NAME, "type" AS TYPE, "auto_suspend" AS AUTO_SUSPEND FROM $1;

-- Export CSV with UTF-8 encoding, a header, and no thousands separators.
-- Represent nullable values with empty, NULL, or \N. For a consistent mature
-- report, select a window ending at least 8 hours before exported_at.
-- Views may be incomplete due to retention, privileges, filters or source lag.

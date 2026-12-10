# Reproducible demonstration

1. Follow the README setup and start the loopback workbench.
2. Select **Explore synthetic example**. Verify the visible partition: 164 attributed + 116 idle + 80 unknown = 360 compute credits.
3. Compare the four warehouse bars. Adaptive metadata stays unknown; a partial standard warehouse export also contains null attribution.
4. Move the scenario slider from 25% to 50%. The hypothetical amount changes from 29 to 58 credits; the observed compute total stays 360.
5. Open the BI warehouse idle candidate. Inspect the 24 source metering records, then open Method for the source fingerprints and current policy snapshot.
6. Open Query costs, filter for `synthetic-202-03`, and inspect the matching record. Query totals are independent of hourly reconciliation.
7. Export HTML, JSON and CSV. The standalone HTML opens without a running server or external assets; JSON includes the full normalized evidence.
8. Select **Load partial example**, open Method and read the note about 24 recent metering records. The app withholds their idle split instead of estimating it.
9. Use **Delete report**, confirm locally, and verify that it disappears from saved reports. Exported files remain under your control.

Screenshots in `screenshots/` are captured from the actual running app by the browser verification suite. All input identities, query IDs, costs and timestamps are synthetic; they do not describe a client or a real Snowflake account.

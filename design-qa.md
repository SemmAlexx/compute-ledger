# Compute Ledger · accounting worksheet design QA

final result: passed

## Selected reference and paired evidence

The autonomous visual target is `docs/design/selected-concept.png`, 1487 × 1058. The reference and actual synthetic Northstar report appear together in `comparison-final.jpg` and `comparison-focused.jpg`, at the same 1487 CSS-pixel width and 25% scenario. The main ledger starts at y317 versus reference y316; its width is 970 versus reference 974. The four-part reconciliation, rust/amber paper palette, book serif and warehouse ledger replace the old sidebar and KPI cards.

## Visual corrections and intentional differences

Native comparison corrected the header and equation height, section rhythm and ledger density. Warehouse bar lengths remain proportional to the actual maximum warehouse compute: 144, 96, 72 and 48. The generated concept's shorter-warehouse bar proportions are inconsistent with those values, so the actual chart preserves correct arithmetic. All segment labels use actual values. Settlement counts, saved-report selection and supplied-price/modelled-total context remain available. Unknown is shown with a distinct labelled/dashed segment rather than a decorative generated texture. The mobile equation preserves all operators in a vertical reconciliation; no term disappears at a breakpoint. Minor typography and control differences are P3. No P0, P1 or P2 issue remains in the verified screens.

## Native application verification

Loaded the real synthetic report: 360 observed = 164 attributed + 116 settled idle + 80 unknown credits. Keyboard-adjusted hypothetical recovery to 0%, 5%, 50% and back to 25%; the observed reconciliation remained unchanged (50% yielded 58 credits). Opened the BI_WH idle-review candidate and its 24 source records, filtered the actual synthetic-202-03 query and inspected query/source fingerprints and interpretation rules. Loaded the partial example: 126 attributed + 90 idle + 144 unknown = 360; 24 recent metering records were withheld from the idle claim. Reloaded and reopened the persisted report through the saved-report control.

All four views passed native layout checks at 320, 390, 768 and 1440 CSS pixels (16 combinations), without document overflow. Final browser warning/error logs were empty.

## File operations and automated regression gate

The local in-app browser's file-chooser/download automation did not complete; a Chrome fallback was unavailable because its extension UI was open. These local adapter checks are recorded as unavailable, not as passed native imports/downloads. No user interaction is required to complete the project verification: the repository's existing GitHub Chromium suite performs real four-file selection, report persistence, portable downloads, refused imports and the full application workflow against the actual backend. Release is gated on that complete suite passing.

Independently inspected actual HTTP export bytes and canonical download filenames: JSON 37544 bytes, HTML 5494 bytes and CSV 179 bytes. JSON retained the four exact totals; HTML contained the current product name and Bundle SHA-256; CSV contained four warehouse rows. The export check did not print private input or credentials. Native Python tests: 26 passed (one upstream deprecation warning). TypeScript/build passed and npm audit reported zero vulnerabilities.

## Public materials

The independent public worksheet uses current real captures and a clearly labelled synthetic accounting table. Native browser checks passed 320/390/768/1440 layouts, loaded images, source navigation and copied-command confirmation; console warning/error logs were empty. Historical CreditLens 1.0 video is explicitly labelled with the previous name and interface. The generated concept is a design target only, never presented as a running-product capture.

## Boundary

Offline compute exports, without account credentials, live Snowflake execution or qualified billing/customer data. Currency and recovery values are supplied assumptions; no verified savings, invoices or annual forecast. Original self-initiated portfolio work with synthetic examples.

## CI follow-up

The first 1.2 CI run passed 13/14 browser scenarios, including actual four-file import/persistence and all three downloaded report formats. It caught an exact label lookup for the warehouse filter whose wrapping label also contained option text. The real select now has the explicit Warehouse accessible name; the selected warehouse, 24-row evidence and source-reference assertions are retained. The complete rerun remains required before release.

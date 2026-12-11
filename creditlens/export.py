"""Portable, inert HTML and spreadsheet-safe CSV exports."""

import csv
import html
import io
from decimal import Decimal


def warehouse_csv(report):
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    fields = [
        "id",
        "name",
        "compute",
        "attributed",
        "idle",
        "unknown",
        "hours",
        "known_hours",
    ]
    writer.writerow(fields)
    for warehouse in report["warehouses"]:
        writer.writerow([safe_cell(warehouse[key]) for key in fields])
    return output.getvalue()


def safe_cell(value):
    value = str(value)
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def html_report(report, reduction="0.25"):
    share = Decimal(str(reduction))
    if not share.is_finite() or not 0 <= share <= 1:
        raise ValueError("Scenario share must be between zero and one.")

    def e(value):
        return html.escape(str(value), quote=True)

    totals = report["totals"]
    rows = "".join(
        "<tr>"
        + "".join(
            f"<td>{e(w[k])}</td>"
            for k in (
                "name",
                "compute",
                "attributed",
                "idle",
                "unknown",
                "known_hours",
                "hours",
            )
        )
        + "</tr>"
        for w in report["warehouses"]
    )
    findings = "".join(
        f"<li><strong>{e(f['title'])}</strong><p>{e(f['detail'])}</p><small>{e(', '.join(f['refs']))}</small></li>"
        for f in report["findings"]
    )
    warnings = "".join(
        f"<li>{e(w)}</li>" for w in report["warnings"] + report["limitations"]
    )
    sources = "".join(
        f"<tr><td>{e(s['file'])}</td><td>{s['records']}</td><td><code>{e(s['sha256'])}</code></td></tr>"
        for s in report["sources"]
    )
    scenario = Decimal(totals["idle"]) * share
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'">
<title>Compute Ledger · {e(report["label"])}</title>
<style>body{{font:16px/1.6 system-ui;color:#142b2a;background:#f5f7f5;max-width:1100px;margin:40px auto;padding:0 24px}}h1{{font-size:42px}}h2{{margin-top:40px}}.card{{background:white;padding:24px;border:1px solid #d7dfdc;border-radius:16px}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:12px;border-bottom:1px solid #d7dfdc}}.scroll{{overflow:auto}}code{{word-break:break-all;font-size:12px}}small{{color:#4c6462}}li{{margin:14px 0}}@media print{{body{{background:white;margin:0}}}}</style>
<p>Compute Ledger / COMPUTE EVIDENCE REPORT</p><h1>{e(report["label"])}</h1>
<p>{e(report["window"]["start"])} → {e(report["window"]["end"])}</p>
<div class="card"><strong>{e(totals["compute"])} compute credits</strong> · {e(totals["idle"])} settled idle · {e(totals["unknown"])} unknown split
<p>Price assumption: {e(report["price"]["per_credit"])} {e(report["price"]["currency"])}/credit. Modeled compute value: {e(totals["modeled_compute_cost"])}. This is not an invoice.</p></div>
<h2>Warehouse reconciliation</h2><div class="scroll"><table><tr><th>Warehouse</th><th>Compute</th><th>Attributed</th><th>Idle</th><th>Unknown</th><th>Known hours</th><th>Metered hours</th></tr>{rows}</table></div>
<h2>Review queue</h2><ul>{findings or "<li>No review rules triggered.</li>"}</ul>
<h2>Hypothetical scenario</h2><p>Recovering {e(share * 100)}% of settled idle would represent {e(scenario)} credits in this observed window. This is a user-selected assumption, not measured savings or an annual forecast. Validate with a controlled workload test.</p>
<h2>Evidence and scope</h2><ul>{warnings}</ul><div class="scroll"><table><tr><th>Source</th><th>Records</th><th>SHA-256</th></tr>{sources}</table></div>
<p><small>Bundle SHA-256: {e(report["bundle_sha256"])}. Record references use CSV record positions, including the header as record 1.</small></p></html>"""

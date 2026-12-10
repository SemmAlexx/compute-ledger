import csv
import hashlib
import io
from decimal import Decimal, localcontext
from pathlib import Path

from creditlens.__main__ import load_directory
from creditlens.analysis import analyze

ROOT = Path(__file__).resolve().parent.parent


def test_raw_utf8_bom_and_crlf_fingerprints_match_uploaded_bytes():
    bundle = load_directory(ROOT / "examples" / "baseline")
    raw = ("\ufeff" + bundle["files"]["metering.csv"]).encode("utf-8")
    bundle["files"]["metering.csv"] = raw.decode("utf-8")
    report = analyze(bundle)
    source = next(s for s in report["sources"] if s["file"] == "metering.csv")
    assert source["sha256"] == hashlib.sha256(raw).hexdigest()
    assert report["totals"]["compute"] == "360"


def test_high_magnitude_currency_model_retains_decimal_precision():
    bundle = load_directory(ROOT / "examples" / "baseline")
    bundle["credit_price"] = "9999.999999999999"
    rows = list(csv.DictReader(io.StringIO(bundle["files"]["metering.csv"])))
    for row in rows:
        row["CREDITS_USED_COMPUTE"] = "999999999999.999999999999"
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    bundle["files"]["metering.csv"] = output.getvalue()
    report = analyze(bundle)
    with localcontext() as context:
        context.prec = 50
        expected = (
            Decimal("999999999999.999999999999") * 96 * Decimal(bundle["credit_price"])
        )
        assert Decimal(report["totals"]["modeled_compute_cost"]) == expected

import copy
import csv
import io
from decimal import Decimal
from pathlib import Path

import pytest

from creditlens.__main__ import load_directory
from creditlens.analysis import InputError, analyze
from creditlens.export import html_report, warehouse_csv

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def bundle():
    return load_directory(ROOT / "examples" / "baseline")


def rewrite(bundle, filename, change):
    rows = list(csv.DictReader(io.StringIO(bundle["files"][filename])))
    change(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    bundle["files"][filename] = out.getvalue()


def test_expected_accounting_partition(bundle):
    report = analyze(bundle)
    t = report["totals"]
    assert {
        key: Decimal(t[key]) for key in ["compute", "attributed", "idle", "unknown"]
    } == {"compute": 360, "attributed": 164, "idle": 116, "unknown": 80}
    assert Decimal(t["compute"]) == sum(
        Decimal(t[k]) for k in ["attributed", "idle", "unknown"]
    )
    assert Decimal(t["modeled_compute_cost"]) == 1080
    assert t["metered_hours"] == 96
    assert len(report["queries"]) == 68
    assert len(report["findings"]) == 4


def test_null_and_adaptive_stay_unknown(bundle):
    report = analyze(bundle)
    adaptive = next(w for w in report["warehouses"] if w["id"] == "404")
    assert Decimal(adaptive["unknown"]) == 72
    assert adaptive["idle_ratio"] is None and adaptive["idle"] == "0"
    assert not any(
        f["kind"] == "idle" and f["warehouse_id"] == "404" for f in report["findings"]
    )


def test_freshness_withholds_recent_idle(bundle):
    bundle["exported_at"] = "2026-12-02T02:00:00Z"
    report = analyze(bundle)
    assert Decimal(report["totals"]["compute"]) == 360
    assert Decimal(report["totals"]["idle"]) == 90
    assert sum(e["status"] == "recent" for e in report["evidence"]) == 24
    assert len(report["queries"]) == 54


def test_duplicate_metering_does_not_inflate_cost(bundle):
    rewrite(bundle, "metering.csv", lambda rows: rows.append(dict(rows[0])))
    report = analyze(bundle)
    assert report["totals"]["compute"] == "360"
    assert any("counted once" in w for w in report["warnings"])


def test_conflicting_hour_is_rejected(bundle):
    def conflict(rows):
        row = dict(rows[0])
        row["CREDITS_USED_COMPUTE"] = "99"
        rows.append(row)

    rewrite(bundle, "metering.csv", conflict)
    with pytest.raises(InputError, match="conflicting duplicate"):
        analyze(bundle)


@pytest.mark.parametrize(
    "value", ["NaN", "Infinity", "-0.1", "1e100000", "0.0000000000001"]
)
def test_unsafe_credit_values_rejected(bundle, value):
    rewrite(
        bundle, "metering.csv", lambda rows: rows[0].update(CREDITS_USED_COMPUTE=value)
    )
    with pytest.raises(InputError, match="finite nonnegative"):
        analyze(bundle)


def test_impossible_attribution_rejected(bundle):
    rewrite(
        bundle,
        "metering.csv",
        lambda rows: rows[0].update(CREDITS_ATTRIBUTED_COMPUTE_QUERIES="9"),
    )
    with pytest.raises(InputError, match="exceed compute"):
        analyze(bundle)


def test_timezone_and_window_contract(bundle):
    for key, value in [
        ("start", "2026-12-01T00:00:00"),
        ("end", "2026-12-02T00:15:00Z"),
        ("end", "2026-12-03T00:00:00Z"),
    ]:
        changed = copy.deepcopy(bundle)
        changed[key] = value
        with pytest.raises(InputError):
            analyze(changed)
    bundle["start"] = "2026-12-01T02:00:00+02:00"
    assert analyze(bundle)["window"]["start"] == "2026-12-01T00:00:00Z"


def test_cross_boundary_query_not_prorated(bundle):
    rewrite(
        bundle,
        "queries.csv",
        lambda rows: rows[0].update(START_TIME="2026-11-30T23:55:00Z"),
    )
    report = analyze(bundle)
    assert len(report["queries"]) == 67
    assert report["totals"]["idle"] == "116"


def test_metering_gap_blocks_query_ranking(bundle):
    def change(rows):
        rows[0]["END_TIME"] = "2026-12-01T02:15:00Z"

    rewrite(bundle, "queries.csv", change)
    rewrite(bundle, "metering.csv", lambda rows: rows.pop(1))
    report = analyze(bundle)
    assert all(q["id"] != "synthetic-101-00" for q in report["queries"])


def test_query_conflict_rejected(bundle):
    def conflict(rows):
        row = dict(rows[0])
        row["CREDITS_ATTRIBUTED_COMPUTE"] = "8"
        rows.append(row)

    rewrite(bundle, "queries.csv", conflict)
    with pytest.raises(InputError, match="duplicate query"):
        analyze(bundle)


def test_extra_private_column_refused(bundle):
    bundle["files"]["queries.csv"] = bundle["files"]["queries.csv"].replace(
        "QUERY_ID,", "QUERY_TEXT,QUERY_ID,", 1
    )
    with pytest.raises(InputError, match="exactly these columns"):
        analyze(bundle)


def test_empty_file_oversized_and_bad_schema_refused(bundle):
    for content in ["", "x" * 1_500_001, "A,A\n1,2\n", "\x00"]:
        changed = copy.deepcopy(bundle)
        changed["files"]["metering.csv"] = content
        with pytest.raises(InputError):
            analyze(changed)


def test_missing_queries_and_price_are_explicit(bundle):
    del bundle["files"]["queries.csv"]
    bundle["credit_price"] = None
    report = analyze(bundle)
    assert report["totals"]["modeled_compute_cost"] is None and report["queries"] == []
    assert any("ranking is unavailable" in w for w in report["warnings"])


def test_decimal_precision_and_reproducibility(bundle):
    bundle["credit_price"] = "0.123456789123"
    one = analyze(bundle)
    two = analyze(copy.deepcopy(bundle))
    assert one == two
    assert Decimal(one["totals"]["modeled_compute_cost"]) == Decimal(360) * Decimal(
        bundle["credit_price"]
    )
    changed = copy.deepcopy(bundle)
    changed["files"]["metering.csv"] += "\n"
    assert analyze(changed)["bundle_sha256"] != one["bundle_sha256"]


def test_rename_grouped_by_id(bundle):
    rewrite(
        bundle, "metering.csv", lambda rows: rows[0].update(WAREHOUSE_NAME="RENAMED_WH")
    )
    report = analyze(bundle)
    assert len(report["warehouses"]) == 4
    assert any("multiple names" in w for w in report["warnings"])


def test_html_escapes_and_csv_neutralizes_formula(bundle):
    bundle["label"] = '<img src=x onerror="alert(1)">'
    rewrite(
        bundle,
        "metering.csv",
        lambda rows: [
            row.update(WAREHOUSE_NAME="=SUM(1+1)")
            for row in rows
            if row["WAREHOUSE_ID"] == "101"
        ],
    )
    report = analyze(bundle)
    output = html_report(report)
    assert "<img src=x" not in output and "&lt;img src=x" in output
    assert "'none'" in output and "<script" not in output
    assert "'=SUM(1+1)" in warehouse_csv(report)
    with pytest.raises(ValueError):
        html_report(report, "NaN")

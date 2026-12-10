"""Deterministic, decimal arithmetic over a deliberately small export contract."""

import csv
import hashlib
import io
import json
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal, InvalidOperation, localcontext

MAX_FILE_BYTES = 1_500_000
MAX_ROWS = 10_000
SCHEMAS = {
    "metering.csv": {
        "START_TIME",
        "END_TIME",
        "WAREHOUSE_ID",
        "WAREHOUSE_NAME",
        "CREDITS_USED_COMPUTE",
        "CREDITS_ATTRIBUTED_COMPUTE_QUERIES",
    },
    "queries.csv": {
        "QUERY_ID",
        "WAREHOUSE_ID",
        "WAREHOUSE_NAME",
        "START_TIME",
        "END_TIME",
        "QUERY_TAG",
        "CREDITS_ATTRIBUTED_COMPUTE",
    },
    "policies.csv": {"NAME", "TYPE", "AUTO_SUSPEND"},
}


class InputError(ValueError):
    pass


def stamp(value):
    try:
        result = datetime.fromisoformat(str(value))
        if result.tzinfo is None or result.utcoffset() is None:
            raise ValueError()
        return result.astimezone(UTC)
    except (ValueError, TypeError, OverflowError):
        raise InputError(
            "Timestamps must be ISO 8601 with an explicit UTC offset."
        ) from None


def iso(value):
    return value.isoformat().replace("+00:00", "Z")


def decimal(value, field="credits", nullable=False):
    if nullable and str(value).strip().upper() in {"", "NULL", "\\N"}:
        return None
    try:
        raw = str(value).strip()
        if len(raw) > 40:
            raise ValueError()
        result = Decimal(raw)
        if not result.is_finite() or result < 0 or result > Decimal(1000000000000):
            raise ValueError()
        if result.as_tuple().exponent < -12:
            raise ValueError()
        return result
    except (ValueError, InvalidOperation):
        raise InputError(
            f"{field} must be a finite nonnegative decimal (up to 12 decimals)."
        ) from None


def number(value):
    return format(value, "f") if value is not None else None


def text_value(value, field, optional=False, maximum=160):
    if not isinstance(value, str) or (not optional and not value.strip()):
        raise InputError(f"{field} must contain text.")
    if len(value) > maximum or any(
        ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in value
    ):
        raise InputError(
            f"{field} contains unsupported control characters or is too long."
        )
    return value


def parse_file(name, content):
    try:
        size = (
            len(content.encode("utf-8"))
            if isinstance(content, str)
            else MAX_FILE_BYTES + 1
        )
    except UnicodeError:
        raise InputError(f"{name}: file must contain valid UTF-8 text.") from None
    if size > MAX_FILE_BYTES:
        raise InputError(
            f"{name}: file must be UTF-8 text, at most {MAX_FILE_BYTES} bytes."
        )
    if "\x00" in content:
        raise InputError(f"{name}: NUL characters are not permitted.")
    reader = csv.DictReader(io.StringIO(content.lstrip("\ufeff")), strict=True)
    try:
        fields = reader.fieldnames
        if fields is None:
            raise InputError(f"{name}: header is missing.")
        normalized = [f.strip().upper() for f in fields]
        if len(set(normalized)) != len(normalized) or set(normalized) != SCHEMAS[name]:
            raise InputError(
                f"{name}: use exactly these columns: {', '.join(sorted(SCHEMAS[name]))}."
            )
        rows = []
        for index, row in enumerate(reader, 2):
            if index > MAX_ROWS + 1:
                raise InputError(f"{name}: at most {MAX_ROWS} records are supported.")
            if None in row or any(value is None for value in row.values()):
                raise InputError(
                    f"{name}: record {index} has the wrong number of fields."
                )
            clean = {
                normalized[i]: row[field].strip() for i, field in enumerate(fields)
            }
            rows.append((f"{name}#{index}", clean))
        return rows
    except csv.Error:
        raise InputError(f"{name}: malformed CSV.") from None


def analyze(bundle):
    with localcontext() as context:
        context.prec = 50
        return _analyze(bundle)


def _analyze(bundle):
    if not isinstance(bundle, dict):
        raise InputError("Expected an export bundle object.")
    allowed = {
        "label",
        "start",
        "end",
        "exported_at",
        "credit_price",
        "currency",
        "files",
    }
    if set(bundle) - allowed:
        raise InputError("Bundle contains unsupported properties.")
    label = text_value(bundle.get("label"), "Label", maximum=80)
    start, end, exported = (
        stamp(bundle.get(k)) for k in ("start", "end", "exported_at")
    )
    if any(t.minute or t.second or t.microsecond for t in (start, end)):
        raise InputError("Analysis boundaries must be complete UTC hours.")
    if not start < end <= exported or end - start > timedelta(days=31):
        raise InputError(
            "Use a positive window of at most 31 days, ending by export time."
        )
    price = (
        None
        if bundle.get("credit_price") in (None, "")
        else decimal(bundle["credit_price"], "Credit price")
    )
    if price is not None and price > 10000:
        raise InputError("Credit price exceeds the supported range.")
    currency = bundle.get("currency", "USD")
    if (
        not isinstance(currency, str)
        or len(currency) != 3
        or not currency.isascii()
        or not currency.isalpha()
    ):
        raise InputError("Currency must be a three-letter code.")
    files = bundle.get("files")
    if (
        not isinstance(files, dict)
        or "metering.csv" not in files
        or set(files) - set(SCHEMAS)
    ):
        raise InputError(
            "Include metering.csv and optionally queries.csv and policies.csv."
        )
    parsed = {name: parse_file(name, content) for name, content in files.items()}
    if not parsed["metering.csv"]:
        raise InputError("Metering export must include at least one row.")
    sources = [
        {
            "file": name,
            "sha256": hashlib.sha256(files[name].encode()).hexdigest(),
            "records": len(parsed[name]),
        }
        for name in sorted(files)
    ]
    cutoff = exported - timedelta(hours=8)
    seen, windows = {}, defaultdict(list)
    warehouses, evidence, findings, warnings = {}, [], [], []
    duplicates, outside, recent = 0, 0, 0
    for ref, row in parsed["metering.csv"]:
        wid = text_value(row["WAREHOUSE_ID"], "Warehouse ID")
        name = text_value(row["WAREHOUSE_NAME"], "Warehouse name")
        a, b = stamp(row["START_TIME"]), stamp(row["END_TIME"])
        if a.minute or a.second or a.microsecond or b - a != timedelta(hours=1):
            raise InputError(
                f"{ref}: metering intervals must be complete single UTC hours."
            )
        compute = decimal(row["CREDITS_USED_COMPUTE"])
        attributed = decimal(row["CREDITS_ATTRIBUTED_COMPUTE_QUERIES"], nullable=True)
        if attributed is not None and attributed > compute:
            raise InputError(
                f"{ref}: attributed credits exceed compute credits; reconcile the export."
            )
        key = (wid, a)
        normalized = (name, b, compute, attributed)
        if key in seen:
            if seen[key] != normalized:
                raise InputError(f"{ref}: conflicting duplicate warehouse hour.")
            duplicates += 1
            continue
        seen[key] = normalized
        if a < start or b > end:
            outside += 1
            continue
        known = attributed is not None and b <= cutoff
        recent += int(b > cutoff)
        if wid not in warehouses:
            warehouses[wid] = {
                "id": wid,
                "name": name,
                "aliases": set(),
                "compute": Decimal(0),
                "attributed": Decimal(0),
                "idle": Decimal(0),
                "unknown": Decimal(0),
                "known_compute": Decimal(0),
                "hours": 0,
                "known_hours": 0,
                "refs": [],
            }
        w = warehouses[wid]
        w["aliases"].add(name)
        w["compute"] += compute
        w["hours"] += 1
        w["refs"].append(ref)
        if known:
            w["known_hours"] += 1
            w["known_compute"] += compute
            w["attributed"] += attributed
            w["idle"] += compute - attributed
        else:
            w["unknown"] += compute
        windows[wid].append((a, b))
        evidence.append(
            {
                "ref": ref,
                "warehouse_id": wid,
                "warehouse": name,
                "start": iso(a),
                "end": iso(b),
                "compute": number(compute),
                "attributed": number(attributed),
                "idle": number(compute - attributed) if known else None,
                "status": "settled"
                if known
                else "recent"
                if b > cutoff
                else "null attribution",
            }
        )
    if not warehouses:
        raise InputError("No metered warehouse hours fall inside this analysis window.")
    policy_seen = set()
    policies = []
    for ref, row in parsed.get("policies.csv", []):
        name = text_value(row["NAME"], "Policy name")
        kind = text_value(row["TYPE"], "Warehouse type")
        if name in policy_seen:
            raise InputError(f"{ref}: duplicate policy name.")
        policy_seen.add(name)
        suspend = decimal(row["AUTO_SUSPEND"], "Auto suspend", nullable=True)
        if suspend is not None and suspend != suspend.to_integral_value():
            raise InputError(
                f"{ref}: auto suspend must be an integer number of seconds."
            )
        policies.append(
            {"name": name, "type": kind, "auto_suspend": number(suspend), "ref": ref}
        )
        matches = [w for w in warehouses.values() if name in w["aliases"]]
        if kind.upper() != "STANDARD":
            warnings.append(
                f"{ref}: {name} is {kind}; only STANDARD warehouse policies are interpreted."
            )
        elif matches and (suspend is None or suspend == 0 or suspend > 300):
            findings.append(
                {
                    "kind": "policy",
                    "title": f"Review auto-suspend · {name}",
                    "detail": f"Current snapshot: {'disabled' if not suspend else str(suspend) + ' seconds'}. Confirm workload and cache needs before a controlled change. This does not establish historical settings or savings.",
                    "warehouse_id": matches[0]["id"],
                    "refs": [ref],
                    "credits": None,
                }
            )
    queries, query_seen, query_excluded = [], {}, 0
    for ref, row in parsed.get("queries.csv", []):
        qid = text_value(row["QUERY_ID"], "Query ID")
        wid = text_value(row["WAREHOUSE_ID"], "Query warehouse ID")
        name = text_value(row["WAREHOUSE_NAME"], "Query warehouse name")
        tag = text_value(row["QUERY_TAG"], "Query tag", optional=True, maximum=256)
        a, b = stamp(row["START_TIME"]), stamp(row["END_TIME"])
        credits = decimal(row["CREDITS_ATTRIBUTED_COMPUTE"])
        if b <= a:
            raise InputError(f"{ref}: query end precedes query start.")
        normalized = (wid, name, tag, a, b, credits)
        if qid in query_seen:
            if query_seen[qid] != normalized:
                raise InputError(f"{ref}: conflicting duplicate query ID.")
            duplicates += 1
            continue
        query_seen[qid] = normalized
        intervals = sorted(windows.get(wid, []))
        covered_until = a
        for left, right in intervals:
            if left <= covered_until < right:
                covered_until = right
        if (
            a < start
            or b > end
            or b > cutoff
            or wid not in warehouses
            or covered_until < b
        ):
            query_excluded += 1
            continue
        queries.append(
            {
                "id": qid,
                "warehouse_id": wid,
                "warehouse": name,
                "tag": tag or "Untagged",
                "credits": number(credits),
                "start": iso(a),
                "end": iso(b),
                "ref": ref,
            }
        )
    query_groups = defaultdict(lambda: {"credits": Decimal(0), "count": 0, "refs": []})
    for q in queries:
        group = query_groups[(q["warehouse_id"], q["tag"])]
        group["credits"] += Decimal(q["credits"])
        group["count"] += 1
        group["refs"].append(q["ref"])
    warehouse_rows = []
    for wid, w in sorted(warehouses.items()):
        ratio = w["idle"] / w["known_compute"] if w["known_compute"] else None
        if ratio is not None and ratio >= Decimal("0.30") and w["known_compute"] >= 1:
            findings.append(
                {
                    "kind": "idle",
                    "title": f"Investigate idle compute · {w['name']}",
                    "detail": "At least 30% of settled, non-null compute is idle under the metering view's definition. Review schedules and suspension; validate latency before and after. Idle credits are not guaranteed recoverable savings.",
                    "warehouse_id": wid,
                    "refs": w["refs"],
                    "credits": number(w["idle"]),
                }
            )
        if len(w["aliases"]) > 1:
            warnings.append(
                f"Warehouse {wid} has multiple names; metering is grouped by stable ID, policies match names only."
            )
        warehouse_rows.append(
            {
                "id": wid,
                "name": w["name"],
                "aliases": sorted(w["aliases"]),
                **{
                    k: number(w[k])
                    for k in (
                        "compute",
                        "attributed",
                        "idle",
                        "unknown",
                        "known_compute",
                    )
                },
                "idle_ratio": number(ratio),
                "hours": w["hours"],
                "known_hours": w["known_hours"],
            }
        )
    total = {
        k: sum((w[k] for w in warehouses.values()), Decimal(0))
        for k in ("compute", "attributed", "idle", "unknown")
    }
    if recent:
        warnings.append(
            f"{recent} metering records are newer than the conservative eight-hour settlement cutoff; their idle split is withheld."
        )
    if total["unknown"]:
        warnings.append(
            "Unknown compute includes null attribution or recent hours. Null is never treated as zero; Adaptive Warehouse attribution is not supported."
        )
    if duplicates:
        warnings.append(f"{duplicates} identical duplicate records were counted once.")
    if outside:
        warnings.append(
            f"{outside} metering records outside the requested window were excluded."
        )
    if query_excluded:
        warnings.append(
            f"{query_excluded} queries were excluded from ranking: outside the window, too recent, or not fully covered by exported metering hours."
        )
    if "queries.csv" not in files:
        warnings.append("No query export supplied; query ranking is unavailable.")
    digest = hashlib.sha256(
        json.dumps(bundle, sort_keys=True, ensure_ascii=False).encode()
    ).hexdigest()
    return {
        "schema_version": 1,
        "id": digest[:24],
        "bundle_sha256": digest,
        "label": label,
        "window": {
            "start": iso(start),
            "end": iso(end),
            "exported_at": iso(exported),
            "settled_through": iso(cutoff),
        },
        "price": {"per_credit": number(price), "currency": currency.upper()},
        "totals": {
            **{k: number(v) for k, v in total.items()},
            "modeled_compute_cost": number(total["compute"] * price)
            if price is not None
            else None,
            "metered_hours": len(evidence),
            "warehouses": len(warehouses),
        },
        "warehouses": sorted(
            warehouse_rows, key=lambda w: Decimal(w["compute"]), reverse=True
        ),
        "queries": sorted(queries, key=lambda q: Decimal(q["credits"]), reverse=True),
        "groups": [
            {
                "warehouse_id": wid,
                "tag": tag,
                "credits": number(g["credits"]),
                "count": g["count"],
                "refs": g["refs"],
            }
            for (wid, tag), g in sorted(
                query_groups.items(), key=lambda item: item[1]["credits"], reverse=True
            )
        ],
        "evidence": sorted(evidence, key=lambda e: (e["warehouse_id"], e["start"])),
        "sources": sources,
        "policies": policies,
        "findings": findings,
        "warnings": warnings,
        "limitations": [
            "Export-only analysis; no Snowflake account connection or live SQL execution was tested.",
            "Compute credits only. Storage, cloud-services billing adjustments, serverless, AI tokens, query acceleration and contractual discounts are outside this report.",
            "Metering split uses the same hourly view, not a subtraction of query totals. Query credits are ranked independently and may cross hour boundaries.",
            "Missing hours do not establish zero spend. Export filters, account scope and access completeness require owner verification.",
            "Current policies are a snapshot, not historical evidence. No production changes or guaranteed savings are proposed automatically.",
        ],
    }

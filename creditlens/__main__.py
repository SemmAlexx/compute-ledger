import argparse
import json
from pathlib import Path

from .analysis import InputError, analyze
from .export import html_report, warehouse_csv


def load_directory(directory):
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text())
    manifest["files"] = {
        p.name: p.read_bytes().decode("utf-8") for p in sorted(directory.glob("*.csv"))
    }
    return manifest


def main():
    parser = argparse.ArgumentParser(
        description="Analyze a local Snowflake metadata export directory."
    )
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = analyze(load_directory(args.directory))
    except (InputError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, body in {
        "report.json": json.dumps(report, indent=2),
        "report.html": html_report(report),
        "warehouses.csv": warehouse_csv(report),
    }.items():
        target = args.output / name
        if target.exists():
            parser.error(
                f"Refusing to overwrite {name}; select a fresh output directory."
            )
    for name, body in {
        "report.json": json.dumps(report, indent=2),
        "report.html": html_report(report),
        "warehouses.csv": warehouse_csv(report),
    }.items():
        (args.output / name).write_text(body, encoding="utf-8")
    print(
        f"Analyzed {report['totals']['metered_hours']} warehouse hours; report {report['id']}."
    )


if __name__ == "__main__":
    main()

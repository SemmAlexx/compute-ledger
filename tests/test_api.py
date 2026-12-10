import json
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from creditlens.__main__ import load_directory
from creditlens.app import create_app

ROOT = Path(__file__).resolve().parent.parent


def test_import_export_restart_and_delete(tmp_path):
    client = TestClient(create_app(tmp_path, False))
    bundle = load_directory(ROOT / "examples" / "baseline")
    response = client.post("/api/reports", json=bundle)
    assert response.status_code == 201
    report = response.json()
    rid = report["id"]
    assert client.post("/api/reports", json=bundle).json()["id"] == rid
    assert len(client.get("/api/reports").json()) == 1
    for ext in ["json", "html", "csv"]:
        export = client.get(f"/api/reports/{rid}.{ext}")
        assert (
            export.status_code == 200
            and "attachment" in export.headers["content-disposition"]
        )
    new_process = subprocess.run(
        [
            sys.executable,
            "-c",
            "from creditlens.store import Store; import sys; assert len(Store(sys.argv[1]).list()) == 1",
            str(tmp_path),
        ],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert new_process.returncode == 0, new_process.stderr
    second = TestClient(create_app(tmp_path, False))
    assert second.get(f"/api/reports/{rid}").json() == report
    assert second.delete(f"/api/reports/{rid}").json() == {"deleted": True}
    assert client.get(f"/api/reports/{rid}").status_code == 404
    assert client.get("/api/reports").json() == []
    assert (tmp_path / "reports.sqlite3").stat().st_mode & 0o777 == 0o600
    assert list(tmp_path.glob("*.csv")) == []


def test_loopback_host_origin_content_type_and_size_guards(tmp_path):
    client = TestClient(create_app(tmp_path, False))
    assert (
        client.post(
            "/api/examples/baseline", headers={"Origin": "https://outside.example"}
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/examples/baseline", headers={"sec-fetch-site": "cross-site"}
        ).status_code
        == 403
    )
    assert (
        client.get("/api/health", headers={"Host": "outside.example"}).status_code
        == 400
    )
    assert client.post("/api/reports", content="x").status_code == 415
    assert (
        client.post(
            "/api/reports",
            content="[broken",
            headers={"Content-Type": "application/json"},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/reports",
            content="x" * 6_000_001,
            headers={"Content-Type": "application/json"},
        ).status_code
        == 413
    )
    assert client.post("/api/examples/not-a-path").status_code == 404
    assert client.delete("/api/reports/missing").status_code == 404
    assert (
        client.post(
            "/api/examples/baseline", headers={"Origin": "http://testserver"}
        ).status_code
        == 201
    )


def test_cli_generates_portable_reports_and_refuses_overwrite(tmp_path):
    command = [
        sys.executable,
        "-m",
        "creditlens",
        "examples/baseline",
        "--output",
        str(tmp_path / "out"),
    ]
    result = subprocess.run(
        command, check=False, cwd=ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr
    report = json.loads((tmp_path / "out/report.json").read_text())
    assert report["totals"]["compute"] == "360"
    assert (tmp_path / "out/report.html").exists() and (
        tmp_path / "out/warehouses.csv"
    ).exists()
    before = (tmp_path / "out/report.json").read_bytes()
    assert (
        subprocess.run(command, check=False, cwd=ROOT, capture_output=True).returncode
        != 0
    )
    assert (tmp_path / "out/report.json").read_bytes() == before

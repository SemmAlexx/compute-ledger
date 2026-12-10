"""Only normalized reports persist; uploaded CSV bytes are not written."""

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Store:
    def __init__(self, directory):
        directory = Path(directory)
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = directory / "reports.sqlite3"
        with self.connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, body TEXT NOT NULL)"
            )
        self.path.chmod(0o600)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA secure_delete=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def save(self, report):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if (
                db.execute("SELECT count(*) FROM reports").fetchone()[0] >= 100
                and not db.execute(
                    "SELECT 1 FROM reports WHERE id=?", (report["id"],)
                ).fetchone()
            ):
                raise ValueError(
                    "Workspace holds 100 reports. Delete one before importing another."
                )
            db.execute(
                "INSERT OR IGNORE INTO reports VALUES (?, ?)",
                (report["id"], json.dumps(report)),
            )
        return report

    def get(self, report_id):
        with self.connect() as db:
            row = db.execute(
                "SELECT body FROM reports WHERE id=?", (report_id,)
            ).fetchone()
        return json.loads(row[0]) if row else None

    def list(self):
        with self.connect() as db:
            rows = db.execute("SELECT body FROM reports ORDER BY rowid DESC").fetchall()
        return [
            {k: r[k] for k in ("id", "label", "window", "totals")}
            for (body,) in rows
            if (r := json.loads(body))
        ]

    def delete(self, report_id):
        with self.connect() as db:
            return (
                db.execute("DELETE FROM reports WHERE id=?", (report_id,)).rowcount > 0
            )

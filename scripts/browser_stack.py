"""A fresh disposable report store for every browser verification run."""

import sys
import tempfile
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from creditlens.app import create_app

with tempfile.TemporaryDirectory(prefix="creditlens-browser-") as directory:
    uvicorn.run(create_app(directory), host="127.0.0.1", port=8917, access_log=False)

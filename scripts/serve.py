"""Serve the compiled workbench on loopback; no remote bind option is exposed."""

import argparse
import sys
from pathlib import Path

import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from creditlens.app import create_app

parser = argparse.ArgumentParser()
parser.add_argument("--port", type=int, default=8797)
parser.add_argument("--data-dir", type=Path, default=Path(".creditlens"))
args = parser.parse_args()
uvicorn.run(
    create_app(args.data_dir), host="127.0.0.1", port=args.port, access_log=False
)

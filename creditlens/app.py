import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .__main__ import load_directory
from .analysis import InputError, analyze
from .export import html_report, warehouse_csv
from .store import Store

ROOT = Path(__file__).resolve().parent.parent
MAX_BODY = 6_000_000


def create_app(data_dir=None, serve_frontend=True):
    app = FastAPI(title="Compute Ledger", version="1.2.0", docs_url=None, redoc_url=None)
    store = Store(data_dir or ROOT / ".creditlens")
    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
    )

    @app.middleware("http")
    async def boundary(request: Request, call_next):
        if request.method in {"POST", "DELETE", "PUT", "PATCH"}:
            origin = request.headers.get("origin")
            if origin and origin != str(request.base_url).rstrip("/"):
                return JSONResponse(
                    {"detail": "Use the local same-origin workspace."}, status_code=403
                )
            if request.headers.get("sec-fetch-site") == "cross-site":
                return JSONResponse(
                    {"detail": "Cross-site writes are refused."}, status_code=403
                )
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"
        )
        if request.url.path.endswith(".html") and request.url.path.startswith(
            "/api/reports/"
        ):
            response.headers["Content-Security-Policy"] = (
                "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'"
            )
        return response

    @app.exception_handler(InputError)
    async def invalid(request, exc):
        return JSONResponse({"detail": str(exc)}, status_code=422)

    @app.get("/api/health")
    def health():
        return {"status": "ready", "mode": "offline exports"}

    @app.get("/api/reports")
    def listing():
        return store.list()

    def persist(bundle):
        try:
            return store.save(analyze(bundle))
        except ValueError as exc:
            raise InputError(str(exc)) from None

    @app.post("/api/reports", status_code=201)
    async def importing(request: Request):
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            raise HTTPException(415, "Use an application/json export bundle.")
        raw = bytearray()
        async for chunk in request.stream():
            raw.extend(chunk)
            if len(raw) > MAX_BODY:
                raise HTTPException(413, "Export bundle exceeds 6 MB.")
        try:
            bundle = json.loads(raw)
        except (ValueError, UnicodeError, RecursionError):
            raise InputError("Export bundle is not valid UTF-8 JSON.") from None
        return persist(bundle)

    @app.post("/api/examples/{name}", status_code=201)
    def demo(name: str):
        if name not in {"baseline", "reviewed"}:
            raise HTTPException(404, "Example not found.")
        return persist(load_directory(ROOT / "examples" / name))

    def get_report(report_id):
        report = store.get(report_id)
        if report is None:
            raise HTTPException(404, "Report not found.")
        return report

    @app.get("/api/reports/{report_id}.json")
    def json_export(report_id: str):
        return JSONResponse(
            get_report(report_id),
            headers={
                "Content-Disposition": 'attachment; filename="compute-ledger-report.json"'
            },
        )

    @app.get("/api/reports/{report_id}.html")
    def html_export(report_id: str):
        return Response(
            html_report(get_report(report_id)),
            media_type="text/html",
            headers={
                "Content-Disposition": 'attachment; filename="compute-ledger-report.html"'
            },
        )

    @app.get("/api/reports/{report_id}.csv")
    def csv_export(report_id: str):
        return Response(
            warehouse_csv(get_report(report_id)),
            media_type="text/csv",
            headers={
                "Content-Disposition": 'attachment; filename="compute-ledger-warehouses.csv"'
            },
        )

    @app.get("/api/reports/{report_id}")
    def detail(report_id: str):
        return get_report(report_id)

    @app.delete("/api/reports/{report_id}")
    def deleting(report_id: str):
        if not store.delete(report_id):
            raise HTTPException(404, "Report not found.")
        return {"deleted": True}

    frontend = ROOT / "frontend" / "dist"
    if serve_frontend and frontend.is_dir():
        app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
    return app

"""Serve the built React app from the API process, so one deployed service hosts both.

In development Vite serves the frontend and proxies /api, so this stays inactive until frontend/dist exists.
"""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

DEFAULT_DIST_DIR = Path(__file__).resolve().parents[2] / "frontend" / "dist"


def mount_frontend(app: FastAPI, dist_dir: Path = DEFAULT_DIST_DIR) -> bool:
    """Registers a catch-all GET route; call it after every API router. Returns False when there is no build."""
    index = dist_dir / "index.html"
    if not index.is_file():
        return False
    root = dist_dir.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    def frontend(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not Found")  # an unknown API route is not a page
        try:
            candidate = (root / path).resolve()
            # Real files (assets, product photos, logo) are served as is; the resolve() check blocks "../" escapes.
            is_asset = bool(path) and candidate.is_file() and root in candidate.parents
        except (ValueError, OSError):  # "/a%00b": a NUL byte made resolve() raise and the request return 500
            is_asset = False
        if is_asset:
            return FileResponse(candidate)
        return FileResponse(index)  # client-side routes (/gio-hang, /san-pham/3 ...) are handled by React Router

    return True

"""Serves the hosted web dashboard and JSON API on the same port as WebSockets."""
import json
import mimetypes
from http import HTTPStatus
from pathlib import Path
from urllib.parse import urlsplit

from websockets.datastructures import Headers
from websockets.http11 import Response

from ml.sound_categories import CATEGORIES, HIGH_PRIORITY, IGNORED_CLASSES, URGENT

WEB_ROOT = (Path(__file__).resolve().parent.parent / "web").resolve()
WS_PATHS = {"/", "/web", "/mic"}

STATIC_ROUTES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/style.css": "style.css",
    "/app.js": "app.js",
    "/manifest.json": "manifest.json",
}


def _response(status: HTTPStatus, body: bytes, content_type: str) -> Response:
    headers = Headers([
        ("Content-Type", content_type),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
        ("X-Content-Type-Options", "nosniff"),
    ])
    return Response(status, status.phrase, headers, body)


def _json_response(payload: dict, status: HTTPStatus = HTTPStatus.OK) -> Response:
    return _response(
        status,
        json.dumps(payload).encode("utf-8"),
        "application/json; charset=utf-8",
    )


def _categories_payload() -> dict:
    items = []
    for label, cfg in CATEGORIES.items():
        items.append({
            "label": label,
            "threshold": cfg.threshold,
            "needed": cfg.needed,
            "agg": cfg.agg,
            "urgent": cfg.urgent,
            "high_priority": label in HIGH_PRIORITY,
            "rgb": list(cfg.rgb),
            "class_count": len(cfg.classes),
            "classes": list(cfg.classes),
        })
    return {
        "total_categories": len(items),
        "total_mapped_classes": sum(c["class_count"] for c in items),
        "total_ignored_classes": len(IGNORED_CLASSES),
        "urgent": list(URGENT),
        "categories": items,
    }


def make_http_handler(hub):
    """Returns a process_request callback for websockets.serve()."""

    def process_request(connection, request):
        path = urlsplit(request.path).path
        upgrade = request.headers.get("Upgrade", "").lower()

        # Let WebSocket upgrades proceed normally on /, /web, and /mic.
        if upgrade == "websocket" and path in WS_PATHS:
            return None

        if path == "/api/health":
            return _json_response({
                "ok": True,
                "mode": hub.mode,
                "model": hub.model_name,
                "esp_connected": hub.esp_ws is not None,
                "web_clients": len(hub.web_clients),
            })

        if path == "/api/categories":
            return _json_response(_categories_payload())

        if path == "/api/history":
            return _json_response({
                "history": list(hub.history),
                "counts": dict(hub.counts.most_common()),
            })

        if path in STATIC_ROUTES:
            file_path = (WEB_ROOT / STATIC_ROUTES[path]).resolve()
            if not str(file_path).startswith(str(WEB_ROOT)) or not file_path.is_file():
                return _json_response({"error": "Not found"}, HTTPStatus.NOT_FOUND)
            ctype, _ = mimetypes.guess_type(str(file_path))
            if not ctype:
                ctype = "application/octet-stream"
            if ctype.startswith("text/") or ctype == "application/javascript":
                ctype += "; charset=utf-8"
            return _response(HTTPStatus.OK, file_path.read_bytes(), ctype)

        if path == "/favicon.ico":
            return _response(HTTPStatus.NO_CONTENT, b"", "image/x-icon")

        return _json_response({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    return process_request

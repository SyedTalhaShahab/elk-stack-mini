"""Tiny standard-library web app that writes one JSON log event per request."""

from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import threading
import time
import uuid

LOG_PATH = Path("/logs/events.jsonl")
LOG_LOCK = threading.Lock()


def record_event(*, level: str, path: str, status: int, duration_ms: float, message: str) -> None:
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "level": level,
        "method": "GET",
        "path": path,
        "status": status,
        "duration_ms": round(duration_ms, 2),
        "request_id": str(uuid.uuid4()),
        "message": message,
    }
    line = json.dumps(event, separators=(",", ":"))
    with LOG_LOCK:
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
            f.flush()
    print(line, flush=True)


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        started = time.perf_counter()
        path = self.path.split("?", 1)[0]
        if path == "/error":
            status, message = 500, "Simulated payment database timeout"
        elif path == "/slow":
            time.sleep(0.35)
            status, message = 200, "Slow request completed"
        elif path in ("/", "/ok", "/health"):
            status, message = 200, "Request completed successfully"
        else:
            status, message = 404, "Endpoint not found"

        # Record before replying so the log is present once the request finishes.
        record_event(
            level="ERROR" if status >= 500 else "WARN" if status >= 400 else "INFO",
            path=path,
            status=status,
            duration_ms=(time.perf_counter() - started) * 1000,
            message=message,
        )

        payload = json.dumps({"status": status, "message": message}).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        # Avoid duplicate, unstructured web-server access messages.
        pass


if __name__ == "__main__":
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    print("Demo app: http://localhost:8000", flush=True)
    record_event(level="INFO", path="startup", status=0, duration_ms=0, message="Demo server started")
    ThreadingHTTPServer(("0.0.0.0", 8000), DemoHandler).serve_forever()

"""Live HTTP-to-AI bridge for Tinkered AI ESP32 HTTPClient integration."""

from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from shared_state import RESET_FLAG_FILE, KitchenFeatureTracker, parse_telemetry_line


def make_handler(tracker: KitchenFeatureTracker):
    class TelemetryHandler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self) -> None:
            self._send_json(200, {"status": "ok", "service": "SiklabSafe AI HTTP Bridge"})

        def do_POST(self) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8", errors="ignore")

            if RESET_FLAG_FILE.exists():
                RESET_FLAG_FILE.unlink(missing_ok=True)
                tracker.reset()
                print("[HTTP] Reset command returned to ESP32.")
                self._send_json(
                    200,
                    {"reset": True, "valve": "OPEN", "relay": "ON", "alert": 0, "label": "RESET OK"},
                )
                return

            parsed = parse_telemetry_line(raw_body)
            if not parsed:
                self._send_json(400, {"error": "Invalid JSON payload"})
                return

            state = tracker.process(parsed, source="http-live")
            print(
                f"[HTTP] {state['timestamp']} -> {state['pred_name']} "
                f"({state['confidence']}%) | Valve={state['command']['valve']} Relay={state['command']['relay']}"
            )
            self._send_json(200, state["command"])

        def log_message(self, format: str, *args) -> None:
            return  # Suppress noisy default HTTP logs

    return TelemetryHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="SiklabSafe AI HTTP Bridge")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    tracker = KitchenFeatureTracker()
    server = ThreadingHTTPServer((args.host, args.port), make_handler(tracker))
    print(f"[HTTP] SiklabSafe AI Bridge listening on http://{args.host}:{args.port}/telemetry")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[HTTP] Stopping bridge...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

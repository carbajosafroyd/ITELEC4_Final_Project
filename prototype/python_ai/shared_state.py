"""Shared ML inference, rolling feature tracking, and atomic runtime state helpers."""

from __future__ import annotations

import csv
import json
import time
from collections import deque
from datetime import datetime
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from train_model import CLASS_NAMES, FEATURE_COLS

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
RUNTIME_DIR = BASE_DIR / "runtime"

LATEST_STATE_FILE = RUNTIME_DIR / "latest_state.json"
TELEMETRY_LOG_FILE = RUNTIME_DIR / "telemetry_log.csv"
SERIAL_INPUT_FILE = RUNTIME_DIR / "serial_input.txt"
RESET_FLAG_FILE = RUNTIME_DIR / "pending_reset.flag"


def ensure_runtime_dir() -> None:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    if not SERIAL_INPUT_FILE.exists():
        SERIAL_INPUT_FILE.write_text("", encoding="utf-8")


def atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON atomically to avoid partial reads by Streamlit on Windows."""
    ensure_runtime_dir()
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tmp_path.replace(path)


def parse_telemetry_line(raw_line: str) -> dict[str, Any] | None:
    """Parse either a raw JSON string or a 'SERIAL_JSON:{...}' line."""
    line = raw_line.strip()
    if not line:
        return None
    if line.startswith("SERIAL_JSON:"):
        line = line[len("SERIAL_JSON:") :].strip()
    try:
        data = json.loads(line)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None


class KitchenFeatureTracker:
    """Maintains rolling sensor history, engineers temporal features, and runs ML inference."""

    def __init__(self, model_path: Path | None = None, window_size: int = 5) -> None:
        ensure_runtime_dir()
        resolved = model_path or (MODELS_DIR / "siklabsafe_rf.joblib")
        if not resolved.exists():
            raise FileNotFoundError(
                f"Trained model not found at {resolved}. Run train_model.py first."
            )
        self.model = joblib.load(resolved)
        self.temp_hist: deque[tuple[float, float]] = deque(maxlen=window_size)
        self.mq2_hist: deque[tuple[float, float]] = deque(maxlen=window_size)
        self.last_pir_ts: float = time.time()
        self.latched_shutoff: bool = False

    def reset(self) -> None:
        self.temp_hist.clear()
        self.mq2_hist.clear()
        self.last_pir_ts = time.time()
        self.latched_shutoff = False

    def _compute_slope(self, hist: deque[tuple[float, float]]) -> float:
        if len(hist) < 2:
            return 0.0
        t0, v0 = hist[0]
        t1, v1 = hist[-1]
        dt = max(t1 - t0, 1.0)
        return float((v1 - v0) / dt)

    def process(self, raw: dict[str, Any], source: str = "mqtt") -> dict[str, Any]:
        now = time.time()
        pir = int(raw.get("pir", 0))
        temp_c = float(raw.get("temp_c", 28.0))
        humidity = float(raw.get("humidity", 60.0))
        mq2_raw = float(raw.get("mq2_raw", 300.0))
        curr_rms = float(raw.get("curr_rms", 0.15))
        curr_var = float(raw.get("curr_var", 0.01))

        if pir == 1:
            self.last_pir_ts = now
        secs_since_pir = float(raw.get("override_secs_since_pir", max(0.0, now - self.last_pir_ts)))

        self.temp_hist.append((now, temp_c))
        self.mq2_hist.append((now, mq2_raw))
        temp_slope = float(raw.get("override_temp_slope", self._compute_slope(self.temp_hist)))
        mq2_slope = float(raw.get("override_mq2_slope", self._compute_slope(self.mq2_hist)))

        row = pd.DataFrame(
            [
                {
                    "temp_c": temp_c,
                    "humidity": humidity,
                    "temp_slope": temp_slope,
                    "mq2_raw": mq2_raw,
                    "mq2_slope": mq2_slope,
                    "curr_rms": curr_rms,
                    "curr_var": curr_var,
                    "secs_since_pir": secs_since_pir,
                }
            ]
        )[FEATURE_COLS]

        probs = self.model.predict_proba(row)[0]
        pred_id = int(probs.argmax())
        pred_name = CLASS_NAMES[pred_id]
        confidence = float(probs[pred_id])

        # Determine closed-loop actuator command
        if pred_id in (2, 3):
            self.latched_shutoff = True

        if self.latched_shutoff:
            valve = "CLOSE"
            relay = "OFF"
            alert = 2
        elif pred_id == 1:
            valve = "OPEN"
            relay = "ON"
            alert = 0
        else:
            valve = "OPEN"
            relay = "ON"
            alert = 0

        short_label = {
            0: "IDLE",
            1: "SAFE COOK",
            2: "UNATTENDED",
            3: "LEAK/ARC!",
        }[pred_id]

        state = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": source,
            "pir": pir,
            "temp_c": round(temp_c, 2),
            "humidity": round(humidity, 2),
            "temp_slope": round(temp_slope, 3),
            "mq2_raw": round(mq2_raw, 1),
            "mq2_slope": round(mq2_slope, 2),
            "curr_rms": round(curr_rms, 2),
            "curr_var": round(curr_var, 3),
            "secs_since_pir": round(secs_since_pir, 1),
            "pred_id": pred_id,
            "pred_name": pred_name,
            "short_label": short_label,
            "confidence": round(confidence * 100.0, 1),
            "probabilities": {CLASS_NAMES[i]: round(float(p) * 100.0, 1) for i, p in enumerate(probs)},
            "command": {
                "valve": valve,
                "relay": relay,
                "alert": alert,
                "label": short_label,
            },
        }

        atomic_write_json(LATEST_STATE_FILE, state)
        self._append_csv(state)
        return state

    def _append_csv(self, state: dict[str, Any]) -> None:
        file_exists = TELEMETRY_LOG_FILE.exists()
        fields = [
            "timestamp",
            "source",
            "pir",
            "temp_c",
            "humidity",
            "temp_slope",
            "mq2_raw",
            "mq2_slope",
            "curr_rms",
            "curr_var",
            "secs_since_pir",
            "pred_id",
            "pred_name",
            "confidence",
            "valve",
            "relay",
        ]
        with TELEMETRY_LOG_FILE.open("a", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            if not file_exists:
                writer.writeheader()
            writer.writerow(
                {
                    "timestamp": state["timestamp"],
                    "source": state["source"],
                    "pir": state["pir"],
                    "temp_c": state["temp_c"],
                    "humidity": state["humidity"],
                    "temp_slope": state["temp_slope"],
                    "mq2_raw": state["mq2_raw"],
                    "mq2_slope": state["mq2_slope"],
                    "curr_rms": state["curr_rms"],
                    "curr_var": state["curr_var"],
                    "secs_since_pir": state["secs_since_pir"],
                    "pred_id": state["pred_id"],
                    "pred_name": state["pred_name"],
                    "confidence": state["confidence"],
                    "valve": state["command"]["valve"],
                    "relay": state["command"]["relay"],
                }
            )

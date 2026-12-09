"""SiklabSafe AI background worker supporting MQTT (primary) and Serial-file tailing (fallback)."""

from __future__ import annotations

import argparse
import json
import random
import time

import paho.mqtt.client as mqtt

from shared_state import (
    RESET_FLAG_FILE,
    SERIAL_INPUT_FILE,
    KitchenFeatureTracker,
    ensure_runtime_dir,
    parse_telemetry_line,
)

DEFAULT_BROKER = "broker.hivemq.com"
DEFAULT_PORT = 1883
TOPIC_TELEMETRY = "itelec4/siklabsafe/team1/telemetry"
TOPIC_CMD = "itelec4/siklabsafe/team1/cmd"


def run_mqtt_worker(broker: str, port: int, topic_in: str, topic_out: str) -> None:
    tracker = KitchenFeatureTracker()
    client_id = f"SiklabSafe-Py-{random.randint(1000, 9999)}"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)

    def on_connect(cli, userdata, flags, reason_code, properties=None):
        print(f"[MQTT] Connected ({client_id}) to {broker}:{port} (rc={reason_code})")
        cli.subscribe(topic_in)
        print(f"[MQTT] Subscribed to {topic_in}")

    def on_disconnect(cli, userdata, flags, reason_code, properties=None):
        print(f"[MQTT] Disconnected (rc={reason_code}). Reconnecting...")

    def on_message(cli, userdata, msg):
        payload_str = msg.payload.decode("utf-8", errors="ignore")
        parsed = parse_telemetry_line(payload_str)
        if not parsed:
            return
        state = tracker.process(parsed, source="mqtt")
        cmd_json = json.dumps(state["command"])
        cli.publish(topic_out, cmd_json)
        print(
            f"[MQTT] {state['timestamp']} -> {state['pred_name']} "
            f"({state['confidence']}%) | Valve={state['command']['valve']} Relay={state['command']['relay']}"
        )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message
    client.connect(broker, port, keepalive=60)
    client.loop_start()

    try:
        while True:
            if RESET_FLAG_FILE.exists():
                RESET_FLAG_FILE.unlink(missing_ok=True)
                tracker.reset()
                client.publish(topic_out, json.dumps({"reset": True}))
                print("[MQTT] Reset command dispatched to ESP32.")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n[MQTT] Stopping worker...")
    finally:
        client.loop_stop()
        client.disconnect()


def run_serial_file_worker() -> None:
    """Fallback A: Tail runtime/serial_input.txt for pasted SERIAL_JSON lines."""
    ensure_runtime_dir()
    tracker = KitchenFeatureTracker()
    print(f"[SERIAL-FILE] Watching {SERIAL_INPUT_FILE} for SERIAL_JSON lines...")
    seen_lines = 0

    try:
        while True:
            if RESET_FLAG_FILE.exists():
                RESET_FLAG_FILE.unlink(missing_ok=True)
                tracker.reset()
                print("[SERIAL-FILE] Tracker reset.")

            lines = SERIAL_INPUT_FILE.read_text(encoding="utf-8", errors="ignore").splitlines()
            if len(lines) < seen_lines:
                seen_lines = 0
            while seen_lines < len(lines):
                parsed = parse_telemetry_line(lines[seen_lines])
                seen_lines += 1
                if parsed:
                    state = tracker.process(parsed, source="serial-file")
                    print(f"[SERIAL] {state['timestamp']} -> {state['pred_name']} ({state['confidence']}%)")
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n[SERIAL-FILE] Stopping worker...")


def main() -> None:
    parser = argparse.ArgumentParser(description="SiklabSafe AI Telemetry Worker")
    parser.add_argument("--mode", choices=["mqtt", "serial-file"], default="mqtt")
    parser.add_argument("--broker", default=DEFAULT_BROKER)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--topic-in", default=TOPIC_TELEMETRY)
    parser.add_argument("--topic-out", default=TOPIC_CMD)
    args = parser.parse_args()

    if args.mode == "mqtt":
        run_mqtt_worker(args.broker, args.port, args.topic_in, args.topic_out)
    else:
        run_serial_file_worker()


if __name__ == "__main__":
    main()

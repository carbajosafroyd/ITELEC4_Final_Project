"""SiklabSafe AI Live Streamlit Dashboard (MQTT + Serial Paste + Demo Simulator)."""

from __future__ import annotations

import json
import time

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from shared_state import (
    LATEST_STATE_FILE,
    MODELS_DIR,
    RESET_FLAG_FILE,
    TELEMETRY_LOG_FILE,
    KitchenFeatureTracker,
    parse_telemetry_line,
)

st.set_page_config(
    page_title="SiklabSafe AI — Smart Kitchen Monitor",
    page_icon="🔥",
    layout="wide",
)


@st.cache_resource
def get_fallback_tracker() -> KitchenFeatureTracker:
    return KitchenFeatureTracker()


def load_latest_state() -> dict | None:
    if not LATEST_STATE_FILE.exists():
        return None
    try:
        return json.loads(LATEST_STATE_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def load_history() -> pd.DataFrame:
    if not TELEMETRY_LOG_FILE.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(TELEMETRY_LOG_FILE).tail(60)
    except Exception:
        return pd.DataFrame()


st.title("🔥 SiklabSafe AI — Smart Kitchen Hazard Monitor")
st.caption("ITElec4 Platform Technologies | ESP32 (Tinkered AI) + Random Forest Sensor Fusion")

# ---------------- SIDEBAR: CONTROLS & FALLBACKS ----------------
with st.sidebar:
    st.header("Controls & Fallbacks")
    auto_refresh = st.checkbox("Auto-refresh (every 2s)", value=True)

    if st.button("🔄 Reset Latch / Re-Arm System", use_container_width=True):
        RESET_FLAG_FILE.write_text("reset", encoding="utf-8")
        get_fallback_tracker().reset()
        st.success("Reset signal queued!")

    st.divider()
    st.subheader("Fallback A: Paste Serial JSON")
    serial_paste = st.text_area(
        "Paste SERIAL_JSON line(s) from Tinkered AI:",
        height=90,
        placeholder='SERIAL_JSON:{"pir":1,"temp_c":39.5,"humidity":74.0,"mq2_raw":680,"curr_rms":1.5,"curr_var":0.02}',
    )
    if st.button("Process Serial Line(s)", use_container_width=True):
        tracker = get_fallback_tracker()
        processed = 0
        for line in serial_paste.splitlines():
            parsed = parse_telemetry_line(line)
            if parsed:
                tracker.process(parsed, source="serial-paste")
                processed += 1
        if processed:
            st.success(f"Processed {processed} line(s) through AI model.")
        else:
            st.warning("No valid JSON found.")

    st.divider()
    st.subheader("Fallback B: 4-Scenario Demo Simulator")
    tracker = get_fallback_tracker()
    col_s1, col_s2 = st.columns(2)
    if col_s1.button("1. Idle", use_container_width=True):
        tracker.reset()
        tracker.process(
            {"pir": 0, "temp_c": 28.0, "humidity": 60.0, "mq2_raw": 300, "curr_rms": 0.12, "curr_var": 0.01, "override_secs_since_pir": 45},
            source="sim-btn",
        )
    if col_s2.button("2. Safe Fry", use_container_width=True):
        tracker.reset()
        tracker.process(
            {"pir": 1, "temp_c": 40.5, "humidity": 76.0, "mq2_raw": 760, "curr_rms": 1.8, "curr_var": 0.03, "override_secs_since_pir": 2, "override_temp_slope": 0.18, "override_mq2_slope": 12},
            source="sim-btn",
        )
    col_s3, col_s4 = st.columns(2)
    if col_s3.button("3. Unattended", use_container_width=True):
        tracker.process(
            {"pir": 0, "temp_c": 54.0, "humidity": 40.0, "mq2_raw": 1650, "curr_rms": 1.9, "curr_var": 0.04, "override_secs_since_pir": 65, "override_temp_slope": 0.65, "override_mq2_slope": 48},
            source="sim-btn",
        )
    if col_s4.button("4. Arc/Leak", use_container_width=True):
        tracker.process(
            {"pir": 0, "temp_c": 29.0, "humidity": 60.0, "mq2_raw": 480, "curr_rms": 3.4, "curr_var": 0.72, "override_secs_since_pir": 20, "override_temp_slope": 0.02, "override_mq2_slope": 3},
            source="sim-btn",
        )

# ---------------- MAIN DASHBOARD ----------------
state = load_latest_state()

if not state:
    st.info(
        "Waiting for telemetry from `worker.py` (MQTT) or click one of the **Demo Simulator** buttons in the left sidebar."
    )
else:
    pred_id = state["pred_id"]
    if pred_id in (2, 3) or state["command"]["alert"] == 2:
        st.error(
            f"🚨 **CRITICAL HAZARD: {state['pred_name'].upper()}** ({state['confidence']}% confidence) — "
            f"LPG Valve: **{state['command']['valve']}** | Outlet Relay: **{state['command']['relay']}** | Source: `{state['source']}`"
        )
    elif pred_id == 1:
        st.success(
            f"🍳 **SAFE ACTIVE COOKING** ({state['confidence']}% confidence) — Cook present (`PIR=1`), alarms suppressed | Source: `{state['source']}`"
        )
    else:
        st.info(
            f"✅ **IDLE / NORMAL** ({state['confidence']}% confidence) — Kitchen clear | Source: `{state['source']}`"
        )

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Temp (°C)", f"{state['temp_c']} °C", f"{state['temp_slope']:+.2f}/s")
    k2.metric("Humidity (%)", f"{state['humidity']} %")
    k3.metric("MQ-2 Gas", f"{state['mq2_raw']}", f"{state['mq2_slope']:+.1f}/s")
    k4.metric("Arc Variance", f"{state['curr_var']:.3f}", f"{state['curr_rms']:.2f} A")
    k5.metric("Secs Since PIR", f"{state['secs_since_pir']} s", "Present" if state["pir"] else "Away")
    k6.metric("Valve / Relay", f"{state['command']['valve']} / {state['command']['relay']}")

    st.caption("Tinkered AI Command Payload (`itelec4/siklabsafe/team1/cmd`):")
    st.code(json.dumps(state["command"]), language="json")

    col_left, col_right = st.columns([2, 1])

    with col_left:
        hist = load_history()
        if not hist.empty:
            fig_trend = go.Figure()
            fig_trend.add_trace(go.Scatter(x=hist["timestamp"], y=hist["temp_c"], name="Temp (°C)", yaxis="y1"))
            fig_trend.add_trace(go.Scatter(x=hist["timestamp"], y=hist["mq2_raw"], name="MQ-2 Gas", yaxis="y2"))
            fig_trend.update_layout(
                title="Live Kitchen Thermal & Gas Trajectory",
                height=340,
                yaxis=dict(title="Temp (°C)"),
                yaxis2=dict(title="MQ-2 ADC", overlaying="y", side="right"),
                margin=dict(l=10, r=10, t=40, b=10),
            )
            st.plotly_chart(fig_trend, use_container_width=True)

    with col_right:
        probs_df = pd.DataFrame(
            {"Class": list(state["probabilities"].keys()), "Probability (%)": list(state["probabilities"].values())}
        )
        fig_prob = px.bar(
            probs_df,
            x="Probability (%)",
            y="Class",
            orientation="h",
            range_x=[0, 100],
            title="Random Forest Class Probabilities",
            height=340,
        )
        fig_prob.update_layout(margin=dict(l=10, r=10, t=40, b=10))
        st.plotly_chart(fig_prob, use_container_width=True)

# ---------------- MODEL METRICS EXPANDER ----------------
metrics_file = MODELS_DIR / "model_metrics.json"
if metrics_file.exists():
    with st.expander("📊 Trained AI Model Metrics (For Proposal & Video Evidence)"):
        metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
        st.write(f"**Test Accuracy:** `{metrics['accuracy'] * 100:.2f}%` on `{metrics['test_samples']}` held-out samples (`{metrics['samples_total']}` total).")
        imp_df = pd.DataFrame(
            {"Feature": list(metrics["feature_importances"].keys()), "Importance": list(metrics["feature_importances"].values())}
        ).sort_values("Importance", ascending=False)
        st.bar_chart(imp_df.set_index("Feature"))

if auto_refresh:
    time.sleep(2)
    st.rerun()

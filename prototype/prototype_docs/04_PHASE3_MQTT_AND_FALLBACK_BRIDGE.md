# Phase 3 — Live MQTT & Fallback Bridge

**Goal:** Connect your Tinkered AI ESP32 to your local Python AI engine (`worker.py`) over MQTT—and verify both offline/firewall fallbacks so your demo cannot fail during grading.

---

## Step 1: Enable Full Mode on ESP32
1. Open `siklabsafe_esp32.ino` and set:
   ```cpp
   #define DEMO_STAGE 3
   ```
2. Ensure `PubSubClient` and `ArduinoJson` libraries are added in Tinkered AI.
3. Check the Wi-Fi & MQTT config at the top of `siklabsafe_esp32.ino`:
   - `WIFI_SSID`: `"Tinkered-GUEST"` *(Tinkered AI's virtual Wi-Fi network)*
   - `MQTT_BROKER`: `"broker.hivemq.com"` (Port `1883`)
   - `TOPIC_TELEMETRY`: `"itelec4/siklabsafe/team1/telemetry"` *(Tip: customize `team1` to your unique group name so other students don't collide!)*
   - `TOPIC_CMD`: `"itelec4/siklabsafe/team1/cmd"`

---

## Step 2: Run the Python AI Worker (Primary MQTT Mode)
In PowerShell:
```powershell
cd C:\Users\Admin\Documents\3rdYearProjects\ITELEC4_Final_Project\prototype
.\run_demo.ps1
```
*(Or manually activate `.venv` and run `python worker.py --mode mqtt` + `streamlit run app.py`.)*

When Tinkered AI's simulation starts, you should see:
- **Tinkered Serial Monitor:** `MQTT connected!`, followed every 2s by `SERIAL_JSON:{"pir":0,"temp_c":28.0,...}`
- **Python Worker Terminal:** `[MQTT] Received -> Class: Idle (96%)`

---

## Step 3: Your 2 Bulletproof Fallbacks (If School Wi-Fi Blocks MQTT)

### Fallback A — Serial JSON Paste / File Tail (Real Hardware Data, Zero Network Needed)
Because `siklabsafe_esp32.ino` **always** prints `SERIAL_JSON:{...}` to Tinkered AI's Serial Monitor:
1. Run `worker.py --mode serial-file` (or paste copied `SERIAL_JSON:...` lines directly into the **Sidebar $\rightarrow$ Serial Log Paste** box inside the Streamlit dashboard!).
2. Python runs the **exact same `RandomForestClassifier`** on your real Tinkered AI sensor readings and updates all live charts and alerts.

### Fallback B — Built-In Interactive Scenario Simulator (Inside Streamlit)
In the Streamlit sidebar, toggle **"Demo Playback Mode"** to step through *Safe Active Cooking*, *Unattended Overheat*, and *LPG Leak / Arc Fault* at any time if Wi-Fi drops completely.

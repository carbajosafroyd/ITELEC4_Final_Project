# SiklabSafe AI — Prototype Roadmap & Progress Tracker

**Project:** `#11 SiklabSafe AI` (Smart Home Unattended-Stove, LPG Leak & Electrical Fault Fusion Node)  
**Target Stack:** `app.tinkered.ai` (`ESP32 DevKit V1`, Arduino C++) + `Python 3.13` (`scikit-learn`, `paho-mqtt`, `Streamlit`)  
**Sensors & Actuators:** `DHT22`, `HC-SR501 PIR`, `MQ-2`, `ACS712`, `Push Button` (Arc-Fault Toggle), `SSD1306 OLED`, `SG90 Servo`, `1-Ch Relay`, `Active Buzzer`

---

## Live Progress Checklist (Update `[ ]` $\rightarrow$ `[x]` as You Go)

### Phase 0 — Automated Local Python & ML Setup
- [x] Verify `Python 3.13.0` installed on Windows
- [x] Run `prototype/setup.ps1` to create `.venv`, install dependencies, and train `siklabsafe_rf.joblib`
- [x] Inspect model accuracy & confusion matrix output from `train_model.py` (`100.00%` test accuracy on `2,400` synthetic samples)
- **Guide:** [01_PHASE0_LOCAL_SETUP.md](01_PHASE0_LOCAL_SETUP.md)

### Phase 1 — Tinkered AI Base Circuit (`ESP32 + DHT22 + PIR + OLED`)
- [x] Create project in `https://app.tinkered.ai/` with `ESP32 DevKit V1`
- [x] Wire `DHT22`, `HC-SR501 PIR`, and `SSD1306 OLED`
- [x] Flash `siklabsafe_esp32.ino` with `#define DEMO_STAGE 1`
- [x] Verify live Temp, Humidity, and PIR updates on Serial Monitor & OLED
- **Guide:** [02_PHASE1_TINKERED_BASE_CIRCUIT.md](02_PHASE1_TINKERED_BASE_CIRCUIT.md)

### Phase 2 — Full Circuit & Actuators (`MQ-2 + ACS712 + Button + Servo + Relay + Buzzer`)
- [x] Wire `MQ-2` (`GPIO 34` ADC1) and `ACS712` (`GPIO 35` ADC1)
- [x] Wire Arc-Fault `Push Button` (`GPIO 26`), `SG90 Servo` (`GPIO 18`), `Relay` (`GPIO 19`), `Buzzer` (`GPIO 32`)
- [x] Flash `siklabsafe_esp32.ino` with `#define DEMO_STAGE 2`
- [x] Confirm Servo sweep, Relay click, Buzzer chirp, and Button fault toggle
- **Guide:** [03_PHASE2_FULL_CIRCUIT_AND_ACTUATORS.md](03_PHASE2_FULL_CIRCUIT_AND_ACTUATORS.md)

### Phase 3 — Live MQTT & Fallback Bridge
- [x] Flash `siklabsafe_esp32.ino` with `#define DEMO_STAGE 3` (Full Mode)
- [x] Test MQTT connection (`broker.hivemq.com`, topic `itelec4/siklabsafe/team1/...`)
- [x] Verify two-way closed-loop MQTT (`telemetry` ↑ and `cmd` ↓ confirmed in Tinkered AI)
- **Guide:** [04_PHASE3_MQTT_AND_FALLBACK_BRIDGE.md](04_PHASE3_MQTT_AND_FALLBACK_BRIDGE.md)

### Phase 4 — Streamlit Dashboard, 4-Scenario Rehearsal & Evidence Capture
- [ ] Launch `prototype/run_demo.ps1`
- [ ] Rehearse all 4 demo scenarios (Idle $\rightarrow$ Safe Frying $\rightarrow$ Unattended Overheat $\rightarrow$ Leak/Arc Fault)
- [ ] Capture screenshots & screen recording clips for `docs/` and `presentation/`
- **Guide:** [05_PHASE4_DEMO_REHEARSAL_AND_EVIDENCE.md](05_PHASE4_DEMO_REHEARSAL_AND_EVIDENCE.md)

---

## Master ESP32 Pinout Reference

> **Important ESP32 Rule:** Never connect `MQ-2` or `ACS712` analog outputs to `ADC2` pins (`GPIO 0, 2, 4, 12–15, 25–27`), because `ADC2` stops working whenever Wi-Fi/MQTT is active. Both analog sensors use **`ADC1`** pins (`GPIO 34` & `GPIO 35`).

| Component | Pin on Component | ESP32 Pin | Mode / Notes |
| :--- | :--- | :--- | :--- |
| **`DHT22`** | `DATA` (`VCC` 3.3V, `GND`) | `GPIO 4` | Digital 1-wire (`10 kΩ` pull-up to `3.3V`) |
| **`HC-SR501 PIR`** | `OUT` (`VCC` 5V, `GND`) | `GPIO 27` | Digital Input (`HIGH` = Person Present) |
| **`MQ-2` Gas/Smoke** | `AOUT` (`VCC` 5V, `GND`) | `GPIO 34` | **ADC1** Analog Input *(use `10kΩ + 20kΩ` divider if 5V)* |
| **`ACS712` Current** | `OUT` (`VCC` 5V, `GND`) | `GPIO 35` | **ADC1** Analog Input *(use `10kΩ + 20kΩ` divider if 5V)* |
| **Arc-Fault `Button`** | Pin 1 $\rightarrow$ GPIO, Pin 2 $\rightarrow$ `GND` | `GPIO 26` | `INPUT_PULLUP` (Press/hold to inject arc variance) |
| **`SSD1306 OLED`** | `SDA` / `SCL` (`VCC` 3.3V, `GND`) | `GPIO 21` / `GPIO 22` | I²C (`0x3C`) |
| **`SG90 Servo`** | `SIG` (`VCC` 5V, `GND`) | `GPIO 18` | PWM (`0°` = Gas OPEN, `90°` = Gas CLOSED) |
| **`1-Ch Relay`** | `IN` (`VCC` 5V, `GND`) | `GPIO 19` | Digital Output (Outlet Power Cutoff + LED) |
| **`Active Buzzer`** | `+` (`-` $\rightarrow$ `GND`) | `GPIO 32` | Digital Output (Stage-1/Stage-2 Alarm via transistor driver) |

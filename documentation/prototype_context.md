# SiklabSafe AI — Prototype Context & Proposal Writing Guide

This document summarizes the **working, verified prototype** of **#11 *SiklabSafe AI*** (`ESP32` in `app.tinkered.ai` + `Python` `RandomForestClassifier` + `Streamlit` dashboard) and maps every technical detail directly to the **I. PROPOSAL DOCUMENTATION (50%)** requirements in [Final Exam Draft_ITElec4.pdf](../Final%20Exam%20Draft_ITElec4.pdf).

> **Target Setting:** Philippine residential kitchens and student boarding houses nationwide.  
> **Academic Integrity Note:** Where national statistics are needed (e.g., annual residential/cooking fire incidents), cite official **Bureau of Fire Protection (BFP)**, **Philippine Statistics Authority (PSA)**, or **DOE** reports—do not invent figures.

---

## 1. Verified Prototype Hardware & Pinout (`app.tinkered.ai`)

All components are **100% natively supported** in Tinkered AI (`ESP32 DevKit V1`), with SPICE validation passed and zero wiring errors:

| Component | Purpose in SiklabSafe AI | ESP32 Pin | Electrical / Simulation Notes |
| :--- | :--- | :--- | :--- |
| **`DHT22`** | Stove-hood temperature (`°C`) & humidity (`% RH`) | `GPIO 4` | Digital 1-wire with `10 kΩ` pull-up to `3.3V` |
| **`HC-SR501 PIR`** | Detects human presence near stove (`1` = cook present) | `GPIO 27` | Digital input (`5V` supply, common `GND`) |
| **`MQ-2` Gas/Smoke** | Detects LPG leaks & grease/cooking smoke | `GPIO 34` *(ADC1)* | `1 kΩ / 2 kΩ` voltage divider scaling `5V` $\rightarrow$ `3.3V` |
| **`ACS712` Current** | Measures appliance current RMS & arc variance | `GPIO 35` *(ADC1)* | `10 kΩ / 20 kΩ` divider + `220 Ω` series load |
| **`Push Button`** | Injects repeatable electrical arc-fault current variance | `GPIO 26` | `INPUT_PULLUP` to `GND` |
| **`SSD1306 OLED`** | Local status, temp, humidity, MQ-2, valve & AI label | `GPIO 21` / `GPIO 22` | I²C (`0x3C`, `3.3V`) |
| **`SG90 Servo`** | Simulates LPG shutoff valve (`0°` OPEN, `90°` CLOSED) | `GPIO 18` | PWM (`5V` supply) |
| **`1-Ch Relay`** | Simulates electrical outlet/breaker cutoff | `GPIO 19` | Digital output (`HIGH` = ON, `LOW` = OFF) |
| **`Active Buzzer`** | Local audible hazard alarm | `GPIO 32` | Transistor driver stage (`5V` supply) |

---

## 2. Verified Software, AI Model & Live Communication Stack

### 2.1 Firmware (`prototype/esp32_firmware/siklabsafe_esp32.ino`)
- **Language & Libraries:** Arduino C++ (`DHT sensor library`, `Adafruit Unified Sensor`, `Adafruit SSD1306`, `Adafruit GFX Library`, `ESP32Servo`, `HTTPClient`, `WiFiClientSecure`, `PubSubClient`, `ArduinoJson` v7).
- **Staged Modes:** `#define DEMO_STAGE 1` (Base Temp/PIR/OLED), `2` (Full Hardware Self-Test), `3` (Full Live Mode).
- **Resilience:** Always prints `SERIAL_JSON:{...}` to Serial Monitor, supports live **HTTP POST** (`http_bridge.py` via `localhost.run` HTTPS tunnel) + studio MQTT (`Tinkered-GUEST`), and includes a local autonomous emergency shutoff if offline (`mq2Raw > 2800 || currVar > 0.40`).

### 2.2 Python AI Pipeline (`prototype/python_ai/`)
- **Training (`train_model.py`):**
  - **Dataset:** `2,400` physics-guided synthetic samples (`600` per class) saved to `data/siklabsafe_dataset.csv`.
  - **8 Engineered Temporal Features:** `temp_c`, `humidity`, `temp_slope`, `mq2_raw`, `mq2_slope`, `curr_rms`, `curr_var`, `secs_since_pir`.
  - **Model:** `RandomForestClassifier` (`n_estimators=120`, `max_depth=12`, `min_samples_leaf=2`, `random_state=42`) saved to `models/siklabsafe_rf.joblib`.
  - **Verified Evaluation (`models/model_metrics.json`):** `100.00%` test accuracy on the `20%` (`480`-sample) stratified held-out synthetic split.
- **4 Classification States:**
  - `0: Idle` (`Valve=OPEN`, `Relay=ON`, `Alert=0`)
  - `1: Safe Active Cooking` (`PIR=1`, humid cooking steam, mild smoke $\rightarrow$ **alarms suppressed!**)
  - `2: Unattended Overheat` (`PIR=0` extended, climbing temp & `MQ-2` $\rightarrow$ **`Valve=CLOSE`, `Relay=OFF`, `Alert=2`**)
  - `3: LPG Leak / Arc Fault` (sharp `MQ-2` jump without cooking OR high `curr_var` $\rightarrow$ **`Valve=CLOSE`, `Relay=OFF`, `Alert=2`**)
- **Live Bridge & UI:** `http_bridge.py` (port `8000`) + `worker.py` (`mqtt` / `serial-file` fallback) + `app.py` (`Streamlit` live dashboard with KPIs, Plotly trends, class probabilities, and Reset Latch).

---

## 3. Section-by-Section Mapping for `Final Exam Draft_ITElec4.pdf`

### Section 1: Background of the Study
- **Problem:** Residential kitchens and student boarding houses across the Philippines face high fire risk from unattended cooking, LPG leaks, and overloaded/arcing outlets. Conventional threshold smoke alarms suffer severe **alarm fatigue** in small Filipino kitchens where frying/steam triggers false alarms—causing residents to unplug them.
- **UN SDG Alignment:**
  - **SDG 3 (Good Health and Well-Being):** Prevents burn injuries, smoke inhalation, and fatalities.
  - **SDG 11 (Sustainable Cities and Communities):** Reduces urban residential and boarding-house fire disasters.
- **Data to Cite:** Pull verified annual residential fire statistics and top fire causes from **BFP (Bureau of Fire Protection)** and housing/boarding-house context from **PSA**.

### Section 2: Objectives (SMART)
- **Primary Objective:** To design, simulate, and evaluate *SiklabSafe AI*, an IoT and machine-learning kitchen safety system in `app.tinkered.ai` and Python that distinguishes safe active cooking from unattended overheating, LPG leaks, and electrical arc faults.
- **Secondary Objectives:**
  1. Integrate `DHT22`, `HC-SR501 PIR`, `MQ-2`, and `ACS712` sensors on an `ESP32 DevKit V1` to stream real-time JSON telemetry every 2 seconds.
  2. Train and validate a `RandomForestClassifier` on temporal features (`temp_slope`, `mq2_slope`, `secs_since_pir`, `curr_var`) to achieve reliable multi-class hazard classification.
  3. Implement closed-loop hardware actuation (`SG90` gas shutoff, `Relay` outlet cutoff, `Buzzer`, `OLED`) and a live `Streamlit` monitoring dashboard.

### Section 3: Scope and Limitations
- **Scope:** Covers a simulation-based prototype (`app.tinkered.ai` + Python 3.13 + Streamlit) for single-kitchen residential and boarding-house monitoring across 4 states (*Idle*, *Safe Active Cooking*, *Unattended Overheat*, *LPG Leak / Arc Fault*).
- **Limitations (Honest Simulation vs. Deployment Boundaries):**
  - Simulated `MQ-2` and `ACS712` use idealized voltage-divider curves rather than real grease-fouled sensors or 220V AC mains harmonics.
  - `SG90` servo models a physical **12V normally-closed fail-safe LPG solenoid valve**; real deployment also requires a UL-listed relay contactor and controlled test enclosure.
  - Browser simulation uses an HTTPS tunnel (`http_bridge.py` + `localhost.run`) because browser sandboxes isolate raw TCP `1883` MQTT; physical ESP32 hardware connects directly to `broker.hivemq.com`.

### Section 4: Conceptual Framework
Use this verified architecture diagram in your proposal:

```mermaid
flowchart LR
    subgraph Tinkered["Tinkered AI Browser Simulator (ESP32 DevKit V1)"]
        S["Sensors: DHT22, PIR, MQ-2, ACS712, Fault Button"] --> ESP["ESP32 Firmware (Arduino C++)"]
        ESP --> ACT["Actuators: SG90 Valve, Relay, Buzzer, OLED"]
    end

    subgraph Bridge["Live Communication Bridge"]
        ESP -- "HTTPS POST / Serial JSON Fallback" --> HTTP["http_bridge.py / worker.py"]
        HTTP -- "JSON Command (Valve/Relay/Alert)" --> ESP
    end

    subgraph PythonAI["Python ML & Dashboard (Laptop)"]
        HTTP --> FE["Temporal Feature Tracker (Slopes + Time Since PIR)"]
        FE --> RF["RandomForestClassifier (4 Classes)"]
        RF --> UI["Streamlit Dashboard (KPIs, Charts, Reset)"]
    end
```

### Section 5: Feasibility Study

#### 5.1 Technical Feasibility
- Proven end-to-end in `app.tinkered.ai` + `Python 3.13.0` (`scikit-learn`, `Streamlit`, `Plotly`) with zero specialized hardware required for the exam prototype.

#### 5.2 Economic Feasibility (Single Household / Boarding-House Unit Template, in PHP ₱)
*(Note: Prototype simulation cost is ₱0 using free Tinkered AI + open-source Python. Below is a realistic hardware-deployment estimate for a single household/boarding-house unit—verify local supplier prices before finalizing.)*

| Item | Estimated Cost (₱) | Notes |
| :--- | :---: | :--- |
| ESP32 DevKit V1 + Power Supply (5V 2A) | ₱450 | Main controller & regulated supply |
| Sensors (`DHT22`, `HC-SR501 PIR`, `MQ-2`, `ACS712`) | ₱550 | Core multi-sensor array |
| Actuators (`12V LPG Solenoid Valve`, `1-Ch Relay`, `Buzzer`, `OLED`) | ₱950 | Upgraded from sim `SG90` to fail-safe solenoid |
| Enclosure, Wiring, Resistors & PCB/Perfboard | ₱350 | Heat/grease-resistant housing |
| **Total Estimated Unit Hardware Cost** | **₱2,300** | One-time hardware cost per kitchen |

- **Cost-Benefit & ROI Framing:** Compare the **₱2,300** unit cost against the **avoided loss** of even a minor kitchen/boarding-house fire (appliance replacement, smoke/water damage, or boarding-house liability/insurance deductibles—easily exceeding ₱25,000–₱100,000+), yielding immediate risk-adjusted payback.

#### 5.3 Operational Feasibility & Risk Matrix
- **User Acceptance:** Eliminating nuisance frying alarms makes residents far more likely to keep the device plugged in.
- **Key Risks & Mitigations:**
  - *Wi-Fi/Cloud Drop:* Mitigated by ESP32's local emergency safety net (`mq2Raw > 2800 || currVar > 0.40`).
  - *Sensor Drift/Grease:* Mitigated by scheduled quarterly sensor cleaning and baseline recalibration.
  - *Physical Gas/Mains Safety:* Mitigated in Capstone by using certified 12V solenoid valves and a controlled non-live test rig.

#### 5.4 Schedule Feasibility (Sample 4-Week Exam Timeline)
- **Week 1:** Ideation, Rubric Alignment & Local Python/ML Setup (`Phase 0`) — *Done*
- **Week 2:** Tinkered AI Circuit & Staged Firmware (`Phase 1–2`) — *Done*
- **Week 3:** Live HTTP/MQTT Bridge, Streamlit UI & 4-Scenario Testing (`Phase 3–4`) — *Done*
- **Week 4:** Proposal Documentation (`docs/`), 5–10 Min Video (`presentation/`) & Final QA

### Section 6: Conclusion
*SiklabSafe AI* demonstrates a practical, simulation-verified IoT + AI solution to Philippine residential and boarding-house kitchen fires—combining `ESP32` multi-sensor fusion, `RandomForest` temporal classification, and automated closed-loop actuation with a clear, low-cost (**~₱2,300**) path to a physical **Capstone Project**.

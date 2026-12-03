# ITElec4 Platform Technologies — Platform Feasibility & Exam Rubric Analysis

This reference guide aligns our **IoT + AI Final Project Ideation** with the grading rubrics in [Final Exam Draft_ITElec4.pdf](Final%20Exam%20Draft_ITElec4.pdf) and the verified capabilities of **Tinkered AI** (`app.tinkered.ai`) using an **ESP32 (Arduino C++) + Python (MQTT / Streamlit)** architecture tailored for **3rd-year undergraduate IT students**.

---

## 1. Alignment with `Final Exam Draft_ITElec4.pdf`

From the course exam draft (Davao del Norte State College — Institute of Computing, *ITElec4: Platform Technologies*), every proposed project is evaluated across three major grading pillars:

### 1.1 Grading Breakdown & Note on Rubric Weights
| Deliverable Component | Weight Stated in Exam Draft | Core Evaluation Criteria in PDF Rubric |
| :--- | :--- | :--- |
| **I. Proposal Documentation** | **50%** | Background of the Study (20 pts), Objectives (20 pts), Scope and Limitations (20 pts), Conceptual Framework (20 pts), Feasibility Study (20 pts), Contribution to Society (UN SDGs), Innovative & Creative, Deployability |
| **II. Video Presentation** | **20%** *(Section II header)* / **30%** *(Page 4 Rubric header)* | 5–10 minute walkthrough: Background of the Study, SMART Objectives, Conceptual Framework, Feasibility Study, Conclusion, Overall Presentation |
| **III. System Prototype** | **20%** | Functionality & Feature Completeness, User Interface & Usability, Innovation & Problem Alignment, **Deployment Readiness** *(feasible as a Capstone project with minimal changes)* |

> **Academic Note for Instructor Clarification:** In `Final Exam Draft_ITElec4.pdf`, Section II lists **Video Presentation (20%)** while the rubric header on page 4 reads **VIDEO PRESENTATION RUBRIC (30%)** (totaling 100% if `50 + 30 + 20`, or 90% if `50 + 20 + 20`). Confirm the final weighting with your instructor before submission, while treating all three components as high-stakes deliverables.

### 1.2 Mandatory Proposal Sections & Rubric Traps to Avoid
1. **Background & Contribution to Society:** Must explicitly connect a verified Philippine problem to relevant **United Nations Sustainable Development Goals (SDGs)** and real institutional/agency context (without fabricating statistics—cite official sources such as PSA, PAGASA, PHIVOLCS, DOH, DENR, BFAR, DA, DOE, BFP, or NDRRMC when drafting your formal paper).
2. **Objectives:** Must separate **Primary Objective** and **Secondary Objectives**, written in **SMART** (Specific, Measurable, Achievable, Relevant, Time-bound) language.
3. **Feasibility Study (4 Dimensions):** Notice that while Section 5 lists **Technical (5.1)**, **Economic (5.2 — Cost-Benefit & ROI)**, and **Operational (5.3)** feasibility, the **Proposal Rubric explicitly grades Schedule Feasibility and Risk Mitigation Strategies** as well. Include a Gantt/milestone timeline and risk mitigation matrix in your chosen project's final write-up.
4. **Capstone Readiness:** The System Prototype rubric rewards *"Excellent (5)"* only if the prototype is *"feasible to be deployed as a capstone project with minimal changes."* Choosing a project with clean real-world hardware migration ensures high marks now and gives your team a head start on Capstone 1 & 2.

### 1.3 Learning from the Reference Proposal (*LeafCheckIT*, Dec 2023)
Pages 7–22 of `Final Exam Draft_ITElec4.pdf` provide a benchmark student proposal (*LeafCheckIT: A Cavendish Leaf Analyzer for Identifying Macronutrient Deficiency* using Python + OpenCV + Django + Ionic). To **stand out and exceed** that baseline:
- **Do NOT duplicate** a crop-leaf image classifier or a static web/mobile upload app.
- *LeafCheckIT* had **no IoT sensors, no microcontrollers, and no automated actuation**. Our project proposals leverage **true closed-loop IoT + AI**: physical/virtual sensor telemetry $\rightarrow$ microcontroller processing $\rightarrow$ machine learning inference $\rightarrow$ automated hardware actuation + live analytics dashboard.

---

## 2. Verified Capabilities & Constraints of `app.tinkered.ai`

To ensure every proposed project is genuinely buildable and demonstrable without physical hardware, all hardware designs follow **verified** `app.tinkered.ai` specifications:

### 2.1 Supported Microcontrollers & Firmware
- **Boards Available:** Arduino (`Uno`, `Nano`, `Mega`, `UNO R4 WiFi`), **ESP32 family** (`ESP32 DevKit V1`, `ESP32-S3`, `ESP32-C3`, `XIAO ESP32-S3`), `ESP8266`, `Raspberry Pi Pico / Pico W / Pico 2`, and `STM32`.
- **Selected Standard Board:** **`ESP32 DevKit V1` (Arduino C++)**. It offers abundant GPIO/ADC/I²C/SPI/UART pins, built-in Wi-Fi, native Arduino library support (`PubSubClient`, `ArduinoJson`, `HTTPClient`), and wide documentation across Tinkered AI's component library.
- **Built-In Debugging & Networking Tools:** 3D virtual breadboard physics, dynamic interactive sensor sliders during live execution, **Serial Monitor**, **Logic Analyzer**, **SPICE/Oscilloscope**, and **simulated Wi-Fi / HTTP / HTTPS / NTP / BLE / MQTT** (including Tinkered's studio MQTT telemetry monitor and external broker support).

### 2.2 Verified Virtual Sensors, Actuators & Honest Proxy Mapping
| Category | Natively Supported in Tinkered AI | How Specialized Real-World Probes Are Simulated Honestly |
| :--- | :--- | :--- |
| **Environmental & Weather** | `DHT11`, `DHT22`, `BME280` (Temp, RH, Pressure), `DS18B20` (Waterproof Temp), `Capacitive Soil Moisture v1.2`, `LDR` (Photoresistor) | **Solar Pyranometer / UV:** Mapped via `LDR` voltage divider.<br>**Tipping-Bucket Rain Gauge:** Mapped via `Push Button` pulse counter or `Potentiometer` rate slider. |
| **Gas & Air Quality** | `MQ-2` (LPG, Methane, Smoke), `MQ-135` (Air Quality / NH₃ / CO₂ proxy / Benzene) | Calibrated analog voltage readings from `MQ-2`/`MQ-135` mapped to parts-per-million (ppm) estimation curves in firmware/Python. |
| **Water & Chemical Probes** | `DS18B20` (Water Temp), `HC-SR04` (Water Level), Water Level/Flow basics | **Dissolved Oxygen (DO), pH, Turbidity, TDS/EC:** Not natively modeled as wet-chemical probes in Tinkered AI; simulated transparently using calibrated **`10kΩ Potentiometers`** feeding ESP32 ADC pins (0–3.3V mapped to realistic physical ranges). |
| **Motion, Seismic & Biometrics** | `MPU6050` (6-axis Accelerometer/Gyroscope), `HC-SR04` / `VL53L0X` (Distance), `HC-SR501` (PIR Motion), `MAX30102` (Pulse Oximeter HR/SpO₂) | `MPU6050` interactive orientation/motion controls + synthetic vibration burst injection mode in firmware for repeatable seismic/bearing-fault testing. |
| **Power, Mass, ID & Location** | `ACS712` (Current), `INA219` (Voltage/Current/Power I²C), `HX711` (Load Cell ADC), `MFRC522` (RFID), `NEO-6M` (GPS UART) | `Potentiometers` or switched resistive loads can vary simulated current draw on `ACS712`/`INA219` during live testing. |
| **Actuators & Displays** | `1-ch / 4-ch / Solid-State Relays`, `SG90 / MG996R Servos`, `Steppers`, `SSD1306 / SH1107 OLED`, `16x2 LCD`, `NeoPixels / LEDs`, `Active & Passive Buzzers` | Relays + LEDs represent high-voltage pumps, aerators, AC units, or circuit breakers safely in simulation. |

### 2.3 Crucial Platform Limitation: Where the AI Runs
- **Fact:** Tinkered AI emulates microcontroller code (Arduino C++ / MicroPython) and electronics—it does **not** run full Python data-science libraries (`scikit-learn`, `pandas`, `TensorFlow`, `PyTorch`, `Streamlit`) inside the virtual ESP32 chip.
- **Fact on Cameras:** Although ESP32-S3 camera modules exist in the catalog, running heavy OpenCV/CNN vision pipelines over live virtual browser camera feeds is impractical and brittle for an undergraduate Tinkered AI circuit demo. Numerical/time-series multi-sensor telemetry is far cleaner, more reliable, and highlights real IoT hardware integration.

---

## 3. Recommended Implementation Architecture (3rd-Year IT Standard)

All 14 proposals in this catalog are engineered around **Architecture A (Hybrid ESP32-to-Python MQTT + Streamlit)**—with **Architecture B (Offline-Trained TinyML / Serial Fallback)** available as live-demo insurance.

```mermaid
flowchart LR
    subgraph Tinkered["Tinkered AI Browser Simulator (app.tinkered.ai)"]
        S["Virtual Sensors + Calibrated Potentiometer Proxies"] --> ESP["ESP32 DevKit V1 (Arduino C++)"]
        ESP --> ACT["Local Actuators & UI: Relays, Servos, OLED, Buzzer"]
    end

    subgraph CloudBridge["Messaging Layer"]
        ESP <-- "Wi-Fi + MQTT JSON Telemetry / Commands (e.g., HiveMQ / Mosquitto)" --> PY
        ESP -. "Fallback: Web Serial / Serial Monitor Log" .-> PY
    end

    subgraph Laptop["Student Laptop: Companion Python AI Backend"]
        PY["Python Worker (paho-mqtt + pandas)"] --> ML["Trained AI Model (scikit-learn: Random Forest / Isolation Forest / Ridge)"]
        ML --> UI["Streamlit Live Dashboard (Charts, Anomaly Scores, Controls)"]
        ML -- "Publish Control Action" --> ESP
    end
```

### Why This Stack Fits 3rd-Year IT Students Best
1. **Directly hits ALL subject concepts:** IoT, IIoT, Arduino programming, Python programming, Python–Arduino/ESP32 integration, sensors/actuators, data collection, simulation, and AI decision-making.
2. **Achievable Timeline:** `Streamlit` builds a clean, professional, multi-page live dashboard in pure Python (no React/Django boilerplate needed), leaving time to tune the ML model and polish the Tinkered AI circuit.
3. **Demo Reliability (Dual Fallback Plan):**
   - **Primary Mode:** Tinkered AI ESP32 publishes JSON telemetry over MQTT (e.g., `broker.hivemq.com` or `test.mosquitto.org`) every 2–3 seconds $\rightarrow$ Python subscribes, computes ML inference, updates Streamlit charts, and publishes actuator commands back to the ESP32.
   - **Fallback Mode (if campus Wi-Fi blocks MQTT ports):** ESP32 prints structured JSON lines to Tinkered's Serial Monitor (or runs exported lightweight decision-tree/linear-regression weights directly on the ESP32 C++ loop), while the Python Streamlit app ingests live pasted/piped serial logs or replay scenarios seamlessly.

---

## 4. Anti-Patterns Strictly Excluded from This Catalog

Every idea in [01_Project_Ideas_Catalog_Part1.md](01_Project_Ideas_Catalog_Part1.md) and [02_Project_Ideas_Catalog_Part2.md](02_Project_Ideas_Catalog_Part2.md) passed three strict filters:
1. **No "Fake AI" (`if/else` thresholds):** Instead of *"if temp > 35 turn on fan"*, models perform **multi-variable sensor fusion**, **time-series forecasting** (predicting failures *before* thresholds break), **unsupervised anomaly fingerprinting** (Isolation Forest separating benign events from real hazards), or **transient signal classification**.
2. **No Disguised CRUD Apps:** Every system centers on real hardware telemetry, microcontroller actuation, and physical process modeling—not database forms with a token sensor.
3. **No Generic Overused Clones:** Basic "automatic plant watering", "smart trash can that opens lid", or "RFID attendance logger" are rejected unless transformed into a genuinely novel predictive/analytical system.

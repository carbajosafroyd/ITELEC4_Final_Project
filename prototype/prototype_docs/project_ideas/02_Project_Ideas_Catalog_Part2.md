# IoT + AI Project Ideas Catalog — Part 2 (Projects #8 to #14)

This catalog presents **Projects #8–#14** spanning **Healthcare & Safety**, **Smart Campus & Education**, **Smart Homes**, **Waste Management**, **Business & Industrial Applications (IIoT)**, and **Community-Based Solutions**. Every project uses **ESP32 (Arduino C++) in Tinkered AI** paired with a **Python (MQTT + scikit-learn + Streamlit)** backend, and follows all 15 required evaluation sections.

---

## Project 8: *BakunaVault AI* — Predictive Rural Health Unit (RHU) Vaccine Cold-Chain Excursion & Compressor Guardian

**Application Area:** Healthcare and Safety  
**UN SDG Alignment:** SDG 3 (Good Health and Well-Being), SDG 9 (Industry, Innovation, and Infrastructure), SDG 12 (Responsible Consumption and Production)

### 1. Project Title
**BakunaVault AI:** Predictive Vaccine Cold-Chain Thermal Excursion and Compressor Failure Guardian for Rural Health Units

### 2. Project Overview
BakunaVault AI is an intelligent medical refrigerator monitoring and early-warning system tailored for Philippine Barangay Health Stations (BHS) and Rural Health Units (RHUs). Going far beyond simple `> 8°C` alarms that alert nurses *after* potency loss begins, it models internal cooling curves alongside compressor electrical current draw and door-open frequency to predict **exact minutes remaining before a thermal excursion** during power outages—and detects silent compressor or door-seal degradation days before breakdown.

### 3. Problem Being Addressed
Vaccines, insulin, and biologics stored in rural Philippine health facilities must stay strictly within $2^\circ\text{C}\text{–}8^\circ\text{C}$. Frequent regional power interruptions, aging refrigerator compressors, worn rubber door gaskets, and unlogged frequent opening expose expensive vaccines to irreversible heat or freezing damage before staff notice. *(Cite DOH Cold Chain Management guidelines and regional electrification/brownout advisories when writing the formal proposal.)*

### 4. Proposed Solution
An ESP32 node monitors internal vaccine-chamber temperature, evaporator plate temperature, room ambient conditions, door open/close events, and compressor motor current (`INA219` / `ACS712`). A Python AI engine learns healthy vs. degraded cooling efficiency and calculates real-time **Time-to-Excursion (TTE)** during outages or door-left-ajar incidents, activating backup cooling relays, local buzzers, and Streamlit RHU alerts *ahead* of spoilage.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `2× DS18B20` Waterproof Temperature Probes (Probe 1: Vaccine Chamber Core Temp; Probe 2: Evaporator / Ice-Pack Compartment Temp)
  - `DHT22` Sensor (RHU Room Ambient Temperature & Humidity — determines heat-leakage driving gradient)
  - `ACS712` or `INA219` Current Sensor (measures simulated refrigerator compressor run current & duty cycle)
  - `Push Button` / `Slide Switch` (simulates magnetic reed door-open contact switch)
- **Actuators & Display:**
  - `1-Channel Relay` + Status LED (activates emergency DC backup cooling fan / battery inverter transfer)
  - `SSD1306 OLED Display` (shows live Core Temp, Safe Band status, and predicted TTE minutes)
  - `Active Buzzer` + Green/Amber/Red LEDs

### 6. AI Integration
- **AI Models:**
  1. **Thermal Excursion Time-to-Threshold Regressor (`Ridge` / `Gradient Boosting Regressor`):** Uses real-time chamber warming slope ($\Delta T_{\text{core}}/\Delta t$), room-to-chamber gradient ($T_{\text{room}} - T_{\text{core}}$), door-open state, and compressor power status to estimate **Minutes Remaining Until $8.0^\circ\text{C}$ (or $2.0^\circ\text{C}$ freeze breach)**.
  2. **Compressor & Seal Health Anomaly Detector (`Isolation Forest`):** Analyzes the relationship between `ACS712/INA219` compressor current draw, compressor run-time duty cycle, and actual cooling rate $\Delta T/\Delta t$. Flags hidden faults such as *refrigerant leak/worn compressor* (compressor runs continuously at abnormal current without dropping temp) or *damaged door gasket* (frequent cycling under steady ambient temp).
- **System Response:** During a simulated brownout (`current = 0 A`), instead of waiting for $8^\circ\text{C}$, the AI immediately predicts *"Excursion in 18 mins — Activate Backup Cooling / Transfer Ice-Lined Box"* and switches the backup relay `ON` automatically if TTE drops below 20 minutes.

### 7. System Workflow
```text
[2× DS18B20 + DHT22 + ACS712/INA219 Compressor Current + Door Switch]
        │ (1-Wire, Digital, ADC/I2C @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► Streams Telemetry JSON via MQTT (Local OLED Safe-Band Display)
        │
        ▼
[Python Cold-Chain AI] ──► Computes Cooling Slope, Thermal Gradient, Compressor Duty
        │
        ├─► [Excursion TTE Regressor] ──► Minutes Left Before 2°C–8°C Breach
        ├─► [Isolation Forest] ─────────► Normal / Door-Seal Leak / Compressor Fault
        │
        ├─► [Streamlit RHU Monitor] (Countdown gauge, WHO 2–8°C band chart, Fault log)
        └─► [MQTT Action] ──► [ESP32 Backup Relay + Buzzer + OLED Alert]
```

### 8. Main Features
- **100% native Tinkered AI components** (zero exotic probe proxies needed).
- Predictive **Time-to-Excursion (TTE)** countdown during brownouts or door-ajar events.
- Early mechanical/compressor anomaly detection separating normal defrost cycles from failing seals or low refrigerant.
- Automated backup cooling relay interlock + WHO/DOH-compliant excursion audit CSV logs.

### 9. Target Users
- Barangay Health Station (BHS) nurses, midwives, and Municipal Health Office (MHO) cold-chain officers.
- Provincial health logistics coordinators and private clinics storing insulin/biologics.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, two `DS18B20` probes (shared 1-Wire bus with `4.7 kΩ` pull-up), `DHT22`, `ACS712` (or `INA219` with potentiometer load), `Slide Switch` (door open/closed), `Relay + LED`, `Buzzer`, and `OLED` in Tinkered AI.
- Optionally add a `10kΩ Potentiometer` driving the simulated compressor current input so evaluators can vary compressor load cleanly (`0 A` outage, `1.2 A` normal run, `2.6 A` stalled/strained compressor).

### 11. AI Demonstration
1. **Scenario A (Brownout Predictive Countdown):** Keep Core `DS18B20` at safe `4.8°C`, cut compressor current to `0 A` (brownout), and slowly warm `DS18B20` toward `5.8°C` while room `DHT22` is `32°C`. Even though `5.8°C` is still well inside `2–8°C`, Streamlit + OLED display *"BROWNOUT — Safe Window: 16 mins left before 8.0°C"* and proactively energize the backup relay!
2. **Scenario B (Silent Compressor/Seal Failure):** Keep door closed, crank compressor current high (`2.4 A`) while Core `DS18B20` fails to cool (`6.9°C` creeping up). `Isolation Forest` flags **"Compressor Degradation / Refrigerant Loss Anomaly"** before a single vaccine exceeds `8.0°C`!

### 12. Estimated Development Difficulty
**Intermediate** — Very clean wiring using standard 1-Wire/I²C/ADC parts; high polish and reliability for 3rd-year IT students.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`OneWire`, `DallasTemperature`, `DHT`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Thermal inertia of real glycol-buffered vaccine vials vs. air temperature is approximated by synthetic chamber heating slopes in simulation.
- **Real-World Deployment Challenges:** RHU brownouts often coincide with cellular/internet outages, meaning physical units need an onboard Li-ion UPS battery, local SD card audit logging, and SMS/GSM fallback alerts.

### 15. Real-World Deployment Potential
Outstanding **Capstone Project** readiness: upgrading from Tinkered AI to an actual RHU refrigerator involves almost zero software rewrites—just placing waterproof `DS18B20` probes inside a glycol bottle in the fridge, clamping a non-invasive CT sensor (`SCT-013` or `ACS712`) on the plug wire, and running the Python dashboard on a low-cost mini-PC or cloud server.

---

## Project 9: *EcoClass AI* — Occupancy-Aware Classroom IAQ, Thermal Comfort & Phantom-Load Optimizer

**Application Area:** Smart Campus and Education  
**UN SDG Alignment:** SDG 4 (Quality Education), SDG 7 (Affordable and Clean Energy), SDG 13 (Climate Action)

### 1. Project Title
**EcoClass AI:** Occupancy-Aware Classroom Indoor Air Quality, Thermal Comfort, and HVAC Phantom-Load Optimizer

### 2. Project Overview
EcoClass AI transforms ordinary Philippine college and high school classrooms into energy-efficient, cognitively healthy learning spaces. Instead of relying on standard PIR motion timers that annoyingly shut off fans/lights when seated students sit quietly during exams—or letting air conditioners run in empty rooms—the AI fuses bidirectional doorway counts, PIR activity, room $\text{CO}_2$/air-staleness (`MQ-135`), daylight (`LDR`), and thermal trajectories to balance student alertness and campus electricity savings.

### 3. Problem Being Addressed
Philippine universities and public schools face high air-conditioning and lighting electricity bills caused by classrooms left running between classes, alongside stuffy, elevated-$\text{CO}_2$ rooms that make afternoon students drowsy. Basic motion sensors fail in classrooms because motionless exam-takers aren't detected by PIR alone. *(Cite DOE energy efficiency guidelines for government buildings/SUCs and classroom IAQ cognitive studies in the formal paper.)*

### 4. Proposed Solution
An ESP32 classroom controller monitors doorway entry/exit counts (`HC-SR04` pair or entry/exit triggers), seated motion (`HC-SR501 PIR`), indoor temperature/humidity (`BME280`/`DHT22`), air staleness (`MQ-135`), and window daylight (`LDR`). A Python AI engine maintains a **probabilistic occupancy confidence score**, forecasts room thermal/air-quality buildup, and optimizes AC/fan relays, exhaust louver servos, and lighting relays.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `HC-SR501 PIR` Motion Sensor (detects active classroom movement)
  - `HC-SR04` Ultrasonic Sensor + `Push Button` (simulates bidirectional doorway people counter / entry-exit tracking)
  - `BME280` or `DHT22` (classroom temperature & relative humidity)
  - `MQ-135` Air Quality Sensor (indoor $\text{CO}_2$ / exhaled VOC staleness proxy)
  - `Photoresistor (LDR)` (natural window daylight intensity for daylight harvesting)
- **Actuators & Display:**
  - `2-Channel Relay Module` (Relay 1: HVAC/Fan power; Relay 2: Perimeter Lights)
  - `SG90 Servo Motor` (automated transom/exhaust vent louver opening for fresh-air purge)
  - `SSD1306 OLED Display` (Room Occupancy Probability, Comfort/IAQ Grade, kWh Saved)

### 6. AI Integration
- **AI Models:**
  1. **Sensor-Fusion Occupancy Estimator (`Logistic Regression` / `Random Forest Classifier`):** Fuses doorway net count, PIR recency, `MQ-135` human respiration slope ($\Delta\text{MQ135}/\Delta t$), and slight temperature rise to compute $P(\text{Occupied})$. Even if `PIR == 0` during a quiet lecture/exam, a positive doorway count + rising `MQ-135` respiration trend keeps $P(\text{Occupied}) > 0.85$!
  2. **Thermal & IAQ Predictive Policy (`Gradient Boosting Regressor` + Comfort-Energy Optimizer):** Predicts room heat/staleness trajectory over the next 20 minutes and outputs optimal actions: *Daylight Dimming* (cut perimeter lights when `LDR` is bright), *Fresh-Air Purge* (crack `SG90` exhaust vent before $\text{CO}_2$ drowsiness hits), and *Phantom-Load Shutdown* (confirm true vacancy before cutting AC/fans).
- **System Response:** Keeps lights/fans smoothly on during quiet seated exams while eliminating empty-room wastage and proactively purging stale air between class periods.

### 7. System Workflow
```text
[PIR + HC-SR04/Btn Entry Counter + BME280/DHT22 + MQ-135 + LDR]
        │ (Digital, I2C, ADC @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► Streams Telemetry JSON via MQTT
        │
        ▼
[Python Campus AI Engine] ──► Computes Respiration Slope, Net Count, Heat Index
        │
        ├─► [Occupancy Fusion Model] ──► P(Occupied) overcomes PIR blind spots
        ├─► [IAQ/Comfort Optimizer] ───► Optimal Fan/AC, Lights & Vent Angle
        │
        ├─► [Streamlit Facility Dashboard] (Room comfort index, kWh saved, Override)
        └─► [MQTT Commands] ──► [2-Ch Relay + SG90 Exhaust Servo + OLED]
```

### 8. Main Features
- Solves the classic "PIR turns off lights while I'm sitting still" failure via multi-sensor fusion.
- Automated fresh-air purge control (`SG90` louver) triggered by predicted air staleness.
- Daylight harvesting lighting control via `LDR`.
- Campus facility Streamlit dashboard tracking real-time room efficiency and estimated peso/kWh savings.

### 9. Target Users
- University/college campus facility management offices (e.g., DNSC General Services / Physical Plant).
- DepEd school heads and smart-building administrators.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `HC-SR501 PIR`, `HC-SR04` (or two push buttons for Entry/Exit simulation), `DHT22` (or `BME280`), `MQ-135`, `LDR`, `2-Channel Relay`, `SG90 Servo`, and `OLED` in Tinkered AI.

### 11. AI Demonstration
1. **Scenario A (Quiet Exam Trap — Proving AI Beats Basic PIR):** Increment occupancy count (students entered), turn `PIR` OFF (students sitting completely still during exam), and nudge `MQ-135` gently upward (breathing $\text{CO}_2$). AI keeps $P(\text{Occupied}) = 91\%$ and leaves HVAC/lights **ON**—no annoying shutoff!
2. **Scenario B (Stale Air Purge & Empty Room Shutdown):** Raise `MQ-135` further $\rightarrow$ AI swings `SG90` exhaust louver open to refresh air. Then decrement doorway count to `0`, wait a short decay window with flat `MQ-135` and `PIR = 0` $\rightarrow$ AI confirms *"Room Truly Vacant"* and shuts off both Relays!

### 12. Estimated Development Difficulty
**Beginner–Intermediate** — Very intuitive for 3rd-year IT students; highly relatable to academic panels who teach in those exact classrooms.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`DHT`, `ESP32Servo`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** `MQ-135` approximates $\text{CO}_2$ broadly rather than measuring true optical NDIR $\text{CO}_2$ ppm, and doorway directionality in a single-sensor setup relies on dual beams or simulated entry/exit buttons.
- **Real-World Deployment Challenges:** Two students walking side-by-side through a wide classroom doorway can undercount single-beam ultrasonic counters; real classrooms should pair an NDIR $\text{CO}_2$ sensor (`MH-Z19B`/`SCD41`) with dual-beam optical gates.

### 15. Real-World Deployment Potential
Immediate **Capstone Project** candidate right on your own college campus: piloting it in one real lecture room or IT laboratory provides authentic baseline vs. AI electricity-bill metrics for Capstone 2!

---

## Project 10: *LabGrid Guard AI* — Non-Intrusive Load Monitoring (NILM) & Electrical Fault Classifier for School Labs

**Application Area:** Smart Campus and Education  
**UN SDG Alignment:** SDG 7 (Affordable and Clean Energy), SDG 9 (Industry, Innovation, and Infrastructure), SDG 11 (Sustainable Cities and Communities)

### 1. Project Title
**LabGrid Guard AI:** Non-Intrusive Appliance Load Disaggregation and Electrical Hazard Anomaly System for Campus Laboratories

### 2. Project Overview
LabGrid Guard AI monitors power strips and sub-panels in university computer, electronics, and science laboratories from a single sensing point. Using **Non-Intrusive Load Monitoring (NILM)** machine learning over transient startup current spikes, steady-state RMS variance, junction thermal rise, and scorch-gas traces, it identifies which equipment types are running, flags dangerously daisy-chained overloaded extension cords, detects failing power supplies, and cuts off forgotten overnight phantom loads.

### 3. Problem Being Addressed
School laboratories and student dormitories frequently suffer burned extension cords, tripped circuit breakers, and electrical fire risks caused by high-draw appliances (soldering stations, electric kettles, heaters, damaged PC PSUs) plugged onto shared outlets—alongside hundreds of watts wasted overnight by monitors and equipment left powered on. *(Cite BFP electrical fire causes and DOE institutional energy audit guidelines in the formal proposal.)*

### 4. Proposed Solution
An ESP32 smart outlet monitor samples simulated current/voltage/power features (`INA219` / `ACS712`), plug-strip housing temperature (`DS18B20`), and insulation-scorch smoke (`MQ-2`). A Python NILM classifier identifies active appliance profiles, scores thermal/electrical anomalies via `Isolation Forest`, and opens a smart safety relay when unsafe combinations or overnight phantom loads occur.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `INA219` High-Side Power Monitor (and/or `ACS712` current sensor) for real-time Voltage, Current, Power, and high-frequency sample variance
  - `DS18B20` Temperature Probe (monitors power strip / breaker terminal heat rise)
  - `MQ-2` Smoke/Gas Sensor (early detection of melting PVC insulation / electrical scorch)
- **Simulated Load Selector (Transparently Modeled):**
  - `Potentiometer` + `2–3 Push Buttons` (lets presenter inject distinct appliance current signatures—e.g., *Desktop PC Startup*, *Soldering Iron*, *Damaged Flickering PSU*, or *Overloaded Strip*)
- **Actuators & Display:**
  - `1-Channel Relay` + Status LED (automatic circuit cutoff / safety trip)
  - `SSD1306 OLED Display` & `Active Buzzer`

### 6. AI Integration
- **AI Models:**
  1. **NILM Appliance Signature Classifier (`Random Forest` / `k-NN`):** Extracts statistical current-waveform features over 2-second windows (Mean Current, Peak Inrush Ratio, Standard Deviation, Skewness, Power Delta) to recognize *Idle/Phantom Standby*, *PC Workstation*, *Heating/Soldering Load*, or *Mixed Multi-Load*.
  2. **Electrical Hazard Anomaly Detector (`Isolation Forest`):** Fuses current instability/jitter + `DS18B20` plug thermal slope ($\Delta T/\Delta I^2$) + `MQ-2` baseline shift to catch overheating loose contacts or sparking PSUs **below** the standard breaker trip rating!
- **System Response:** Trips the cutoff relay *before* an ordinary 15A breaker trips if a loose high-resistance outlet heats abnormally at only 6A, or flags forgotten standby lab racks after class hours.

### 7. System Workflow
```text
[INA219/ACS712 Fast Current Buffer + DS18B20 Plug Temp + MQ-2 Scorch]
        │ (I2C/ADC @ high-rate window -> 2s feature summary)
        ▼
[ESP32 DevKit V1] ──► Publishes Power Feature Vector via MQTT
        │
        ▼
[Python NILM & Safety AI]
        ├─► [Random Forest NILM] ────► Identifies Active Equipment Profile
        ├─► [Isolation Forest] ──────► Detects Loose-Contact Heat / PSU Arc Fault
        │
        ├─► [Streamlit Lab Energy & Safety Console] (Live Load Pie, Fault Alerts)
        └─► [MQTT Cutoff Command] ──► [ESP32 Safety Relay + Buzzer + OLED]
```

### 8. Main Features
- Single-point Non-Intrusive Load Monitoring (NILM) disaggregating appliance types without individual smart plugs on every machine.
- Early thermal-electrical fault correlation catching high-resistance loose plugs at moderate currents.
- Automated after-hours phantom-load alert & remote cutoff control.
- Lab technician Streamlit view showing active load breakdown and hazard risk score.

### 9. Target Users
- University IT/Engineering laboratory custodians and campus electrical maintenance teams.
- School dormitory supervisors and co-working/internet-cafe owners.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `INA219` (or `ACS712`), `DS18B20`, `MQ-2`, `10kΩ Potentiometer` / `Push Buttons` (to drive realistic signature modes), `Relay`, `Buzzer`, and `OLED` in Tinkered AI.
- Include deterministic firmware load-signature synthesis triggered by push buttons or potentiometer bands so waveform features (`inrush spike`, `arcing variance`, `steady resistive`) are clear and repeatable during demo.

### 11. AI Demonstration
1. **Scenario A (NILM Identification):** Toggle Button 1 (*PC Workstation startup spike $\rightarrow$ steady draw*) vs. Button 2 (*Heating/Soldering resistive load*) $\rightarrow$ Streamlit identifies exact appliance class live without separate sensors per device!
2. **Scenario B (Sub-Breaker Thermal/Fault Catch):** Inject moderate current (`5.5 A`, normally well below a `15 A` fuse!) while ramping `DS18B20` plug temp upward and adding current jitter $\rightarrow$ `Isolation Forest` flags **"Abnormal Thermal/Loose-Contact Fault"** and immediately cuts the Relay before fire ignition!

### 12. Estimated Development Difficulty
**Intermediate** — Straightforward electronics; educational value shines in feature engineering (`mean`, `std`, `crest factor`, `dT/dt`) for NILM and anomaly detection.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`Adafruit_INA219`, `DallasTemperature`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Real AC mains NILM uses harmonic FFT signatures at kHz sampling rates (`SCT-013` + ZMPT101B); DC/low-rate simulation in Tinkered AI approximates transient shape and RMS variance.
- **Real-World Deployment Challenges:** Measuring 220V AC mains safely requires isolated non-invasive current transformers (`SCT-013`), voltage transformers, and certified electrical enclosures compliant with the Philippine Electrical Code.

### 15. Real-World Deployment Potential
Strong **Capstone Project** for IT/Computer Engineering teams when built around certified smart sub-metering modules (`PZEM-004T` AC power sensor over UART) inside an insulated junction box for a campus server closet or computer lab.

---

## Project 11: *SiklabSafe AI* — Smart Home Electrical Arc-Signature, Kitchen Unattended-Stove & Gas-Hazard Fusion Node

**Application Area:** Smart Homes  
**UN SDG Alignment:** SDG 3 (Good Health and Well-Being), SDG 11 (Sustainable Cities and Communities)

### 1. Project Title
**SiklabSafe AI:** Context-Aware Smart Home Kitchen Unattended-Stove, LPG Leak, and Electrical Fault Prevention Node

### 2. Project Overview
SiklabSafe AI protects densely packed Philippine residences, apartments, and boarding houses from the two leading domestic fire triggers: unattended cooking and electrical/LPG hazards. Unlike cheap smoke detectors that scream constantly during normal *prito* (frying) or steam—causing residents to unplug them—the AI fuses human kitchen presence (`PIR`), stove temperature rate-of-rise, `MQ-2` LPG/smoke patterns, and appliance current variance (`ACS712`) to distinguish **safe active cooking** from **unattended overheating or faulty wiring**.

### 3. Problem Being Addressed
Residential fires spread catastrophically through high-density urban Philippine *barangays* and boarding houses, driven heavily by faulty electrical connections, unattended stoves, and leaking LPG tanks. Conventional threshold smoke alarms suffer severe alarm fatigue in small Filipino kitchens where frying/grilling happens inches from living areas. *(Cite Bureau of Fire Protection (BFP) annual fire-cause summaries in the formal proposal.)*

### 4. Proposed Solution
An ESP32 kitchen/utility hub watches human presence near the stove (`HC-SR501 PIR`), stove-hood temperature slope (`DS18B20`/`DHT22`), gas/smoke (`MQ-2`), and kitchen outlet current (`ACS712`). A Python AI sensor-fusion classifier identifies *Active Safe Cooking*, *Unattended Stove Overheat*, *LPG Pre-Ignition Leak*, or *Electrical Outlet Fault*, acting with a staged response (gentle reminder $\rightarrow$ automated LPG valve shutoff servo + outlet relay cutoff + mobile/Streamlit alert).

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `HC-SR501 PIR` Motion Sensor (detects whether a cook is actually present in the kitchen)
  - `DHT22` or `DS18B20` (monitors stove-hood temperature and **rate of temperature rise** $\Delta T/\Delta t$)
  - `MQ-2` Combustible Gas & Smoke Sensor (LPG leak & grease smoke detection)
  - `ACS712` Current Sensor (tracks rice cooker / induction / kettle current stability)
- **Actuators & Display:**
  - `SG90 Servo Motor` (simulates automatic LPG regulator / stove shutoff valve)
  - `1-Channel Relay` + LED (cuts electrical outlet / exhaust fan toggle)
  - `Active Buzzer` & `SSD1306 OLED Display`

### 6. AI Integration
- **AI Models:**
  1. **Context-Aware Hazard Classifier (`Random Forest Classifier`):** Uses 6 dynamic features—minutes since last `PIR` motion, `MQ-2` level & slope, temperature & $\Delta T/\Delta t$ slope, and `ACS712` current variance—to classify 4 scenarios: *Idle*, *Safe Active Cooking* (`PIR = 1` + moderate heat climb + mild smoke), *Unattended Boiling/Burning Risk* (`PIR = 0` > threshold + steady $\Delta T/\Delta t > 0$ + rising `MQ-2`), and *Silent LPG Leak / Electrical Arc* (`MQ-2 ↑` with cool stove OR erratic `ACS712` variance).
- **System Response:** Suppresses nuisance alarms while someone stands cooking (`PIR = 1` + normal variance), issues a Stage-1 beep reminder if the cook steps away while temp climbs, and executes Stage-2 `SG90` gas shutoff + Relay trip if unattended overheating or an LPG leak escalates.

### 7. System Workflow
```text
[HC-SR501 PIR + DS18B20/DHT22 + MQ-2 + ACS712]
        │ (Digital, 1-Wire, ADC @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► Streams Telemetry JSON via MQTT
        │
        ▼
[Python Home Safety AI] ──► Tracks Presence Timer + Temp Slope + Gas/Current Slopes
        │
        ├─► [Random Forest Hazard Classifier] ──► Safe Cooking / Unattended / Leak / Arc
        │
        ├─► [Streamlit Homeowner Monitor] (Kitchen state, Shutoff log, Emergency SOS)
        └─► [MQTT Action] ──► [SG90 LPG Shutoff + Relay Cutoff + Buzzer + OLED]
```

### 8. Main Features
- **Zero-nuisance active cooking awareness** via `PIR` + rate-of-rise fusion (avoids "unplugged alarm" syndrome).
- Multi-hazard coverage in one compact hub (unattended stove + LPG leak + outlet electrical fault).
- Automated mechanical shutoff simulation (`SG90` valve + `Relay` breaker).
- Clear homeowner/landlord Streamlit alert timeline with remote reset/arming.

### 9. Target Users
- Urban homeowners, apartment tenants, and student boarding-house landlords/dormitories.
- Elderly residents living independently who risk forgetting active stoves.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `HC-SR501 PIR`, `DS18B20` (or `DHT22`), `MQ-2`, `ACS712` (with potentiometer test load), `SG90 Servo`, `Relay`, `Buzzer`, and `OLED` in Tinkered AI.

### 11. AI Demonstration
1. **Scenario A (Normal Frying — Proving False-Alarm Immunity):** Trigger `PIR` active (`1`), nudge `DS18B20` to `42°C`, bump `MQ-2` mildly $\rightarrow$ AI classifies **"Safe Active Cooking"**, buzzer stays silent, gas valve stays `OPEN`!
2. **Scenario B (Unattended Pan / Gas Leak):** Toggle `PIR` OFF (`0`), wait 15 simulated seconds while continuing steady heat climb + rising `MQ-2` $\rightarrow$ AI detects **"Unattended Cooking Hazard"**, chirps warning, then closes `SG90` gas valve, cuts Relay, and fires Streamlit Emergency Alert!

### 12. Estimated Development Difficulty
**Beginner–Intermediate** — Clean, 100% native Tinkered AI parts, quick to wire, and super clear live narrative during video defense.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`PubSubClient`, `ArduinoJson`, `DallasTemperature`, `ESP32Servo`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Virtual `PIR` detects binary motion switches cleanly, whereas real kitchen pets or ceiling fans can affect poorly aimed PIR sensors unless properly baffled.
- **Real-World Deployment Challenges:** Grease buildup fouls optical/gas sensors over months; automated main-line gas valves must use certified fail-safe solenoid actuators rather than hobby servos.

### 15. Real-World Deployment Potential
Strong **Capstone Project** potential for residential smart-home safety kits or boarding-house fire-prevention ordinances using an industrial 12V gas solenoid valve and UL-listed relay contactor.

---

## Project 12: *LuntianBin AI* — Barangay MRF Fill-Rate Forecaster, Waste-Density Classifier & Methane Hazard Scheduler

**Application Area:** Waste Management  
**UN SDG Alignment:** SDG 11 (Sustainable Cities and Communities), SDG 12 (Responsible Consumption and Production), SDG 13 (Climate Action)

### 1. Project Title
**LuntianBin AI:** Smart Barangay MRF Fill-Rate Forecaster, Waste-Density Classifier, and Methane Hazard Collection Scheduler

### 2. Project Overview
LuntianBin AI upgrades municipal and campus Material Recovery Facility (MRF) bins from dumb "open-lid" gadgets into predictive waste-logistics nodes. By fusing ultrasonic fill height (`HC-SR04`) with load-cell mass (`HX711`), the AI estimates **bulk waste density** to catch mis-sorted heavy wet organics inside dry-recycling bins, monitors decomposition gases (`MQ-135`/`MQ-2`) and internal heat (`DHT22`) to prevent odor/spontaneous-combustion hazards, and forecasts **hours remaining until overflow** for dynamic garbage-truck routing.

### 3. Problem Being Addressed
Under Philippine Republic Act 9003 (Ecological Solid Waste Management Act), barangays and schools operate MRFs and segregated bins, yet collection trucks still follow rigid fixed routes—emptying half-empty bins while overflowing market/canteen bins rot, leach liquid, and emit foul ammonia/methane gases. Simple ultrasonic "smart bins" cannot tell light crumpled plastic apart from heavy soggy food waste or rotting hazards. *(Cite DENR-NSWMC solid waste management reports in the formal proposal.)*

### 4. Proposed Solution
An ESP32 MRF bin lid module combines `HC-SR04` volume measurement, `HX711` load-cell weight sensing, `MQ-135`/`MQ-2` decomposition gas sensing, and `DHT22` bin-interior temperature. A Python AI engine computes bulk density, classifies waste category mismatches, predicts overflow ETA per bin, and ranks Barangay/Campus collection priority on a Streamlit logistics dashboard while driving a NeoPixel fill indicator and lock/compactor servo.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `HC-SR04` Ultrasonic Distance Sensor (measures remaining bin headspace $\rightarrow$ Fill Volume %)
  - `HX711` Load Cell Amplifier (measures total waste mass in kg)
  - `MQ-135` / `MQ-2` Gas Sensor (detects ammonia/methane/putrefaction gas spikes)
  - `DHT22` Sensor (internal bin temperature & humidity — tracks active anaerobic heating)
- **Actuators & Display:**
  - `NeoPixel RGB Strip` or RGB LED (Green = Ready, Yellow = Filling/Mis-sorted, Red = Urgent Pickup / Gas Hazard)
  - `SG90 Servo Motor` (locks intake flap when overflowing/hazardous to prevent illegal side-dumping)
  - `SSD1306 OLED Display` & `Buzzer`

### 6. AI Integration
- **AI Models:**
  1. **Waste-Density & Contamination Classifier (`Random Forest Classifier`):** Computes apparent density $\rho = \text{Mass} / \text{Occupied Volume}$ alongside gas/humidity features to classify bin contents into *Dry Recyclables (PET/Paper — low density)*, *Mixed General Waste*, or *Heavy Wet Organics / Mis-Sorted Liquid Contamination (high density + rising gas/RH)*.
  2. **Overflow ETA Regressor (`Linear/Ridge Trend Forecaster`):** Fits recent fill-rate velocity ($\Delta\%/\text{hr}$) adjusted by time-of-day patterns to predict exact **Hours Until 90% Full** and output a **Dynamic Collection Priority Score** combining fullness + rot/methane hazard.
- **System Response:** Dispatches priority pickup flags for a *55%-full rotting organic bin* ahead of an *80%-full clean plastic-bottle bin*, while locking the `SG90` lid and flashing Red NeoPixels upon overflow or methane spike.

### 7. System Workflow
```text
[HC-SR04 Fill % + HX711 Mass (kg) + MQ-135/MQ-2 Gas + DHT22]
        │ (Digital, I2C, ADC @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► Publishes Bin Telemetry JSON via MQTT
        │
        ▼
[Python Waste Logistics AI] ──► Calculates Density (kg/L) & Fill-Rate Velocity
        │
        ├─► [Density Contamination Classifier] ──► Dry Recyclable vs Wet Organic Alert
        ├─► [ETA & Priority Forecaster] ─────────► Hours-to-Full + Route Priority Rank
        │
        ├─► [Streamlit MRF Route Optimizer] (Multi-Bin Priority Table, Gas Warnings)
        └─► [MQTT Action] ──► [ESP32 NeoPixel Color + SG90 Lid Lock + OLED]
```

### 8. Main Features
- **Volume + Mass Density Fusion** catching wet-waste contamination inside dry-recyclable bins.
- Predictive **Hours-to-Overflow** countdown and **Hazard-Weighted Collection Priority** ranking.
- Automated `SG90` bin-lock actuator + NeoPixel status ring when overflowing or hazardous.
- Simulated multi-bin Barangay/Campus routing queue in Streamlit.

### 9. Target Users
- Barangay MRF operators and Municipal Environment & Natural Resources Offices (MENRO).
- University/campus custodial services, shopping malls, and public market administrators.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `HC-SR04`, `HX711`, `MQ-135`, `DHT22`, `NeoPixel/RGB LED`, `SG90 Servo`, and `OLED` in Tinkered AI.
- Simulate multiple virtual bins cleanly by pairing 1 live Tinkered AI ESP32 hardware bin with 2 background simulated bins in Streamlit so the **Dynamic Route Priority Re-ranking** looks impressive!

### 11. AI Demonstration
1. **Scenario A (High Volume, Light Recyclables):** Set `HC-SR04` to `75% full` with light `HX711` weight (`1.8 kg`), low `MQ-135` $\rightarrow$ AI classifies *"Clean Dry Recyclables — Low Rot Risk (Priority: Medium)"*.
2. **Scenario B (Moderate Volume, Wet Organic Contamination):** Set `HC-SR04` to `60% full` but raise `HX711` weight (`12.5 kg`) and bump `MQ-135` + `DHT22` $\rightarrow$ AI computes high bulk density, alerts **"Mis-Sorted Wet Organic / Methane Buildup!"**, vaults Bin #1 to **Urgent Priority #1** on Streamlit, turns NeoPixels Red, and locks the `SG90` intake flap!

### 12. Estimated Development Difficulty
**Beginner–Intermediate** — Super intuitive physical sliders (`HC-SR04` distance + `HX711` weight + `MQ-135` gas) make this one of the easiest prototypes to build and demonstrate convincingly.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`HX711`, `DHT`, `ESP32Servo`, `Adafruit_NeoPixel`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Non-uniformly piled trash (e.g., a cardboard box leaning near the ultrasonic beam) can skew single-point `HC-SR04` height readings unless averaged or paired with load-cell sanity checks.
- **Real-World Deployment Challenges:** Corrosive leachate and rain damage exposed electronics inside public bins; outdoor barangay stations need solar battery packs and protective ultrasonic mesh guards.

### 15. Real-World Deployment Potential
Very strong **Capstone Project** candidate with immediate deployment feasibility inside your own college campus MRF or partner barangay hall with ruggedized PVC sensor housings.

---

## Project 13: *MakinaPulse AI* — Low-Cost IIoT Predictive Maintenance Node for Philippine MSME Motors & Pumps

**Application Area:** Business and Industrial Applications (IIoT)  
**UN SDG Alignment:** SDG 8 (Decent Work and Economic Growth), SDG 9 (Industry, Innovation, and Infrastructure), SDG 12 (Responsible Consumption and Production)

### 1. Project Title
**MakinaPulse AI:** Low-Cost Industrial IoT (IIoT) Predictive Maintenance and Fault Diagnostic Node for MSME Motors and Pumps

### 2. Project Overview
MakinaPulse AI brings affordable **Industrial IoT (IIoT)** predictive maintenance to Philippine micro, small, and medium enterprises (MSMEs)—such as community rice mills (*kiskisan*), purified water refilling station RO pumps, ice plants, carpentry shops, and cold-storage compressors. By fusing motor vibration features (`MPU6050`), casing heat (`DS18B20`), and operating current (`ACS712` / `INA219`), the AI detects early shaft misalignment, bearing wear, and overload stall *days before* costly motor coil burnout, issuing maintenance forecasts and automatic safety cutoffs.

### 3. Problem Being Addressed
Philippine MSMEs rely on single electric motors or high-pressure pumps whose sudden burnout halts daily revenue and forces costly emergency rewinding or replacement. Enterprise IIoT vibration analyzers from global industrial vendors are far too expensive for neighborhood businesses, leaving owners dependent on reactive run-to-failure maintenance. *(Cite DTI MSME statistics and industrial energy/maintenance studies in the formal proposal.)*

### 4. Proposed Solution
An ESP32 magnetic-mount sensor pod captures triaxial motor vibration RMS/crest/frequency-proxy metrics (`MPU6050`), motor housing temperature (`DS18B20`), and current draw (`ACS712`/`INA219`). A Python IIoT analytics backend executes `Isolation Forest` anomaly scoring and `Random Forest` fault-stage classification (*Healthy*, *Shaft Unbalance*, *Bearing Wear*, *Thermal Overload/Stall*), updating a Remaining Health Index on Streamlit and triggering a safety contactor relay before burnout.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `MPU6050` 6-Axis IMU (captures 3-axis vibration RMS, peak acceleration, and oscillation zero-crossing rate)
  - `DS18B20` Waterproof/Metal Temperature Probe (monitors motor stator casing temperature)
  - `ACS712` or `INA219` Current Sensor (monitors steady vs. locked-rotor motor draw)
- **Simulation Controls & Actuators:**
  - `Push Buttons` or `Potentiometer` (allows toggling simulated healthy/misaligned/bearing-wear vibration regimes alongside real `MPU6050` manipulation)
  - `1-Channel Relay` + Status LED (motor contactor safety interlock cutoff)
  - `SSD1306 OLED Display` & `Active Buzzer`

### 6. AI Integration
- **AI Models:**
  1. **Unsupervised Baseline Health Scorer (`Isolation Forest`):** Learns each motor's normal vibration + current + temperature operating envelope and outputs a continuous **0–100% Machine Health Score**.
  2. **Multi-Class Fault Stage Classifier (`Random Forest Classifier`):** Uses 6 engineered IIoT features—3-axis Vibration RMS, Peak-to-RMS Crest Factor, Zero-Crossing Rate, Current Ratio ($I / I_{\text{rated}}$), Casing Temp, and Temp-over-Current Slope—to diagnose *Healthy Run*, *Mechanical Unbalance* (high RMS, normal temp), *Early Bearing Wear* (high Crest Factor spikes + mild heat climb), or *Electrical Stall/Overload* (surge current + rapid casing heating).
- **System Response:** Logs early advisories (*"Schedule Bearing Lubrication / Alignment Check"*) for Stage 1–2 wear while tripping the contactor relay immediately during Stage 3 Overload/Stall.

### 7. System Workflow
```text
[MPU6050 Triaxial Vib + DS18B20 Casing Temp + ACS712/INA219 Current]
        │ (I2C, 1-Wire, ADC burst sampling @ 2s summary)
        ▼
[ESP32 DevKit V1] ──► Streams Vibration & Power Features via MQTT
        │
        ▼
[Python IIoT Predictive Engine]
        ├─► [Isolation Forest] ────────► Continuous Machine Health Index (0–100%)
        ├─► [Random Forest Classifier] ──► Healthy / Unbalance / Bearing Wear / Stall
        │
        ├─► [Streamlit IIoT Console] (Health trend gauge, Vibration spectrum proxy, Alerts)
        └─► [MQTT Interlock] ──► [ESP32 Contactor Relay Cutoff + Buzzer + OLED]
```

### 8. Main Features
- Explicit **IIoT** industrial predictive maintenance architecture achievable on undergraduate budgets.
- Distinguishes mechanical wear (vibration crest factor) from electrical overload (current + heat).
- Live Machine Health Index gauge and maintenance scheduling log in Streamlit.
- Automatic protective relay cutoff preventing motor coil burnout.

### 9. Target Users
- Philippine MSMEs: rice/corn mills, purified water refilling stations, bakeries, ice/cold-storage facilities, and machine shops.
- Technical-vocational workshops and campus engineering machine shops.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `MPU6050`, `DS18B20`, `ACS712` (or `INA219` + load potentiometer), `Relay`, `Buzzer`, and `OLED` in Tinkered AI.
- Pair live `MPU6050` axis sliders with 3 firmware test-regime toggles (via buttons or serial commands) so high-frequency bearing-wear impulses (which exceed manual mouse-drag speed) can be cleanly simulated and analyzed by the Python AI!

### 11. AI Demonstration
1. **Scenario A (Healthy Water-Pump Run):** Normal low vibration RMS, casing `38°C`, rated current $\rightarrow$ Health Index `97%`, AI status **"Healthy Operation"**.
2. **Scenario B (Early Bearing Wear Diagnostic):** Engage Bearing-Wear impulse mode + raise `DS18B20` gently to `52°C` while current stays *normal* $\rightarrow$ Health Index drops to `62%`, AI diagnoses **"Early Bearing Wear — Schedule Maintenance"** (a threshold breaker would miss this!).
3. **Scenario C (Rotor Stall / Overload):** Spike current + casing temperature to `75°C` $\rightarrow$ AI classifies **"Critical Stall / Thermal Overload"** and trips the Tinkered AI Contactor Relay `OFF`!

### 12. Estimated Development Difficulty
**Intermediate–Advanced** — Calculating clean RMS, crest factor, and zero-crossing features from `MPU6050` burst windows takes disciplined firmware timing, though well within 3rd-year IT skill levels.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`Adafruit_MPU6050`, `DallasTemperature`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `numpy`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Real industrial bearing fault analysis (outer-race/inner-race ball pass frequencies) requires 1–10 kHz piezoelectric accelerometers rather than 100 Hz–1 kHz MEMS IMUs or simulated Tinkered bursts.
- **Real-World Deployment Challenges:** Industrial motors create strong electromagnetic interference (EMI) and heavy dust/oil requiring shielded cables, opto-isolated relays, and thermal epoxy mounting.

### 15. Real-World Deployment Potential
Top-tier **Capstone Project** candidate with clear commercial MSME value: clamping an ESP32 + MPU6050 + `SCT-013` pod onto a real water-refilling pump or workshop bench grinder creates an impressive live hardware defense!

---

## Project 14: *SilawShare AI* — Barangay Solar Microgrid Yield Forecaster & Priority-Tier Brownout Controller

**Application Area:** Community-Based Solutions  
**UN SDG Alignment:** SDG 7 (Affordable and Clean Energy), SDG 11 (Sustainable Cities and Communities), SDG 13 (Climate Action)

### 1. Project Title
**SilawShare AI:** Barangay Solar Microgrid Yield Forecaster and Fair-Allocation Priority Brownout Controller

### 2. Project Overview
SilawShare AI manages off-grid or typhoon-backup solar-battery microgrids in barangay halls, rural evacuation centers, and island sitios across the Philippines. Instead of allowing non-essential phone-charging or appliances to drain community batteries before nightfall—leaving medical refrigerators or emergency VHF radios dead—the AI forecasts short-term solar recharge yield vs. community drain rate and dynamically switches 3 priority load tiers so critical lifelines stay powered overnight.

### 3. Problem Being Addressed
Island barangays, off-grid upland communities, and post-typhoon evacuation centers across the Philippines suffer prolonged grid blackouts and rely on limited solar-plus-battery setups. Uncoordinated community power usage rapidly exhausts batteries during cloudy afternoons, causing total nighttime power loss for emergency lights, radio repeaters, and clinic coolers. *(Cite DOE off-grid electrification programs and NEA/DRRMC disaster backup power challenges in the formal proposal.)*

### 4. Proposed Solution
An ESP32 microgrid controller measures solar panel input and battery bus power (`INA219`), solar irradiance trend (`LDR`), battery enclosure temperature (`DHT22`), and simulated community demand. A Python AI engine forecasts the next 4-hour solar generation vs. consumption curve and automates 3 priority relays (*Tier 1: Critical Medical/Comms*, *Tier 2: Community Lighting/Water Pump*, *Tier 3: Convenience/Device Charging*), displaying transparent energy quotas on an OLED & Streamlit community monitor.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `INA219` Voltage/Current/Power Sensor (tracks battery bus voltage, State-of-Charge proxy, and load current)
  - `Photoresistor (LDR)` (real-time solar irradiance / approaching cloud cover proxy)
  - `DHT22` Sensor (battery bank thermal safety monitoring — protects LiFePO4/lead-acid cells)
- **Simulated Inputs & Actuators:**
  - `2× 10kΩ Potentiometers` (Pot 1: Simulated Solar Generation Input; Pot 2: Simulated Community Load Demand)
  - `3-Channel Relay` (or `3× Single Relays` + Color-Coded LEDs: Red LED = Tier 1 Lifeline, Yellow LED = Tier 2 Lighting, Green LED = Tier 3 Charging)
  - `SSD1306 OLED Display` & `Active Buzzer`

### 6. AI Integration
- **AI Models:**
  1. **Short-Horizon Solar & SoC Forecaster (`Gradient Boosting` / `Ridge Regressor`):** Uses lagged `LDR` irradiance slope, time-of-day solar curve, and current battery draw slope to predict **Battery State-of-Charge (SoC) at Sunset & Dawn Reserve Hours**.
  2. **Dynamic Load-Shedding Policy (`Multi-Output Classifier / Predictive Optimization Engine`):** Proactively sheds Tier 3 early when cloudy irradiance (`LDR` drop) + heavy load indicate the battery won't survive until morning—even while current battery SoC still looks comfortable (`65%`)—and restores Tier 2/3 gracefully once solar surplus resumes.
- **System Response:** Prevents reactive deep-discharge blackouts by smoothly throttling convenience outlets hours ahead of cloud-induced depletion while safeguarding Tier 1 medical/comms loads and halting charging if battery `DHT22` temp spikes dangerously.

### 7. System Workflow
```text
[INA219 Battery Bus + LDR Irradiance + DHT22 Battery Temp + Solar/Load Pots]
        │ (I2C, ADC, Digital @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► Streams Power Telemetry JSON via MQTT
        │
        ▼
[Python Microgrid AI] ──► Computes Net Power Balance (Watts_in - Watts_out)
        │
        ├─► [Solar & SoC Forecaster] ──► Predicts Overnight Reserve Hours
        ├─► [Priority Policy Engine] ──► Tier 1 / Tier 2 / Tier 3 Relay States
        │
        ├─► [Streamlit Barangay Power Board] (SoC Forecast, Tier Status, Fairness Log)
        └─► [MQTT Relay Schedule] ──► [3× Priority Relays + OLED Notice + Buzzer]
```

### 8. Main Features
- Predictive energy budgeting (sheds non-critical Tier 3 *before* evening battery collapse).
- Transparent 3-tier priority allocation tailored to Philippine barangay evacuation centers.
- Battery thermal safety cutoff via `DHT22` preventing thermal runaway.
- Clear community energy dashboard in Streamlit showing remaining Tier-1 survival hours.

### 9. Target Users
- Barangay councils, BDRRMC evacuation center managers, and rural health station caretakers.
- Off-grid island cooperatives and NGOs deploying portable disaster solar kits.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `INA219` (or voltage-divider bus monitor), `LDR`, `DHT22`, two `10kΩ potentiometers` (Solar Supply & Load Demand), `3 Relays + 3 colored LEDs`, `Buzzer`, and `OLED` in Tinkered AI.

### 11. AI Demonstration
1. **Scenario A (Sunny Surplus Day):** Bright `LDR`, high Solar Pot, moderate Load Pot $\rightarrow$ AI forecasts overnight surplus (`100%` by sunset); **all 3 Tiers (`T1 + T2 + T3`) stay ON**!
2. **Scenario B (Typhoon Cloud Cover + High Demand):** Dim `LDR`, drop Solar Pot, raise Load Pot while battery still reads `62%` (above a naive `20%` cutoff!). AI forecasts overnight deficit (`only 4.5 hrs reserve left`), proactively **sheds Tier 3 (Convenience Charging)**, warns on OLED *"Cloud Deficit — Tier 3 Paused to Protect T1 Medical/Radio"*, and preserves Tier 1 & 2!

### 12. Estimated Development Difficulty
**Intermediate** — Very clear electrical/IoT logic with native Tinkered AI relays, LEDs, `LDR`, `DHT22`, and `INA219`.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`Adafruit_INA219`, `DHT`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Real lead-acid/LiFePO4 State-of-Charge estimation requires Coulomb counting + Peukert/voltage-under-load curves rather than linear battery approximations.
- **Real-World Deployment Challenges:** Controlling AC inverter circuits requires properly rated contactors/DC-breakers, surge protection, and charge controllers (MPPT) to avoid relay arcing.

### 15. Real-World Deployment Potential
High-impact **Capstone Project** easily tested on a 12V 50W mini solar panel + 12V LiFePO4 battery rig powering simulated DC medical cooler, LED emergency lights, and USB charging ports!

# IoT + AI Project Ideas Catalog — Part 1 (Projects #1 to #7)

This catalog presents **Projects #1–#7** spanning **Smart Agriculture & Fisheries**, **Environmental Monitoring**, **Disaster Preparedness & Risk Monitoring**, and **Healthcare & Safety**. Every project uses **ESP32 (Arduino C++) in Tinkered AI** paired with a **Python (MQTT + scikit-learn + Streamlit)** backend, and follows all 15 required evaluation sections.

---

## Project 1: *AquaPulse AI* — Predictive Fishpond Hypoxia Forecaster & Smart Aeration Controller

**Application Area:** Smart Agriculture and Fisheries  
**UN SDG Alignment:** SDG 2 (Zero Hunger), SDG 12 (Responsible Consumption and Production), SDG 14 (Life Below Water)

### 1. Project Title
**AquaPulse AI:** Multi-Sensor Aquaculture Hypoxia Forecaster and Automated Energy-Saving Aeration Controller

### 2. Project Overview
AquaPulse AI is an intelligent aquaculture monitoring and closed-loop aeration system designed for Philippine tilapia and *bangus* (milkfish) fishponds and fish cages. Rather than switching paddlewheel aerators on continuously (wasting electricity/diesel) or waiting until Dissolved Oxygen (DO) drops to lethal levels, the system fuses water temperature, barometric pressure, ambient weather, and simulated water-quality metrics to forecast DO crashes **30 to 60 minutes in advance** and detect sensor fouling anomalies.

### 3. Problem Being Addressed
Small- and medium-scale aquaculture operators across the Philippines (such as pond and cage farms in Taal, Laguna de Bay, Pangasinan, Iloilo, and Davao del Norte) suffer sudden fish kills during overcast days, abrupt barometric pressure drops, or pre-dawn algal respiration spikes when Dissolved Oxygen plummets rapidly. Most smallholders lack continuous monitoring and either run aerators blindly at high power cost or discover low oxygen too late. *(When writing the formal proposal, cite official fish-kill advisories and aquaculture statistics from BFAR and PSA.)*

### 4. Proposed Solution
An ESP32-based floating pond node collects continuous water-surface and atmospheric telemetry in Tinkered AI and streams readings via MQTT to a Python AI engine. The AI forecasts short-horizon DO trajectories and detects abnormal sensor drift/fouling. When a downward oxygen trend crosses a predicted risk trajectory, the system pre-emptively activates a relay-controlled aerator, updates the local OLED warning display, and logs energy savings on a Streamlit operator dashboard.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `DS18B20` Waterproof Temperature Probe (pond water temperature — strongly governs oxygen solubility)
  - `BME280` Sensor (ambient air temp, humidity, and barometric pressure — sudden pressure drops often precede pond turnover/hypoxia)
  - `Photoresistor (LDR)` (daylight/cloud-cover proxy affecting algal photosynthesis vs. respiration)
- **Simulated Probe Proxies (Transparently Modeled):**
  - `2× 10kΩ Potentiometers` wired to ESP32 ADC pins representing a **Dissolved Oxygen (DO) probe (0–12 mg/L)** and **Turbidity/pH probe**
- **Actuators & Local Display:**
  - `1-Channel 5V Relay Module` + Status LED / DC Motor proxy (simulating the pond paddlewheel aerator)
  - `SSD1306 128×64 OLED Display` & `Active Buzzer` (local hypoxia/fault alert)

### 6. AI Integration
- **AI Models:**
  1. **Time-Series Regression (`Ridge Regression` / `Random Forest Regressor` in `scikit-learn`):** Uses rolling 15-minute windows of water temperature, temperature slope, barometric pressure delta, light level, hour-of-day diurnal cycle, and DO rate-of-change to predict DO concentration 30 minutes ahead ($\hat{DO}_{t+30}$).
  2. **Unsupervised Anomaly Detection (`Isolation Forest`):** Flags physically inconsistent readings (e.g., flat-lined DO sensor despite temperature jump or erratic probe spikes indicating biofouling/wiring fault).
- **System Response:** Activates the aerator relay **proactively** when $\hat{DO}_{t+30} < 4.5\text{ mg/L}$ even if current DO is still safe ($\approx 5.6\text{ mg/L}$), and triggers a *"Check Probe / Sensor Fouling"* maintenance alert instead of blindly running motors if the Isolation Forest detects an impossible reading.

### 7. System Workflow
```text
[DS18B20 + BME280 + LDR + DO/pH Potentiometers]
        │ (1-Wire, I2C, ADC @ 2s interval)
        ▼
[ESP32 DevKit V1 in Tinkered AI] ──(Local Safety Fallback + OLED)
        │ (MQTT JSON over Wi-Fi)
        ▼
[Python paho-mqtt Listener] ──► [Feature Engineering: slopes & rolling stats]
        │
        ├─► [Random Forest Regressor] ──► Predicts DO in +30 mins
        ├─► [Isolation Forest] ─────────► Scores Sensor Health / Fouling
        │
        ├─► [Streamlit Pond Dashboard] (Forecast chart, Pond Risk Status, Logs)
        └─► [MQTT Command: AERATOR_ON/OFF] ──► [ESP32 Relay + Buzzer]
```

### 8. Main Features
- Real-time telemetry display on both Tinkered AI OLED and Streamlit web dashboard.
- 30-minute ahead Dissolved Oxygen forecasting curve overlaid against safe species thresholds.
- Sensor-fouling / impossible-reading anomaly indicator (distinguishing dirty probes from real hypoxia).
- Automated pre-emptive aerator relay control with manual operator override toggle.
- Estimated aerator power-saving tracker comparing smart AI scheduling vs. 24/7 continuous aeration.

### 9. Target Users
- Smallholder tilapia and milkfish (*bangus*) pond and fish-cage operators.
- Municipal agriculture/fisheries offices (MAO/BFAR technicians) monitoring barangay aquaculture clusters.
- Agritech cooperatives seeking low-cost aquaculture automation.

### 10. Simulation Requirements
- Build the circuit in `app.tinkered.ai` using `ESP32 DevKit V1`, `DS18B20` (with `4.7 kΩ` pull-up), `BME280` (I²C), `LDR` voltage divider, two `10kΩ potentiometers` (DO & Turbidity), `SSD1306 OLED`, `Relay + LED/Motor`, and `Buzzer`.
- Connect ESP32 to a public/test MQTT broker (e.g., `test.mosquitto.org` or `broker.hivemq.com`) using `PubSubClient` (with Serial-line streaming fallback if campus Wi-Fi restricts MQTT).
- Run a local Python script generating a physics-guided synthetic aquaculture training dataset (diurnal oxygen sag, cloudy overcast drop, warm-water saturation drop) to train and save the `.joblib` models beforehand.

### 11. AI Demonstration
1. **Scenario A (Normal Daytime Photosynthesis):** High LDR light + stable DO slider (`6.8 mg/L`). Dashboard predicts steady DO; aerator stays `OFF` (saving energy).
2. **Scenario B (Pre-Dawn / Overcast Predictive Catch):** Dim LDR light, raise `DS18B20` temp slider, lower `BME280` pressure, and slowly turn the DO potentiometer downward from `6.5` toward `5.4 mg/L`. Even *before* DO hits a hardcoded `4.0 mg/L` alarm, the AI's negative slope + thermal/pressure features forecast $\hat{DO}_{t+30} < 4.5\text{ mg/L}$, proactively clicking the Tinkered AI Relay `ON`!
3. **Scenario C (Biofouled Probe Anomaly):** Rapidly jitter or freeze the DO potentiometer while changing water temp steeply—`Isolation Forest` flags `"Sensor Anomaly / Biofouling Suspected"` instead of falsely claiming healthy water.

### 12. Estimated Development Difficulty
**Intermediate** — Straightforward I²C/ADC wiring; main engineering effort is crafting realistic rolling-window features and synthetic diurnal training curves in Python.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`) in Chrome/Edge; Arduino C++ (`PubSubClient`, `ArduinoJson`, `DallasTemperature`, `Adafruit_BME280`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `numpy`, `joblib`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Real wet-chemical DO and pH probes require membrane maintenance, temperature compensation, and amplifier boards; Tinkered AI approximates them via linear potentiometer voltages.
- **Real-World Deployment Challenges:** Pond environments have high humidity, corrosive brackish water, biofouling on submerged optical/electrochemical probes, and weak rural cellular/Wi-Fi connectivity requiring solar power and LoRaWAN/GSM backhaul.

### 15. Real-World Deployment Potential
Highly viable as a **Capstone Project**: replacing the two potentiometers with an actual industrial RS485/analog Dissolved Oxygen probe (`DFRobot` or `Atlas Scientific`) and solar-charged LiFePO4 battery in an IP65 waterproof enclosure requires minimal firmware/AI changes. Partnerships with local LGUs or BFAR demonstration ponds make pilot testing practical.

---

## Project 2: *CacaoDry AI* — Adaptive Solar-Biomass Crop Dryer with Moisture-Equilibrium & Mold-Risk Predictor

**Application Area:** Smart Agriculture and Fisheries  
**UN SDG Alignment:** SDG 2 (Zero Hunger), SDG 8 (Decent Work and Economic Growth), SDG 12 (Responsible Consumption and Production)

### 1. Project Title
**CacaoDry AI:** Adaptive Solar-Biomass Cacao & Copra Dryer with Moisture-Equilibrium and Mold-Risk Predictor

### 2. Project Overview
CacaoDry AI optimizes post-harvest drying of cacao beans, copra, coffee, or palay in hybrid solar-assisted drying chambers. By monitoring internal vs. external humidity gradients, solar availability, and batch weight loss in real time, an AI model predicts Equilibrium Moisture Content (EMC), time-to-safe-dryness, and mold spoilage risk—automatically modulating intake vents and auxiliary heat to prevent over-drying or fungal contamination.

### 3. Problem Being Addressed
Across Philippine farming provinces (e.g., Davao Region for cacao/coconut, Benguet/Mindanao highlands for coffee, Central Luzon for rice), farmers rely heavily on open-air sun drying. Sudden afternoon tropical rain, high ambient humidity, and uneven airflow trap moisture inside beans/kernels, causing mold growth, poor fermentation flavor, and steep price deductions from buyers. *(Cite DA, Philippine Coconut Authority, and PhilMech post-harvest loss reports in the formal proposal.)*

### 4. Proposed Solution
An ESP32 inside a simulated solar dryer monitors chamber microclimate, outside weather, solar irradiance, and batch mass reduction. A Python machine learning engine computes drying kinetics, forecasts hours remaining to target moisture (e.g., $\le 7.5\%$ for cacao), classifies mold-growth risk, and commands a servo-driven exhaust/rain louver and backup heater relay in Tinkered AI.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `2× DHT22` Sensors (Chamber internal Temp/RH vs. External ambient Temp/RH)
  - `HX711 Load Cell Amplifier` (tracks simulated drying tray weight loss as moisture evaporates)
  - `Photoresistor (LDR)` (solar irradiance intensity inside collector/roof)
- **Actuators & Display:**
  - `SG90 Servo Motor` (modulates intake/exhaust vent louver angle $0^\circ\text{–}90^\circ$ to trap heat or vent humid air)
  - `1-Channel Relay` + LED (controls auxiliary biomass/electric heater blower)
  - `SSD1306 OLED Display` & `Buzzer` (displays moisture %, ETA, and mold alerts)

### 6. AI Integration
- **AI Models:**
  1. **Moisture & Drying-Time Regressor (`Gradient Boosting Regressor` / `Random Forest Regressor`):** Estimates latent crop moisture content and remaining drying hours using cumulative Vapor Pressure Deficit (VPD), chamber-to-ambient RH gradient, temperature history, and normalized HX711 weight-loss slope.
  2. **Mold Spoilage Risk Classifier (`Random Forest Classifier`):** Classifies drying state into *Optimal Drying*, *Case-Hardening Risk (too fast/hot)*, or *Mold Incubation Risk* (prolonged warm + high internal RH stagnation).
- **System Response:** If the AI predicts internal RH stagnation alongside dropping solar LDR (incoming rain/cloud), it closes external intake louvers via `SG90` while pulsing the auxiliary blower relay; if case-hardening risk appears, it opens vents slightly to moderate temperature.

### 7. System Workflow
```text
[Internal/External DHT22 + HX711 Load Cell + LDR]
        │ (Digital/I2C/ADC @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► MQTT JSON (T_in, RH_in, T_out, RH_out, Weight_g, Lux)
        │
        ▼
[Python AI Engine] ──► Computes VPD, Moisture Loss Rate, Cumulative Damp Hours
        │
        ├─► [Moisture & ETA Regressor] ──► Est. Moisture % & Hours Left
        ├─► [Mold Risk Classifier] ──────► Optimal / Case-Hardening / Mold Alert
        │
        ├─► [Streamlit Dryer Monitor] (Drying curve, Vent %, Heater status)
        └─► [MQTT Actuation] ──► [ESP32 SG90 Louver Angle + Heater Relay + OLED]
```

### 8. Main Features
- Dual-zone climate comparison (Chamber vs. Ambient Vapor Pressure Deficit calculation).
- Non-invasive moisture estimation via load-cell evaporation curve (no expensive grain moisture probe needed per bean).
- Automated vent louver angle modulation (`SG90` servo) + auxiliary heat relay control.
- Real-time Mold Risk Index and drying completion ETA countdown on Streamlit and OLED.

### 9. Target Users
- Smallholder cacao, coffee, coconut/copra, and grain farmer cooperatives.
- Barangay/municipal agricultural processing centers and PhilMech-assisted solar dryer operators.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, two `DHT22` sensors, `HX711` load cell module, `LDR`, `SG90 Servo`, `Relay`, and `OLED` in Tinkered AI.
- Simulate batch drying dynamically by adjusting the `HX711` virtual weight input downward over time while manipulating `DHT22` temp/RH and `LDR` brightness.

### 11. AI Demonstration
1. **Scenario A (Sunny Optimal Drying):** High `LDR`, warm internal `DHT22` ($45^\circ\text{C}$, $35\%\text{ RH}$), steady `HX711` mass drop $\rightarrow$ AI reports *"Optimal Drying — Est. 4.2 hrs remaining"*, sets vent servo to $45^\circ$ exhaust.
2. **Scenario B (Tropical Cloudburst / High Humidity Stagnation):** Dim `LDR`, raise external `DHT22` RH to $90\%$ and internal RH to $82\%$, flatten `HX711` weight loss $\rightarrow$ AI classifies *"High Mold Incubation Risk"*, swings `SG90` rain-intake flap closed ($0^\circ$), engages heater relay, and alerts operator!

### 12. Estimated Development Difficulty
**Intermediate** — Dual `DHT22` + `HX711` + `Servo` wiring is well-supported; requires calibrating synthetic drying curves in Python.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`DHT`, `HX711`, `ESP32Servo`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Tinkered AI does not model physical thermodynamics or airflow inside a 3D chamber; chamber temperature/humidity responses to louver movement are simulated manually or via coupled Python dynamics.
- **Real-World Deployment Challenges:** Agricultural dryers expose electronics to dust, biomass smoke, and condensation; load cells require mechanical leveling and periodic tare calibration under heavy trays.

### 15. Real-World Deployment Potential
Strong **Capstone Project** candidate for provincial state colleges and agricultural cooperatives: migrating from simulation only requires fabricating a small wooden/polycarbonate scale dryer box with physical 12V DC fans and a load-cell tray platform.

---

## Project 3: *AgosGuard AI* — Urban Creek Pollution Fingerprinting & Illegal Discharge Anomaly Node

**Application Area:** Environmental Monitoring  
**UN SDG Alignment:** SDG 6 (Clean Water and Sanitation), SDG 11 (Sustainable Cities and Communities), SDG 14 (Life Below Water)

### 1. Project Title
**AgosGuard AI:** Multi-Parameter Waterway Pollution Fingerprinting and Illegal Discharge Anomaly Detection Node

### 2. Project Overview
AgosGuard AI is an automated waterway surveillance node designed for urban *esteros*, rivers, and agricultural drainage canals across the Philippines. Instead of triggering false alarms every time heavy tropical rain muddies a river, its AI correlates water level, temperature, turbidity, and conductivity/TDS trends simultaneously to distinguish **harmless storm runoff** from **suspicious illegal chemical, septic, or industrial dumping**—and triggers an automated water-sampling valve.

### 3. Problem Being Addressed
Philippine urban creeks and coastal tributaries face chronic illegal wastewater discharge from factories, commercial establishments, and livestock farms, often timed at night or during rains to evade manual DENR/LGU inspection. Simple threshold alarms fail because normal Philippine monsoon rain naturally raises turbidity, causing constant false positives. *(Cite DENR-EMB water quality classification reports and Clean Water Act enforcement challenges in the formal paper.)*

### 4. Proposed Solution
A bridge/culvert-mounted ESP32 station continuously monitors water level, water temperature, turbidity, and Total Dissolved Solids (TDS). A Python AI engine executes multivariate anomaly detection and event classification. When the AI detects a pollution signature inconsistent with natural rainfall dilution, it alerts LGU/CENRO officers on a live dashboard and actuates a servo-driven water sampler bottle so inspectors obtain physical evidence.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `HC-SR04` Ultrasonic Sensor (monitors creek water level / surge height)
  - `DS18B20` Waterproof Temperature Probe (detects warm industrial effluent)
  - `NEO-6M GPS` (provides station coordinates for multi-node LGU mapping; optional fixed ID)
- **Simulated Probe Proxies (Transparently Modeled):**
  - `2× 10kΩ Potentiometers` wired to ESP32 ADC pins simulating **Turbidity (NTU)** and **TDS / Electrical Conductivity (ppm)**
- **Actuators & Display:**
  - `SG90 Servo Motor` (simulates opening an automated evidence water-sampler intake valve)
  - `NeoPixel RGB Ring` or RGB LED (Green = Normal, Yellow = Storm Runoff, Red = Illegal Discharge Anomaly)
  - `SSD1306 OLED Display` & `Active Buzzer`

### 6. AI Integration
- **AI Models:**
  1. **Multivariate Event Classifier (`Random Forest Classifier`):** Trained on synthetic hydrological profiles across 4 classes: *Baseline Flow*, *Natural Rain Runoff* (`Level ↑ + Turbidity ↑ + TDS ↓ due to dilution`), *Thermal/Chemical Discharge* (`Level flat + TDS ↑↑ + Temp ↑`), and *Organic/Sewage Surge* (`Level flat + Turbidity ↑ + TDS ↑`).
  2. **Novelty/Anomaly Scorer (`Isolation Forest`):** Computes a continuous 0–100 Anomaly Score for unseen combinations of sensor deltas.
- **System Response:** Natural storm surges are logged harmlessly as *"Rain Runoff (Yellow)"* without wasting physical sampler bottles; only high-confidence *"Illegal Discharge"* anomalies actuate the `SG90` sampler servo and dispatch high-priority alerts.

### 7. System Workflow
```text
[HC-SR04 Level + DS18B20 Water Temp + Turbidity/TDS Potentiometers + GPS]
        │ (Digital/1-Wire/ADC/UART @ 2s interval)
        ▼
[ESP32 DevKit V1] ──► Publishes MQTT Telemetry JSON
        │
        ▼
[Python AI Pipeline] ──► Computes 60s Rolling Deltas (ΔLevel, ΔTurbidity, ΔTDS, ΔTemp)
        │
        ├─► [Random Forest Classifier] ──► Baseline / Rain Runoff / Illegal Discharge
        ├─► [Isolation Forest] ──────────► Anomaly Severity Score (0–100)
        │
        ├─► [Streamlit CENRO Dashboard] (Live GPS Map, Signature Plot, Evidence Log)
        └─► [MQTT Command: TRIGGER_SAMPLER] ──► [ESP32 SG90 Servo + Red LED + OLED]
```

### 8. Main Features
- Real-time multivariate pollution fingerprinting (separates mud/rain from chemical/sewage dumping).
- Automated physical sample-capture trigger (`SG90` servo) activated only on verified anomalies.
- Color-coded local NeoPixel status ring + OLED diagnostic summary.
- Streamlit LGU monitoring dashboard with event timeline, anomaly confidence gauge, and CSV incident export.

### 9. Target Users
- City/Municipal Environment and Natural Resources Offices (CENRO / MENRO).
- DENR Environmental Management Bureau (EMB) regional water monitoring teams.
- Barangay Disaster Risk Reduction and Management Committees (BDRRMCs) and watershed NGOs.

### 10. Simulation Requirements
- Assemble `ESP32 DevKit V1`, `HC-SR04`, `DS18B20`, two `10kΩ potentiometers` (Turbidity & TDS), `SG90 Servo`, `NeoPixel/RGB LED`, and `SSD1306 OLED` in Tinkered AI.
- Optionally add `NEO-6M GPS` (or hardcode 2–3 virtual node IDs) to show multi-creek mapping on Streamlit.

### 11. AI Demonstration
1. **Scenario A (Monsoon Rainstorm — Proving NO False Alarm):** Reduce `HC-SR04` distance slider (water rises!), turn **Turbidity** up, and turn **TDS** slightly *down* (dilution). AI classifies **"Natural Rain Runoff"**—NeoPixel turns Yellow, sampler stays locked!
2. **Scenario B (Midnight Illegal Dumping — Proving Multivariate Catch):** Keep `HC-SR04` level *steady*, twist **TDS** high and raise `DS18B20` water temperature by $+4^\circ\text{C}$. AI flags **"Suspected Industrial/Chemical Discharge (94% confidence)"**—NeoPixel flashes Red, `SG90` servo rotates $90^\circ$ to capture water sample, and Streamlit logs timestamped coordinates!

### 12. Estimated Development Difficulty
**Beginner–Intermediate** — Very clean wiring and intuitive slider-driven demo; AI feature engineering uses straightforward deltas (`ΔLevel`, `ΔTDS`, `ΔTurbidity`, `ΔTemp`).

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`PubSubClient`, `ArduinoJson`, `DallasTemperature`, `ESP32Servo`, `Adafruit_NeoPixel`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Analog potentiometers approximate optical turbidity and conductivity probes without simulating optical scattering or electrode polarization.
- **Real-World Deployment Challenges:** Flood debris can physically damage submerged sensors; real TDS/turbidity probes drift over weeks and need periodic cleaning and calibration against lab samples.

### 15. Real-World Deployment Potential
Excellent **Capstone Project** path: upgrading the two potentiometers to real `DFRobot Gravity TDS` and `Turbidity` analog probes inside a PVC protective stilling well costs relatively little and integrates directly with LGU water monitoring initiatives.

---

## Project 4: *HanginSense AI* — Urban Microclimate Heat-Index & Air-Toxicity Forecaster

**Application Area:** Environmental Monitoring  
**UN SDG Alignment:** SDG 3 (Good Health and Well-Being), SDG 11 (Sustainable Cities and Communities), SDG 13 (Climate Action)

### 1. Project Title
**HanginSense AI:** Roadside Urban Microclimate Heat-Index and Air-Toxicity Forecaster for Schools and Commuter Hubs

### 2. Project Overview
HanginSense AI monitors hyper-local roadside air pollution and thermal stress around Philippine public schools, jeepney/tricycle terminals, and bustling street markets. Beyond showing raw current readings, its AI clusters hourly pollution regimes (rush-hour exhaust vs. waste burning vs. heat stagnation) and forecasts localized Heat Index and Air Quality Index (AQI) deterioration **1 to 2 hours ahead** to trigger early recess/commuter advisories.

### 3. Problem Being Addressed
Urban Philippine roadsides trap vehicle exhaust (from aging PUJs, tricycles, and diesel trucks) alongside intense Urban Heat Island effects where Heat Index regularly reaches hazardous levels. Regional weather stations cover entire cities rather than micro-hotspots outside specific schools or terminals, leaving administrators without localized early warnings. *(Cite PAGASA Heat Index advisories and DENR Clean Air Act monitoring gaps in the formal proposal.)*

### 4. Proposed Solution
An ESP32 roadside pole node reads temperature, relative humidity, barometric pressure, and multi-gas sensor voltages (`MQ-135` & `MQ-2`). A Python AI backend forecasts short-term Heat Index + gas toxicity trends and classifies active pollution sources, pushing automated school-bell/kiosk alerts and Streamlit visualizations.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `BME280` (Temperature, Relative Humidity, Barometric Pressure — computes exact Heat Index & atmospheric stagnation)
  - `MQ-135` Air Quality Sensor (ammonia, $\text{NO}_x$, benzene, smoke proxy)
  - `MQ-2` Gas/Smoke Sensor (CO, LPG, particulate combustion smoke proxy)
  - `Photoresistor (LDR)` (direct solar radiation / shade proxy)
- **Actuators & Display:**
  - `Traffic-Light LED Module` (Green = Safe, Amber = Caution/Sensitive Groups, Red = Hazard/Suspend Outdoor PE)
  - `SSD1306 OLED Display` & `Passive Piezo Buzzer` (public microclimate advisory readout)

### 6. AI Integration
- **AI Models:**
  1. **Multi-Output Time-Series Forecaster (`Random Forest` / `Gradient Boosting Regressor`):** Uses lagged 15–60 minute temperature, humidity, pressure trend, LDR solar gain, and gas concentration slopes to predict Heat Index and Gas Hazard Score 1 hour ahead.
  2. **Pollution Regime Clusterer / Classifier (`K-Means` / `Gaussian Mixture` mapped to labeled profiles):** Separates *Photochemical/Heat Stagnation* (`High Temp + Moderate MQ-135 + High LDR`), *Vehicle Rush-Hour Plume* (`MQ-135 ↑ + MQ-2 moderate`), and *Open Trash/Biomass Smoke* (`MQ-2 ↑↑ + MQ-135 ↑`).
- **System Response:** Issues distinct advisories (*"High Heat Index Predicted — Shift PE Indoors"* vs. *"Traffic/Smoke Plume Detected — Close Roadside Classroom Windows"*) and switches roadside warning beacons proactively.

### 7. System Workflow
```text
[BME280 + MQ-135 + MQ-2 + LDR] ──► [ESP32 DevKit V1]
        │ (MQTT Telemetry JSON)
        ▼
[Python Feature Buffer] ──► Computes Heat Index, Lagged Slopes, MQ-2/MQ-135 Ratios
        │
        ├─► [1-Hour Ahead Regressor] ──► Forecasted Heat Index & Toxicity
        ├─► [Regime Classifier] ───────► Clear / Heat Stagnation / Exhaust / Smoke
        │
        ├─► [Streamlit Campus/Commuter Kiosk] (Forecast timeline + Advisory cards)
        └─► [MQTT Alert Tier] ──► [ESP32 Traffic LEDs + OLED + Buzzer]
```

### 8. Main Features
- Hyper-local Heat Index computation paired with 1-hour predictive escalation warnings.
- Multi-gas ratio profiling (`MQ-2` vs. `MQ-135`) to infer pollution type rather than showing a meaningless single "gas number".
- Color-coded commuter/school roadside beacon + OLED summary.
- Historical rush-hour heatmap and actionable school policy recommendations in Streamlit.

### 9. Target Users
- Public school principals and campus DRRM coordinators (for outdoor PE/recess safety).
- City traffic offices, jeepney/tricycle terminal operators, and barangay health workers.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `BME280`, `MQ-135`, `MQ-2`, `LDR`, 3 LEDs (Green/Yellow/Red), `Buzzer`, and `OLED` in Tinkered AI (using voltage dividers if stepping 5V MQ outputs down to 3.3V ESP32 ADC pins).
- Train Python models using open urban weather/AQI patterns augmented with synthetic Philippine diurnal curves.

### 11. AI Demonstration
1. **Scenario A (Pre-Noon Rising Thermal Trajectory):** Gradually step `BME280` temp from $31^\circ\text{C} \rightarrow 36^\circ\text{C}$ and humidity $65\% \rightarrow 72\%$ under bright `LDR`. Even while current status is "Caution", the regressor predicts "Extreme Caution / Danger" within 60 minutes and turns on the Amber pre-warning!
2. **Scenario B (Exhaust vs. Trash Burning Discrimination):** Spike `MQ-135` moderately with normal `MQ-2` $\rightarrow$ AI classifies *"Vehicular Exhaust Accumulation"*. Spike `MQ-2` sharply alongside `MQ-135` $\rightarrow$ AI classifies *"Open Smoke / Combustion Event"*, flashing Red LED and triggering window-closure alert.

### 12. Estimated Development Difficulty
**Beginner–Intermediate** — 100% native Tinkered AI components with no special probe substitutions needed.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`PubSubClient`, `ArduinoJson`, `Adafruit_BME280`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Real `MQ-135`/`MQ-2` sensors are broad-spectrum resistive heaters sensitive to humidity/temperature cross-interference and require 24–48 hr burn-in; Tinkered AI outputs idealized voltage curves.
- **Real-World Deployment Challenges:** MQ metal-oxide sensors lack laboratory-grade ppb precision (unlike expensive electrochemical $\text{NO}_2$/$\text{PM}_{2.5}$ optical counters) and consume noticeable heater current on battery deployments.

### 15. Real-World Deployment Potential
Readily extendable into a **Capstone Project** by swapping or augmenting the MQ sensors with a low-cost optical laser particulate sensor (`PMS5003` for $\text{PM}_{2.5}$) and mounting the unit on a school perimeter fence.

---

## Project 5: *LupaWatch AI* — Multi-Sensor Slope-Saturation, Micro-Tilt & Flash-Flood Early Warning Node

**Application Area:** Disaster Preparedness and Risk Monitoring  
**UN SDG Alignment:** SDG 11 (Sustainable Cities and Communities), SDG 13 (Climate Action), SDG 15 (Life on Land)

### 1. Project Title
**LupaWatch AI:** Multi-Sensor Landslide Pore-Saturation, Micro-Tilt, and Flash-Flood Early Warning Node

### 2. Project Overview
LupaWatch AI is a community-scale disaster monitoring node built for landslide-prone uplands and flash-flood-prone barangays across the Philippines. Instead of triggering panic alarms whenever a heavy truck rumbles past or a brief rain shower wets the topsoil, the AI fuses soil saturation trends, cumulative rainfall proxy, creek level rise, and triaxial ground micro-tilt/vibration to separate **harmless ambient disturbances** from **progressive slope failure or flash-flood surges**.

### 3. Problem Being Addressed
Typhoons, shear lines, and southwest monsoon (*habagat*) rains routinely trigger deadly rain-induced landslides and flash floods across mountainous and riverine Philippine communities (e.g., Cordillera, Bicol, Eastern Visayas, Caraga, and Davao Region). Many rural barangays lack localized real-time instrumentation, relying only on regional advisories or late manual visual checks. *(Cite PHIVOLCS, MGB geohazard maps, PAGASA, and NDRRMC incident logs in the formal proposal.)*

### 4. Proposed Solution
An ESP32 field station monitors hillside soil moisture, 3-axis accelerometer tilt/vibration (`MPU6050`), nearby creek level (`HC-SR04`), and simulated tipping-bucket rainfall pulses. A Python AI ensemble evaluates multi-hour saturation buildup alongside slope creep/vibration patterns, issuing a 3-tier Barangay Alert Level (Level 1 Monitor, Level 2 Prepare, Level 3 Evacuate) to an LGU Streamlit dashboard and triggering local siren/beacon relays.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `Capacitive Soil Moisture Sensor v1.2` (subsurface pore-water saturation index)
  - `MPU6050` 6-Axis IMU (detects subtle hillside pitch/roll creep in degrees AND ground vibration RMS)
  - `HC-SR04` Ultrasonic Sensor (monitors adjacent drainage creek water level)
- **Simulated Probe Proxy (Transparently Modeled):**
  - `Push Button` pulse counter or `10kΩ Potentiometer` (simulating a **Tipping-Bucket Rain Gauge**, e.g., $0.2\text{ mm}$ per tip)
- **Actuators & Display:**
  - `1-Channel Relay` + `Active Siren Buzzer` + `Red/Yellow/Green LEDs` (Barangay alert beacon)
  - `SSD1306 OLED Display` (displays current Alert Level & tilt/moisture values)

### 6. AI Integration
- **AI Models:**
  1. **Multi-Class Geohazard Risk Classifier (`Random Forest Classifier`):** Uses 6 engineered features—soil moisture %, soil saturation slope ($\Delta \text{SM}/\Delta t$), cumulative rainfall proxy, tilt angle drift ($\Delta\theta$), vibration RMS, and creek level rise rate—to output *Safe*, *Level 1: Saturated Ground Watch*, *Level 2: Prepare Evacuation*, or *Level 3: Imminent Failure / Flash Flood*.
  2. **Transient Disturbance Filter (`Isolation Forest` / Context Gate):** Distinguishes an isolated high-vibration spike on *dry, non-tilting* soil (passing dump truck / construction) from sustained micro-tilt creep + rising soil moisture.
- **System Response:** Suppresses siren false alarms during dry vibration events while immediately escalating to Level 3 Siren Relay + Streamlit Emergency Dispatch when wet-slope tilt creep or rapid creek surge occurs.

### 7. System Workflow
```text
[Soil Moisture + MPU6050 Tilt/Vib + HC-SR04 Creek + Rain Pulse Button]
        │ (ADC, I2C, Digital @ 1–2s interval)
        ▼
[ESP32 DevKit V1] ──► Streams Telemetry JSON via MQTT (Local OLED Backup)
        │
        ▼
[Python Geohazard AI] ──► Extracts Tilt Drift, Vib RMS, Saturation Slope, Rain Sum
        │
        ├─► [Random Forest Risk Model] ──► Alert Level 0 / 1 / 2 / 3
        ├─► [Disturbance Filter] ────────► Suppresses Dry Traffic Vibration
        │
        ├─► [Streamlit BDRRMC Command Map] (Hydrograph, Slope Tilt Gauge, Alert Log)
        └─► [MQTT Alert Level] ──► [ESP32 Siren Relay + LED Beacon + OLED]
```

### 8. Main Features
- Real-time triaxial micro-tilt and ground vibration tracking via `MPU6050`.
- False-alarm suppression separating vehicle tremors from saturated slope creep.
- Simultaneous landslide + flash-flood monitoring in a single integrated node.
- 3-tier Barangay DRRMC alert protocol matching Philippine evacuation color codes.

### 9. Target Users
- Barangay Disaster Risk Reduction and Management Committees (BDRRMCs) in geohazard zones.
- Municipal/City DRRMOs and provincial resilience offices.
- Rural school campuses situated near slopes or riverbanks.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `Capacitive Soil Moisture Sensor`, `MPU6050`, `HC-SR04`, `Push Button` (rain tips), `Relay + Buzzer`, 3 status LEDs, and `OLED` in Tinkered AI.
- Include an optional serial-command test mode or interactive `MPU6050` tilt adjustment so evaluators see exact angle drift (`0.0°` $\rightarrow$ `4.5°`) cleanly during video capture.

### 11. AI Demonstration
1. **Scenario A (False Alarm Test — Passing Truck on Dry Slope):** Keep soil moisture low (`25%`), press rain button zero times, briefly shake/jitter `MPU6050` acceleration $\rightarrow$ AI classifies **"Transient Vibration (Safe — No Landslide Risk)"**, siren stays silent!
2. **Scenario B (Typhoon Landslide Precursor):** Pump rain button pulses repeatedly, increase soil moisture to `85%`, and tilt `MPU6050` pitch by `+3.5°` while lowering `HC-SR04` creek distance $\rightarrow$ AI immediately escalates to **"Level 3: Imminent Slope/Flood Hazard"**, activating Tinkered AI siren relay, Red beacon, OLED warning, and Streamlit evacuation banner!

### 12. Estimated Development Difficulty
**Intermediate** — All core sensors are native to Tinkered AI; requires careful complementary filtering on `MPU6050` tilt angles to avoid noisy jumps.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`Adafruit_MPU6050`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `numpy`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Tinkered AI simulates surface tilt on a virtual board rather than deep soil shear mechanics (inclinometer casings buried several meters underground).
- **Real-World Deployment Challenges:** Real hillside deployments face lightning surges, solar canopy shading under trees, animal tampering, and cellular dead zones requiring LoRa repeaters to reach the barangay hall.

### 15. Real-World Deployment Potential
Exceptionally strong **Capstone Project** candidate with high LGU sponsorship potential: transitioning to deployment mainly involves adding solar/battery power, weatherproof PVC/stainless soil housing, and a LoRa (`SX1278`/`RFM95`) radio link to a barangay gateway.

---

## Project 6: *QuakeTriage AI* — Post-Earthquake Structural Tilt, Gas-Leak & Occupancy Safety Evaluator

**Application Area:** Disaster Preparedness and Risk Monitoring  
**UN SDG Alignment:** SDG 9 (Industry, Innovation, and Infrastructure), SDG 11 (Sustainable Cities and Communities)

### 1. Project Title
**QuakeTriage AI:** Post-Earthquake Building Structural Drift, Gas-Leak, and Occupancy Safety Triage Node

### 2. Project Overview
QuakeTriage AI is a smart building resilience node designed for Philippine schools, dormitories, hospitals, and municipal buildings along active fault lines. During and immediately after an earthquake or aftershock, it runs lightweight seismic tremor vs. ambient-knock classification, measures permanent residual structural tilt, checks for ruptured LPG/electrical smoke hazards, scans for remaining trapped/moving occupants, and automatically shuts off gas lines while streaming a Green/Yellow/Red triage map to responders.

### 3. Problem Being Addressed
The Philippines lies along the Pacific Ring of Fire with active fault systems nationwide (West Valley Fault, Philippine Fault Zone, Cotabato Trench, etc.). After strong quakes or swarms of aftershocks, facility managers face urgent uncertainty: Which classrooms or floors shifted structurally? Did a gas pipe crack? Is anyone still moving inside? Manual inspections take hours while secondary fires and collapses pose acute risks. *(Cite PHIVOLCS earthquake hazard briefings and DPWH/DepEd post-quake inspection protocols in the formal paper.)*

### 4. Proposed Solution
Each building zone hosts an ESP32 wall-mounted node combining an `MPU6050` IMU, `MQ-2` gas/smoke detector, and `HC-SR501` PIR motion sensor. An on-device signal classifier + Python AI triage engine distinguishes genuine seismic shaking from slammed doors or footfalls, compares post-event resting tilt against calibrated pre-quake baseline, fuses gas/smoke slopes and occupancy detection, and triggers emergency gas-valve shutoff + exit lighting.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (Arduino C++)
- **Native Virtual Sensors:**
  - `MPU6050` 6-Axis IMU (captures peak ground/floor acceleration $g$, shaking duration, and permanent post-quake structural tilt angle)
  - `MQ-2` Combustible Gas & Smoke Sensor (detects post-quake LPG leak or electrical fire)
  - `HC-SR501` PIR Motion Sensor (detects trapped/remaining occupant movement post-evacuation)
- **Actuators & Display:**
  - `SG90 Servo Motor` (automated gas-main shutoff valve simulation)
  - `1-Channel Relay` + LED (emergency exit lighting / power breaker cutoff)
  - `SSD1306 OLED Display` & `Active Buzzer`

### 6. AI Integration
- **AI Models:**
  1. **Dual-Architecture Vibration Classifier (On-Device TinyML Decision Tree exported from Python `scikit-learn` + Python Verification):** Evaluates short-window `MPU6050` features (3-axis RMS magnitude, peak-to-RMS crest factor, dominant zero-crossing frequency, duration) to classify *Ambient Building Noise / Door Slam* (short impulsive spike) vs. *Seismic Tremor / Aftershock* (sustained multi-axis oscillatory energy).
  2. **Post-Event Triage Fusion Model (`Random Forest Classifier` in Python):** Combines post-shake permanent tilt offset ($\Delta\theta_{\text{residual}}$), `MQ-2` rate-of-rise, and `PIR` occupancy flag to output **Green (Safe Re-entry)**, **Yellow (Structural Inspection Required)**, or **Red (Critical Tilt / Gas Hazard / Occupant Alert)**.
- **System Response:** If a seismic signature coincides with rising `MQ-2` gas or $> 1.5^\circ$ residual tilt, the ESP32 immediately closes the `SG90` gas shutoff valve, trips non-essential power relay, and flags exact floor occupancy status on the responder dashboard.

### 7. System Workflow
```text
[MPU6050 High-Rate Buffer + MQ-2 + HC-SR501 PIR]
        │
        ▼
[ESP32 Edge TinyML Feature Extractor] ──► Filters Door Slam vs. Seismic Event
        │ (MQTT Event Packet + Continuous Telemetry)
        ▼
[Python Post-Quake Triage AI] ──► Checks Residual Tilt Delta + Gas Slope + PIR
        │
        ├─► [Streamlit Building Responder Board] (Floor Triage: Green/Yellow/Red + Occupancy)
        └─► [MQTT / Local Safety Interlock] ──► [SG90 Gas Shutoff + Relay + Buzzer + OLED]
```

### 8. Main Features
- Edge-level discrimination between brief impacts (door slams/machinery) and sustained seismic waveforms.
- Automated pre- vs. post-quake tilt baseline comparison.
- Automatic gas-shutoff servo + breaker relay safety interlock during severe events.
- Responder triage dashboard highlighting **"Occupant Detected in Red Zone"** for priority rescue.

### 9. Target Users
- University/school DRRM teams, hospital safety engineers, condominium/mall building admins, and BFP/CDRRMO urban search-and-rescue teams.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `MPU6050`, `MQ-2`, `HC-SR501 PIR`, `SG90 Servo`, `Relay`, `Buzzer`, and `OLED` in Tinkered AI.
- Because rapid physical shaking of a virtual `MPU6050` in a browser can be hard to repeat identically, implement a clean button/serial-triggered **Waveform Replay Mode** alongside live interactive `MPU6050` tilt sliders (one button injects a recorded door-slam impulse into the MPU/buffer, another injects a seismic tremor + permanent tilt offset!).

### 11. AI Demonstration
1. **Scenario A (Door Slam / False Shake Test):** Trigger impulsive spike with $0^\circ$ permanent tilt $\rightarrow$ Edge TinyML classifies *"Non-Seismic Impact — Ignored"*, gas stays `ON`, triage remains **Green**.
2. **Scenario B (Moderate Quake + Gas Leak + Trapped Occupant):** Inject sustained oscillatory vibration, leave `MPU6050` tilted by $2.2^\circ$, raise `MQ-2` gas slider, and trigger `PIR` motion $\rightarrow$ AI switches building zone to **RED**, rotates `SG90` gas valve to `CLOSED`, cuts breaker relay, and alerts Streamlit responder panel that motion is detected inside!

### 12. Estimated Development Difficulty
**Intermediate–Advanced** — Requires building both the TinyML feature-extraction loop on ESP32 and the Python triage model.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`Adafruit_MPU6050`, `ESP32Servo`, `PubSubClient`, `ArduinoJson`, `micromlgen` or exported C decision-tree header).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** Consumer-grade `MPU6050` cannot match scientific seismographs, and virtual Tinkered AI simulation relies on user sliders or synthetic waveform injection to represent P-wave/S-wave shaking.
- **Real-World Deployment Challenges:** Structural tilt of $<0.5^\circ$ on reinforced concrete requires ultra-rigid wall mounting and temperature-drift compensation; wireless networks frequently fail during major earthquakes, requiring battery backup and local autonomous shutoff.

### 15. Real-World Deployment Potential
Strong **Capstone Project** for campus safety engineering: deploying battery-backed nodes inside school laboratories or multi-story academic buildings demonstrates tangible institutional value with minimal hardware cost.

---

## Project 7: *InitShield AI* — Personalized Heat-Exhaustion & Physiological Stress Predictor for Outdoor Workers & Seniors

**Application Area:** Healthcare and Safety  
**UN SDG Alignment:** SDG 3 (Good Health and Well-Being), SDG 8 (Decent Work and Economic Growth), SDG 13 (Climate Action)

### 1. Project Title
**InitShield AI:** Context-Aware Wearable Heat-Exhaustion and Cardiovascular Thermal-Strain Predictor

### 2. Project Overview
InitShield AI is a simulated wearable safety monitor built for Filipino outdoor workers (construction crews, farmers, traffic enforcers, delivery riders) and heat-vulnerable elderly residents. Rather than firing alarms just because heart rate rises during normal physical work, the AI compares cardiovascular response (`MAX30102`) against movement intensity (`MPU6050`) and surrounding Heat Index (`DHT22`/`DS18B20`) to detect **disproportionate cardiovascular thermal strain** before heat stroke or syncope occurs.

### 3. Problem Being Addressed
Extreme Philippine dry-season Heat Index warnings (frequently crossing $42^\circ\text{C}\text{–}47^\circ\text{C}$ danger thresholds) expose millions of outdoor laborers and senior citizens to heat exhaustion, dehydration, and fatal heat stroke. Static heart-rate watches fail because high heart rate during brisk labor is normal—what signals danger is rising heart rate + dropping activity/fatigue + elevated skin/microclimate heat. *(Cite PAGASA heat index bulletins and DOH/DOLE heat-stress health advisories in the formal paper.)*

### 4. Proposed Solution
An ESP32 wearable prototype node streams heart rate, $\text{SpO}_2$, ambient/skin temperature, humidity, and 3-axis physical activity/fall status via MQTT to a Python AI health engine. The AI estimates expected heart rate given physical exertion, scores abnormal **Cardiac Drift / Thermal Strain**, detects sudden falls, and vibrates/buzzes a wrist alert while notifying site supervisors or family caregivers on Streamlit.

### 5. IoT Components
- **Microcontroller:** `ESP32 DevKit V1` (or `XIAO ESP32-S3` in Tinkered AI)
- **Native Virtual Sensors:**
  - `MAX30102` Pulse Oximeter (Heart Rate BPM & Blood Oxygen $\text{SpO}_2\ \%$ via I²C)
  - `DHT22` (Ambient Heat Index temperature & relative humidity around the worker)
  - `DS18B20` (Simulated skin/collar microclimate temperature)
  - `MPU6050` 6-Axis IMU (Quantifies physical exertion intensity + detects sudden collapse/fall)
- **Actuators & Display:**
  - `Passive Piezo Buzzer` + `Haptic/LED Alert` (wearer hydration/rest cue)
  - `SSD1306 OLED Display` (displays BPM, $\text{SpO}_2$, Heat Index, and Risk Tier)

### 6. AI Integration
- **AI Models:**
  1. **Exertion-Adjusted Heart-Rate Residual Model (`Ridge` / `Random Forest Regressor`):** Predicts expected healthy HR from `MPU6050` motion magnitude + baseline resting HR. The residual $(\text{HR}_{\text{actual}} - \text{HR}_{\text{expected}})$ captures **thermal cardiovascular drift**.
  2. **Heat-Strain State Classifier (`Random Forest Classifier`):** Combines HR residual, $\text{SpO}_2$, Heat Index, skin-to-ambient gradient, and sudden-fall flag into 4 states: *Normal Active Work*, *Early Thermal Drift (Hydrate)*, *High Heat-Exhaustion Risk (Mandatory Shade Rest)*, and *Emergency Fall / Syncope*.
- **System Response:** Ignores elevated BPM (`125 bpm`) when `MPU6050` shows steady active movement in mild heat, yet immediately triggers rest alerts if BPM stays `125+ bpm` while movement slows down under high Heat Index!

### 7. System Workflow
```text
[MAX30102 (HR/SpO2) + DHT22 (Heat Index) + DS18B20 (Skin) + MPU6050 (Motion/Fall)]
        │ (I2C, 1-Wire, Digital @ 2s interval)
        ▼
[ESP32 Wearable Node] ──► Publishes MQTT Health Telemetry JSON
        │
        ▼
[Python Health AI Engine] ──► Computes Heat Index + Motion Intensity + HR Residual
        │
        ├─► [HR Residual & State Classifier] ──► Normal / Hydrate / Rest Now / Fall SOS
        ├─► [Streamlit Safety Monitor] (Crew cards, Cardiac Drift trend, SOS alerts)
        └─► [MQTT Alert Command] ──► [ESP32 OLED + Buzzer/LED Vibration Proxy]
```

### 8. Main Features
- Context-aware cardiovascular strain scoring (separates normal labor exertion from heat stress).
- Integrated sudden-collapse / fall-detection SOS alert via `MPU6050`.
- Real-time Heat Index calculation and mandatory rest-break countdown timer.
- Multi-worker / barangay-senior monitoring view in Streamlit.

### 9. Target Users
- Construction safety officers, agricultural plantation teams, traffic management units, and delivery fleets.
- Barangay Health Stations (BHS) monitoring elderly residents living alone during peak summer heatwaves.

### 10. Simulation Requirements
- Wire `ESP32 DevKit V1`, `MAX30102`, `DHT22`, `DS18B20`, `MPU6050`, `SSD1306 OLED`, `Buzzer`, and Alert LED in Tinkered AI.
- Because `MAX30102` simulated readings can be static or manual in virtual environments, provide interactive serial/potentiometer test overrides in firmware if needed so presenters can sweep HR (`75` $\rightarrow$ `138 BPM`) and $\text{SpO}_2$ smoothly during demo.

### 11. AI Demonstration
1. **Scenario A (Normal Heavy Work — No False Alarm):** Set `DHT22` mild ($29^\circ\text{C}$), shake/move `MPU6050` (high activity), set HR to `122 BPM`. AI computes near-zero HR residual $\rightarrow$ *"Normal Physical Exertion"*.
2. **Scenario B (Heat Exhaustion Onset):** Raise `DHT22` to $38^\circ\text{C}$ / $70\%$ RH, stop moving `MPU6050` (worker slowed/fatigued), keep HR high (`134 BPM`) and raise skin temp $\rightarrow$ AI detects huge cardiac thermal drift residual, switches state to **"High Heat-Exhaustion Risk — Stop Work & Hydrate"**, triggers OLED + buzzer!

### 12. Estimated Development Difficulty
**Intermediate–Advanced** — Integrating `MAX30102` + `MPU6050` on the same I²C bus plus realistic HR-vs-exertion synthetic training data requires careful calibration.

### 13. Software and Platform Requirements
- **Simulation:** Tinkered AI (`app.tinkered.ai`), Arduino C++ (`SparkFun_MAX3010x`, `Adafruit_MPU6050`, `DHT`, `DallasTemperature`, `PubSubClient`, `ArduinoJson`, `Adafruit_SSD1306`).
- **Python Backend:** Python 3.10+, `paho-mqtt`, `scikit-learn`, `pandas`, `streamlit`, `plotly`.

### 14. Potential Limitations
- **Simulation Constraints:** `MAX30102` PPG motion-artifact noise (caused by wrist movement in real life) is not fully replicated in browser simulation; synthetic physiological profiles must be carefully modeled without making medical diagnostic claims.
- **Real-World Deployment Challenges:** Sweat interferes with optical PPG readings, outdoor sun warms dark enclosures skewing ambient sensors, and continuous Wi-Fi drains small wearable LiPo batteries quickly (requiring BLE-to-phone or LoRa relay in production).

### 15. Real-World Deployment Potential
Viable **Capstone Project** as an occupational safety prototype if framed clearly as a *preventive wellness & rest-advisory tool* (not a certified medical device) using a compact ESP32-C3/S3 wearable PCB and BLE mobile relay.

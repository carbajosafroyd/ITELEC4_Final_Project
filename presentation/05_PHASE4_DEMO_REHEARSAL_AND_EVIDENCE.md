# Phase 4 — Demo Rehearsal & Evidence Capture (For Proposal & Video)

**Goal:** Run a polished, repeatable 4-scenario live demonstration combining Tinkered AI + Streamlit, and capture the exact evidence your teammates need for `docs/` (50%) and `presentation/` (20%/30%).

---


## Start both terminals fresh in 20 seconds:                                                                                           
                                                                                                                                      
  1. Terminal 1 (Start http_bridge.py + Streamlit):                                                                                   
    cd C:\Users\Admin\Documents\3rdYearProjects\ITELEC4_Final_Project\prototype                                                       
    .\run_demo.ps1                                                                                                                    
                                                                                                                                      
  2. Terminal 2 (Open a fresh HTTPS tunnel):                                                                                          
    ssh -R 80:127.0.0.1:8000 nokey@localhost.run                                                                                      
                                                                                                                                      
  3. In app.tinkered.ai: Copy the new https://xxxxxx.lhr.life URL printed by Terminal 2 into HTTP_ENDPOINT:                           
    const char* HTTP_ENDPOINT = "https://xxxxxx.lhr.life/telemetry";                                                                  
  Then click Start Simulation—those 502 errors will turn into live updates on Streamlit (Source: http-live). 




## Pre-Demo Checklist
- [ ] `.\run_demo.ps1` running (`worker.py` + `Streamlit` open at `http://localhost:8501`)
- [ ] `app.tinkered.ai` simulation running with `#define DEMO_STAGE 3`
- [ ] Screen layout ready: **Left half = Tinkered AI 3D Circuit**, **Right half = Streamlit Dashboard**

---

## 4-Scenario Live Demo Script (~3 Minutes Total)

### Scenario 1: Idle Kitchen (Baseline)
- **Setup:** `PIR = 0`, `DHT22` = `28°C / 60% RH`, `MQ-2` = low (`~300`), `Fault Button` = unpressed.
- **Expected Result:** OLED & Streamlit show **`IDLE`**, `SG90` = `0° (OPEN)`, `Relay` = `ON`.

### Scenario 2: Safe Active Cooking (Proving Zero False Alarms!)
- **Action:** Set `PIR = 1` (cook is at the stove), slide `DHT22` up to `41°C / 72% RH` (steam + pan heat), nudge `MQ-2` slightly upward (`~750`).
- **Expected Result:** AI classifies **`SAFE ACTIVE COOKING`**. Buzzer stays **silent**, `SG90` stays **OPEN**, `Relay` stays **ON**.
- **Pitch Line:** *"Notice a normal smoke detector would already be screaming here—causing people to unplug it. SiklabSafe AI sees PIR=1 and humid cooking steam, so it stays calm."*

### Scenario 3: Unattended Stove Overheat (Closed-Loop Shutoff!)
- **Action:** Switch `PIR = 0` (cook walked away), keep `DHT22` climbing (`45°C -> 52°C`, lower humidity) and raise `MQ-2` (`~1300`). Wait **12–15 seconds** (simulation timeout representing 3–5 minutes in real life).
- **Expected Result:**
  1. `secs_since_pir` climbs past threshold $\rightarrow$ AI classifies **`UNATTENDED OVERHEAT`**.
  2. Streamlit turns **RED**, publishes MQTT command `{"valve":"CLOSE","relay":"OFF","alert":2}`.
  3. In Tinkered AI: `SG90 Servo` swings to **`90° (CLOSED)`**, `Relay` cuts **`OFF`**, `Buzzer` alarms, and `OLED` flashes `SHUTOFF: UNATTENDED!`.

### Scenario 4: Silent LPG Leak or Electrical Arc Fault
- **Action:** Click **Reset System** in Streamlit (`SG90` returns to `0°`, `Relay` `ON`). Keep `DHT22` cool (`28°C`), then either:
  - Spike `MQ-2` high (`> 2200`) to simulate an **LPG Leak**, OR
  - Hold/press the **Arc-Fault `Push Button`** (`GPIO 26`) to inject high `curr_var` electrical instability.
- **Expected Result:** AI immediately classifies **`LPG LEAK / ARC FAULT`**, closing `SG90` and tripping `Relay` without waiting for a temperature rise!

---

## Evidence to Hand Off to Member 3 (`docs/` & `presentation/`)
1. Screenshot of `train_model.py` accuracy & confusion matrix + `prototype/python_ai/models/model_metrics.json`.
2. High-res screenshot of the full `app.tinkered.ai` 3D circuit wiring.
3. Split-screen screenshots/recordings of **Scenario 2 (Safe Cooking)** vs. **Scenario 3 (Unattended Shutoff)** and **Scenario 4 (Arc/LPG Shutoff)**.

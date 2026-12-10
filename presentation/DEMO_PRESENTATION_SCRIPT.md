# SiklabSafe AI — Full Live Prototype Demo Flow & Presenter Script

**Target Duration:** ~4 minutes *(fits cleanly inside your 5–10 minute ITElec4 Video Presentation)*  
**Screen Layout:** Split-Screen — **Left:** `app.tinkered.ai` (3D Circuit + OLED) | **Right:** `http://localhost:8501` (Streamlit Dashboard)

---

## Pre-Recording Setup Checklist (Do Before Hitting Record)

1. **Terminal 1:** Run `.\run_demo.ps1` inside `prototype\` (`http_bridge.py` + `Streamlit`).
2. **Terminal 2:** Run `ssh -R 80:127.0.0.1:8000 nokey@localhost.run`, copy the `https://xxxxxx.lhr.life` URL, and paste it into `HTTP_ENDPOINT` in `siklabsafe_esp32.ino`.
3. **Tinkered AI:** Click **Start Simulation** and confirm Streamlit's banner shows **`Source: http-live`**.
4. **Reset Sensors:** `PIR = 0`, `DHT22 = 25°C / 50% RH`, `MQ-2 = low (~372)`, `Push Button = unpressed`.

---

## Scene 1 — Hook & Split-Screen Architecture Tour (0:00 – 0:35)

- **On Screen:** Show the full split-screen (Tinkered AI 3D breadboard on the left, Streamlit dashboard on the right).
- **Script:**
  > *"Hi everyone, I'm [Your Name], and I'll be demonstrating the live working prototype of **SiklabSafe AI**—our IoT and Machine Learning kitchen safety system built for Philippine homes and student boarding houses.*
  >
  > *On the left is our virtual hardware in **Tinkered AI**, powered by an **ESP32 DevKit V1** with a `DHT22` temperature and humidity sensor, `HC-SR501 PIR` motion sensor, `MQ-2` gas and smoke sensor, `ACS712` current sensor with an arc-fault test button, plus an `SG90` servo modeling the LPG shutoff valve, a `Relay` for outlet power cutoff, an `OLED` display, and a `Buzzer`.*
  >
  > *On the right is our **Python AI and Streamlit dashboard**. Every two seconds, the ESP32 streams live sensor telemetry to our trained **Random Forest** model, which classifies the kitchen state and sends automated control commands right back to the circuit."*

---

## Scene 2 — Baseline: `IDLE / NORMAL` (0:35 – 1:00)

- **On Screen:** Point to the blue **`✅ IDLE / NORMAL`** banner on Streamlit, `Valve: OPEN`, `Relay: ON`, and the `OLED` on the left.
- **Script:**
  > *"Right now, the kitchen is idle: no motion is detected, temperature is at room baseline, gas levels are low, and current variance is near zero. Both the LPG valve servo and the outlet relay remain open and powered."*

---

## Scene 3 — *Safe Active Cooking* (Proving Zero False Alarms!) (1:00 – 1:50)

- **Action:**
  1. In Tinkered AI, click **`HC-SR501 PIR`** and trigger **Motion ON** (`pir = 1`).
  2. Click **`DHT22`** and slide Temperature to **`~40°C`** and Humidity to **`~75%`** (simulating cooking steam).
  3. Click **`MQ-2`** and nudge Gas slightly up (**`~600–900`**).
- **On Screen:** Wait 2–4 seconds for Streamlit to switch to green **`🍳 SAFE ACTIVE COOKING`**. Show that the Tinkered AI `Buzzer` stays silent and `SG90` stays at `0°`.
- **Script:**
  > *"Now let's test the #1 reason people unplug normal smoke detectors in Filipino kitchens: **alarm fatigue during normal frying**.*
  >
  > *I'll trigger the `PIR` sensor to show someone is standing at the stove, raise the `DHT22` to 40 degrees with 75% humidity from cooking steam, and nudge the `MQ-2` sensor slightly up.*
  >
  > *Look at Streamlit: our Random Forest model recognizes **Safe Active Cooking**. Because a person is present and the heat/humidity profile matches normal cooking, it suppresses false alarms—the buzzer stays silent and the gas valve stays open."*

---

## Scene 4 — *Unattended Stove Overheat* (Closed-Loop Shutoff!) (1:50 – 2:55)

- **Action:**
  1. Turn **`PIR` Motion OFF** (`pir = 0` — pretending the cook walked away).
  2. Slide **`DHT22`** Temperature up to **`~52°C`** and Humidity down to **`~40%`**, and raise **`MQ-2`** to **`~1400–1800`**.
  3. Wait **12–15 seconds** while pointing out **`Secs Since PIR`** climbing on Streamlit.
- **On Screen:** Streamlit turns red (**`🚨 CRITICAL HAZARD: UNATTENDED OVERHEAT`**). Within 2 seconds, Tinkered AI's **`SG90` Servo swings to `90°` (CLOSED)**, **`Relay` cuts `OFF`**, **`Buzzer` alarms**, and **`OLED` shows `AI: UNATTENDED`**.
- **Script:**
  > *"Now, what if the cook walks away and forgets the pan? I'll turn `PIR` off, let the temperature climb past 50 degrees with drier air, and raise `MQ-2` smoke levels.*
  >
  > *Watch the **Secs Since PIR** counter on Streamlit—in real deployment this represents 3 to 5 minutes, shortened to 12 seconds for our live demo. As soon as the model sees prolonged absence combined with rising temperature and gas slopes, it classifies **Unattended Overheat**.*
  >
  > *Automatically, Python sends a shutoff command back to the ESP32: on the left, the `SG90` servo swings 90 degrees to close the LPG valve, the relay cuts outlet power, the buzzer sounds, and the OLED updates."*

---

## Scene 5 — System Reset + *Electrical Arc Fault / LPG Leak* (2:55 – 3:45)

- **Action:**
  1. Lower `MQ-2` back down (`~370`) and `DHT22` back to `25–28°C`.
  2. Click **`🔄 Reset Latch / Re-Arm System`** in Streamlit's sidebar (show Servo returning to `0°` and Relay turning `ON`).
  3. **Press and hold the `GPIO 26` Push Button** in Tinkered AI for 2–3 seconds (injecting `ACS712` arc-fault variance). *(Alternatively, spike `MQ-2 > 2200` while cool for an LPG leak.)*
- **On Screen:** `Arc Variance` spikes on Streamlit $\rightarrow$ instant **`🚨 LPG LEAK / ARC FAULT`** shutoff!
- **Script:**
  > *"After clearing the kitchen, I'll click **Reset Latch** in Streamlit to re-arm the valve and relay.*
  >
  > *Finally, SiklabSafe AI also catches **electrical arc faults and silent LPG leaks** even when the stove is cool. By pressing our arc-fault test button on the `ACS712` circuit, current variance spikes—and the AI immediately trips the relay and closes the gas valve without waiting for a fire to start."*

---

## Scene 6 — AI Metrics & Capstone Readiness Wrap-Up (3:45 – 4:15)

- **Action:** Scroll down in Streamlit and expand **`📊 Trained AI Model Metrics`** showing the `100.00%` synthetic test accuracy and feature importance chart (`temp_slope`, `curr_rms`, `secs_since_pir`, `mq2_raw`, etc.).
- **Script:**
  > *"To wrap up, here are our Random Forest training metrics—trained on 2,400 physics-guided samples across all 8 temporal features, proving that our system relies on multi-variable machine learning rather than simple `if/else` thresholds.*
  >
  > *For real-world Capstone deployment, the virtual `SG90` servo maps directly to a certified 12V normally-closed LPG solenoid valve at an estimated unit cost of around ₱2,300. Thank you!"*

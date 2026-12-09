# Phase 2 — Full Circuit & Actuators (`MQ-2 + ACS712 + Button + Servo + Relay + Buzzer`)

**Goal:** Add the gas/smoke sensor, current sensor, arc-fault push button, and all three safety actuators, then run an automated hardware self-test.

---

## Step 1: Add Remaining Components in `app.tinkered.ai`
Keep your Phase 1 wiring intact and add:

| Component | Pin | Connect To | Notes |
| :--- | :--- | :--- | :--- |
| **`MQ-2` Gas/Smoke** | `VCC` / `GND` / `AOUT` | `5V` / `GND` / **`GPIO 34`** *(ADC1)* | If Tinkered flags >3.3V warning, use a `10kΩ` (top) + `20kΩ` (bottom to GND) divider into `GPIO 34`. |
| **`ACS712` Current** | `VCC` / `GND` / `OUT` | `5V` / `GND` / **`GPIO 35`** *(ADC1)* | Leave `IP+/IP-` wired through a simple `1kΩ` load or leave idle—the Push Button lets you inject clean arc-fault current variance! |
| **`Push Button`** *(Arc Fault)* | Leg 1 / Leg 2 | **`GPIO 26`** / `GND` | Uses internal `INPUT_PULLUP` (no external resistor needed). |
| **`SG90 Servo`** *(LPG Valve)* | `VCC` / `GND` / `SIG` | `5V` / `GND` / **`GPIO 18`** | `0°` = Valve OPEN, `90°` = Valve CLOSED. |
| **`1-Ch Relay`** *(Outlet Cutoff)* | `VCC` / `GND` / `IN` | `5V` / `GND` / **`GPIO 19`** | Optional: wire an LED + `220Ω` resistor on the relay's `NO`/`COM` side so you visually see power cut ON/OFF. |
| **`Active Buzzer`** | `+` / `-` | **`GPIO 32`** / `GND` | Chirps on Stage-1 warning; continuous alarm on Stage-2 shutoff (transistor driver). |

> **Copy-Paste Prompt Helper (if using Tinkered AI assistant to wire Stage 2):**  
> *"Add to the existing ESP32 circuit: MQ-2 AOUT to GPIO 34, ACS712 OUT to GPIO 35, a push button between GPIO 26 and GND, an SG90 servo signal to GPIO 18 (5V), a 1-channel relay IN to GPIO 19 (5V), and an active buzzer + to GPIO 23. Ensure all grounds are connected."*

---

## Step 2: Run Stage 2 Hardware Self-Test
1. In `siklabsafe_esp32.ino`, set:
   ```cpp
   #define DEMO_STAGE 2
   ```
2. Add library `ESP32Servo` in Tinkered AI if not already added.
3. Click **Start Simulation**.

---

## Step 3: Expected Result (Pass Criteria)
- `SG90 Servo` sweeps `0° -> 90° -> 0°` smoothly on startup.
- `Relay` clicks `OFF -> ON` and `Buzzer` gives two short test beeps.
- **Serial Monitor** prints live `MQ2`, `ACS_var`, and `BTN` state every 2 seconds.
- Pressing the `Push Button` (`GPIO 26`) immediately jumps `curr_var` in the Serial Monitor (simulating electrical arc instability!).

# Phase 1 — Tinkered AI Base Circuit (`ESP32 + DHT22 + PIR + OLED`)

**Goal:** Build and verify the minimal core circuit in `https://app.tinkered.ai/` so you gain confidence before adding analog sensors and actuators.

---

## Step 1: Create the Project in Tinkered AI
1. Log in to `https://app.tinkered.ai/` (Chrome or Edge).
2. Create a new project named **`SiklabSafe_AI`**.
3. You can **either** prompt Tinkered AI's circuit assistant using the prompt below **or** place the 4 parts manually on the virtual breadboard:

> **Copy-Paste Prompt for Tinkered AI (Stage 1):**  
> *"Create a 3D breadboard circuit with an ESP32 DevKit V1, a DHT22 temperature and humidity sensor on GPIO 4 (with a 10k pull-up resistor to 3.3V), an HC-SR501 PIR motion sensor on GPIO 27, and an SSD1306 128x64 I2C OLED display on GPIO 21 (SDA) and GPIO 22 (SCL) powered by 3.3V. Share a common ground."*

---

## Step 2: Double-Check Stage 1 Wiring
| Part | Pin | Connect To |
| :--- | :--- | :--- |
| `DHT22` | `VCC` / `GND` / `DATA` | `3.3V` / `GND` / `GPIO 4` *(+ `10kΩ` pull-up from `GPIO 4` to `3.3V`)* |
| `HC-SR501 PIR` | `VCC` / `GND` / `OUT` | `5V` (`VIN`) / `GND` / `GPIO 27` |
| `SSD1306 OLED` | `VCC` / `GND` / `SDA` / `SCL` | `3.3V` / `GND` / `GPIO 21` / `GPIO 22` |

---

## Step 3: Flash Stage 1 Firmware
1. Open [siklabsafe_esp32.ino](../prototype/esp32_firmware/siklabsafe_esp32.ino).
2. Change line 12 to:
   ```cpp
   #define DEMO_STAGE 1
   ```
3. Paste the code into Tinkered AI's firmware editor, ensure these libraries are included/installed in Tinkered AI:
   - `DHT sensor library` + `Adafruit Unified Sensor`
   - `Adafruit SSD1306` + `Adafruit GFX Library`
4. Click **Start Simulation**.

---

## Step 4: Expected Result (Pass Criteria)
- **Serial Monitor:** Prints `[STAGE 1] Temp: 28.0 C | Hum: 60.0 % | PIR: 0` every 2 seconds.
- **OLED Screen:** Displays `SiklabSafe STAGE 1`, live Temp, Humidity, and `COOK: YES/NO`.
- **Interactive Test:** Toggle `HC-SR501 PIR` ON/OFF and slide `DHT22` temperature up/down—both Serial Monitor and OLED update immediately.

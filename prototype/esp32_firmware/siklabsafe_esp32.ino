/*
 * SiklabSafe AI — ESP32 Firmware for Tinkered AI (app.tinkered.ai)
 * Project: #11 SiklabSafe AI (ITElec4 Platform Technologies)
 *
 * Required Arduino Libraries (install in Tinkered AI / Arduino IDE):
 *   - DHT sensor library (by Adafruit) + Adafruit Unified Sensor
 *   - Adafruit SSD1306 + Adafruit GFX Library
 *   - ESP32Servo
 *   - PubSubClient (for DEMO_STAGE 3)
 *   - ArduinoJson  (for DEMO_STAGE 3)
 *
 * Set DEMO_STAGE to match your current phase:
 *   1 = Phase 1: Base Circuit Test (DHT22 + PIR + OLED)
 *   2 = Phase 2: Full Hardware & Actuator Self-Test (MQ-2 + ACS712 + Button + Servo + Relay + Buzzer)
 *   3 = Phase 3: Full MQTT + Serial JSON Fallback Mode (Default)
 */
#define DEMO_STAGE 3

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <DHT.h>

#if DEMO_STAGE >= 2
  #include <ESP32Servo.h>
#endif

#if DEMO_STAGE == 3
  #include <WiFi.h>
  #include <HTTPClient.h>
  #include <WiFiClientSecure.h>
  #include <PubSubClient.h>
  #include <ArduinoJson.h>
#endif

// ---------------- PIN DEFINITIONS (ADC1 ONLY for Analog!) ----------------
#define PIN_DHT        4      // Digital (10k pull-up to 3.3V)
#define PIN_PIR        27     // HC-SR501 PIR OUT
#define PIN_MQ2        34     // ADC1: MQ-2 AOUT
#define PIN_ACS712     35     // ADC1: ACS712 OUT
#define PIN_FAULT_BTN  26     // Push Button to GND (INPUT_PULLUP) for Arc-Fault test
#define PIN_SERVO      18     // SG90 Servo (0 = Gas OPEN, 90 = Gas CLOSED)
#define PIN_RELAY      19     // 1-Ch Relay IN (Outlet Power)
#define PIN_BUZZER     32     // Active Buzzer transistor driver +

// Relay polarity (flip if your virtual relay module is active-LOW)
#define RELAY_ON       HIGH
#define RELAY_OFF      LOW

// ---------------- SENSOR & DISPLAY SETUP ----------------
#define DHTTYPE        DHT22
#define SCREEN_WIDTH   128
#define SCREEN_HEIGHT  64
#define OLED_ADDR      0x3C

DHT dht(PIN_DHT, DHTTYPE);
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

#if DEMO_STAGE >= 2
  Servo gasValveServo;
#endif

// ---------------- WIFI, HTTP BRIDGE & MQTT CONFIG (STAGE 3) ----------------
#if DEMO_STAGE == 3
  #define USE_HTTP_BRIDGE 1   // 1 = Live HTTP POST to Python AI Bridge; 0 = MQTT only
  const char* WIFI_SSID       = "Tinkered-GUEST"; // Tinkered AI virtual Wi-Fi network
  const char* WIFI_PASS       = "";
  const char* HTTP_ENDPOINT   = "https://219a9a15cfe5e8.app.lhr.life/telemetry"; // Or http://localhost:8000/telemetry
  const char* MQTT_BROKER     = "broker.hivemq.com";
  const int   MQTT_PORT       = 1883;
  const char* TOPIC_TELEMETRY = "itelec4/siklabsafe/team1/telemetry";
  const char* TOPIC_CMD       = "itelec4/siklabsafe/team1/cmd";

  WiFiClient espClient;
  PubSubClient mqtt(espClient);
#endif

// ---------------- RUNTIME STATE ----------------
unsigned long lastPublishMs = 0;
const unsigned long PUBLISH_INTERVAL_MS = 2000;

bool valveClosed = false;
bool relayOff    = false;
int  alertLevel  = 0;     // 0 = Normal, 1 = Warning, 2 = Critical Shutoff
String statusLabel = "BOOTING";

// ---------------- HELPER: OLED RENDER ----------------
void updateOLED(float tempC, float hum, int pir, int mq2Raw, float currVar) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);

  display.setCursor(0, 0);
  display.print("SiklabSafe STG");
  display.println(DEMO_STAGE);

  display.setCursor(0, 12);
  display.print("T:");
  display.print(tempC, 1);
  display.print("C  H:");
  display.print(hum, 0);
  display.println("%");

  display.setCursor(0, 24);
  display.print("PIR:");
  display.print(pir ? "COOK" : "EMPTY");
  display.print(" MQ2:");
  display.println(mq2Raw);

  display.setCursor(0, 36);
  display.print("ArcVar:");
  display.print(currVar, 2);
  display.print(" V:");
  display.println(valveClosed ? "SHUT" : "OPEN");

  display.setCursor(0, 50);
  display.print("AI: ");
  display.println(statusLabel);

  display.display();
}

// ---------------- HELPER: ACTUATORS ----------------
void applyActuators(bool closeValve, bool cutRelay, int level) {
#if DEMO_STAGE >= 2
  valveClosed = closeValve;
  relayOff    = cutRelay;
  alertLevel  = level;

  gasValveServo.write(valveClosed ? 90 : 0);
  digitalWrite(PIN_RELAY, relayOff ? RELAY_OFF : RELAY_ON);

  if (alertLevel == 0) {
    digitalWrite(PIN_BUZZER, LOW);
  } else if (alertLevel == 1) {
    digitalWrite(PIN_BUZZER, HIGH);
    delay(120);
    digitalWrite(PIN_BUZZER, LOW);
  } else {
    digitalWrite(PIN_BUZZER, HIGH);
  }
#endif
}

// ---------------- HELPER: ACS712 BURST SAMPLING ----------------
void readCurrentMetrics(float &currRms, float &currVar, bool faultBtnPressed) {
  const int N = 20;
  float samples[N];
  float sum = 0.0;

  for (int i = 0; i < N; i++) {
    int raw = analogRead(PIN_ACS712);
    // Convert 12-bit ADC (0..4095) centered near mid-rail (~2048) to proxy Amps
    float amps = fabs((raw - 2048) * (3.3 / 4095.0)) * 5.0;
    if (faultBtnPressed) {
      // Inject realistic alternating arc-fault spike pattern for repeatable demo
      amps += (i % 2 == 0) ? 2.4 : -0.8;
      if (amps < 0) amps = 0.1;
    }
    samples[i] = amps;
    sum += amps;
    delay(2);
  }

  float mean = sum / N;
  float varSum = 0.0;
  for (int i = 0; i < N; i++) {
    float diff = samples[i] - mean;
    varSum += diff * diff;
  }
  currRms = mean;
  currVar = varSum / N;
}

#if DEMO_STAGE == 3
// ---------------- COMMAND JSON HANDLER ----------------
void handleCommandJson(const char* payload, unsigned int length) {
  JsonDocument doc;
  DeserializationError err = deserializeJson(doc, payload, length);
  if (err) return;

  if (doc["reset"].is<bool>() && doc["reset"].as<bool>()) {
    statusLabel = "RESET OK";
    applyActuators(false, false, 0);
    return;
  }

  bool closeV = strcmp(doc["valve"] | "OPEN", "CLOSE") == 0;
  bool cutR   = strcmp(doc["relay"] | "ON", "OFF") == 0;
  int  lvl    = doc["alert"] | 0;
  statusLabel = String((const char*)(doc["label"] | "ACTIVE"));

  applyActuators(closeV, cutR, lvl);
}

void mqttCallback(char* topic, byte* payload, unsigned int length) {
  handleCommandJson((const char*)payload, length);
}

bool postTelemetryHttp(const char* jsonBuf) {
  if (WiFi.status() != WL_CONNECTED) return false;
  HTTPClient http;
  String url = String(HTTP_ENDPOINT);
  bool began = false;

  if (url.startsWith("https://")) {
    WiFiClientSecure *secClient = new WiFiClientSecure();
    secClient->setInsecure();
    began = http.begin(*secClient, url);
    if (began) {
      http.addHeader("Content-Type", "application/json");
      int code = http.POST((uint8_t*)jsonBuf, strlen(jsonBuf));
      if (code == 200) {
        String resp = http.getString();
        handleCommandJson(resp.c_str(), resp.length());
        http.end();
        delete secClient;
        return true;
      }
      Serial.printf("[HTTP] POST failed, code: %d\n", code);
      http.end();
    }
    delete secClient;
    return false;
  } else {
    began = http.begin(url);
    if (began) {
      http.addHeader("Content-Type", "application/json");
      int code = http.POST((uint8_t*)jsonBuf, strlen(jsonBuf));
      if (code == 200) {
        String resp = http.getString();
        handleCommandJson(resp.c_str(), resp.length());
        http.end();
        return true;
      }
      Serial.printf("[HTTP] POST failed, code: %d\n", code);
      http.end();
    }
    return false;
  }
}

void ensureConnections() {
  if (WiFi.status() != WL_CONNECTED) {
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    unsigned long start = millis();
    while (WiFi.status() != WL_CONNECTED && millis() - start < 4000) {
      delay(250);
    }
  }
  if (WiFi.status() == WL_CONNECTED && !mqtt.connected()) {
    String clientId = "SiklabSafe-ESP32-" + String(random(1000, 9999));
    if (mqtt.connect(clientId.c_str())) {
      mqtt.subscribe(TOPIC_CMD);
      Serial.println("MQTT connected!");
    }
  }
}
#endif

// ---------------- SETUP ----------------
void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  dht.begin();

  pinMode(PIN_PIR, INPUT);
  pinMode(PIN_FAULT_BTN, INPUT_PULLUP);

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println("OLED init failed (check 0x3C address)");
  } else {
    display.clearDisplay();
    display.setTextSize(1);
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 20);
    display.println("SiklabSafe AI Ready");
    display.display();
  }

#if DEMO_STAGE >= 2
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  gasValveServo.attach(PIN_SERVO);
  applyActuators(false, false, 0);
#endif

#if DEMO_STAGE == 2
  // Stage 2 Startup Hardware Self-Test
  Serial.println("[STAGE 2] Running actuator self-test...");
  statusLabel = "SELF-TEST";
  gasValveServo.write(90);
  digitalWrite(PIN_RELAY, RELAY_OFF);
  digitalWrite(PIN_BUZZER, HIGH); delay(150); digitalWrite(PIN_BUZZER, LOW);
  delay(600);
  gasValveServo.write(0);
  digitalWrite(PIN_RELAY, RELAY_ON);
  Serial.println("[STAGE 2] Self-test complete.");
#endif

#if DEMO_STAGE == 3
  statusLabel = "MONITORING";
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);
  mqtt.setCallback(mqttCallback);
  ensureConnections();
#endif
}

// ---------------- MAIN LOOP ----------------
void loop() {
#if DEMO_STAGE == 3
  if (WiFi.status() == WL_CONNECTED && mqtt.connected()) {
    mqtt.loop();
  }
#endif

  if (millis() - lastPublishMs < PUBLISH_INTERVAL_MS) {
    return;
  }
  lastPublishMs = millis();

  float tempC = dht.readTemperature();
  float hum   = dht.readHumidity();
  if (isnan(tempC)) tempC = 28.0;
  if (isnan(hum))   hum   = 60.0;

  int pir = digitalRead(PIN_PIR);

#if DEMO_STAGE == 1
  statusLabel = pir ? "COOKING" : "EMPTY";
  Serial.printf("[STAGE 1] Temp: %.1f C | Hum: %.1f %% | PIR: %d\n", tempC, hum, pir);
  updateOLED(tempC, hum, pir, 0, 0.0);
#else
  int mq2Raw = analogRead(PIN_MQ2);
  bool faultBtn = (digitalRead(PIN_FAULT_BTN) == LOW);
  float currRms = 0.0, currVar = 0.0;
  readCurrentMetrics(currRms, currVar, faultBtn);

  #if DEMO_STAGE == 2
    statusLabel = faultBtn ? "ARC TEST" : "HW OK";
    Serial.printf("[STAGE 2] T:%.1f H:%.1f PIR:%d MQ2:%d RMS:%.2f VAR:%.2f BTN:%d\n",
                  tempC, hum, pir, mq2Raw, currRms, currVar, faultBtn ? 1 : 0);
    if (faultBtn) {
      applyActuators(true, true, 2);
    } else {
      applyActuators(false, false, 0);
    }
    updateOLED(tempC, hum, pir, mq2Raw, currVar);
  #elif DEMO_STAGE == 3
    JsonDocument doc;
    doc["pir"]      = pir;
    doc["temp_c"]   = round(tempC * 10.0) / 10.0;
    doc["humidity"] = round(hum * 10.0) / 10.0;
    doc["mq2_raw"]  = mq2Raw;
    doc["curr_rms"] = round(currRms * 100.0) / 100.0;
    doc["curr_var"] = round(currVar * 100.0) / 100.0;
    doc["fault_btn"]= faultBtn ? 1 : 0;

    char jsonBuf[256];
    serializeJson(doc, jsonBuf);

    // Always print SERIAL_JSON for Fallback A (Serial Paste / Tail)
    Serial.print("SERIAL_JSON:");
    Serial.println(jsonBuf);

    // Primary Connections: HTTP Bridge + Studio MQTT Monitor
    ensureConnections();
    bool httpOk = false;
    #if USE_HTTP_BRIDGE == 1
      httpOk = postTelemetryHttp(jsonBuf);
    #endif
    if (mqtt.connected()) {
      mqtt.publish(TOPIC_TELEMETRY, jsonBuf);
    } else if (!httpOk) {
      // Autonomous local emergency safety net if completely offline
      if (mq2Raw > 2800 || currVar > 0.40) {
        statusLabel = "LOCAL SHUT";
        applyActuators(true, true, 2);
      }
    }

    updateOLED(tempC, hum, pir, mq2Raw, currVar);
  #endif
#endif
}

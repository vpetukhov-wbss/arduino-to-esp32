#include <WiFi.h>
#include <PubSubClient.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#if __has_include("secrets.h")
#include "secrets.h"
#else
#include "secrets.example.h"
#endif
WiFiClient tcp;
PubSubClient mqtt(tcp);
OneWire wire(4);
DallasTemperature sensor(&wire);
const char *state = "lab/rack1/status";
const char *topic = "lab/rack1/temp";
uint32_t lastTry, lastRead, lastWiFi;
char name[24];

void setup() {
  Serial.begin(115200);
  sensor.begin();
  snprintf(name, sizeof name, "rack-%012llX",
           (unsigned long long)ESP.getEfuseMac());
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_NAME, WIFI_KEY);
  mqtt.setServer(BROKER, 1883);
  mqtt.setSocketTimeout(3);
  mqtt.setKeepAlive(15);
}

void loop() {
  delay(5);
  uint32_t now = millis();
  if (WiFi.status() != WL_CONNECTED) {
    if (now - lastWiFi >= 15000) {
      lastWiFi = now;
      WiFi.reconnect();
    }
    return;
  }
  if (!mqtt.connected()) {
    if (now - lastTry < 5000) return;
    lastTry = now;
    if (!mqtt.connect(name, USER_NAME, USER_KEY,
                      state, 1, true, "offline")) {
      Serial.printf("MQTT rc=%d\n", mqtt.state());
      return;
    }
    mqtt.publish(state, "online", true);
    Serial.println("MQTT online");
  }
  mqtt.loop();
  if (now - lastRead < 5000) return;
  lastRead = now;
  sensor.requestTemperatures();
  float c = sensor.getTempCByIndex(0);
  char out[72];
  if (c >= -55 && c <= 125) {
    snprintf(out, sizeof out, "{\"ok\":true,\"tempC\":%.2f}", c);
  } else {
    strcpy(out, "{\"ok\":false}");
  }
  if (mqtt.publish(topic, out, false)) Serial.println(out);
  else Serial.println("Publish failed");
}

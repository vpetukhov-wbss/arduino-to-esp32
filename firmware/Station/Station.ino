#include <WiFi.h>
#include <WebServer.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#if __has_include("secrets.h")
#include "secrets.h"
#else
#include "secrets.example.h"
#endif

struct Sample {
  uint32_t seq, tick;
  float c;
  bool ok;
};
QueueHandle_t latest;
WebServer web(80);

void sampleTask(void *) {
  OneWire wire(4);
  DallasTemperature sensor(&wire);
  sensor.begin();
  uint32_t seq = 0;
  TickType_t wake = xTaskGetTickCount();
  for (;;) {
    sensor.requestTemperatures();
    float c = sensor.getTempCByIndex(0);
    Sample s{++seq, millis(), c, c >= -55 && c <= 125};
    xQueueOverwrite(latest, &s);
    vTaskDelayUntil(&wake, pdMS_TO_TICKS(2000));
  }
}

void reading() {
  Sample s;
  web.sendHeader("Cache-Control", "no-store");
  if (!xQueuePeek(latest, &s, 0) || !s.ok ||
      millis() - s.tick > 6000) {
    web.send(503, "application/json", "{\"ok\":false}");
    return;
  }
  char out[128];
  snprintf(out, sizeof out,
           "{\"ok\":true,\"seq\":%lu,\"tempC\":%.2f,\"ageMs\":%lu}",
           (unsigned long)s.seq, s.c,
           (unsigned long)(millis() - s.tick));
  web.send(200, "application/json", out);
}

void setup() {
  Serial.begin(115200);
  latest = xQueueCreate(1, sizeof(Sample));
  if (!latest || xTaskCreate(sampleTask, "probe", 4096,
                             nullptr, 1, nullptr) != pdPASS) {
    Serial.println("Task allocation failed");
    for (;;) delay(1000);
  }
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_NAME, WIFI_KEY);
  web.on("/reading", HTTP_GET, reading);
  web.on("/", HTTP_GET, []() {
    web.send(200, "text/html",
      "<meta http-equiv=refresh content=3;url=/reading>"
      "<a href='/reading'>Temperature JSON</a>");
  });
}

void loop() {
  static bool online = false;
  static uint32_t retry;
  if (WiFi.status() == WL_CONNECTED) {
    if (!online) {
      web.begin();
      Serial.print("IP ");
      Serial.println(WiFi.localIP());
      online = true;
    }
    web.handleClient();
  } else {
    if (online) web.stop();
    online = false;
    if (millis() - retry >= 15000) {
      retry = millis();
      Serial.println("WiFi retry");
      WiFi.reconnect();
    }
  }
  delay(3);
}

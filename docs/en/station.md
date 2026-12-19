# 06 · A network sensor with an HTTP API

[Contents](README.md) · [Български](../bg/station.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## A sensor with a local HTTP endpoint

**Unplug USB, remove the OLED and keep the probe circuit from 05. Read JSON from a phone or computer on the same network.**

![A sensor with a local HTTP endpoint](../../assets/maps/station-en.svg)

### Create a local configuration

1. Inside firmware/Station copy secrets.example.h to secrets.h in the same folder. Set WIFI_NAME and WIFI_KEY for a separate 2.4 GHz lab network. Keep the quotation marks. Leave the example file unchanged.

```text
cp firmware/Station/secrets.example.h firmware/Station/secrets.h
```

2. Upload Station. Wait for the IP line in Serial Monitor and note the address, for example 192.168.1.42. Substitute the actual address in the command or open that URL in a browser.

```text
curl -i http://192.168.1.42/reading
{"ok":true,"seq":12,"tempC":23.50,"ageMs":410}
```

> [!IMPORTANT]
> This HTTP service has no encryption or login. Use an isolated local network without port forwarding. Keep secrets.h, firmware binaries containing passwords and configuration screenshots out of public repositories.

## How FreeRTOS separates sampling

### Two tasks and a one-slot queue

The sampleTask task owns the 1-Wire bus. A sensor conversion can occupy it for hundreds of milliseconds. Meanwhile loop() continues to serve HTTP. The address of the local s object is passed to xQueueOverwrite, which copies the structure into the queue. The next sample replaces the previous one.

The reader calls xQueuePeek with zero wait. Two consecutive clients can read the same sample. Using xQueueReceive would remove the item. The queue length is exactly one as required by xQueueOverwrite.

### Interpret the response

| Field | Meaning |
| --- | --- |
| ok | true for a recent, valid reading |
| seq | Measurement attempt number since boot |
| tempC | Probe temperature in °C |
| ageMs | Elapsed ms since conversion completed |

### Trigger a data fault

Disconnect power, remove DATA and restart. Recheck the IP in the monitor. The endpoint should return HTTP 503 and {"ok":false}. Restore the probe with USB unplugged. After restarting wait for the first valid reading and check for 200.

> [!IMPORTANT]
> For WiFi retry check the credentials and frequency band. If the device has an IP but is unreachable, check client isolation on your router. A reset restarts seq.

[ESP-IDF · FreeRTOS](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/freertos_idf.html) · [ESP32 · Arduino IDE](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)

[firmware/Station/Station.ino](../../firmware/Station/Station.ino)

```cpp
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
```

[← An OLED thermometer](panel.md)   ·   [→ A dashboard and history with .NET 10](dashboard.md)

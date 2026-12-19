# 06 · Мрежов датчик с HTTP API

[Съдържание](README.md) · [English](../en/station.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Датчик с локален HTTP адрес

**Изключи USB, махни OLED и запази схемата на сондата от 05. Ще четеш JSON от телефон или компютър в същата мрежа.**

![Датчик с локален HTTP адрес](../../assets/maps/station-bg.svg)

### Направи локална конфигурация

1. Във firmware/Station копирай secrets.example.h като secrets.h в същата папка. Попълни WIFI_NAME и WIFI_KEY с име и парола на отделна тестова мрежа на 2,4 GHz. Запази кавичките. Остави файла пример непроменен.

```text
cp firmware/Station/secrets.example.h firmware/Station/secrets.h
```

2. Качи Station. Изчакай ред IP в Serial Monitor и запиши адреса, например 192.168.1.42. Използвай действителния адрес в командата или отвори същия URL в браузър.

```text
curl -i http://192.168.1.42/reading
{"ok":true,"seq":12,"tempC":23.50,"ageMs":410}
```

> [!IMPORTANT]
> HTTP тук е без криптиране и вход. Използвай изолирана локална мрежа без пренасочване на портове. Не качвай secrets.h, компилиран фърмуер с пароли или снимки на конфигурацията.

## Как FreeRTOS отделя измерването

### Две задачи и пощенска кутия с едно място

Задачата sampleTask притежава 1-Wire шината. Заявката към датчика може да я задържи стотици милисекунди. През това време loop() продължава да обслужва HTTP. Адресът на локалния обект s се подава към xQueueOverwrite, което копира структурата в опашката. Следващата проба заменя предишната.

Четецът използва xQueuePeek с нулево чакане. Така и два поредни клиента могат да прочетат една и съща проба. Вариант с xQueueReceive би извадил елемента. Опашката има дължина точно 1, както изисква xQueueOverwrite.

### Какво означават полетата

| Поле | Смисъл |
| --- | --- |
| ok | true при валидна скорошна проба |
| seq | Номер на опита за измерване от последния старт |
| tempC | Температура на сондата в °C |
| ageMs | Изминали ms от края на измерването |

### Предизвикай липса на данни

Изключи захранването, откачи DATA и стартирай отново. Провери адреса от монитора. Заявката трябва да върне HTTP 503 и {"ok":false}. Възстанови сондата при изключен USB. След ново стартиране изчакай първата валидна проба и провери за 200.

> [!IMPORTANT]
> При WiFi retry провери данните и честотната лента. При IP без достъпен адрес провери дали рутерът забранява връзки между Wi-Fi клиентите. При рестарт seq започва отначало.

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

[← Термометър с OLED екран](panel.md)   ·   [→ Табло и история с .NET 10](dashboard.md)

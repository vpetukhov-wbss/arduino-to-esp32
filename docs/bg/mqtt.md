# 08 · Телеметрия с MQTT

[Съдържание](README.md) · [English](../en/mqtt.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Изпращай данни с MQTT

**В този проект ESP32-S3 публикува съобщение през пет секунди. Получателите се абонират за тема през локален брокер. Сондата остава на GPIO4 с резистор към 3V3.**

![Изпращай данни с MQTT](../../assets/maps/mqtt-bg.svg)

### Брокер за отделна тестова мрежа

1. На компютъра инсталирай Mosquitto 2.x. В macOS с Homebrew изпълни brew install mosquitto. В Windows използвай официалния инсталатор и добави папката на Mosquitto към PATH. Провери дали друг процес вече използва порт 1883.

2. От основната папка отвори host/mqtt. Копирай примерния конфигурационен файл. В новия файл замени 192.168.1.20 с IPv4 адреса на компютъра в лабораторната мрежа. За тест само на компютъра използвай 127.0.0.1.

```text
cd host/mqtt
cp mosquitto.example.conf mosquitto.local.conf
mosquitto_passwd -c passwd probe
mosquitto_passwd passwd observer
mosquitto -c mosquitto.local.conf -v
```

> [!IMPORTANT]
> Задай различни тестови пароли. Използвай -c при mosquitto_passwd само за нов файл, защото изтрива съществуващите записи. Остави терминала отворен.

[Mosquitto](https://mosquitto.org/download/) · [mosquitto_passwd](https://mosquitto.org/man/mosquitto_passwd-1.html) · [mosquitto.conf](https://mosquitto.org/man/mosquitto-conf-5.html)

## Тест с два клиента

### Терминал 2 · наблюдател

Отвори още един терминал в основната папка. Следващите команди са за macOS или Linux. В PowerShell създай средата с py -3 -m venv .venv и използвай .venv\Scripts\python.exe вместо python, без source.

```text
cd host/mqtt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python watch.py 192.168.1.20
```

Въведи паролата за observer и изчакай Listening. Замени адреса навсякъде с адреса от listener. Файлът acl дава на observer само четене и на probe само запис в двете теми.

### Терминал 3 · пробно съобщение

```text
cd host/mqtt
.venv/bin/python watch.py 192.168.1.20 --sample
```

За Windows използвай .venv\Scripts\python.exe. Въведи паролата за probe. Абонатът трябва да получи следния ред.

```text
lab/rack1/temp {"ok":true,"tempC":22.50}
```

### Как да локализираш проблема

Connection refused обикновено означава грешен адрес, порт или спрян брокер. При Not authorized провери потребителя, паролата и правата. Ако си тествал на 127.0.0.1, спри брокера с Ctrl+C и смени listener с частния адрес, преди да включиш платката.

> [!IMPORTANT]
> Порт 1883 в този пример пренася пароли и данни без криптиране. Разреши достъп само на лабораторните устройства. Не го публикувай към интернет. За друга мрежа първо добави TLS с проверка на сертификата.

[host/mqtt/acl](../../host/mqtt/acl)

[host/mqtt/mosquitto.example.conf](../../host/mqtt/mosquitto.example.conf)

[host/mqtt/watch.py](../../host/mqtt/watch.py)

```python
"""Private lab only. Pass broker IPv4 and optionally --sample."""
import getpass
import sys
import paho.mqtt.client as mqtt


def connect(client, userdata, flags, reason, properties):
    if reason.is_failure:
        raise SystemExit(f"Connection refused: {reason}")
    if sample:
        client.publish("lab/rack1/temp", '{"ok":true,"tempC":22.50}',
                       qos=1, retain=False)
    else:
        client.subscribe("lab/rack1/#")
        print("Listening on lab/rack1/#", flush=True)


def display(client, userdata, msg):
    print(msg.topic, msg.payload.decode("utf-8", "replace"), flush=True)


def sent(client, userdata, mid, reason, properties):
    print("Sample acknowledged", flush=True)
    client.disconnect()


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("python watch.py BROKER_IP [--sample]")
    sample = sys.argv[2:] == ["--sample"]
    user = "probe" if sample else "observer"
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(user, getpass.getpass(user + " password: "))
    client.on_connect = connect
    client.on_message = display
    if sample:
        client.on_publish = sent
    client.connect(sys.argv[1], 1883, 30)
    try:
        client.loop_forever()
    except KeyboardInterrupt:
        client.disconnect()
```

## Премини от проба към издател

### Фърмуер и локални параметри

Спри таблото от 07. Копирай secrets.example.h в secrets.h този път в папката Publisher и попълни петте настройки. За BROKER използвай адреса на компютъра, без http:// и без номер на порт.

```text
cd firmware/Publisher
cp secrets.example.h secrets.h
```

| Константа | Локална стойност |
| --- | --- |
| WIFI_NAME | Име на Wi-Fi мрежата на 2,4 GHz |
| WIFI_KEY | Парола на тестовата Wi-Fi мрежа |
| BROKER | Частен IPv4 адрес на брокера |
| USER_NAME | probe |
| USER_KEY | Парола за probe от mosquitto_passwd |

Качи Publisher, отвори Serial Monitor и остави абоната от терминал 2 да работи. IP адресът на компютъра трябва да съвпада с адреса в listener. Виждаш online и след това температури.

```text
lab/rack1/status online
lab/rack1/temp {"ok":true,"tempC":23.75}
```

### Три проверки за надеждност

1. Стартирай отново абоната. Брокерът пази последния статус заради retain. Следващата температура пристига при ново публикуване.

2. Изключи USB без нормално прекъсване. Брокерът публикува завещанието offline, когато установи загубата на връзка. Изчакай поне 30 s.

3. Стартирай с изключен DATA. Очаквай online и {"ok":false}. Така отличаваш работеща мрежа от повреда на сензора. Възстанови сондата при изключено захранване.

> [!IMPORTANT]
> Температурите са QoS 0. Пропуснатите измервания не се възстановяват автоматично. При втори датчик промени rack1 и допълни acl с отделни права.

[PubSubClient](https://pubsubclient.knolleary.net/api) · [mosquitto_sub](https://mosquitto.org/man/mosquitto_sub-1.html)

[firmware/Publisher/Publisher.ino](../../firmware/Publisher/Publisher.ino)

```cpp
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
```

[← Табло и история с .NET 10](dashboard.md)   ·   [→ Проверки и справочници](reference.md)

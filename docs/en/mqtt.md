# 08 · MQTT telemetry

[Contents](README.md) · [Български](../bg/mqtt.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## Publish readings over MQTT

**The ESP32-S3 now publishes a message every five seconds. Receivers subscribe to a topic through a local broker. Keep the probe on GPIO4 with its pull-up to 3V3.**

![Publish readings over MQTT](../../assets/maps/mqtt-en.svg)

### A broker for an isolated lab network

1. Install Mosquitto 2.x on the computer. On macOS with Homebrew run brew install mosquitto. On Windows use the official installer and add its folder to PATH. Check for an existing service on port 1883.

2. From the root enter host/mqtt. Copy the sample configuration file. Replace 192.168.1.20 with the computer's IPv4 address on the lab network. For a computer-only test use 127.0.0.1.

```text
cd host/mqtt
cp mosquitto.example.conf mosquitto.local.conf
mosquitto_passwd -c passwd probe
mosquitto_passwd passwd observer
mosquitto -c mosquitto.local.conf -v
```

> [!IMPORTANT]
> Use different lab passwords. Use -c with mosquitto_passwd only for a new file because it overwrites existing entries. Leave the terminal open.

[Mosquitto](https://mosquitto.org/download/) · [mosquitto_passwd](https://mosquitto.org/man/mosquitto_passwd-1.html) · [mosquitto.conf](https://mosquitto.org/man/mosquitto-conf-5.html)

## Test with two clients

### Terminal 2 · observer

Open another terminal at the repository root. The following commands target macOS and Linux. In PowerShell create the environment with py -3 -m venv .venv and use .venv\Scripts\python.exe in place of python, skipping source.

```text
cd host/mqtt
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python watch.py 192.168.1.20
```

Enter the observer password and wait for Listening. Use the listener address throughout. The acl file grants observer read access and probe write access to the two topics.

### Terminal 3 · test message

```text
cd host/mqtt
.venv/bin/python watch.py 192.168.1.20 --sample
```

On Windows use .venv\Scripts\python.exe. Enter the probe password. Expect this line in the subscriber terminal.

```text
lab/rack1/temp {"ok":true,"tempC":22.50}
```

### Locate a fault

Connection refused usually points to a wrong address, port or stopped broker. For Not authorized check the account, password and permissions. If you tested with 127.0.0.1, stop the broker with Ctrl+C and change the listener to the private address before adding the board.

> [!IMPORTANT]
> Port 1883 in this setup carries passwords and data without encryption. Limit access to the lab devices. Do not expose it to the internet. Add TLS with certificate validation before using another network.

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

## Switch from a sample to a publisher

### Firmware and local settings

Stop the dashboard from 07. Copy secrets.example.h to secrets.h in the Publisher folder this time. Fill in the five settings. Use the computer's IP for BROKER, without http:// or a port number.

```text
cd firmware/Publisher
cp secrets.example.h secrets.h
```

| Constant | Local value |
| --- | --- |
| WIFI_NAME | 2.4 GHz network name |
| WIFI_KEY | Lab Wi-Fi password |
| BROKER | Private broker IPv4 address |
| USER_NAME | probe |
| USER_KEY | Password set for probe with mosquitto_passwd |

Upload Publisher, open Serial Monitor and keep the subscriber from terminal 2 running. The computer address should match listener. Expect online followed by temperatures.

```text
lab/rack1/status online
lab/rack1/temp {"ok":true,"tempC":23.75}
```

### Three reliability checks

1. Restart the observer. The broker keeps the last status because retain is set. The next temperature arrives on a new publication.

2. Unplug USB without a graceful disconnect. The broker publishes the offline Last Will once it detects the loss. Allow at least 30 s.

3. Start with DATA disconnected. Expect online and {"ok":false}. This distinguishes a working network from a probe fault. Reconnect the sensor with power off.

> [!IMPORTANT]
> Temperatures use QoS 0. Missed readings are not automatically recovered. For a second station change rack1 and add separate permissions in acl.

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

[← A dashboard and history with .NET 10](dashboard.md)   ·   [→ Checks and references](reference.md)

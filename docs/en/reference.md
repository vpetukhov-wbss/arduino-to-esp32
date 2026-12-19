# 09 · Checks and references

[Contents](README.md) · [Български](../bg/reference.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## Troubleshooting from cable to API

| Symptom | First action |
| --- | --- |
| No new port | Check the data cable and USB socket. Reconnect only the board. |
| Upload failed | Close serial programs. Check the board profile and port. |
| Garbled text | Use 115200 baud and check the S3 UART port. |
| Fixed ADC | Check B7, D7 and A7 share the same connected strip. |
| INVALID | Check D6/TRIG and D7/ECHO. Place a flat target 20 cm away. |
| Servo jitters | Switch the pack off. Check ground, charge and freedom of movement. |
| FAULT | Unplug USB and check DATA, polarity and the 4.7 kΩ pull-up to the supply. |
| Devices: 0 | Trace SDA on GPIO8, SCL on GPIO9, VCC and GND. |
| HTTP 503 | The server was reached. Check the probe for a fresh valid sample. |
| Simulation shown | Check STATION_URL in the same shell and restart the process. |
| MQTT rc=5 | Check the probe user and password. For denied topics check acl as well. |

### A repeatable bench routine

Record the initial state, change one thing, repeat and compare. If 05 works and 06 has no IP, return briefly to the last working firmware to verify the probe. Then review the network settings.

> [!IMPORTANT]
> These are low-voltage learning projects. Do not depend on a training station as the sole safeguard for equipment, people, food or medicines.

## A final project for your home lab

**Measure how intake air changes under a routine computer workload. Produce a record that another person can reproduce.**

### A 30-minute protocol

1. Fix the probe outside at intake height, clear of metal. Record its position and room temperature. Start 06 and 07. Verify the Simulation label is absent.

2. Record 10 minutes at idle, 10 minutes during a normal build or another repeatable task and 10 minutes afterwards. Note each start in UTC. Leave cooling unchanged.

3. Download the CSV. Calculate each stage's mean and maximum. Count blank samples. Use timestamps for elapsed time since a crash or restart may interrupt collection.

| Stage | UTC | Mean °C | Max °C | Missing |
| --- | --- | --- | --- | --- |
| Idle | ________ | ________ | _______ | _______ |
| Workload | ________ | ________ | _______ | _______ |
| Cooldown | ________ | ________ | _______ | _______ |

Example means of 23.4 °C and 26.1 °C give a +2.7 °C change. If 117 of 120 scheduled samples are valid, coverage is 97.5%. These numbers are provided to check your arithmetic.

> [!IMPORTANT]
> Completion test. Show a CSV, a graph and a separate disconnection test. Explain why a missing value is not zero and why an intake probe cannot measure CPU temperature.

## What was checked

| Sketch | Flash · bytes | Static RAM · B |
| --- | --- | --- |
| LightWatch | 2 534 | 201 |
| BinGauge | 5 074 | 226 |
| Gate | 3 154 | 184 |
| SerialProbe | 5 764 | 248 |
| BusScan | 317 321 | 23 340 |
| Panel | 363 070 | 24 028 |
| Station | 931 339 | 46 264 |
| Publisher | 902 491 | 46 072 |

### Automated checks

Built with Arduino CLI 1.3.1 for arduino:avr:uno and esp32:esp32:esp32s3 with FlashSize=16M and PSRAM=opi. Sizes reflect the selected versions and sample network configuration. Library or constant changes can alter them.

```text
g++ -std=c++17 -Itests/stubs tests/sim.cpp -o /tmp/uno-sim
/tmp/uno-sim
python3 tests/test_logger.py
python3 tests/dashboard.py
```

The first test drives the actual loop() functions of 01–03 with simulated inputs. CSV checks and a .NET test with a mock HTTP source follow. A test message was also exchanged with Mosquitto 2.0.22 on loopback.

> [!IMPORTANT]
> The assembled devices have not been bench-tested. Example readings are not lab measurements. Before extended use verify your board, wiring, power and readings against an independent instrument.

## Photos and technical sources

Photographs come from Wikimedia Commons. Each title links to the original page and the licence links to its terms. Images were resized and optimised for print. CC BY-SA images retain their respective licences.

| Photograph | Author | Licence |
| --- | --- | --- |
| [Arduino Uno Rev3 with Atmega328P.jpg](https://commons.wikimedia.org/wiki/File:Arduino_Uno_Rev3_with_Atmega328P.jpg) | HonCode | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [ESP32-S3 on paper.jpg](https://commons.wikimedia.org/wiki/File:ESP32-S3_on_paper.jpg) | VectorVoyager | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Metal contacts within a breadboard.jpg](https://commons.wikimedia.org/wiki/File:Metal_contacts_within_a_breadboard.jpg) | Zeroping | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [LDResistor.jpg](https://commons.wikimedia.org/wiki/File:LDResistor.jpg) | Ulfbastel | Public domain |
| [SparkFun HC-SR04 Ultrasonic-Sensor 13959-01a.jpg](https://commons.wikimedia.org/wiki/File:SparkFun_HC-SR04_Ultrasonic-Sensor_13959-01a.jpg) | SparkFun | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| [Tower Pro SG90 micro servo motor.jpg](https://commons.wikimedia.org/wiki/File:Tower_Pro_SG90_micro_servo_motor.jpg) | Suyash Dwivedi | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Sonda de Temperatura Impermeável DS18B20.png](https://commons.wikimedia.org/wiki/File:Sonda_de_Temperatura_Imperme%C3%A1vel_DS18B20.png) | Luiz Augusto Souza de Mesquita | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

The connection maps are original drawings. Screenshots come from the included app in simulation mode. Vendor and manufacturer names identify the products. Store links have no affiliate codes.

### Selected references

[Cytron Maker UNO · p. 6](https://cdn.cytron.io/makeruno/Maker_UNO_Starter_Kit_Module.pdf#page=6) · [Arduino · Analog Input](https://docs.arduino.cc/tutorials/uno-rev3/AnalogInput) · [Arduino · millis()](https://docs.arduino.cc/language-reference/en/functions/time/millis/) · [Adafruit · Breadboard](https://learn.adafruit.com/lesson-0-getting-started/breadboard) · [Adafruit · Multimeters](https://learn.adafruit.com/multimeters/overview)

[HC-SR04 · PDF](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf) · [Arduino · Servo](https://docs.arduino.cc/learn/electronics/servo-motors/) · [DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf) · [Waveshare · 14657](https://www.waveshare.com/product/displays/oled/oled-3/0.91inch-oled-module.htm)

[ESP32 · Arduino IDE](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) · [Espressif · Tools](https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html) · [DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [ESP-IDF · FreeRTOS](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/freertos_idf.html)

[.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) · [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0) · [pySerial](https://pyserial.readthedocs.io/en/latest/tools.html)

[mosquitto.conf](https://mosquitto.org/man/mosquitto-conf-5.html) · [mosquitto_passwd](https://mosquitto.org/man/mosquitto_passwd-1.html) · [PubSubClient](https://pubsubclient.knolleary.net/api) · [mosquitto_sub](https://mosquitto.org/man/mosquitto_sub-1.html)

[← MQTT telemetry](mqtt.md)

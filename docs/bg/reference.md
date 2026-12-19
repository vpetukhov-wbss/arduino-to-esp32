# 09 · Проверки и справочници

[Съдържание](README.md) · [English](../en/reference.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Диагностика от кабела до API

| Симптом | Какво да направиш първо |
| --- | --- |
| Няма нов порт | Провери кабела за данни и USB гнездото. Изключи и включи само платката. |
| Upload failed | Затвори програмите за сериен достъп. Провери профила на платката и порта. |
| Нечетлив текст | Избери 115200 baud и провери дали използваш UART на S3. |
| ADC не се мени | Провери дали B7, D7 и A7 са в една и съща свързана група. |
| INVALID | Провери D6/TRIG и D7/ECHO. Сложи плоска цел на 20 cm. |
| Сервото трепти | Изключи пакета. Провери общия GND, заряда и свободното движение. |
| FAULT | Изключи USB и провери DATA, поляритета и 4,7 kΩ между DATA и захранване. |
| Devices: 0 | Провери SDA на GPIO8, SCL на GPIO9, VCC и GND. |
| HTTP 503 | Достигаш сървъра. Провери за нова валидна проба на сондата. |
| Таблото е в демо | Провери STATION_URL в същия терминал, после рестартирай процеса. |
| MQTT rc=5 | Провери профила probe и паролата. За забранена тема провери и acl. |

### Правило за повторяем опит

Запиши началното състояние, промени само едно нещо, повтори теста и сравни. Ако 05 работи, а 06 няма IP, върни се към последната работеща версия само за проверка на сондата. После прегледай мрежовите параметри.

> [!IMPORTANT]
> Тези опити са за обучение на ниско напрежение. Не използвай учебната станция като единствена защита на оборудване, хора, храни или лекарства.

## Финален проект за домашна лаборатория

**Измери дали температурата на входящия въздух се променя при обичайно натоварване на компютъра. Запази резултат, който друг човек може да повтори.**

### Протокол за 30 минути

1. Постави сондата отвън на една и съща височина при входа за въздух. Не я допирай до метал. Запиши позицията и стайната температура. Стартирай 06 и 07. Провери, че няма етикет „Симулация“.

2. Запиши 10 минути в покой, 10 минути при обичайна компилация или друга повторяема задача и 10 минути след нея. Отбележи началото на всеки етап в UTC. Не променяй охлаждането.

3. Изтегли CSV. Изчисли средна температура и максимум на всеки етап. Преброй празните редове. За реалните интервали използвай времевите печати, защото срив или рестарт може да прекъсне записа.

| Етап | UTC | Средна °C | Макс. °C | Пропуски |
| --- | --- | --- | --- | --- |
| Покой | ________ | ________ | _______ | _______ |
| Задача | ________ | ________ | _______ | _______ |
| След края | ________ | ________ | _______ | _______ |

Примерни средни 23,4 °C и 26,1 °C дават промяна +2,7 °C. Ако има 117 валидни проби от 120 планирани, покритието е 97,5%. Това са числа за проверка на сметката.

> [!IMPORTANT]
> Критерий за завършване. Покажи CSV, графика и отделен тест с прекъсване. Обясни защо липсващата стойност не е нула и защо една проба на входа не измерва температурата на процесора.

## Какво е проверено

| Скеч | Флаш · байта | Статична RAM · B |
| --- | --- | --- |
| LightWatch | 2 534 | 201 |
| BinGauge | 5 074 | 226 |
| Gate | 3 154 | 184 |
| SerialProbe | 5 764 | 248 |
| BusScan | 317 321 | 23 340 |
| Panel | 363 070 | 24 028 |
| Station | 931 339 | 46 264 |
| Publisher | 902 491 | 46 072 |

### Автоматични проверки

Компилация с Arduino CLI 1.3.1 за arduino:avr:uno и esp32:esp32:esp32s3 с FlashSize=16M и PSRAM=opi. Размерите са за конкретните версии и примерни мрежови настройки. При промяна на библиотеки или константи може да се различават.

```text
g++ -std=c++17 -Itests/stubs tests/sim.cpp -o /tmp/uno-sim
/tmp/uno-sim
python3 tests/test_logger.py
python3 tests/dashboard.py
```

Първият тест извиква реалните loop() функции на 01–03 със симулирани входове. Следват проверки на CSV и тест на .NET със симулиран HTTP източник. Проверена е и размяната на тестово съобщение с Mosquitto 2.0.22 на локален адрес.

> [!IMPORTANT]
> Няма физическо изпитване на сглобените устройства. Данните в примерите не са лабораторни измервания. Преди продължителна работа провери своята платка, окабеляване, захранване и показания спрямо независим уред.

## Снимки и технически източници

Снимките са от Wikimedia Commons. Заглавието води към оригиналната страница, а лицензът към условията. Изображенията са преоразмерени и оптимизирани за печат. Снимките с CC BY-SA остават под съответния лиценз.

| Фотография | Автор | Лиценз |
| --- | --- | --- |
| [Arduino Uno Rev3 with Atmega328P.jpg](https://commons.wikimedia.org/wiki/File:Arduino_Uno_Rev3_with_Atmega328P.jpg) | HonCode | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| [ESP32-S3 on paper.jpg](https://commons.wikimedia.org/wiki/File:ESP32-S3_on_paper.jpg) | VectorVoyager | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Metal contacts within a breadboard.jpg](https://commons.wikimedia.org/wiki/File:Metal_contacts_within_a_breadboard.jpg) | Zeroping | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [LDResistor.jpg](https://commons.wikimedia.org/wiki/File:LDResistor.jpg) | Ulfbastel | Public domain |
| [SparkFun HC-SR04 Ultrasonic-Sensor 13959-01a.jpg](https://commons.wikimedia.org/wiki/File:SparkFun_HC-SR04_Ultrasonic-Sensor_13959-01a.jpg) | SparkFun | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| [Tower Pro SG90 micro servo motor.jpg](https://commons.wikimedia.org/wiki/File:Tower_Pro_SG90_micro_servo_motor.jpg) | Suyash Dwivedi | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| [Sonda de Temperatura Impermeável DS18B20.png](https://commons.wikimedia.org/wiki/File:Sonda_de_Temperatura_Imperme%C3%A1vel_DS18B20.png) | Luiz Augusto Souza de Mesquita | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

Схемите са оригинални чертежи. Екранните снимки са от демонстрационния режим на включеното приложение. Имената на търговците и производителите служат за идентификация. Връзките към магазините са без партньорски кодове.

### Избрани технически справки

[Cytron Maker UNO · p. 6](https://cdn.cytron.io/makeruno/Maker_UNO_Starter_Kit_Module.pdf#page=6) · [Arduino · Analog Input](https://docs.arduino.cc/tutorials/uno-rev3/AnalogInput) · [Arduino · millis()](https://docs.arduino.cc/language-reference/en/functions/time/millis/) · [Adafruit · Breadboard](https://learn.adafruit.com/lesson-0-getting-started/breadboard) · [Adafruit · Multimeters](https://learn.adafruit.com/multimeters/overview)

[HC-SR04 · PDF](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf) · [Arduino · Servo](https://docs.arduino.cc/learn/electronics/servo-motors/) · [DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf) · [Waveshare · 14657](https://www.waveshare.com/product/displays/oled/oled-3/0.91inch-oled-module.htm)

[ESP32 · Arduino IDE](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) · [Espressif · Tools](https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html) · [DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [ESP-IDF · FreeRTOS](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/system/freertos_idf.html)

[.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) · [Minimal APIs](https://learn.microsoft.com/en-us/aspnet/core/fundamentals/minimal-apis?view=aspnetcore-10.0) · [pySerial](https://pyserial.readthedocs.io/en/latest/tools.html)

[mosquitto.conf](https://mosquitto.org/man/mosquitto-conf-5.html) · [mosquitto_passwd](https://mosquitto.org/man/mosquitto_passwd-1.html) · [PubSubClient](https://pubsubclient.knolleary.net/api) · [mosquitto_sub](https://mosquitto.org/man/mosquitto_sub-1.html)

[← Телеметрия с MQTT](mqtt.md)

# Arduino → ESP32-S3

**[Български курс](docs/bg/README.md) · [English course](docs/en/README.md)**

[Свали PDF на български](output/pdf/Arduino-ESP32-BG.pdf?raw=true) · [Download English PDF](output/pdf/Arduino-ESP32-EN.pdf?raw=true)

Започни с измерване на светлина и завърши със станция за наблюдение на сървърен шкаф. Всяка глава съдържа връзките, нужния код, очакваните данни и опит за проверка. За офлайн работа избери **Code → Download ZIP**, разархивирай и отвори PDF от `output/pdf`.

Start by measuring light and finish with a networked rack monitor. Each chapter pairs the wiring and source code with expected readings and a test. For offline use choose **Code → Download ZIP**, extract the archive and open your copy in `output/pdf`.

| № | Български | English | Код / Source |
|---|---|---|---|
| 00 | [Покупки и настройка](docs/bg/start.md) | [Parts and setup](docs/en/start.md) | [CLI](tools/) |
| 01 | [Дневник на светлината](docs/bg/light.md) | [Light exposure counter](docs/en/light.md) | [LightWatch](firmware/LightWatch/) |
| 02 | [Ниво в кутия](docs/bg/bin.md) | [Bin level gauge](docs/en/bin.md) | [BinGauge](firmware/BinGauge/) |
| 03 | [Бариера с брояч](docs/bg/gate.md) | [Tabletop gate](docs/en/gate.md) | [Gate](firmware/Gate/) |
| 04 | [Дневник по USB](docs/bg/logger.md) | [USB data logger](docs/en/logger.md) | [SerialProbe](firmware/SerialProbe/) · [Python](host/logger/) |
| 05 | [Термометър с OLED](docs/bg/panel.md) | [OLED thermometer](docs/en/panel.md) | [BusScan](firmware/BusScan/) · [Panel](firmware/Panel/) |
| 06 | [Мрежов датчик](docs/bg/station.md) | [HTTP sensor](docs/en/station.md) | [Station](firmware/Station/) |
| 07 | [Табло с .NET 10](docs/bg/dashboard.md) | [.NET 10 dashboard](docs/en/dashboard.md) | [Dashboard](host/Dashboard/) |
| 08 | [MQTT и Mosquitto](docs/bg/mqtt.md) | [MQTT and Mosquitto](docs/en/mqtt.md) | [Publisher](firmware/Publisher/) · [Broker](host/mqtt/) |
| 09 | [Финален проект и диагностика](docs/bg/reference.md) | [Final project and troubleshooting](docs/en/reference.md) | [Tests](tests/) |

## Първа схема / First circuit

![Maker UNO and light-dependent resistor](assets/maps/light-en.svg)

**18,60 €** за първия проект и **71,54 €** за основните части в курса по публикуваните цени от 19.12.2026 г. Виж [списъка](docs/bg/start.md) за опаковките, доставката и допълнителните консумативи.

**€18.60** for the first build and **€71.54** for the listed course parts at prices checked on 19 December 2026. See the [shopping list](docs/en/start.md) for pack sizes and excluded costs.

## Демо без хардуер / Hardware-free demo

С [.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) изпълни командата от основната папка. Отвори [локалното табло](http://127.0.0.1:5180). За реални показания следвай 06 и 07.

With the [.NET 10 SDK](https://dotnet.microsoft.com/en-us/download/dotnet/10.0) run the following command at the repository root. Open the [local dashboard](http://127.0.0.1:5180). To use actual readings, follow 06 and 07.

```sh
dotnet run --project host/Dashboard --no-launch-profile
```

![Dashboard in simulation mode](assets/dashboard-en.png)

## Проверки и ограничения / Verification and limits

Всички осем скеча са компилирани за референтните платки. Част от логиката е проверена със симулирани входове, локален HTTP сървър и MQTT брокер. Предстои проверка с физически хардуер. Работи с изключено захранване при промяна на схемата. Не подавай 5 V към изводите на ESP32-S3.

All eight sketches were compiled for the reference boards. Selected logic was checked with simulated inputs, a local HTTP stub and an MQTT broker. Physical bench validation remains open. Disconnect power before changing wiring. Keep 5 V away from ESP32-S3 GPIO.

Use **secrets.h** only on your own machine. Никога не публикувай пароли, локални конфигурации или компилиран фърмуер с Wi-Fi данни. Keep credentials, private configurations and firmware with embedded credentials out of Git.

[Създаване на PDF и тестове / Book build and tests](book/README.md) · [Снимки и лицензи / Image credits](CREDITS.md)

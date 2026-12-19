# 05 · Термометър с OLED екран

[Съдържание](README.md) · [English](../en/panel.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Премини към ESP32-S3

**Запази сондата и резистора от 04. Настрой новата платка без външни връзки. После свържи сондата и дисплея.**

<img src="../../assets/photos/esp2.jpg" width="270" alt="Илюстрация на платка от семейството ESP32-S3 с два USB порта. Референтният модел е Waveshare ESP32-S3-DEV-KIT-N16R8, код 3401. Следвай надписа UART на конкретната платка.">

Илюстрация на платка от семейството ESP32-S3 с два USB порта. Референтният модел е Waveshare ESP32-S3-DEV-KIT-N16R8, код 3401. Следвай надписа UART на конкретната платка.

### Настрой Arduino IDE 2

1. В macOS отвори Arduino IDE → Settings. В Windows или Linux избери File → Preferences. В Additional Boards Manager URLs добави следния адрес на отделен ред.

```text
https://espressif.github.io/arduino-esp32/package_esp32_index.json
```

2. Отвори Boards Manager, потърси esp32 от Espressif Systems и инсталирай 3.3.8. От Tools → Board → esp32 избери ESP32S3 Dev Module.

3. За N16R8 избери Flash Size → 16MB, PSRAM → OPI PSRAM и USB CDC On Boot → Disabled. Свържи с кабел за данни порта USB-UART, избери новия сериен порт и скорост 115200 за монитора. Остави втория USB порт свободен.

> [!IMPORTANT]
> Ако качването остава на Connecting, задръж BOOT, натисни и отпусни RESET, отпусни BOOT и пробвай Upload. След записа натисни RESET. Провери и дали ползваш правилния USB порт.

![Премини към ESP32-S3](../../assets/maps/s3pins-bg.svg)

[ESP32 · Arduino IDE](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) · [Espressif · Tools](https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html) · [ESP32-S3 · 3401](https://erelement.com/shop/esp32-s3-dev-kit-n16r8/) · [DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)

## Премести сондата на 3,3 V

![Премести сондата на 3,3 V](../../assets/maps/esp-bg.svg)

### Смени трите връзки към контролера

1. Изключи USB и от двете платки. Откачи всички проводници на UNO. На макетната платка остави C5–C7 за резистора и E5, E7, E9 за трите извода на сондата.

2. С три M-F проводника свържи 3V3 към A5, GPIO4 към A7 и GND към A9. Резисторът сега свързва DATA към 3V3. Следвай номера на GPIO върху платката, а не номера на отвора от края на редицата.

3. Провери с мултиметър в режим DC, ако разполагаш с такъв. Измери между B5 и B9 след захранване през UART. Търси приблизително 3,3 V. Изключи USB, преди да добавиш дисплея.

### Какво се пренася от UNO

Запазваме същия протокол 1-Wire и същия код за преобразуване. Сменяме захранването и физическия извод. Константата 4 в OneWire bus(4) обозначава D4 на UNO и GPIO4 при избрания ESP32-S3 профил.

> [!IMPORTANT]
> Не оставяй стария 5 V проводник или резистор към 5 V. При N16R8 избягвай GPIO35–37, които могат да се използват от паметта.

[DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf) · [1-Wire · Erelement](https://erelement.com/shop/one-wire-temp/)

## Открий адреса на дисплея

![Открий адреса на дисплея](../../assets/maps/panel-bg.svg)

_Дисплей Waveshare 0,91″, SSD1306, 128 × 32, I²C. Четирите линии се свързват по надпис. До дисплея има и отделна трипроводна сонда от предишната страница._

1. При изключен USB постави четирите пина на дисплея в четири различни реда, например E15–E18. Запиши кой ред е VCC, GND, SDA и SCL. Редът на изводите се различава между модулите.

2. От гнездо A на реда VCC пусни M-M проводник до B5. От реда GND пусни друг до B9. От реда SDA пусни M-F до GPIO8, от SCL до GPIO9. При модул с кабел използвай същите означения.

3. Качи BusScan. При едно устройство очаквай ACK 0x3C и Devices: 1. Ако видиш 0x3D, промени ADDR в Panel. При нула изключи захранването и проследи SDA и SCL.

> [!IMPORTANT]
> Скенерът проверява кой адрес потвърждава заявка. Той не разпознава модела или резолюцията на дисплея.

[Waveshare · 14657](https://www.waveshare.com/product/displays/oled/oled-3/0.91inch-oled-module.htm) · [DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)

[firmware/BusScan/BusScan.ino](../../firmware/BusScan/BusScan.ino)

```cpp
#include <Wire.h>
void setup() {
  Serial.begin(115200);
  Wire.begin(8, 9);  // SDA, SCL
}
void loop() {
  int found = 0;
  for (int addr = 8; addr < 120; ++addr) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.printf("ACK 0x%02X\n", addr);
      ++found;
    }
  }
  Serial.printf("Devices: %d\n", found);
  delay(3000);
}
```

## Термометър с памет за състоянието

![Термометър с памет за състоянието](../../assets/maps/hysteresis-bg.svg)

### Как да избегнеш непрекъснатото превключване

Качи Panel. Първият ред на екрана е температурата, вторият е състоянието. При 28 °C или повече преминаваме в HOT. След това стойност 27 °C задържа HOT. При 26 °C или по-малко се връщаме към OK. Двата прага образуват хистерезис.

### Проведи възпроизводим тест

Изчакай сондата да се стабилизира. За демонстрация постави горния праг 2 °C над стайната температура и долния 0,5 °C над нея. Качи кода, затопли с длан и остави да изстине. Наблюдавай реда на състоянията.

```text
25.5 → OK     28.1 → HOT     27.0 → HOT     25.9 → OK
```

Това е пример с фабричните прагове на скеча. При невалидна проба виждаш FAULT. Екранът е едноцветен. Буферът му използва 128 × 32 / 8 = 512 байта. oled.display() изпраща подготвения кадър през I²C.

> [!IMPORTANT]
> При светъл, но празен дисплей провери адреса, контролера и резолюцията 128 × 32. Ако дисплеят показва FAULT, връзката по I²C вече работи. Търси причината по линията на сондата.

[firmware/Panel/Panel.ino](../../firmware/Panel/Panel.ino)

```cpp
#include <Wire.h>
#include <Adafruit_SSD1306.h>
#include <OneWire.h>
#include <DallasTemperature.h>
OneWire bus(4);
DallasTemperature probe(&bus);
Adafruit_SSD1306 oled(128, 32, &Wire, -1);
constexpr uint8_t ADDR = 0x3C;
bool hot = false;

void setup() {
  Serial.begin(115200);
  probe.begin();
  Wire.begin(8, 9);
  Wire.beginTransmission(ADDR);
  if (Wire.endTransmission() != 0 ||
      !oled.begin(SSD1306_SWITCHCAPVCC, ADDR, false, false)) {
    for (;;) {
      Serial.println("Check OLED pins and address");
      delay(2000);
    }
  }
  oled.setTextColor(SSD1306_WHITE);
}

void loop() {
  probe.requestTemperatures();
  float c = probe.getTempCByIndex(0);
  bool ok = c >= -55 && c <= 125;
  if (ok && c >= 28) hot = true;
  if (ok && c <= 26) hot = false;
  const char *state = !ok ? "FAULT" : hot ? "HOT" : "OK";
  oled.clearDisplay();
  oled.setTextSize(2);
  oled.setCursor(0, 0);
  if (ok) {
    oled.print(c, 1);
    oled.print(" C");
  } else oled.print("--.- C");
  oled.setCursor(0, 16);
  oled.print(state);
  oled.display();
  Serial.println(state);
  delay(1250);
}
```

[← Температурен дневник по USB](logger.md)   ·   [→ Мрежов датчик с HTTP API](station.md)

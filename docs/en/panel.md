# 05 · An OLED thermometer

[Contents](README.md) · [Български](../bg/panel.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## Move to the ESP32-S3

**Keep the probe and resistor from 04. Start with the new board alone. Then connect the probe and finally the display.**

<img src="../../assets/photos/esp2.jpg" width="270" alt="Example of a dual-USB ESP32-S3 board. The reference build uses the Waveshare ESP32-S3-DEV-KIT-N16R8, shop code 3401. Locate the UART label on your board.">

Example of a dual-USB ESP32-S3 board. The reference build uses the Waveshare ESP32-S3-DEV-KIT-N16R8, shop code 3401. Locate the UART label on your board.

### Configure Arduino IDE 2

1. On macOS open Arduino IDE → Settings. On Windows or Linux use File → Preferences. Add this URL on its own line under Additional Boards Manager URLs.

```text
https://espressif.github.io/arduino-esp32/package_esp32_index.json
```

2. Open Boards Manager, find esp32 by Espressif Systems and install 3.3.8. Choose Tools → Board → esp32 → ESP32S3 Dev Module.

3. For N16R8 select Flash Size → 16MB, PSRAM → OPI PSRAM and USB CDC On Boot → Disabled. Connect the USB-to-UART port with a data cable. Choose the new serial port and 115200 for the monitor. Leave the second USB port free.

> [!IMPORTANT]
> If upload stalls at Connecting, hold BOOT, tap RESET, release BOOT and try Upload. After flashing, tap RESET. Verify the USB port as well.

![Move to the ESP32-S3](../../assets/maps/s3pins-en.svg)

[ESP32 · Arduino IDE](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html) · [Espressif · Tools](https://docs.espressif.com/projects/arduino-esp32/en/latest/guides/tools_menu.html) · [ESP32-S3 · 3401](https://erelement.com/shop/esp32-s3-dev-kit-n16r8/) · [DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)

## Move the probe to 3.3 V

![Move the probe to 3.3 V](../../assets/maps/esp-en.svg)

### Replace the three controller leads

1. Disconnect both USB supplies. Remove all UNO leads. On the breadboard keep the resistor across C5–C7 and the three probe connections at E5, E7 and E9.

2. Use three M-F jumpers to connect 3V3 to A5, GPIO4 to A7 and GND to A9. The resistor now pulls DATA up to 3V3. Read the labelled GPIO number on the board rather than counting header positions.

3. If you have a meter, set DC volts and measure B5 against B9 after powering via UART. Look for approximately 3.3 V. Disconnect USB before adding the display.

### What carries over from the UNO

The 1-Wire protocol and conversion logic carry over. The supply and physical pin change. The 4 in OneWire bus(4) means D4 on the UNO and GPIO4 in this ESP32-S3 board profile.

> [!IMPORTANT]
> Remove the old 5 V wire and any pull-up to 5 V. Avoid GPIO35–37 on N16R8 boards where they may be used for memory.

[DevKitC-1 · GPIO](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html) · [DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf) · [1-Wire · Erelement](https://erelement.com/shop/one-wire-temp/)

## Find the display address

![Find the display address](../../assets/maps/panel-en.svg)

_Waveshare 0.91″ SSD1306, 128 × 32, I²C. Follow the four labels. Keep the separate three-wire probe connected as on the previous page._

1. With USB off, insert the display pins into four different rows such as E15–E18. Write down which row is VCC, GND, SDA and SCL. Their order varies across modules.

2. Run an M-M wire from socket A on the VCC row to B5. Connect its GND row to B9. Use M-F leads from the SDA row to GPIO8 and from SCL to GPIO9. Follow the same labels on a cabled module.

3. Upload BusScan. With one display expect ACK 0x3C and Devices: 1. If detection returns 0x3D, edit ADDR in Panel. If zero devices appear, disconnect power and trace SDA and SCL.

> [!IMPORTANT]
> The scanner detects which address acknowledges a request. It cannot identify the display model or resolution.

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

## A thermometer that remembers its state

![A thermometer that remembers its state](../../assets/maps/hysteresis-en.svg)

### Prevent repeated switching

Upload Panel. The first line displays the temperature and the second shows the state. At 28 °C or above the state becomes HOT. A subsequent 27 °C keeps it HOT. At 26 °C or below it returns to OK. This two-threshold behaviour is hysteresis.

### Run a repeatable test

Let the probe settle. To demonstrate, set the upper threshold 2 °C above room temperature and the lower one 0.5 °C above it. Upload, warm by hand and allow it to cool. Observe the order of states.

```text
25.5 → OK     28.1 → HOT     27.0 → HOT     25.9 → OK
```

This example uses the sketch's original thresholds. An invalid sample shows FAULT. A monochrome frame buffer occupies 128 × 32 / 8 = 512 bytes. oled.display() sends the prepared frame over I²C.

> [!IMPORTANT]
> If the display powers up but stays blank, check the address, controller and 128 × 32 size. If it says FAULT, I²C is already working. Trace the probe wiring.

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

[← A USB temperature logger](logger.md)   ·   [→ A network sensor with an HTTP API](station.md)

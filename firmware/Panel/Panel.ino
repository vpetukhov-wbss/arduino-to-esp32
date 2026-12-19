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

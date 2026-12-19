#include <OneWire.h>
#include <DallasTemperature.h>
OneWire bus(4);
DallasTemperature probe(&bus);
unsigned long lastStart;
bool pending = false;

void setup() {
  Serial.begin(115200);
  probe.begin();
  probe.setWaitForConversion(false);
  Serial.println(F("uptime_ms,temp_c,status"));
}

void loop() {
  unsigned long now = millis();
  if (!pending && now - lastStart >= 2000) {
    probe.requestTemperatures();
    lastStart = millis();
    pending = true;
    return;
  }
  if (!pending || now - lastStart < 800) return;
  pending = false;
  float c = probe.getTempCByIndex(0);
  Serial.print(now);
  Serial.print(',');
  if (c >= -55 && c <= 125) {
    Serial.print(c, 2);
    Serial.println(F(",OK"));
  } else {
    Serial.println(F(",FAULT"));
  }
}

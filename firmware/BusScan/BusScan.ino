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

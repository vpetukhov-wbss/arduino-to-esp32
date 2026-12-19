#include <Servo.h>
// A tabletop paper arm only. No obstruction detection.
Servo arm;
const byte KEY = 2, SIGNAL = 9;
const int DOWN = 1300, UP = 1700;
bool opened = false, stableKey = HIGH, candidate = HIGH;
unsigned long changed, openedAt, count;

void setup() {
  Serial.begin(115200);
  pinMode(KEY, INPUT_PULLUP);
  arm.attach(SIGNAL);
  arm.writeMicroseconds(DOWN);
  Serial.println(F("CLOSED"));
}

void loop() {
  unsigned long now = millis();
  bool raw = digitalRead(KEY);
  if (raw != candidate) {
    candidate = raw;
    changed = now;
  }
  if (candidate != stableKey && now - changed >= 35) {
    stableKey = candidate;
    if (!stableKey && !opened) {
      opened = true;
      openedAt = now;
      arm.writeMicroseconds(UP);
      Serial.print(F("OPEN,"));
      Serial.println(++count);
    }
  }
  if (opened && now - openedAt >= 3000) {
    arm.writeMicroseconds(DOWN);
    opened = false;
    Serial.println(F("CLOSED"));
  }
}

# 03 · A tabletop gate with a counter

[Contents](README.md) · [Български](../bg/gate.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## A gate for a tabletop model

**Press a button to raise a paper arm for three seconds and count a cycle. Use only a lightweight paper arm about 6 cm long.**

![A gate for a tabletop model](../../assets/maps/gate-en.svg)

_Maker UNO, FS90 positional servo, switched holder, 4 × 1.2 V AA NiMH, M-M leads and insulated connectors. The continuous-rotation FS90R is unsuitable._

1. Disconnect USB and switch the battery holder off. Identify signal, positive and ground from the servo documentation. Check your actual lead functions against the labels on the map.

2. Connect signal to D9. Join pack negative, servo ground and UNO GND in a common connector. In a separate connector join pack positive to servo positive only. Insulate exposed conductors.

3. Upload Gate via USB. Secure the body without an arm. Turn on the pack and press D2. After checking movement, turn both supplies off, attach the paper arm and repeat.

> [!IMPORTANT]
> Never power a servo from GPIO. Switch the pack off immediately if the motor stalls or buzzes without motion. This model has no obstacle detection and cannot control a real gate.

## One press, one cycle

![One press, one cycle](../../assets/maps/debounce-en.svg)

D2 uses an internal pull-up resistor. The released button reads HIGH. A press connects it to GND and reads LOW. Mechanical contact bounce produces several quick transitions.

### How the code filters bounce

Each change of raw records a candidate state and its start time. After 35 ms without another change we accept it. Only a confirmed press while closed starts a cycle. Holding the key creates no new transition.

<img src="../../assets/photos/servo.jpg" width="270" alt="An SG90 illustrates the micro servo form factor. This build uses an FS90. Pulses of 1300 and 1700 µs are starting positions. The angle depends on the mechanism.">

An SG90 illustrates the micro servo form factor. This build uses an FS90. Pulses of 1300 and 1700 µs are starting positions. The angle depends on the mechanism.

> [!IMPORTANT]
> Test. Hold D2 for 5 s. Expect OPEN,1 and one CLOSED. Release, wait 0.1 s and press again for OPEN,2. If the UNO resets, disconnect everything and check common ground and the separate supplies.

[Arduino · Servo](https://docs.arduino.cc/learn/electronics/servo-motors/) · [FS90 · 4.8–6 V](https://erelement.com/shop/feetech-fs90/) · [Cytron Maker UNO · p. 6](https://cdn.cytron.io/makeruno/Maker_UNO_Starter_Kit_Module.pdf#page=6)

[firmware/Gate/Gate.ino](../../firmware/Gate/Gate.ino)

```cpp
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
```

[← How full is the bin?](bin.md)   ·   [→ A USB temperature logger](logger.md)

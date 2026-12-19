# 02 · How full is the bin?

[Contents](README.md) · [Български](../bg/bin.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## A supply bin level gauge

**Mount the sensor on the lid of a dry bin. Measure the gap above its contents and sound a short warning when the bin is nearly full.**

![A supply bin level gauge](../../assets/maps/bin-en.svg)

_Maker UNO, HC-SR04 and four M-F leads. Follow the actual module labels. This map shows connections independently of physical pin order._

### Assembly and first test

1. Disconnect USB. Connect VCC to 5V, GND to GND, TRIG to D6 and ECHO to D7. Turn on the D8 buzzer switch. Leave the two metal cylinders unobstructed.

2. Place flat cardboard perpendicular to the beam, 20 cm from the sensor face. Upload BinGauge and check the first column at 115200 baud. Look for a steady reading close to 20 cm.

3. Measure the empty bin and the highest fill level you want. Set EMPTY_CM and FULL_CM. Leave a gap of several centimetres and upload again.

> [!IMPORTANT]
> Never connect a 5 V ECHO output directly to an ESP32-S3. Use only the UNO for this circuit.

## How ranging works

![How ranging works](../../assets/maps/timing-en.svg)

A short TRIG pulse starts ultrasonic transmission. The width of ECHO represents the round trip. About 343 m/s equals 0.0343 cm/µs. Divide by two for the one-way distance. That gives the approximate µs / 58 conversion.

<img src="../../assets/photos/sonar.jpg" width="270" alt="An example HC-SR04. A tilted surface can deflect the echo. Fabric often absorbs part of the signal.">

An example HC-SR04. A tilted surface can deflect the echo. Fabric often absorbs part of the signal.

### Three checks

With EMPTY_CM = 40 and FULL_CM = 6 use 100 × (40 − d) / 34. Gaps of 40, 23 and 6 cm give 0%, 50% and 100%. For a tapered container this percentage measures height.

> [!IMPORTANT]
> At 10 cm expect a beep every 2 s. It stays active at 12 cm and stops at 16 cm. If no echo arrives, pulseIn times out after about 25 ms and you see INVALID.

[HC-SR04 · PDF](https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf)

[firmware/BinGauge/BinGauge.ino](../../firmware/BinGauge/BinGauge.ino)

```cpp
// Empty gap and minimum safe gap, measured from the sensor face.
const float EMPTY_CM = 40, FULL_CM = 6;
const byte TRIG = 6, ECHO = 7, PIEZO = 8;
unsigned long lastPing, lastBeep;
bool full = false;

float gapCm() {
  digitalWrite(TRIG, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  unsigned long us = pulseIn(ECHO, HIGH, 25000UL);
  return us / 58.0f;
}

void setup() {
  Serial.begin(115200);
  pinMode(TRIG, OUTPUT);
  pinMode(ECHO, INPUT);
}

void loop() {
  unsigned long now = millis();
  if (now - lastPing < 250) return;
  lastPing = now;
  float cm = gapCm();
  if (cm < 2 || cm > 400 || EMPTY_CM <= FULL_CM) {
    Serial.println(F("INVALID"));
    noTone(PIEZO);
    full = false;
    return;
  }
  float pct = 100 * (EMPTY_CM - cm) / (EMPTY_CM - FULL_CM);
  pct = constrain(pct, 0.0f, 100.0f);
  if (pct >= 85) full = true;
  if (pct <= 75) full = false;
  if (full && now - lastBeep >= 2000) {
    lastBeep = now;
    tone(PIEZO, 1800, 100);
  }
  Serial.print(cm, 1);
  Serial.print(',');
  Serial.println(pct, 1);
}
```

[← How long is the shelf in light?](light.md)   ·   [→ A tabletop gate with a counter](gate.md)

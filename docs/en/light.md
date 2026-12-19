# 01 · How long is the shelf in light?

[Contents](README.md) · [Български](../bg/light.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## A light exposure counter

**Pick a seedling shelf or a desk. The device accumulates the seconds above a light threshold that you calibrate on site.**

![A light exposure counter](../../assets/maps/light-en.svg)

_Maker UNO, PGM5526 light-dependent resistor, 4.7 kΩ, breadboard and three M-M jumpers._

### Build the voltage divider

1. With USB disconnected, put the two LDR legs in B5 and B7. Fit the fixed resistor in D7 and D9. Neither part has polarity. The junction in row 7 is the signal.

2. Connect 5V to breadboard A5, the UNO A0 pin to socket A7, and GND to A9. A5 here is a row-5 socket. The UNO analog input is A0.

3. Upload LightWatch. Open Serial Monitor at 115200. Cover the sensor with a card, then shine a desk lamp on it. The first number should rise as the light increases.

> [!IMPORTANT]
> The result is time above a local threshold. To measure lux you would need calibration against a reference instrument.

## From voltage to seconds

<img src="../../assets/photos/ldr.jpg" width="270" alt="The light-sensitive track changes resistance. In brighter light its resistance drops and the voltage on A0 rises.">

The light-sensitive track changes resistance. In brighter light its resistance drops and the voltage on A0 rises.

### Predict a reading

With a 5 V supply the junction voltage is 5 × 4700 / (Rldr + 4700). At 4700 Ω for the LDR, A0 sees about 2.5 V. With the default reference a 10-bit ADC gives about 512 out of 1024 possible codes.

### Calibrate with two measurements

Take ten readings each in dim and bright conditions. Sort each set and average its middle pair. For medians of 200 and 800 choose OFF_LEVEL = 440 and ON_LEVEL = 560, at 40% and 60% of the span. Edit the constants and upload again.

```text
710,1,12
305,0,12
```

The first line reads ADC 710, bright, 12 seconds accumulated. The second shows a paused count. Hold the built-in D2 button for 0.2 s to reset. For a constant 0 or 1023 disconnect power and check the legs and row 7.

> [!IMPORTANT]
> Exercise. Switch the lamp on for 30 s, off for 10 s and on for another 15 s. Expect about 45 s. A reset clears the counter.

[Arduino · Analog Input](https://docs.arduino.cc/tutorials/uno-rev3/AnalogInput)

[firmware/LightWatch/LightWatch.ino](../../firmware/LightWatch/LightWatch.ino)

```cpp
// Maker UNO: LDR to +5 V, 4.7k to GND, junction to A0.
// Built-in D2 button resets the exposure counter.
const int ON_LEVEL = 600, OFF_LEVEL = 500;
bool bright = false, previous = HIGH;
unsigned long sampleAt, reportAt, brightMs;

void setup() {
  Serial.begin(115200);
  pinMode(2, INPUT_PULLUP);
  sampleAt = reportAt = millis();
}

void loop() {
  unsigned long now = millis();
  unsigned long dt = now - sampleAt;
  if (dt < 50) return;
  sampleAt = now;
  if (bright) brightMs += dt;

  int raw = analogRead(A0);
  if (raw >= ON_LEVEL) bright = true;
  if (raw <= OFF_LEVEL) bright = false;
  bool key = digitalRead(2);
  if (previous && !key) brightMs = 0;
  previous = key;
  if (now - reportAt >= 1000) {
    reportAt = now;
    Serial.print(raw);
    Serial.print(',');
    Serial.print(bright);
    Serial.print(',');
    Serial.println(brightMs / 1000UL);
  }
}
```

[← Setting up the bench](start.md)   ·   [→ How full is the bin?](bin.md)

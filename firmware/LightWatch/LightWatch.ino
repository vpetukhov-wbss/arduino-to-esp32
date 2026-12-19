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

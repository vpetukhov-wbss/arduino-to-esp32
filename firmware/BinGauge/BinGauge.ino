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

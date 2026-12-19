# 02 · Колко е пълна кутията?

[Съдържание](README.md) · [English](../en/bin.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Ниво в кутия за материали

**Монтирай датчика на капака на суха кутия. Ще измериш празното пространство над съдържанието и ще подадеш кратък сигнал при почти пълна кутия.**

![Ниво в кутия за материали](../../assets/maps/bin-bg.svg)

_Maker UNO, HC-SR04 и четири M-F кабела. Следвай надписите на модула. Схемата показва връзките, независимо от физическия ред на изводите._

### Монтаж и проба

1. Изключи USB. Свържи VCC към 5V, GND към GND, TRIG към D6, ECHO към D7. Включи плъзгача на зумера D8. Остави двата метални цилиндъра открити.

2. Постави плосък картон перпендикулярно на датчика на 20 cm от челото му. Качи BinGauge и погледни първата колона на 115200 baud. Търси стабилно показание около 20 cm.

3. Измери празната кутия и желаното най-високо ниво. Попълни EMPTY_CM и FULL_CM. Остави няколко сантиметра свободно пространство и качи пак.

> [!IMPORTANT]
> Не свързвай 5-волтовия ECHO директно към ESP32-S3. В този проект работим само с UNO.

## Как се измерва разстояние

![Как се измерва разстояние](../../assets/maps/timing-bg.svg)

Изпращаш кратък импулс на TRIG. Датчикът излъчва ултразвук, а ширината на ECHO съответства на времето за отиване и връщане. Приблизително 343 m/s са 0,0343 cm/µs. Делиш на две за еднопосочното разстояние. Затова използваме µs / 58.

<img src="../../assets/photos/sonar.jpg" width="270" alt="Примерен HC-SR04. При наклонена повърхност отражението може да се отклони. Текстилът често поглъща част от сигнала.">

Примерен HC-SR04. При наклонена повърхност отражението може да се отклони. Текстилът често поглъща част от сигнала.

### Три контролни точки

При EMPTY_CM = 40 и FULL_CM = 6 използваме 100 × (40 − d) / 34. При 40, 23 и 6 cm резултатите са съответно 0%, 50% и 100%. За кутия с променлива ширина процентът описва височината.

> [!IMPORTANT]
> При 10 cm чуваш сигнал през 2 s. На 12 cm той остава включен, при 16 cm спира. При липса на ехо pulseIn приключва след около 25 ms и виждаш INVALID.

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

[← Колко време е светло на рафта?](light.md)   ·   [→ Макет на бариера с брояч](gate.md)

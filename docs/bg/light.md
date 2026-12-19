# 01 · Колко време е светло на рафта?

[Съдържание](README.md) · [English](../en/light.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Дневник на светлината

**Избери рафт за разсад или работно бюро. Уредът натрупва секундите над избран праг на светлина. Първо калибрирай на място.**

![Дневник на светлината](../../assets/maps/light-bg.svg)

_Maker UNO, фоторезистор PGM5526, 4,7 kΩ, макетна платка и три M-M проводника._

### Сглоби делителя на напрежение

1. При изключен USB постави двата крака на фоторезистора в B5 и B7. Постави резистора в D7 и D9. Няма поляритет. Съединението в ред 7 е сигналът.

2. Свържи 5V към A5 на макетната платка, извода A0 на UNO към гнездо A7, GND към A9. A5 тук е гнездо от ред 5, а аналоговият вход на UNO е A0.

3. Качи LightWatch. Отвори Serial Monitor на 115200. Закрий датчика с карта и освети с настолна лампа. Първото число трябва да расте при повече светлина.

> [!IMPORTANT]
> Резултатът показва време над локален праг. За измерване в луксове ще ти трябва калибриране с еталонен уред.

## От напрежение до секунди

<img src="../../assets/photos/ldr.jpg" width="270" alt="Светлочувствителната писта променя съпротивлението си. При по-силна светлина съпротивлението намалява и напрежението на A0 расте.">

Светлочувствителната писта променя съпротивлението си. При по-силна светлина съпротивлението намалява и напрежението на A0 расте.

### Изчисли какво очакваш

При 5 V захранване напрежението е 5 × 4700 / (Rldr + 4700). Ако Rldr е 4700 Ω, A0 получава около 2,5 V. При стандартната опора 10-битовият АЦП връща число около 512 от общо 1024 възможни кода.

### Калибрирай с две измервания

Вземи по десет показания при слаба и силна светлина. Подреди всяка група и усредни двете средни числа. При резултати 200 и 800 избери OFF_LEVEL = 440 и ON_LEVEL = 560, на 40% и 60% от разликата. Редактирай константите и качи отново.

```text
710,1,12
305,0,12
```

Първият ред означава ADC 710, светло, общо 12 секунди. Вторият показва спряно броене. Задръж вградения бутон D2 за 0,2 s и провери нулирането. При постоянни 0 или 1023 изключи захранването и провери двата крака и ред 7.

> [!IMPORTANT]
> Задача. Пусни лампата за 30 s, изключи за 10 s и включи за още 15 s. Очаквай около 45 s. Рестартът изчиства брояча.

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

[← Подготовка на работното място](start.md)   ·   [→ Колко е пълна кутията?](bin.md)

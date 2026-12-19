# 03 · Макет на бариера с брояч

[Съдържание](README.md) · [English](../en/gate.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Бариера за настолен макет

**Натискаш бутон, рамото се повдига за три секунди и броячът записва един цикъл. Използвай само леко хартиено рамо с дължина около 6 cm.**

![Бариера за настолен макет](../../assets/maps/gate-bg.svg)

_Maker UNO, позиционно серво FS90, гнездо с ключ, 4 × AA NiMH по 1,2 V, M-M проводници и изолирани клеми. FS90R се върти непрекъснато и не е подходящо._

1. Изключи USB и ключа на гнездото. Намери сигнал, плюс и маса по документацията на сервото. Проводниците на конкретната партида имат предимство пред цветовете на схемата.

2. Свържи сигнала към D9. Съедини минуса на пакета, масата на сервото и GND на UNO в обща клема. В отделна клема свържи плюса на пакета само към плюса на сервото. Изолирай всички открити проводници.

3. Качи Gate през USB. Закрепи корпуса без рамо. Включи пакета и натисни D2. След проверката изключи двете захранвания, закрепи хартиеното рамо и повтори опита.

> [!IMPORTANT]
> Не захранвай сервото от GPIO. При бръмчене без движение изключи пакета веднага. Макетът няма защита от препятствия и не управлява истинска врата.

## Едно натискане, един цикъл

![Едно натискане, един цикъл](../../assets/maps/debounce-bg.svg)

Входът D2 има вътрешен резистор към положителното захранване. Свободният бутон дава HIGH. Натиснатият го свързва към GND и четеш LOW. Контактите отскачат механично и създават няколко бързи прехода.

### Как кодът отсява отскока

При промяна на raw записваме нов кандидат и неговото начално време. Приемаме го след 35 ms без промяна. Само потвърдено натискане при затворено рамо започва цикъл. При задържане не се появява нов преход.

<img src="../../assets/photos/servo.jpg" width="270" alt="Показан е SG90 за ориентация как изглежда микросерво. Проектът използва FS90. Командите 1300 и 1700 µs са начални позиции, ъгълът зависи от механиката.">

Показан е SG90 за ориентация как изглежда микросерво. Проектът използва FS90. Командите 1300 и 1700 µs са начални позиции, ъгълът зависи от механиката.

> [!IMPORTANT]
> Тест. Задръж D2 за 5 s. Очаквай OPEN,1 и един CLOSED. Отпусни, изчакай 0,1 s и натисни за OPEN,2. Ако UNO се рестартира, изключи всичко и провери общата маса и разделянето на захранванията.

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

[← Колко е пълна кутията?](bin.md)   ·   [→ Температурен дневник по USB](logger.md)

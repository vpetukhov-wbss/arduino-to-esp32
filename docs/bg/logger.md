# 04 · Температурен дневник по USB

[Съдържание](README.md) · [English](../en/logger.md) · [PDF](../../output/pdf/Arduino-ESP32-BG.pdf)

## Температурен дневник по USB

**Постави сондата до входа за въздух на сървърен шкаф. Сравни стойностите в покой и под товар. Остави електрониката на сухо, далеч от вентилатори и захранващи клеми.**

![Температурен дневник по USB](../../assets/maps/probe-bg.svg)

_Maker UNO, трипроводна сонда DS18B20, резистор 4,7 kΩ, макетна платка, M-M проводници. Библиотеки OneWire и DallasTemperature._

1. При изключен USB свържи 5V към A5, D4 към A7 и GND към A9. Постави резистора между C5 и C7. Той държи линията DATA висока, когато никой не я дърпа към маса.

2. Свържи VDD към E5, DQ към E7 и GND към E9. При многожилен кабел използвай клеми и твърди джъмпери. Не оставяй свободни жички между редовете.

3. Качи SerialProbe. След около 2,8 s очаквай първия ред с температура. Затопли металната част с длан. Изчакай няколко проби и виж посоката на промяната.

> [!IMPORTANT]
> При посочената сонда търговецът описва червен VCC, жълт DATA и черен или бял GND. Провери конкретната партида преди включване.

[DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf) · [1-Wire · Erelement](https://erelement.com/shop/one-wire-temp/)

## Защо изчакваме 800 ms

<img src="../../assets/photos/probe.jpg" width="270" alt="Сонда с три проводника. Вътре има цифров датчик. При този модел използваме отделен проводник за захранване.">

Сонда с три проводника. Вътре има цифров датчик. При този модел използваме отделен проводник за захранване.

### Команда, изчакване, отчитане

При 12 бита преобразуването на DS18B20 може да отнеме до 750 ms. setWaitForConversion(false) освобождава loop() след командата. pending показва дали има започнала проба. Кодът чете след 800 ms и започва следващото измерване две секунди след предишния старт.

```text
uptime_ms,temp_c,status
2800,21.50,OK
4800,21.62,OK
6800,,FAULT
```

При липсващ датчик библиотеката може да върне −127 °C. Филтърът приема само физическия диапазон −55 до 125 °C. Празната колона при FAULT запазва реда и не изкривява статистиката със стойност 0.

### Провери повредата умишлено

Изключи захранването, махни DATA и включи отново. Потърси FAULT след първия цикъл. Изключи, върни връзката и рестартирай. Ако виждаш постоянно 85 °C на бюрото, провери захранването и изчакването след командата. 85 °C е и началната стойност на регистъра.

> [!IMPORTANT]
> Двете цифри след точката са формат. За оригиналния DS18B20 стъпката при 12 бита е 0,0625 °C, а специфицираната точност е ±0,5 °C в диапазона −10 до +85 °C. Съвместимите сонди може да се различават.

[DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf)

[firmware/SerialProbe/SerialProbe.ino](../../firmware/SerialProbe/SerialProbe.ino)

```cpp
#include <OneWire.h>
#include <DallasTemperature.h>
OneWire bus(4);
DallasTemperature probe(&bus);
unsigned long lastStart;
bool pending = false;

void setup() {
  Serial.begin(115200);
  probe.begin();
  probe.setWaitForConversion(false);
  Serial.println(F("uptime_ms,temp_c,status"));
}

void loop() {
  unsigned long now = millis();
  if (!pending && now - lastStart >= 2000) {
    probe.requestTemperatures();
    lastStart = millis();
    pending = true;
    return;
  }
  if (!pending || now - lastStart < 800) return;
  pending = false;
  float c = probe.getTempCByIndex(0);
  Serial.print(now);
  Serial.print(',');
  if (c >= -55 && c <= 125) {
    Serial.print(c, 2);
    Serial.println(F(",OK"));
  } else {
    Serial.println(F(",FAULT"));
  }
}
```

## Запиши измерванията в CSV

### Пробен файл без свързана платка

Използвай Python 3.10 или по-нова версия. Отвори терминал в основната папка. Командите са за Bash на macOS или Linux. В Windows използвай PowerShell командите по-долу.

```text
cd host/logger
python3 -m venv .venv
source .venv/bin/activate
python capture.py - sample-run.csv < sample.txt
python -m pip install -r requirements.txt
python -m serial.tools.list_ports
python capture.py /dev/cu.usbserial-1234 run01.csv
```

### Windows PowerShell

```text
cd host/logger
py -3 -m venv .venv
Get-Content sample.txt | .venv\Scripts\python.exe capture.py - test.csv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m serial.tools.list_ports
.venv\Scripts\python.exe capture.py COM5 run01.csv
```

Затвори Serial Monitor и замени примерния порт със своя. Спри с Ctrl+C. При повторно стартиране избери ново име за файла. Скриптът отваря файла в режим x, за да запази старите записи.

### Провери CSV

Тестът дава заглавие и четири реда. В третия ред данни полето temp_c е празно. utc е времето на получаване на компютъра, uptime_ms е времето от старта на платката. При отваряне на порта UNO може да се рестартира.

> [!IMPORTANT]
> Задача. Запиши по пет минути при свободен и натоварен компютър. Сравни средните само на редовете OK и преброй отделно FAULT. Запиши и позицията на сондата.

[Python 3](https://www.python.org/downloads/) · [pySerial](https://pyserial.readthedocs.io/en/latest/tools.html)

[host/logger/capture.py](../../host/logger/capture.py)

```python
"""Write a new, UTC-stamped CSV, leaving invalid readings blank."""
import csv
import math
import sys
from datetime import datetime, timezone


def parse(line):
    parts = line.strip().split(",")
    if len(parts) != 3:
        return None
    ms, value, status = parts
    if not ms.isascii() or not ms.isdigit() or len(ms) > 10:
        return None
    if status == "FAULT" and not value:
        return ms, "", status
    try:
        c = float(value)
    except ValueError:
        return None
    if status != "OK" or not math.isfinite(c) or not -55 <= c <= 125:
        return None
    return ms, f"{c:.2f}", status


def capture(lines, output):
    writer = csv.writer(output)
    writer.writerow(["utc", "uptime_ms", "temp_c", "status"])
    for line in lines:
        row = parse(line)
        if row:
            writer.writerow([datetime.now(timezone.utc).isoformat(), *row])
            output.flush()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("python capture.py PORT|- NEW_FILE.csv")
    try:
        with open(sys.argv[2], "x", newline="", encoding="utf-8") as out:
            if sys.argv[1] == "-":
                capture(sys.stdin, out)
            else:
                import serial
                with serial.Serial(sys.argv[1], 115200, timeout=5) as port:
                    def read_port():
                        while True:
                            yield port.readline().decode("ascii", "replace")
                    capture(read_port(), out)
    except KeyboardInterrupt:
        pass
```

[← Макет на бариера с брояч](gate.md)   ·   [→ Термометър с OLED екран](panel.md)

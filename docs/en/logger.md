# 04 · A USB temperature logger

[Contents](README.md) · [Български](../bg/logger.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## A USB temperature logger

**Place the probe near the intake of a server cabinet. Compare readings at idle and under load. Keep the electronics dry, clear of fans and power terminals.**

![A USB temperature logger](../../assets/maps/probe-en.svg)

_Maker UNO, three-wire DS18B20 probe, 4.7 kΩ resistor, breadboard and M-M jumpers. Install OneWire and DallasTemperature._

1. With USB disconnected, wire 5V to A5, D4 to A7 and GND to A9. Insert the resistor across C5 and C7. It holds DATA high whenever no device pulls the line low.

2. Connect VDD to E5, DQ to E7 and GND to E9. Use connectors and solid jumpers for stranded cables. Leave no stray strands between rows.

3. Upload SerialProbe. Expect the first temperature row after about 2.8 s. Warm the metal tip in your palm. Watch the trend over several readings.

> [!IMPORTANT]
> For the linked probe the seller lists red VCC, yellow DATA and black or white GND. Check the actual batch before powering it.

[DS18B20 · PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf) · [1-Wire · Erelement](https://erelement.com/shop/one-wire-temp/)

## Why wait 800 ms?

<img src="../../assets/photos/probe.jpg" width="270" alt="A three-wire probe contains a digital sensor. This build uses a dedicated supply conductor.">

A three-wire probe contains a digital sensor. This build uses a dedicated supply conductor.

### Request, wait, read

A DS18B20 conversion at 12 bits can take up to 750 ms. setWaitForConversion(false) releases loop() after the request. The pending flag marks a conversion in progress. Read after 800 ms and start the next measurement two seconds after the previous start.

```text
uptime_ms,temp_c,status
2800,21.50,OK
4800,21.62,OK
6800,,FAULT
```

A missing probe may produce the library sentinel −127 °C. The filter only accepts the device range of −55 to 125 °C. An empty field for FAULT preserves the row without introducing a false zero into statistics.

### Reproduce a fault

Power off, remove DATA and power up. Look for FAULT after the first cycle. Power off, reconnect and restart. For persistent readings of 85 °C on a desk, check power and conversion timing. The temperature register also powers up at 85 °C.

> [!IMPORTANT]
> Two decimals are a display format. A genuine DS18B20 has a 0.0625 °C step at 12 bits, with specified accuracy of ±0.5 °C from −10 to +85 °C. Compatible probes can differ.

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

## Save the readings as CSV

### Sample file without a board

Use Python 3.10 or later. Open a terminal in the repository root. These commands use Bash on macOS or Linux. Windows PowerShell commands follow below.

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

Close Serial Monitor and replace the example port with your own. Stop with Ctrl+C. Use a new filename next time. Exclusive creation mode x protects existing logs.

### Verify the CSV

The sample produces a header and four rows. The third data row has an empty temp_c. The computer records utc at reception, while uptime_ms measures time since board startup. Opening the port can reset the UNO.

> [!IMPORTANT]
> Exercise. Record five minutes each at idle and under load. Compare averages of OK rows, count FAULT separately and record the probe position.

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

[← A tabletop gate with a counter](gate.md)   ·   [→ An OLED thermometer](panel.md)

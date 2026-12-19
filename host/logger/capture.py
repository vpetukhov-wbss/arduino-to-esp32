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

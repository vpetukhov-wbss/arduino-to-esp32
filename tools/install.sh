#!/usr/bin/env bash
set -euo pipefail
url=https://espressif.github.io/arduino-esp32/package_esp32_index.json
arduino-cli core update-index --additional-urls "$url"
arduino-cli core install arduino:avr@1.8.6
arduino-cli core install esp32:esp32@3.3.8 --additional-urls "$url"
arduino-cli lib install --no-deps "OneWire@2.3.8" "DallasTemperature@3.9.0" \
  "Servo@1.2.2" "Adafruit BusIO@1.17.4" "Adafruit GFX Library@1.12.6" \
  "Adafruit SSD1306@2.5.16" "PubSubClient@2.8.0"

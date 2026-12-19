#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
for app in LightWatch BinGauge Gate SerialProbe BusScan Panel Station Publisher; do
  case "$app" in
    LightWatch|BinGauge|Gate|SerialProbe) board=arduino:avr:uno ;;
    *) board=esp32:esp32:esp32s3:FlashSize=16M,PSRAM=opi ;;
  esac
  echo ">>> $app ($board)"
  "${ARDUINO_CLI:-arduino-cli}" compile --jobs 4 --fqbn "$board" "firmware/$app"
done

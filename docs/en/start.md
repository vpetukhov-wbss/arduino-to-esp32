# 00 · Setting up the bench

[Contents](README.md) · [Български](../bg/start.md) · [PDF](../../output/pdf/Arduino-ESP32-EN.pdf)

## Where to begin

**First measure how long a shelf receives light. By the end you can check your home server cabinet temperature in a browser and keep a CSV history.**

<img src="../../assets/photos/uno.jpg" width="40%" alt="Arduino UNO"> <img src="../../assets/photos/esp2.jpg" width="40%" alt="ESP32-S3">

_A classic UNO R3 on the left and an ESP32-S3 board on the right. These photographs show board families. Check the product links and the labels on your own board for the exact variants._

### One bench, eight projects

1. Extract the entire package. Open each .ino file inside the matching folder in firmware. Run commands from the repository root unless told otherwise.

2. Start with 01–04 for analog inputs, pulses, motion and serial data. Disconnect power and take down the previous circuit before starting another build.

3. Projects 05–08 reuse one probe. Run 06 and 07 together. Project 08 replaces the firmware from 06. Two stations are needed to run both network versions simultaneously.

> [!IMPORTANT]
> With no hardware, try the simulation in 07 and the sample file in 04. Photos show components. The wiring maps are original drawings and expected readings are examples.

## Shopping list

The merchant in each row is a direct link. Buy one unit or one listed pack per row. The two 4.7 kΩ entries give you two resistors in total.

| Project | Part or pack | Shop | EUR |
| --- | --- | --- | --- |
| 01 | Cytron Maker UNO · 3408 | [Erelement](https://erelement.com/shop/maker-uno/) | 9.51 |
| 01 | USB-A → Micro-B · 2811 | [Erelement](https://erelement.com/shop/micro-usb-cable-1m/) | 1.69 |
| 01 | Breadboard 400 · 2474 | [Erelement](https://erelement.com/shop/breadboard-400/) | 3.00 |
| 01 | 40 × M-M · 20 cm | [Erelement](https://erelement.com/shop/wires-kit-40-m-m/) | 3.30 |
| 01 | LDR · PGM5526 | [Vikiwat](https://vikiwat.com/photoresistor-pgm5526-100mw-150vdc-540nm) | 0.97 |
| 01 | 4.7 kΩ · 1/4 W · 127504 | [Vikiwat](https://vikiwat.com/rezistor-47-kohm-250mw-5-vagleroden) | 0.13 |
| 02 | HC-SR04 · 2154 | [Erelement](https://erelement.com/shop/hc-sr04/) | 3.00 |
| 02 | 40 × M-F · 20 cm | [Erelement](https://erelement.com/shop/wires-kit-40-m-f/) | 3.30 |
| 03 | FEETECH FS90 | [Erelement](https://erelement.com/shop/feetech-fs90/) | 4.60 |
| 03 | AA × 4 · holder · ON/OFF | [Erelement](https://erelement.com/shop/holder-aa-4/) | 2.05 |
| 03 | 4 × NiMH AA · 1.2 V | [Vikiwat](https://vikiwat.com/rechargeable-battery-1-2v-2100mah-aa.html) | 14.27 |
| 04 | DS18B20 · 1-Wire · 1 m | [Erelement](https://erelement.com/shop/one-wire-temp/) | 3.30 |
| 04 | 4.7 kΩ · 1/4 W · 127504 | [Vikiwat](https://vikiwat.com/rezistor-47-kohm-250mw-5-vagleroden) | 0.13 |
| 05 | Waveshare ESP32-S3 N16R8 · 3401 | [Erelement](https://erelement.com/shop/esp32-s3-dev-kit-n16r8/) | 12.15 |
| 05 | USB-A → USB-C · 3125 | [Erelement](https://erelement.com/shop/usb-c-cable-1m/) | 2.64 |
| 05 | SSD1306 · 128 × 32 · 3054 | [Erelement](https://erelement.com/shop/oled-091-blue/) | 7.50 |
|  | Total |  | 71.54 |

> [!IMPORTANT]
> Listing prices checked on 19 December 2026. Shipping, tools, connectors, a NiMH charger and adapters are excluded. Some prices came from indexed listings. Check stock, minimum quantities and checkout totals.

## What to order first

| Build | Shopping list groups | EUR |
| --- | --- | --- |
| Light exposure counter | 01 | 18.60 |
| All four UNO builds | 01 + 02 + 03 + 04 | 49.25 |
| ESP32-S3 and OLED add-on | 05 | 22.29 |
| Entire course except the gate | 01 + 02 + 04 + 05 | 50.62 |
| All projects | 01–05 | 71.54 |

### Check the connectors before ordering

M-M wires have two male ends. Use them between UNO sockets and the breadboard. An M-F lead has a socket for a module pin and a male end for the breadboard. Look for an ESP32-S3 with soldered headers. If the headers come loose, arrange assembly or choose a fitted version with the same pinout.

On a USB-C-only Mac use a data hub or USB-C to USB-A adapter. A data-capable C-C cable also works for the second board. Remove any cables you already own from the order.

### Bring from home

Find a flat-bottomed box, ruler, opaque card, paper arm, tape and insulated connectors for stranded wires. For 03 prepare four matching charged AA NiMH cells and a suitable charger. For the network projects use a private 2.4 GHz Wi-Fi network.

Connectors are also excluded. Use separate positive and ground connectors in 03 and up to three for the probe in 04. Match the connectors to the wire gauge. Use suitable adapters for thin strands.

[USB-C → USB-A](https://erelement.com/shop/usb-c-otg-cable/) · [USB-C → USB-C](https://erelement.com/shop/usb-c-usb-c-cable-1m/) · [UNI-T UT33D+](https://vikiwat.com/multitset-ut33d-tsifrov-lcd-vdc-vac-adc-ohm-uni-t) · [WAGO 221-413](https://vikiwat.com/terminal-quick-splice-02-4-mm2-trible-wago-221-413) · [AA NiMH · Vikiwat](https://vikiwat.com/zariadni-za-akumulatorni-baterii?showStoreAvailable=1)

## Five holes, one connection

<img src="../../assets/photos/bread.jpg" width="270" alt="The underside of a breadboard. Each short metal strip joins five sockets. One strip has been removed in the photo.">

The underside of a breadboard. Each short metal strip joins five sockets. One strip has been removed in the photo.

### Check continuity with all power removed

1. Locate the centre trench. A7, B7, C7, D7 and E7 share one node. F7 to J7 form a different node across the trench. A7 and A8 are on different rows. Our maps use only the A–E group.

2. If using a meter, plug black into COM and red into VΩ. Select continuity. Touch the probes together, then test A7–E7 and A7–F7 on a bare board. Only the first socket pair should have continuity.

3. Set the meter to Ω and measure a loose resistor. For 4.7 kΩ with 5% tolerance expect 4.465–4.935 kΩ. Look for yellow, violet, red and gold bands.

> [!IMPORTANT]
> For voltage, choose DC volts with black on GND and red on the test point. Never put a meter in A or mA mode across a supply. Keep mains voltage off the bench.

[Adafruit · Breadboard](https://learn.adafruit.com/lesson-0-getting-started/breadboard) · [Adafruit · Multimeters](https://learn.adafruit.com/multimeters/overview)

## From a sketch to the first reading

**Connect just the Maker UNO with a data cable. The port that appears will help you identify the board in the next projects.**

![From a sketch to the first reading](../../assets/maps/uno-en.svg)

### Arduino IDE 2 · macOS / Windows / Linux

1. Download Arduino IDE below. On macOS open the disk image and drag the app into Applications. On Windows run the installer. On Linux choose the package for your system.

2. Open Tools → Board → Boards Manager. Find Arduino AVR Boards by Arduino and install 1.8.6. Select Tools → Board → Arduino AVR Boards → Arduino Uno.

3. Compare Tools → Port before and after connecting USB. Pick the new port, such as /dev/cu.usbserial-… or COM5. If nothing changes, try another data cable.

4. Unplug USB, build circuit 01 and reconnect. Use File → Open to select LightWatch.ino. The Verify check mark compiles the program. The Upload arrow writes it to flash.

5. Open Tools → Serial Monitor and choose 115200 baud. Project 01 prints three numbers each second. Close external programs using the port before another upload.

> [!IMPORTANT]
> For an original UNO R3 use its matching USB cable. For 01 and 03 add a normally open push-button between D2 and GND. In 02 you can read the fill percentage over USB without sound.

[Arduino IDE](https://www.arduino.cc/en/software/) · [Arduino UNO R3](https://docs.arduino.cc/tutorials/uno-rev3/getting-started) · [Cytron Maker UNO · p. 6](https://cdn.cytron.io/makeruno/Maker_UNO_Starter_Kit_Module.pdf#page=6)

## Inside the microcontroller

### What happens at reset

At startup the Arduino runtime prepares the hardware, runs setup() once, then repeatedly calls loop(). A local variable in loop() is recreated on every call. Global and static variables keep their values between calls until reset.

### Where the data lives

The ATmega328P has 2 KB of SRAM for variables, buffers, dynamic memory and the stack. The compiler reports static usage. Each active nested call and its local data also need space. A 500-element array of four-byte floats would take 2,000 bytes. This is why project 04 streams samples to a computer.

### Timing without pausing

```text
uint32_t now = millis();
if (uint32_t(now - last) >= 1000) {
  last = now;
  sample();
}
```

This is a fragment. Declare last outside loop() and replace sample() with an action. A 32-bit counter wraps after about 49.7 days. With last = 4,294,967,280 and now = 34, subtraction modulo 2³² gives 50 ms. Compare elapsed time and check it frequently.

> [!IMPORTANT]
> delay(1000) suspends the current code for a second. In 03 this would miss short presses. In 05 a pause is acceptable because the display only shows a slowly changing temperature.

[Arduino UNO R3](https://docs.arduino.cc/tutorials/uno-rev3/getting-started) · [Arduino · millis()](https://docs.arduino.cc/language-reference/en/functions/time/millis/)

## Libraries and versions

In Arduino IDE open Tools → Manage Libraries. Search by exact name, select a version and click Install. Use these versions to reproduce the checked build.

| Core or library | Version | Build |
| --- | --- | --- |
| Arduino AVR Boards | 1.8.6 | 01–04 |
| esp32 · Espressif Systems | 3.3.8 | 05, 06, 08 |
| Servo · Arduino | 1.2.2 | 03 |
| OneWire · Paul Stoffregen | 2.3.8 | 04, 05, 06, 08 |
| DallasTemperature | 3.9.0 | 04, 05, 06, 08 |
| Adafruit BusIO | 1.17.4 | 05 |
| Adafruit GFX Library | 1.12.6 | 05 |
| Adafruit SSD1306 | 2.5.16 | 05 |
| PubSubClient · Nick O’Leary | 2.8.0 | 08 |

### Automated terminal setup

With Arduino CLI installed, run these commands from the repository root in Bash. On Windows you can use Git Bash. The script installs both cores and the libraries. The ESP32 package needs substantial free disk space.

```text
bash tools/install.sh
bash tools/build.sh
```

Arduino AVR Boards alone covers the first two projects. The ESP32 examples use WiFi, Wire, WebServer and FreeRTOS from the board core. For 05 install BusIO before GFX and SSD1306.

> [!IMPORTANT]
> For a “No such file or directory” error, match the #include name to the compiler's library selection. A separate library with a similar name can shadow the board's built-in version.

[Arduino CLI](https://arduino.github.io/arduino-cli/) · [ESP32 · Arduino IDE](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)

[→ How long is the shelf in light?](light.md)

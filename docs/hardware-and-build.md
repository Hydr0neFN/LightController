**English** · [繁體中文](hardware-and-build.zh-TW.md)

# Hardware, PCB history and build details

Back to [README](../README.md).

## Key components

| Component | Role |
|---|---|
| ESP32-C3 Super Mini | MCU, WiFi, HomeKit bridge |
| CH224K | USB-C PD sink controller (5V/9V/12V/15V/20V negotiation) |
| AP63205WU | Buck converter, PD/DC rail → 5V for MCU |
| SN74LVC1T45 | 3.3V → 5V level shifter for NeoPixel DIN |
| IRFZ44N × 2 | Low-side N-MOSFETs for LED strip channels |
| UCC2742x | Dual gate driver for MOSFET channels. The BOM leaves the suffix open; the firmware treats PWM duty as brightness, so fit the non-inverting UCC27424 ([TI datasheet](https://www.ti.com/lit/ds/symlink/ucc27425.pdf): UCC27423 inverts) |

## Power input (designed around 24V)

- **USB-C PD** via CH224K — negotiates 5V/9V/12V/15V/20V from a PD source
- **DC barrel jack** — direct input (e.g. 12/24V wall adapter), bypasses PD negotiation
- **Terminal block** — direct input if the user has a PSU input, bypasses PD negotiation

## Outputs

All outputs share the same power rail, VIN. That includes the supply pin of the NeoPixel connector (J6 pin 1), so it carries 12 or 24 V when the board is fed that. The three inputs share the USB-C VBUS net, ahead of an SS54 diode, so a barrel-jack or terminal voltage also appears on the USB-C socket.

- **Channel A** — PWM-dimmed LED strip (low-side MOSFET, enable gate)
- **Channel B** — PWM-dimmed LED strip (low-side MOSFET, enable gate)
- **NeoPixel** — addressable RGB string via level-shifted DIN (SN74LVC1T45)

## PCB history

The PCB was originally designed by [Andrei (ihoneypot)](https://github.com/ihoneypot) as a basic LED controller. I modified the design to add:

- USB-C PD input with CH224K voltage negotiation
- DC barrel jack input as alternative power source
- ESP8266 → ESP32-C3 Super Mini swap (HomeKit-capable, smaller footprint)
- Unified power routing: three input paths merged to one rail, split to two LED strip outputs + NeoPixel output
- 3.3V→5V level shifter for NeoPixel data line

## PD status — not working

The CH224K PD negotiation circuit is disabled (`ENABLE_PD 0` in config). During bringup we burned several CH224K chips and found, through debugging:

- The 1kΩ resistor from VBUS to VDD drops everything above the chip's 3.0–3.6 V supply. At 20V: (20 − 3.3)²/1000 = 0.28 W. The first resistor was an 0603, rated 0.10 W ([Vishay CRCW](https://www.vishay.com/docs/20035/dcrcwe3.pdf)), too small for that. It burned and took the CH224K with it, because the chip forms a voltage divider together with that resistor. Andrei traced the fault. The 0805 fitted now (0.125 W) is temporary and still under-rated for 15V (0.14 W) and 20V.
- D+/D-: [WCH's CH224 datasheet](https://www.wch-ic.com/products/CH224.html) says that to use PD only, disconnect the chip's DP/DM from the USB-C connector and short them to each other. The committed board file still routes them to the connector.
- The USB-C connector requires careful reflow; loose joints cause intermittent communication.

Fixes needed for a future revision:

- Replace the temporary 0805 with a resistor rated 1 W or more (recommended)
- Short D+/D- on the CH224K side, remove the data line routing from the USB-C connector
- The firmware PD controller (`PDController.h`) is implemented but untested on hardware; the hardware has to be fixed before it can be tested end to end

**The committed board file differs from this account.** In `pcb/LEDController.kicad_pcb` the CH224K VDD pin sits on the 3.3 V net and there is no 1 kΩ resistor to VBUS (R1–R3 are the CFG series resistors). Either the files were changed after the boards that burned, or the built board differs from them. Check this before you order.

## Repo layout

```
├── src/
│   ├── main.cpp           # Setup, loop, serial commands, status LED
│   ├── config.h.example   # Configuration template (copy to config.h)
│   ├── Lights.h           # DimmableChannel + NeoStrip HomeKit services
│   ├── PDController.h     # CH224K PD voltage negotiation driver
│   └── StatusReporter.h   # MQTT publisher + JSON status builder
├── pcb/                   # KiCad 10 design files
│   ├── LEDController.kicad_sch   # Schematic
│   ├── LEDController.kicad_pcb   # PCB layout
│   ├── LEDController.kicad_pro   # Project file
│   ├── LEDController.csv         # BOM
│   ├── LEDController.pretty/     # Custom footprints (ESP32-C3 module, UCC27423)
│   ├── LedPannel.pretty/        # Custom footprints (PowerDI diode, inductor)
│   └── Prod/                    # Old Gerbers of the original 2021 board, not of this design
└── platformio.ini
```

## Pin map

| GPIO | Function |
|---|---|
| 0 | CH B PWM (strapping pin) |
| 1 | CH A PWM |
| 2 | CH A enable |
| 3 | CH B enable |
| 4 | NeoPixel DIN |
| 5 | CH224K CFG1 |
| 6 | CH224K CFG3 |
| 7 | CH224K CFG2 |
| 8 | Status LED (boot strapping) |
| 21 | CH224K PG (Power Good) |

## Dependencies

| Library | Version | Purpose |
|---|---|---|
| [HomeSpan](https://github.com/HomeSpan/HomeSpan) | ≥2.1.0 | HomeKit accessory framework |
| [PubSubClient](https://github.com/knolleary/pubsubclient) | ≥2.8 | MQTT client |

## Credits

- **PCB base design** — [Andrei (ihoneypot)](https://github.com/ihoneypot)
- **Modifications, firmware, bringup** — [Yu-I (Hydr0neFN)](https://github.com/Hydr0neFN)

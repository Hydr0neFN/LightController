**English** · [繁體中文](README.zh-TW.md)

# LightController

A small orange board that puts two LED strips and one NeoPixel string into Apple Home, on an ESP32-C3 Super Mini. It also has a USB-C PD input that burned out several negotiation chips. The cause has been found; until the fix is in, that input is switched off.

<img width="460" alt="The assembled orange PCB: USB-C, barrel jack and screw terminals on the edges, an ESP32-C3 Super Mini module with its LEDs lit" src="docs/img/board.png" />

A school project for "Year 1 Period 4, Power up Yourself" at Hanze University of Applied Sciences, Groningen. [Andrei (ihoneypot)](https://github.com/ihoneypot) drew the original board; I added the PD input, barrel jack, ESP32-C3 and NeoPixel output, wrote the firmware and did the bring-up. The repo is archived.

## Before you connect anything

These follow from the netlist in [`pcb/LEDController.kicad_pcb`](pcb/LEDController.kicad_pcb).

- **The barrel jack and power terminal share a net with USB-C VBUS.** Power them at 12 V and that voltage is also on the USB-C socket's power pins. Do not plug anything into that socket then.
- **The NeoPixel connector's power pin is the input rail, not 5 V.** Only the data line is 5 V. Feed the board 12 V and a 5 V NeoPixel string gets 12 V.
- **`pcb/Prod/` is out of date.** Those Gerbers are from the original 2021 board (28 × 24 mm, no PD, no USB-C, no NeoPixel). Export new ones from the KiCad file before ordering.

## How it is wired

```mermaid
flowchart TD
    IN["USB-C · barrel · terminal"] -->|"one net, then a diode"| V(("VIN"))
    V --> S["LED strips A and B"]
    V -->|"power"| N["NeoPixel string"]
    V --> B["AP63205 buck, 5 V"]
    B --> E["ESP32-C3"]
    E -->|"PWM + enable"| D["UCC2742x gate driver"]
    D -->|"low-side MOSFETs"| S
    E -->|"data, shifted to 5 V"| N
```

## What it does

- In the Home app: a bridge with two dimmable lights (channel A and B) and one colour light (the NeoPixel string, one colour for all pixels). [HomeSpan](https://github.com/HomeSpan/HomeSpan) does the HomeKit part.
- A web log at `http://<device-ip>/status`.
- Over serial: `@J` prints the state as JSON, `@V0` to `@V4` picks the PD voltage, `?` lists HomeSpan's own commands.
- Optional MQTT: status JSON on `lightctrl/status` every 10 s, voltage commands on `lightctrl/cmd/voltage`.
- Over-the-air updates through HomeSpan. Change the default OTA password.

## Why the PD input is off

The CH224K negotiates the voltage with a USB-C charger and is fed through a 1 kΩ resistor from VBUS. The chip holds its supply pin near 3.3 V, so the resistor takes the rest: 16.7 V at a 20 V contract, which is 0.28 W. The first resistor we fitted was an 0603, too small for that: it is rated 0.10 W. It burned, and it took the CH224K PD controller with it, because the chip forms a voltage divider together with that resistor. Andrei traced the fault.

![Power in the 1 kΩ resistor at each PD voltage: 0.14 W at 15 V and 0.28 W at 20 V are above even the 0805 rating of 0.125 W](docs/img/resistor-power.png)

The 0805 fitted now is temporary; a resistor rated 1 W or more is recommended. The firmware (`PDController.h`) has never run against working hardware; `ENABLE_PD 0` keeps it out of the way. [PD notes and PCB history](docs/hardware-and-build.md#pd-status--not-working), including a place where the committed board file does not match this story.

## Build

PlatformIO, board `nologo_esp32c3_super_mini`, on the [pioarduino](https://github.com/pioarduino/platform-espressif32) fork (Arduino-ESP32 3.3.9), because HomeSpan 2.1 needs core 3.3 or newer.

1. Copy `src/config.h.example` to `src/config.h`.
2. Set your Wi-Fi name and password, a HomeKit pairing code, the MQTT broker (or `ENABLE_MQTT 0`) and `NEOPIXEL_COUNT`.
3. Flash and watch:

```bash
pio run -t upload
pio device monitor
```

[Pin map, parts, dependencies and repo layout](docs/hardware-and-build.md).

## Credits

- **PCB base design**: [Andrei (ihoneypot)](https://github.com/ihoneypot)
- **Modifications, firmware, bring-up**: [Yu-I (Hydr0neFN)](https://github.com/Hydr0neFN)

## License

MIT, see [`LICENSE`](LICENSE).

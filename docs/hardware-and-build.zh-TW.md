[English](hardware-and-build.md) · **繁體中文**

# 硬體、PCB 沿革與建置細節

回到 [README](../README.zh-TW.md)。

## 主要元件

| 元件 | 角色 |
|---|---|
| ESP32-C3 Super Mini | MCU、WiFi、HomeKit 橋接器 |
| CH224K | USB-C PD sink 控制器（5V/9V/12V/15V/20V 協商） |
| AP63205WU | 降壓轉換器（Buck converter），PD/DC 電軌 → MCU 用的 5V |
| SN74LVC1T45 | 3.3V → 5V 電位轉換器，接 NeoPixel DIN |
| IRFZ44N × 2 | 低側 N-MOSFET，驅動 LED 燈條通道 |
| UCC2742x | 雙閘極驅動器，推動 MOSFET 通道。BOM 沒寫型號尾碼；韌體把 PWM 佔空比直接當亮度，所以要裝非反相的 UCC27424（[TI 規格書](https://www.ti.com/lit/ds/symlink/ucc27425.pdf)：UCC27423 是反相型） |

## 電源輸入（以 24V 為設計上限）

- **USB-C PD** 透過 CH224K — 跟 PD 供電端協商 5V/9V/12V/15V/20V
- **DC 圓孔插孔** — 直接輸入（例如 12/24V 插牆式變壓器），不經 PD 協商
- **端子台** — 手邊已經有 PSU 的話可直接接，不經 PD 協商

## 輸出

所有輸出共用同一條電源軌 VIN，NeoPixel 接頭的電源腳（J6 第 1 腳）也接在上面，板子吃 12 V 或 24 V，那支腳就是 12 V 或 24 V。三個輸入在 SS54 二極體之前跟 USB-C 的 VBUS 是同一條線，所以圓孔座或端子台的電壓也會出現在 USB-C 母座上。

- **Channel A** — PWM 調光 LED 燈條（低側 MOSFET、致能閘極）
- **Channel B** — PWM 調光 LED 燈條（低側 MOSFET、致能閘極）
- **NeoPixel** — 經電位轉換 DIN 的可定址 RGB 燈條（SN74LVC1T45）

## PCB 沿革

這塊 PCB 原本是 [Andrei (ihoneypot)](https://github.com/ihoneypot) 設計的基本款 LED 控制器。我改了設計，新增：

- 具備 CH224K 電壓協商的 USB-C PD 輸入
- DC 圓孔插孔輸入，可當替代電源
- ESP8266 換成 ESP32-C3 Super Mini（支援 HomeKit、佔板面積更小）
- 統一電源走線：三條輸入路徑併成一條電源軌，再分給兩組 LED 燈條輸出 + NeoPixel 輸出
- NeoPixel 資料線用的 3.3V→5V 電位轉換器

## PD 狀態 — 尚未正常運作

CH224K 的 PD 協商電路目前停用（設定中的 `ENABLE_PD 0`）。上電除錯時燒掉了好幾顆 CH224K 晶片，除錯後發現：

- VBUS 電壓扣掉晶片電源（3.0–3.6 V）之後，剩下的全由 VBUS 到 VDD 之間的 1kΩ 電阻吃掉。20V 時電阻功率為 (20 − 3.3)²/1000 = 0.28 W。第一顆用的是 0603，額定 0.10 W（[Vishay CRCW](https://www.vishay.com/docs/20035/dcrcwe3.pdf)），撐不住。電阻燒掉，CH224K 也跟著燒掉，因為晶片和這顆電阻組成分壓電路。故障原因是 Andrei 查出來的。現在焊的 0805（0.125 W）只是暫時用，跑 15V（0.14 W）和 20V 都還是不夠。
- D+/D-：[WCH 的 CH224 規格書](https://www.wch-ic.com/products/CH224.html)寫明，只用 PD 協定時，晶片的 DP/DM 要跟 USB-C 連接器斷開，並且彼此短接。repo 裡的電路板檔案目前仍然接到連接器。
- USB-C 連接器要仔細迴焊；虛焊會讓通訊斷斷續續。

下一版要修的：

- 建議把暫時用的 0805 換成額定 1 W 以上的電阻
- 在 CH224K 端把 D+/D- 短接，並把 USB-C 連接器過來的資料線走線拿掉
- 韌體的 PD 控制器（`PDController.h`）已經實作，但還沒在硬體上跑過 — 要先修好硬體，才能做端對端測試

**repo 裡的電路板檔案跟上面的經過不一致。** `pcb/LEDController.kicad_pcb` 裡，CH224K 的 VDD 腳接在 3.3 V 上，也沒有接到 VBUS 的 1 kΩ 電阻（R1–R3 是 CFG 的串聯電阻）。可能是燒板之後改過檔案，也可能實際做出來的板子跟檔案不同。下單前請先確認。

## 專案結構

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

## 腳位對應

| GPIO | 功能 |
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

## 相依性

| 函式庫 | 版本 | 用途 |
|---|---|---|
| [HomeSpan](https://github.com/HomeSpan/HomeSpan) | ≥2.1.0 | HomeKit accessory framework |
| [PubSubClient](https://github.com/knolleary/pubsubclient) | ≥2.8 | MQTT client |

## 致謝

- **PCB 基礎設計** — [Andrei (ihoneypot)](https://github.com/ihoneypot)
- **修改、韌體、上電除錯** — [Yu-I (Hydr0neFN)](https://github.com/Hydr0neFN)

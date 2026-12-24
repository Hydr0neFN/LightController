[English](README.md) · **繁體中文**

# LightController

一塊橘色小板子，用 ESP32-C3 Super Mini 把兩路 LED 燈條和一串 NeoPixel 接進 Apple 的「家庭」App。板上還有一個 USB-C PD 輸入，前後燒掉好幾顆 PD 協商晶片。原因已經查出來了，修好之前先停用。

<img width="460" alt="組裝好的橘色電路板：板邊有 USB-C、DC 圓孔座和螺絲端子，ESP32-C3 Super Mini 模組亮著燈" src="docs/img/board.png" />

這是荷蘭格羅寧根漢斯應用科技大學（Hanze University of Applied Sciences）「Year 1 Period 4, Power up Yourself」的課堂專題。原始電路板是 [Andrei (ihoneypot)](https://github.com/ihoneypot) 畫的；我加上 PD 輸入、DC 圓孔座、ESP32-C3 和 NeoPixel 輸出，寫了韌體，也負責實機調試。這個儲存庫已封存。

## 接線前先看

以下幾點是從 [`pcb/LEDController.kicad_pcb`](pcb/LEDController.kicad_pcb) 的 netlist 看出來的。

- **DC 圓孔座、電源端子和 USB-C 的 VBUS 是同一條線。** 從前兩者接 12 V，USB-C 母座的電源腳上也會有 12 V，這時 USB-C 上什麼都不要插。
- **NeoPixel 接頭的電源腳是輸入電壓。** 只有資料線是 5 V。板子吃 12 V，5 V 的 NeoPixel 燈串就會吃到 12 V。
- **`pcb/Prod/` 是舊檔。** 裡面的 Gerber 是 2021 年的原始版本（28 × 24 mm，沒有 PD、USB-C、NeoPixel）。要下單請從 KiCad 檔重新匯出。

## 電路怎麼接

```mermaid
flowchart TD
    IN["USB-C、圓孔座、端子"] -->|"同一條線，再過二極體"| V(("VIN"))
    V --> S["LED 燈條 A、B"]
    V -->|"供電"| N["NeoPixel 燈串"]
    V --> B["AP63205 降壓 5 V"]
    B --> E["ESP32-C3"]
    E -->|"PWM 與致能"| D["UCC2742x 閘極驅動器"]
    D -->|"低側 MOSFET"| S
    E -->|"資料，轉成 5 V"| N
```

## 功能

- 在「家庭」App 裡是一個橋接器，底下有兩盞可調光的燈（A、B 通道）和一盞彩色燈（NeoPixel 整串同一色）。HomeKit 部分由 [HomeSpan](https://github.com/HomeSpan/HomeSpan) 處理。
- 網頁日誌在 `http://<device-ip>/status`。
- 序列埠指令：`@J` 印出狀態 JSON，`@V0` 到 `@V4` 選 PD 電壓，`?` 列出 HomeSpan 內建指令。
- MQTT（選用）：每 10 秒把狀態 JSON 發到 `lightctrl/status`，從 `lightctrl/cmd/voltage` 收電壓指令。
- HomeSpan 的 OTA 無線更新。預設密碼記得改掉。

## PD 輸入為什麼關掉

CH224K 負責跟 USB-C 充電器談電壓，它的電源是從 VBUS 串一顆 1 kΩ 電阻接進來的。晶片會把自己的電源腳穩在 3.3 V 左右，剩下的電壓全落在電阻上：談到 20 V 時是 16.7 V，功率 0.28 W。第一顆焊上去的是 0603，封裝太小、瓦數不夠（額定 0.10 W）。電阻燒掉，CH224K 這顆 PD 控制器也跟著燒掉，因為晶片和這顆電阻組成分壓電路。故障原因是 Andrei 查出來的。

![各 PD 電壓下 1 kΩ 電阻的功率：15 V 時 0.14 W、20 V 時 0.28 W，連 0805 的額定 0.125 W 都超過](docs/img/resistor-power.png)

現在換上的 0805 只是暫時頂著，建議用額定 1 W 以上的電阻。韌體裡的 PD 控制（`PDController.h`）還沒在正常的硬體上跑過，目前用 `ENABLE_PD 0` 關掉。詳見 [PD 筆記與電路板沿革](docs/hardware-and-build.zh-TW.md#pd-狀態--尚未正常運作)，裡面也寫到 repo 的電路板檔案有一處跟這段經過兜不起來。

## 建置

用 PlatformIO，開發板選 `nologo_esp32c3_super_mini`，平台是 [pioarduino](https://github.com/pioarduino/platform-espressif32) 分支（Arduino-ESP32 3.3.9），因為 HomeSpan 2.1 需要 3.3 以上的核心。

1. 把 `src/config.h.example` 複製成 `src/config.h`。
2. 填 Wi-Fi 名稱和密碼、HomeKit 配對碼、MQTT broker 位址（不用就設 `ENABLE_MQTT 0`）和 `NEOPIXEL_COUNT`。
3. 燒錄並看序列輸出：

```bash
pio run -t upload
pio device monitor
```

[腳位、零件、相依套件和儲存庫結構](docs/hardware-and-build.zh-TW.md)。

## 致謝

- **原始 PCB 設計**：[Andrei (ihoneypot)](https://github.com/ihoneypot)
- **修改、韌體、實機調試**：[Yu-I (Hydr0neFN)](https://github.com/Hydr0neFN)

## 授權

MIT，詳見 [`LICENSE`](LICENSE)。

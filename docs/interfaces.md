# MCU interfaces and firmware

## Two communication setups

**USB on every heater board.** Every heater board (Hydra, four Micro 4 boards, or your own) talks to the host over USB. The Fly Tool-Lite CAN is the **only** CAN device — nothing else uses CAN.

| Setup | What it means |
|-------|---------------|
| **A. Direct wiring** | Toolhead stepper, fans, probe wired straight to mainboard pins. `[mcu toolhead]` is deleted. |
| **B. Fly Tool-Lite CAN** | Tool-Lite talks over CAN via USB-to-CAN adapter (U2C, UTOC-1 or UTOC-3) or mainboard CAN port. `[mcu toolhead]` added with its CAN UUID. |

`configure.py --build a|b` or `--toolhead-board none|tool-lite` writes the correct `[mcu]` blocks automatically. Do not leave both a USB and CAN block for the same board.

---

## The seven toolhead pins

These seven signals are the same in both setups; only which board they live on changes:

| Pin | What it does | Where it lives |
|-----|-------------|----------------|
| `step_pin` | Extruder step | Tool-Lite `gpio24` or mainboard pin |
| `dir_pin` | Extruder direction | Tool-Lite `gpio23` or mainboard pin |
| `enable_pin` | Extruder enable | Tool-Lite `gpio29` or mainboard pin |
| `uart_pin` | TMC2209 UART | Tool-Lite `gpio25` or mainboard pin |
| `PART_FAN_PIN` | Part cooling fan | Tool-Lite `gpio13` or mainboard pin |
| `HOTEND_FAN_PIN` | Hotend/heatbreak fan | Tool-Lite `gpio14` or mainboard pin |
| `PROBE_PIN` | Z probe (Omron D2F-01) | Tool-Lite `gpio22` or mainboard pin |

Give `--pin` the **bare pin name** (no `toolhead:` prefix). The wiring decides where it goes and removes any prefix you pass:

```bash
# Tool-Lite CAN board (configure.py adds the toolhead: prefix):
--pin PROBE_PIN=gpio22 --pin PART_FAN_PIN=gpio13 ...

# Direct wiring to mainboard:
--pin PROBE_PIN=PA3 --pin PART_FAN_PIN=PA4 ...
```

Hydra keeps its own pins (`Hydra:PE9` for heaters) — nothing changes there.

---

## Firmware reminder

Build each firmware on the printer host with `make menuconfig` and enable
**Enable extra low-level configuration options** first. [Step 3](getting-started-step-03-flash-the-boards.md)
has the full walkthrough for each board, and [MCU
options](../mcu/README.md#firmware-reminders) has the same firmware table.

| Board | `make menuconfig` selections | Flash from the printer host |
|-------|------------------------------|-----------------------------|
| Hydra | **Micro-controller Architecture** STMicroelectronics STM32; **Processor model** STM32F446; **Bootloader offset** No bootloader; **Clock Reference** 8 MHz crystal; **Communication interface** USB (on PA11/PA12); **GPIO pins to set at micro-controller startup** Not set | Put in DFU mode (`0483:df11`), then `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB) |
| Fly Micro-4 ×4 | **Micro-controller Architecture** Raspberry Pi RP2040/RP235x; **Processor model** rp2040; **Bootloader offset** 16KiB bootloader; **Communication interface** USB (serial); **Optimize stepper code for 'step on both edges'** enable; **GPIO pins to set at micro-controller startup** Not set | One file for all four, flashed one board at a time over USB: `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -f ~/micro4-usb.bin -d /dev/serial/by-id/usb-katapult_rp2040_<serial>` |
| Fly Tool-Lite CAN | **Micro-controller Architecture** Raspberry Pi RP2040/RP235x; **Processor model** rp2040; **Bootloader offset** 16KiB bootloader; **Communication interface** CAN bus; **CAN RX gpio number** 1; **CAN TX gpio number** 0; **CAN bus speed** 1000000; **Optimize stepper code for 'step on both edges'** enable; **GPIO pins to set at micro-controller startup** Not set | Over CAN: `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -i can0 -u <uuid> -f ~/tool-lite-can.bin` |

Each Micro-4 board gets its own USB serial ID — find them one at a time with `ls /dev/serial/by-id/`.

---

## Two part-cooling blowers, one speed

The YUDX head uses two part-cooling blowers that must run at the same speed:

- **`--part-fans 1`** (default): both blowers in parallel on `PART_FAN_PIN`
- **`--part-fans 2`**: separate outputs, plus `--pin PART_FAN2_PIN=...`. A `[multi_pin]` drives both with one `M106`.

Either way the slicer sends `M106`/`M107`. Socket count is the limit: a Tool-Lite has two controllable fan outputs (one taken by the heatsink fan), so wire both part coolers in parallel on one output, or put the second on the mainboard.

---

## ⚠️ Read before starting Klipper

1. **Replace every `__PLACEHOLDER__`** with a real pin, CAN UUID, or USB path. They are invalid on purpose — Klipper refuses to boot until all are real.
2. **Heater fuses and scheduler** — One Hydra shares one 5A fuse (~120W) across all eight hotends, so the shipped copy limits ramps to two heaters at a time. Four Micro-4 boards each get their own 7.5A or 10A fuse, and the generated copy lets two boards (four heaters) heat together within the 200W heater budget until all are running. **Never bypass or replace a factory fuse.**
3. **GPIO pins** (`gpio22` probe, `gpio13` part fan, `gpio14` hotend fan, `gpio24/23/29/25` stepper) are the same regardless of board — only *which board* they're on changes.
4. **Hall sensors / dock switches are not implemented** — placeholders are commented out. The design prefers Omron D2F-01 switches for any future tool-presence detection.

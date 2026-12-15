# Step 7 — Fill the blanks, or let `configure.py` fill them

The zebra crossing is `python configure.py`. It writes a filled-in copy of
`toolchanger/` and already covers the include line. Pick the row for your build:

| Heater board | Carriage board | Flags |
|---|---|---|
| Your own outputs | nothing (direct) | `--heater-board own --toolhead-board none` |
| Your own outputs | Fly Tool-Lite CAN | `--heater-board own --toolhead-board tool-lite` |
| One Hydra | nothing (direct) | `--build a` |
| One Hydra | Fly Tool-Lite CAN | `--build b` |
| Four Micro 4 boards | nothing (direct) | `--heater-board micro4 --toolhead-board none` |
| Four Micro 4 boards | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite` |

Add `--profile` for a verified public printer shape: for example `hevort-280`,
`sv08-350`, `snakeoil-250`, `ratrig-vcore3-400`, `monolith-v2-350` or
`saladfork-160`. `--list-profiles` prints every key, source and licence, and
[Open printers that fit YUDX](printers.md) explains which family fits your
gantry. For any other CoreXY or Monolith printer use `--from-config` or the
generic shape flags. On direct wiring, add
`--mainboard` to fill the seven pins: `btt_octopus`, `btt_manta_m8p_v1_1`,
`btt_manta_m8p_v2_0` or `spider_v2_2`. Build B fills the Fly Tool-Lite pins
automatically. For `--heater-board own`, also pass `--own-boards FILE` naming your
boards and pins (see [MCU options](../mcu/README.md#your-own-heater-boards)). Examples:

```bash
# Hydra, direct wiring: SnakeOil XY 250 is one example from the catalogue
python configure.py --out ~/yudx-install --build a \
    --profile snakeoil-250 --mainboard btt_octopus \
    --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00

# Four Micro 4 boards, one USB path each
python configure.py --out ~/yudx-install --heater-board micro4 \
    --toolhead-board none \
    --pin HOTEND_1_2_USB_ID=/dev/serial/by-id/usb-Klipper_rp2040_1A2B-if00
```

You can also fill the placeholders by hand. Search every file in `toolchanger/` for
`__` and replace each one:

| Placeholder | Where to find it |
|---|---|
| `__HYDRA_USB_ID__` | `ls /dev/serial/by-id/` (Hydra only) |
| `__HOTEND_1_2_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #1) |
| `__HOTEND_3_4_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #2) |
| `__HOTEND_5_6_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #3) |
| `__HOTEND_7_8_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #4) |
| `__TOOLHEAD_CAN_UUID__` | `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` |
| `__PROBE_PIN__` | Your probe GPIO pin |
| `__PART_FAN_PIN__` | Your part cooling fan GPIO pin |
| `__HOTEND_FAN_PIN__` | Your hotend fan GPIO pin |
| `__E_STEP_PIN__` | Extruder stepper step pin |
| `__E_DIR_PIN__` | Extruder stepper dir pin |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin |
| `__E_UART_PIN__` | Extruder stepper UART pin |

Use `--from-config` if you already converted your printer with the converter:
[bring-your-own-config.md](bring-your-own-config.md). It writes all eight
hotend files `tool_0.cfg` through `tool_7.cfg` by default and carries compatible
values from your config into them; all YUDX macro variables are in the built
`toolchanger/` folder. `configure.py` lists any placeholder it could not fill
and writes `BUILD_SHEET.txt` next to the configs: machine, open placeholders and
install order. Placeholders are invalid on purpose: Klipper will not start until
every one is real.

Restart Klipper. It should say `Config Check [OK]`.

---

**Continue to next step:** [Step 8 — Find where the docks are](getting-started-step-08-find-where-the-docks-are.md)
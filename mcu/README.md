# MCU connections — USB heater boards, CAN on the carriage

Every heater board is a **USB** device: one Hydra, four Micro 4 boards, or your
own. The **Mellow Fly Tool-Lite CAN is the only CAN device** in this package, and
it sits on the carriage. Klipper picks the interface in the MCU firmware at build
time, so flash each board for the interface it will use before you edit the
config.

Pick the arrangement that matches your carriage:

| Arrangement | File | When to use it |
|---|---|---|
| **Hydra on USB, Tool-Lite CAN on the carriage** (shipped) | [toolhead-can.cfg.example](toolhead-can.cfg.example) | You fit the Fly Tool-Lite. The Tool-Lite reaches the host through a USB-to-CAN adapter (BTT U2C or Mellow FLY-UTOC-1), or through the mainboard's own CAN port. |
| **Hydra on USB, nothing on the carriage** | [direct.cfg.example](direct.cfg.example) | The stock YUDX wiring: the shared extruder stepper, both toolhead fans and the Z probe wire straight to the printer mainboard. No adapter, no CAN device. |

Copy the chosen `[mcu]` blocks into
[`../toolchanger/00_config.cfg`](../toolchanger/00_config.cfg), replacing the two
blocks there. For the direct wiring, **delete `[mcu toolhead]`** rather than
leaving it empty, and give `--pin` the bare pin name.

Everything else — pins, macros, heaters, fans, `save_variables`, safety limits —
works with either one.

> Keep exactly **one** `[mcu Hydra]` and, unless you chose direct wiring, exactly
> **one** `[mcu toolhead]`.

## The two hardware choices behind these blocks

| Choice | Options | Written down in |
|---|---|---|
| **What heats the hotends** | your own outputs, one Pulsar3D Hydra (the shipped example), or four Mellow Fly Micro 4 boards — all on USB | [the Hydra](../board-sets/pulsar3d-hydra/README.md) or [four Micro 4](../board-sets/mellow-micro4-x4/README.md) |
| **What sits on the carriage** | a Mellow Fly Tool-Lite CAN (the KF version is the same board with screw terminals), or nothing | [wiring/README.md](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |

The seven changer pins on that board are `gpio22` (probe), `gpio13` (part fan),
`gpio14` (hotend fan) and `gpio24`, `gpio23`, `gpio29`, `gpio25` (E stepper). On
direct wiring they are mainboard pins of your own board. On the command line the
board is `tool-lite`, Mellow's own name: `--toolhead-board tool-lite` fills those
seven pins from its built-in table automatically; `--mainboard tool-lite` names
the table explicitly. The older spellings `can`, `flylite` and `fly-lite` still
work.

## Your own heater boards

Boards the package does not know go in a small JSON file, and `configure.py`
writes the copy from it. [own-example.json](own-example.json) is a working
example: two boards, four tools each.

```json
{"boards": [{"name": "REAR_A", "id_key": "REAR_A_USB_ID",
              "tools": [{"tool": 0, "heater": "gpio20",
                         "sensor": "gpio28", "fan": "gpio16"}]}]}
```

- `name` is the MCU name: letters, digits and underscores.
- `id_key` is that board's ID blank. Leave it out and it is `<name>_USB_ID`.
- `tools` gives each tool its heater, thermistor and dock fan pin. Every tool
  from 0 up must appear once.
- `"leds": "hydra"` keeps the shipped dock LED sections, for boards with the
  same LED outputs. Leave it out and the copy sets up no LED output.

```bash
python configure.py --out ~/yudx-install --heater-board own \
  --own-boards mcu/own-example.json --hydra /dev/serial/by-id/usb-Klipper_...
```

Your boards are USB devices too, like the Hydra, so their `[mcu]` blocks hold a
`serial:` line and a `/dev/serial/by-id/` blank. Fill those paths before Klipper
will start; the build sheet lists them.

Dock LEDs are not written for these boards, because the builder cannot see them;
the copy keeps `variable_led_layout: 'none'` and `SET_TOOL_LED` says so. To light
them, add one `[neopixel dock_led_tN]` per dock on a free output, as
[00_leds.cfg.example](../board-sets/mellow-micro4-x4/00_leds.cfg.example) shows,
then set `variable_led_layout` to `per_dock`, or `two_in_series` when the strip
puts two LEDs on one output.

Power sizing: with your own boards you are responsible for making sure the
supply, fuses and wiring can feed all eight heaters and the shared extruder
stepper at full power at the same time. If they cannot, rapid tool changes will
wait on the heater scheduler just like a Hydra build.

## Finding your values

### USB heater boards

Flash the USB variant of each board, plug them in, then list the stable paths:

```bash
ls /dev/serial/by-id/
```

Write the **whole** path into the `[mcu]` block, for example
`/dev/serial/by-id/usb-Klipper_stm32f446_1234567890-if00`. Never write
`/dev/ttyACM0`: that number changes when a board is plugged in or reflashed. Plug
in one board at a time, so you know which path belongs to which board.

### The Tool-Lite CAN UUID

The Tool-Lite is the only board that needs CAN. Bring the CAN link up first: a
USB-to-CAN adapter (see [Host setup](../docs/host-setup.md)) or the mainboard's
own CAN port, at 1,000,000 baud, with 120 Ω at the two physical ends of that one
link. Then:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Replace `__TOOLHEAD_CAN_UUID__` with the reported 12-character ID. A U2C and a
UTOC-1 do the same job here; the UTOC-1 can also power the Tool-Lite over its
harness, the U2C cannot. Terminals and wiring:
[wiring/README.md](../wiring/README.md#adapters).

## Firmware reminders

- **Hydra (USB):** STM32F446, **no bootloader**, 8 MHz crystal, communication
  **USB (PA11/PA12)**. Flash with `make flash FLASH_DEVICE=0483:df11`.
- **Four Micro 4 boards (USB):** RP2040, 16 KiB bootloader offset,
  communication **USB**. One file for all four; only the path differs.
- **Tool-Lite (CAN):** RP2040, 16 KiB bootloader offset, RX `gpio1` / TX `gpio0`,
  1,000,000 baud. Mellow's own settings; [the board
  set](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite) has the
  steps.

The YUDX itself has no firmware: the tool heads are passive.

# MCU connections — USB heater boards, CAN on the carriage

Every heater board is a **USB** device: one Hydra, four Micro 4 boards, or your
own. The **Mellow Fly Tool-Lite CAN is the only CAN device** in the shipped
package, and it sits on the carriage. An optional Cartographer V4 eddy probe
([docs/cartographer-v4.md](../docs/cartographer-v4.md)) is a second CAN node on
that same link, with its own UUID. Klipper picks the interface in the MCU
firmware at build time, so flash each board for the interface it will use before
you edit the config.

Pick the arrangement that matches your carriage:

| Arrangement | File | When to use it |
|---|---|---|
| **Hydra on USB, Tool-Lite CAN on the carriage** (shipped) | [toolhead-can.cfg.example](toolhead-can.cfg.example) | You fit the Fly Tool-Lite. The Tool-Lite reaches the host through a USB-to-CAN adapter (BTT U2C, Mellow FLY-UTOC-1 or UTOC-3), or through the mainboard's own CAN port. |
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

Replace `__TOOLHEAD_CAN_UUID__` with the reported 12-character ID. A U2C and a UTOC-1 do the same job here; the UTOC-1 can also power the Tool-Lite over its harness, the U2C cannot. The UTOC-3 adds USB-A ports for STM32 boards without a CAN transceiver; the Tool-Lite does not use them. Explanation of the three adapters: [Host setup, section 3](../docs/host-setup.md#3-the-adapter-u2c-utoc-1-or-utoc-3). Terminals and wiring:
[wiring/README.md](../wiring/README.md#adapters).

### The Cartographer V4 CAN UUID (optional)

If a Cartographer V4 eddy probe replaces the Omron
([docs/cartographer-v4.md](../docs/cartographer-v4.md)), it is its own CAN node
on the same link as the Tool-Lite. It has its own 12-character UUID from its
STM32G431 chip. It is **not** the Tool-Lite UUID; do not copy one into the
other's block. With both boards wired and Klipper stopped, the same
`canbus_query.py can0` command lists both UUIDs. The commented block in
[toolhead-can.cfg.example](toolhead-can.cfg.example) shows where it goes:

```ini
[mcu cartographer]
canbus_uuid: __CARTOGRAPHER_CAN_UUID__
```

[optional/cartographer_v4.cfg.example](../optional/cartographer_v4.cfg.example)
holds the full probe template. The full wiring and setup are in
[docs/cartographer-v4.md](../docs/cartographer-v4.md).

## Firmware reminders

Run `make menuconfig` on the printer host. Enable **Enable extra low-level
configuration options** first so the processor, clock, CAN pin and GPIO entries
appear. Then select the column for your board:

| Menu entry | Hydra (USB) | Four Micro 4 (USB) | Fly Tool-Lite (CAN) |
|---|---|---|---|
| **Enable extra low-level configuration options** | enable | enable | enable |
| **Micro-controller Architecture** | **STMicroelectronics STM32** | **Raspberry Pi RP2040/RP235x** | **Raspberry Pi RP2040/RP235x** |
| **Processor model** | **STM32F446** | **rp2040** | **rp2040** |
| **Bootloader offset** | **No bootloader** | **16KiB bootloader** | **16KiB bootloader** |
| **Clock Reference** | **8 MHz crystal** | — | — |
| **Communication interface** | **USB (on PA11/PA12)** | **USB (serial)** | **CAN bus** |
| **CAN RX gpio number** | — | — | **1** |
| **CAN TX gpio number** | — | — | **0** |
| **CAN bus speed** | — | — | **1000000** |
| **Optimize stepper code for 'step on both edges'** | leave default | enable | enable |
| **GPIO pins to set at micro-controller startup** | leave empty (**Not set**) | leave empty (**Not set**) | leave empty (**Not set**) |

Build with `make -j4`, then flash from the printer host:

- **Hydra:** put it in DFU mode (hold **BOOT**, press and release **RESET**,
  release **BOOT**), check `0483:df11` with `lsusb`, then run
  `make flash FLASH_DEVICE=0483:df11`. With Katapult already on the Hydra,
  use Katapult's Python `flashtool.py` over USB instead.
- **Four Micro 4 boards:** build one USB file (`~/micro4-usb.bin`) for all
  four. With Klipper stopped, flash each board **one at a time** through
  Katapult's `flashtool.py` over USB, using the `usb-katapult_rp2040_...` path
  from `ls /dev/serial/by-id/`. Each board then appears as its own
  `usb-Klipper_rp2040_...-if00` path. Mellow's [Fly Micro4
  docs](https://mellow.klipper.cn/en/docs/category/fly-micro4) and [bootloader
  recovery
  page](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl)
  cover its factory files.
- **Fly Tool-Lite CAN:** finish the CAN parts of [Host setup](../docs/host-setup.md)
  first. Build one CAN file (`~/tool-lite-can.bin`); with Klipper stopped,
  read its UUID with `canbus_query.py can0`, flash it over CAN with Katapult's
  `flashtool.py`, then scan again for `Application: Klipper`. Mellow's
  [Tool-Lite CAN docs](https://mellow.klipper.cn/en/docs/category/tool-lite-can)
  and [bootloader recovery
  page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
  cover its factory files.

[Step 3](../docs/getting-started-step-03-flash-the-boards.md) has every command
in order, and [the board set
page](../board-sets/mellow-micro4-x4/README.md) has the Micro 4 no-Katapult UF2
method.

The YUDX itself has no firmware: the tool heads are passive.

# MCU connection options — CAN, USB, mixed, or direct

Klipper decides **CAN vs USB in the MCU firmware at build time**. It is not a
runtime toggle, so reflash the boards with the firmware for the interface you
choose before editing the config.

Pick **one** of these options:

| Option | File | When to use it |
|---|---|---|
| **CAN only** | [canbus.cfg.example](canbus.cfg.example) | The rear board on `can0` via a BTT U2C or Mellow FLY-UTOC-1 USB-to-CAN adapter, and a toolhead board on the same bus if you fitted one. **The stock YUDX has no toolhead MCU** — its hotend wires run to the mainboard. |
| **USB only** | [usb.cfg.example](usb.cfg.example) | Both boards on USB. Simplest wiring; adds a USB cable to the drag chain. Not with the Tool-Lite, which has CAN firmware only. |
| **Mixed** | [mixed.cfg.example](mixed.cfg.example) | One board on CAN and the other on USB — e.g. frame-mounted rear board on USB, moving toolhead on CAN. With a Tool-Lite, use this arrangement. |
| **Direct umbilical (stock YUDX)** | [direct.cfg.example](direct.cfg.example) | No toolhead board at all — the shared extruder stepper, both toolhead fans and the Z probe are wired to the printer mainboard. Delete `[mcu toolhead]` instead of replacing it. This is the factory wiring; use it unless you have added a toolhead MCU. |

For CAN, USB or mixed, copy the chosen `[mcu]` blocks into
[`../toolchanger/00_config.cfg`](../toolchanger/00_config.cfg), replacing the
CAN blocks that ship there by default. For the direct umbilical, delete the
`[mcu toolhead]` block and re-pin the `toolhead:` references to mainboard pins
(see [direct.cfg.example](direct.cfg.example)).

Everything else in this package — pins, macros, heaters, fans, `save_variables`,
safety limits — is communication-agnostic.

> Keep exactly **one** `[mcu Hydra]` section and, unless you chose the direct
> umbilical, exactly **one** `[mcu toolhead]` section in `00_config.cfg`. Do
> not leave a CAN and USB block for the same board active.

## The two hardware choices behind these blocks

The blocks above describe how a board talks to the host. Two other choices are
independent of that, and both are covered page by page:

| Choice | Options | Where it is written down |
|---|---|---|
| **What heats the hotends** | your own heater outputs, one Pulsar3D Hydra (the shipped example), or four Mellow Fly Micro 4 boards | [board-sets/](../board-sets/mellow-micro4-x4/README.md) |
| **What sits on the carriage** | a Mellow Fly Tool-Lite CAN (the KF version is the same board with screw terminals), or nothing (direct umbilical) | [wiring/README.md](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |

The seven changer pins are `gpio22` (probe), `gpio13` (part fan), `gpio14`
(hotend fan) and `gpio24`, `gpio23`, `gpio29`, `gpio25` (E stepper) on that
board. On the direct umbilical they are mainboard pins of your own board. On the command line the board is `tool-lite`, Mellow's own name:
`--toolhead-board tool-lite`, and `--mainboard tool-lite` reads its pin table.
The older spelling `flylite` is still accepted.

## Your own heater boards

If your hotends are heated by boards this package does not know, write them
in a small JSON file and let `configure.py` write the copy from it.
[own-example.json](own-example.json) is a working example: two boards, four
tools on each.

```json
{"boards": [{"name": "REAR_A", "id_key": "REAR_A_CAN_UUID",
              "tools": [{"tool": 0, "heater": "gpio20",
                         "sensor": "gpio28", "fan": "gpio16"}]}]}
```

- `name` is the MCU name. Use letters, digits and underscores.
- `id_key` is the name of that board's ID blank. Leave it out and it is
  `<name>_CAN_UUID`.
- `tools` lists the tools that board heats, with their heater, thermistor and
dock fan pin. Every tool from 0 up must appear once.
- `"leds": "hydra"` keeps the shipped dock LED sections, for boards that have
the same LED outputs. Leave it out and the copy sets up no LED output.

Then run:

```bash
python configure.py --out ~/yudx-install --heater-board own \
  --own-boards mcu/own-example.json --hydra 0123456789ab
```

The `[mcu]` blocks it writes still hold ID blanks, so fill in the real CAN
UUIDs or USB paths before Klipper will start. The build sheet lists them.

Dock LEDs are not written for these boards, because the builder cannot see
them. The copy keeps `variable_led_layout: 'none'` and `SET_TOOL_LED` says so.
To light them, add one `[neopixel dock_led_tN]` per dock on a free output of your
board, as [00_leds.cfg.example](../board-sets/mellow-micro4-x4/00_leds.cfg.example)
shows, then set `variable_led_layout` to `per_dock`, or to `two_in_series` when
the strip has two LEDs on one output.

## Finding your values

### CAN

Flash CAN firmware at 1,000,000 baud, terminate the bus with 120 Ω at
the two physical ends, then get UUIDs with:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Replace `__HYDRA_CAN_UUID__` and `__TOOLHEAD_CAN_UUID__` with the reported IDs
(the toolhead one only applies if a toolhead board is fitted).

### USB-to-CAN adapters

The BTT U2C and the Mellow FLY-UTOC-1 are equivalent
choices here. The FLY-UTOC-1 connects to the host by USB-C and offers two
XH2.54-4P CAN sockets (CAN_H, CAN_L, 5 V, GND) and two KF128 screw terminals
(12–24 V, GND, CAN_H, CAN_L) for powering CAN devices. It has a built-in
120 Ω termination resistor, so do **not** fit another at that end — put the
second 120 Ω at the far end of the bus. If a CAN board is powered from its
own supply instead of the adapter, tie that supply's GND to the adapter's GND
for a common signal reference, and ground any cable shield at one end only.
Wiring details: [Mellow FLY-UTOC-1 wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring).

### USB

Flash the USB firmware variant for each board, plug them in, then
list stable device paths with:

```bash
ls /dev/serial/by-id/
```

Replace `__HYDRA_USB_ID__` and `__TOOLHEAD_USB_ID__` with those full paths
(example: `usb-Klipper_stm32f446_1234567890-if00`).

## Firmware reminders

- **Hydra (CAN):** STM32F446, 32 KiB bootloader offset, 8 MHz crystal,
  CAN on PB8/PB9, 1,000,000 baud. Flash Katapult, then Klipper with `flashtool.py`.
- **Hydra (USB):** STM32F446, **no bootloader**, 8 MHz crystal,
  Communication interface **USB (PA11/PA12)**. Flash with
  `make flash FLASH_DEVICE=0483:df11`.
- **Toolhead board (optional):** only relevant if you have fitted one. Use the
  board vendor's firmware variant for the interface you selected — for the
  Mellow Fly Tool-Lite CAN toolhead board, Mellow's CAN firmware and documented
  build settings. With the stock direct wiring there is no toolhead firmware
  to build.

The YUDX itself has no firmware — the tool heads are passive.

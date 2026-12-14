# MCU connection options — CAN, USB, mixed, or direct

Klipper picks **CAN or USB in the MCU firmware at build time**, not at runtime.
Reflash a board for the interface you choose before you edit the config.

Pick **one**:

| Option | File | When to use it |
|---|---|---|
| **CAN only** | [canbus.cfg.example](canbus.cfg.example) | The rear board on `can0` through a BTT U2C or Mellow FLY-UTOC-1 adapter, plus a toolhead board on the same bus if fitted. **The stock YUDX has no toolhead MCU**: its hotend wires run to the mainboard. |
| **USB only** | [usb.cfg.example](usb.cfg.example) | Both boards on USB. Simplest wiring, one more cable in the drag chain. Not for the Tool-Lite, which has CAN firmware only. |
| **Mixed** | [mixed.cfg.example](mixed.cfg.example) | One board on each bus, e.g. a frame-mounted rear board on USB and the moving toolhead on CAN. Use this with a Tool-Lite. |
| **Direct umbilical (stock YUDX)** | [direct.cfg.example](direct.cfg.example) | No toolhead board: the shared extruder stepper, both toolhead fans and the Z probe wire to the printer mainboard. Delete `[mcu toolhead]` rather than replacing it. This is the factory wiring. |

For CAN, USB or mixed, copy the chosen `[mcu]` blocks into
[`../toolchanger/00_config.cfg`](../toolchanger/00_config.cfg), replacing the CAN
blocks shipped there. For the direct umbilical, delete `[mcu toolhead]` and
re-pin the `toolhead:` references to mainboard pins
(see [direct.cfg.example](direct.cfg.example)).

Everything else — pins, macros, heaters, fans, `save_variables`, safety limits —
works on any of them.

> Keep exactly **one** `[mcu Hydra]` and, unless you chose the direct umbilical,
> exactly **one** `[mcu toolhead]`. Never leave a CAN and a USB block for the same
> board active.

## The two hardware choices behind these blocks

| Choice | Options | Written down in |
|---|---|---|
| **What heats the hotends** | your own outputs, one Pulsar3D Hydra (the shipped example), or four Mellow Fly Micro 4 boards | [the Hydra](../board-sets/pulsar3d-hydra/README.md) or [four Micro 4](../board-sets/mellow-micro4-x4/README.md) |
| **What sits on the carriage** | a Mellow Fly Tool-Lite CAN (the KF version is the same board with screw terminals), or nothing | [wiring/README.md](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |

The seven changer pins on that board are `gpio22` (probe), `gpio13` (part fan),
`gpio14` (hotend fan) and `gpio24`, `gpio23`, `gpio29`, `gpio25` (E stepper). On
the direct umbilical they are mainboard pins of your own board. On the command
line the board is `tool-lite`, Mellow's own name: `--toolhead-board tool-lite`,
and `--mainboard tool-lite` reads its pin table. The older spelling `flylite`
still works.

## Your own heater boards

Boards the package does not know go in a small JSON file, and `configure.py`
writes the copy from it. [own-example.json](own-example.json) is a working
example: two boards, four tools each.

```json
{"boards": [{"name": "REAR_A", "id_key": "REAR_A_CAN_UUID",
              "tools": [{"tool": 0, "heater": "gpio20",
                         "sensor": "gpio28", "fan": "gpio16"}]}]}
```

- `name` is the MCU name: letters, digits and underscores.
- `id_key` is that board's ID blank. Leave it out and it is `<name>_CAN_UUID`.
- `tools` gives each tool its heater, thermistor and dock fan pin. Every tool
  from 0 up must appear once.
- `"leds": "hydra"` keeps the shipped dock LED sections, for boards with the
  same LED outputs. Leave it out and the copy sets up no LED output.

```bash
python configure.py --out ~/yudx-install --heater-board own \
  --own-boards mcu/own-example.json --hydra 0123456789ab
```

Its `[mcu]` blocks still hold ID blanks: fill the real CAN UUIDs or USB paths
before Klipper will start. The build sheet lists them.

Dock LEDs are not written for these boards, because the builder cannot see them;
the copy keeps `variable_led_layout: 'none'` and `SET_TOOL_LED` says so. To light
them, add one `[neopixel dock_led_tN]` per dock on a free output, as
[00_leds.cfg.example](../board-sets/mellow-micro4-x4/00_leds.cfg.example) shows,
then set `variable_led_layout` to `per_dock`, or `two_in_series` when the strip
puts two LEDs on one output.

## Finding your values

### CAN

Flash CAN firmware at 1,000,000 baud, put 120 Ω at the two physical ends of the
bus, then:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Replace `__HYDRA_CAN_UUID__` and `__TOOLHEAD_CAN_UUID__` with the reported IDs
(the second only with a toolhead board fitted).

### USB-to-CAN adapters

The BTT U2C and the Mellow FLY-UTOC-1 are equivalent here. The UTOC-1 reaches the
host by USB-C and has two XH2.54-4P CAN sockets and two KF128 terminals for
powering CAN devices, with its 120 Ω built in: fit the second one at the far end.
When a board runs from its own supply, tie that ground to the adapter's, and
ground a cable shield at one end only. Terminals and wiring:
[wiring/README.md](../wiring/README.md#mellow-fly-utoc-1).

### USB

Flash the USB variant, plug the boards in, then list stable paths:

```bash
ls /dev/serial/by-id/
```

Replace `__HYDRA_USB_ID__` and `__TOOLHEAD_USB_ID__` with those full paths, for
example `usb-Klipper_stm32f446_1234567890-if00`.

## Firmware reminders

- **Hydra (CAN):** STM32F446, 32 KiB bootloader offset, 8 MHz crystal, CAN on
  PB8/PB9 at 1,000,000 baud. Katapult first, then Klipper with `flashtool.py`.
- **Hydra (USB):** STM32F446, **no bootloader**, 8 MHz crystal, communication
  **USB (PA11/PA12)**. Flash with `make flash FLASH_DEVICE=0483:df11`.
- **Toolhead board (optional):** use the vendor's variant for your interface —
  for the Mellow Fly Tool-Lite CAN, Mellow's CAN firmware and its documented
  settings. Direct wiring means no toolhead firmware at all.

The YUDX itself has no firmware: the tool heads are passive.

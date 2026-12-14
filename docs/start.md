# Pick your build

The machine itself comes from
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer):
its CAD, STLs, bill of materials and assembly PDF. This page chooses only the
Klipper side. [Where this package fits](upstream.md) shows how the two meet.

Three choices decide the build. Answer them in this order, then the machine
questions at the end. Nothing here chooses a brand: every board you already own
fits, and the pins and IDs come from your own board.

1. **What heats the eight hotends.**
2. **What sits on the carriage.**
3. **How each of those boards reaches the host: CAN or USB.**

At the end you have one row of the nine, and one command.

## 1. What heats the eight hotends

| Way | Boards to flash | What you get | Read |
|---|---|---|---|
| **Your own outputs** | yours | your pins, filled from your own file | [MCU options](../mcu/README.md#your-own-heater-boards) |
| **One Pulsar3D Hydra** (shipped and worked example) | one | eight heaters, thermistors, dock fans and LEDs on one board; one 5 A fuse for all eight (~120 W), so heat-ups stagger | [Wiring](../wiring/README.md) |
| **Four Mellow Fly Micro 4 boards** | four | two hotends per board; one 5 A fuse per board (~100 W per pair), so each pair can heat together; 24 V dock fans | [Board set](../board-sets/mellow-micro4-x4/README.md) |

The macros ask for `[extruderN]` and `[dock_fan_tN]`, never for a board, so
nothing else in the package depends on this choice. On the command line it is
`--heater-board hydra` (the default), `micro4`, or `own` with
`--own-boards FILE`.

## 2. What sits on the carriage

Follow the YUDX extruder's stepper wires.

| Answer | How to tell | Flag |
|---|---|---|
| **Nothing** | the wires run to the printer mainboard through the umbilical | `--toolhead-board none` |
| **A CAN board** | they end at a small board wired CAN, such as the Mellow Fly Tool-Lite | `--toolhead-board can`, or `tool-lite` for Mellow's board |
| **A USB board** | they end at a small board wired USB | `--toolhead-board usb` |

The carriage board owns the shared extruder stepper, the two toolhead fans and
the Z probe. With no board, those sit on the printer mainboard. Details:
[the toolhead board](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none).

## 3. How each board reaches the host

The two boards choose their bus separately. An adapter is needed only where
something uses CAN; one adapter serves the whole chain.

| Board | CAN | USB |
|---|---|---|
| **One Hydra** | default; `can0` through a U2C or UTOC-1 | `--hydra-bus usb` |
| **Four Micro 4** | default; one chain, one adapter | `--heater-bus usb`: four `/dev/serial/by-id/` paths through one USB hub |
| **Your own heater boards** | `canbus_uuid:` in each block | `serial:` in each block |
| **Carriage board** | `--toolhead-board can` or `tool-lite` | `--toolhead-board usb` |

The hub for the four boards needs no supply of its own: each board runs from its
24 V input and its own regulators, so the port carries data only. Any USB 2.0
hub will do, and cables of about 1 m are far inside the 5 m limit.

## The nine combinations

Find your pair. The `--build` letters cover the Hydra rows only; the four-board
and own rows are flags.

| # | Heater board | Carriage board | What you type |
|---|---|---|---|
| 1 | your own outputs | nothing, direct umbilical | `--heater-board own --own-boards FILE --toolhead-board none` |
| 2 | your own outputs | a CAN board | the same, with `--toolhead-board can` |
| 3 | your own outputs | a USB board | the same, with `--toolhead-board usb` |
| 4 | one Hydra | nothing, direct umbilical | `--build a` |
| 5 | one Hydra | a CAN board | `--build b` (Hydra on CAN) or `--build c` (Hydra on USB) |
| 6 | one Hydra | a USB board | `--build d` |
| 7 | four Micro 4 | nothing, direct umbilical | `--heater-board micro4 --toolhead-board none` |
| 8 | four Micro 4 | a CAN board | `--heater-board micro4 --toolhead-board can` |
| 9 | four Micro 4 | a USB board | `--heater-board micro4 --toolhead-board usb` |

Add `--heater-bus usb` to rows 7-9 to reach the host by USB instead of a CAN
chain. It changes no other flag.

## The four builds

The letters are the four common wiring combinations, as a shortcut. Any CAN
board on the carriage does the job of B or C, and any USB board the job of D.
`--list-builds` prints them.

| Build | Carriage board | Hydra | Adapter the buses need | Firmware builds |
|---|---|---|---|---|
| **A. Direct** | none, extruder wired to the mainboard | CAN | one CAN adapter for the Hydra | mainboard, Hydra |
| **B. All CAN** | a CAN board | CAN | one adapter that can also power the carriage board (a UTOC-1 does) | mainboard, Hydra, that board |
| **C. Carriage CAN, Hydra USB** | a CAN board | USB | one adapter for the carriage board only (a U2C does) | mainboard, Hydra, that board |
| **D. All USB** | a USB board | USB | none | mainboard, Hydra, that board |

The wiring for each is in [Wiring and power](../wiring/README.md) as schemes A, B
and C, with the pinouts, the fusing and the termination rules. Which firmware
each board needs is in [Interfaces](interfaces.md#firmware-reminder).

## The machine itself

Four questions, all answerable off the hardware in front of you.

| Question | How to answer it | The flag |
|---|---|---|
| **What motion?** | `[printer] kinematics` in your own `printer.cfg` | `--kinematics corexy` or `monolith` |
| **How many XY motors?** | count them: two (AB) or four (AWD). The copy is the same either way | `--xy-drive ab` or `awd` |
| **How big is it?** | the build area on the spec sheet, `position_max`, or a tape measure | `--size 350x350` |
| **Where do the docks park?** | does the whole gantry climb on its Z motors? Then the docks ride it. Does the bed rise while the gantry stays put? Then they bolt to the frame | `--dock-style gantry` or `fixed`; `--dock-mount` overrides |

The build area is what the dock row is checked against: eight 40 mm docks need at
least 280 mm of X travel, and a row that cannot fit is reported before anything
is installed.

`--dock-mount` wins over `--dock-style`, so a flying-gantry machine with the
docks on the front extrusion is `--dock-style gantry --dock-mount
frame_front_top`. With neither flag it keeps the shipped `frame_front_top`
default, and the run prints what it settled on:

```text
machine: new build - AB XY motors, monolith kinematics, dock mount flying_gantry
```

## One command

Start from the row you found:

```bash
# rows 4-6, the Hydra: the build letter carries the wiring
python configure.py --out ~/yudx-build --build a --hydra <hydra-uuid>
python configure.py --out ~/yudx-build --build b --hydra <hydra-uuid> \
  --toolhead <carriage-board-uuid>
python configure.py --out ~/yudx-build --build c \
  --hydra /dev/serial/by-id/<hydra> --toolhead <carriage-board-uuid>
python configure.py --out ~/yudx-build --build d \
  --hydra /dev/serial/by-id/<hydra> --toolhead /dev/serial/by-id/<carriage-board>

# rows 7-9, the four boards: name the set, then the carriage
python configure.py --out ~/yudx-build --heater-board micro4 \
  --toolhead-board can --hydra <micro4-1-uuid>

# rows 1-3, your own boards
python configure.py --out ~/yudx-build --heater-board own \
  --own-boards my-boards.json --toolhead-board can
```

Add `--kinematics monolith`, `--dock-style fixed` and `--dock-z` where they
apply. Add `--tools 4`, `--dock-x`, `--dock-y`, `--pitch` and `--pitch-y` when
you already know the row. `--printer "Name"` only labels the build sheet.

The ID form follows the bus, and the tool refuses the wrong one rather than
writing it: a CAN UUID is the twelve hex characters `canbus_query.py can0`
prints, and a USB ID is the `/dev/serial/by-id/...` path `ls /dev/serial/by-id/`
prints.

Prefer being asked? `--wizard` prompts for the machine, the dock style, the
mainboard, the wiring and the IDs, then writes the same folder.

## The seven pins

The copy exits 2 the first time, and that is deliberate: it names the pins only
you know.

```text
Re-run with --pin NAME=VALUE for each one, then install.
  __PROBE_PIN__  __PART_FAN_PIN__  __HOTEND_FAN_PIN__
  __E_STEP_PIN__  __E_DIR_PIN__  __E_ENABLE_PIN__  __E_UART_PIN__
```

They are the mainboard's pins with no carriage board (`PA0`, `PE5`, …), the
carriage board's with one (`toolhead:gpio22` on a Tool-Lite), and the USB board's
on a USB carriage.

Most of the time you do not type them: `--mainboard <your board>` fills them from
`machines/boards.json` when the table knows your board (`--list-mainboards` lists
the keys), and converting an existing printer fills them from the pins its old
toolhead used. Any other name is accepted, fills nothing, and says so.

```bash
python configure.py --out ~/yudx-build --interface can --hydra <hydra-uuid> \
  --toolhead <carriage-board-uuid> --dock-mount flying_gantry --force \
  --pin PROBE_PIN=toolhead:gpio22 --pin PART_FAN_PIN=toolhead:gpio13 \
  --pin HOTEND_FAN_PIN=toolhead:gpio14 --pin E_STEP_PIN=toolhead:gpio24 \
  --pin E_DIR_PIN=toolhead:gpio23 --pin E_ENABLE_PIN=toolhead:gpio29 \
  --pin E_UART_PIN=toolhead:gpio25
```

For the four-board set, `--heater-board micro4` writes the four `[mcu]` blocks
and names their blanks too, on the bus you chose:
`--pin HOTEND_1_2_CAN_UUID=<uuid>` on CAN, or
`--pin HOTEND_1_2_USB_ID=/dev/serial/by-id/...` on USB.

## Every flag

The full list, with defaults, is on the front page: [every choice on the
command line](../README.md#every-choice-on-the-command-line). The same list is
in `python configure.py --help`. It exits 0 when the copy is complete and 2 while
placeholders remain, so it can gate a script, and every run writes
`BUILD_SHEET.txt` next to the configs.

## The shapes this package suits

Four combinations cover every machine here: CoreXY or Monolith motion, with the
docks riding the gantry that moves in Z, or bolted to a fixed frame.

Monolith is the Monolith3D gantry platform, which LDO sells as milled kits for a
V2.4 frame and a Trident frame, so it appears in both rows. Bed-slingers, CoreXZ
and delta machines are out of scope: the changer needs a CoreXY or Monolith
gantry with either the gantry moving in Z or the bed doing it. AB (two XY motors)
and AWD (four) are the same package.

## Then: new build, or a printer you already have

- **New build:** the folder `--out` wrote is the whole toolchanger configuration.
  Copy it to `~/printer_data/config/toolchanger/`, put your board definitions in
  `printer.cfg`, and add `[include toolchanger/*.cfg]`. Then continue at
  [step 4 of For testers](testers.md#step-by-step).
- **Existing working printer:** convert its config first, in one pass, so the
  stock toolhead and everything that used it is commented out:

  ```bash
  python "Printer Config Converter/check_conflicts.py" ~/printer_data/config
  python "Printer Config Converter/convert_config.py"  ~/printer_data/config
  python "Printer Config Converter/check_conflicts.py" converted
  ```

  Both headings of the last command should say "none". Then put the `--out`
  folder beside it. The conversion page explains every line it touched:
  [Converting an existing printer](../conversion/README.md).

## Start from the config you already have

Prebuilt, kit or custom: the intake is the same. Read the printer's own config
first, then convert and build on top of it. Nothing about the board, the drivers
or the motors is assumed.

```bash
python "Printer Config Converter/inspect_config.py" ~/printer_data/config
python "Printer Config Converter/convert_config.py" ~/printer_data/config --out ~/yudx-copy
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --build b --hydra <hydra-uuid> --toolhead <carriage-board-uuid>
```

The first command writes `MACHINE_INVENTORY.txt`: kinematics, AB or four-motor
XY, Z motors, dock style, exactly which sections the changer replaces, and
anything that stops the job. If the folder also holds a bundle's `manifest.json`,
the report starts with **From the machine generator (bundle handoff)**: the
machine it describes, what the bundle covers, what this package adds, whether
there is anything to remove, where the docks park, and what is still needed. The
conversion is refused when it would remove a stepper with the stock toolhead
board. Full page: [Start from the config you already
have](bring-your-own-config.md).

## If you have no printer.cfg yet

Write the machine side first — mainboard, drivers, motors, endstops, bed and
leveling — in your own `printer.cfg`, and add the changer on top with one line:

```ini
[include toolchanger/*.cfg]
```

Then run the same steps above. The intake reads what you wrote, and
`configure.py` fills the changer's pins and dock row. This package owns the
changer only: it does not own the machine, and it is not a second Klipper.

A single-toolhead config from
[`CNCTrix/corexy-klipper-config-gen`](https://github.com/CNCTrix/corexy-klipper-config-gen)
still works as a donor: run `convert_config.py` on what it wrote before you add
this package. Copy the **converted** `essential_macros.cfg` too — keeping the
original next to the changer leaves two `PRINT_START` macros, and Klipper refuses
to load. Most stock configs and that donor call `PRINT_START` and `PRINT_END`,
which this package ships as aliases for `START_PRINT` and `END_PRINT`.

## The rest is one page, not one setting

Milestones, order and the parts that need a terminal:
[For testers](testers.md). Docks, nozzle offsets and the wiper are measured on
the machine, in steps 8 and 9 of that page.

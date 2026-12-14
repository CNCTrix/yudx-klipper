# Pick your build

The machine itself comes from
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer):
its CAD, STLs, bill of materials and assembly PDF. This page chooses only the
Klipper side. [Where this package fits](upstream.md) shows how the two meet.

The three hardware choices are explained on the front page: [what heats the
eight hotends](../README.md#1-what-heats-the-eight-hotends), [what sits on the
carriage](../README.md#2-what-sits-on-the-carriage) and [how each board reaches
the host](../README.md#3-how-each-board-reaches-the-host). This page covers what
is left: the machine itself, the four build letters, and the command.

## The nine combinations

Find your heater board and carriage answer in [the nine
combinations](../README.md#the-nine-combinations). Each row gives the flags you
type. Nothing else changes between the rows.

Where each way is written down: your own boards in
[MCU options](../mcu/README.md), the Hydra in [its board
page](../board-sets/pulsar3d-hydra/README.md), the four Micro 4 boards in [their
board set](../board-sets/mellow-micro4-x4/README.md), and the carriage in
[Wiring](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none).

## The four builds

The four `--build` letters are shortcuts for the four common wiring combinations
with a Hydra. Any CAN board on the carriage does the job of B or C, and any USB
board the job of D. `--list-builds` prints them.

| Build | Carriage board | Hydra | Adapter the buses need | Firmware builds |
|---|---|---|---|---|
| **A. Direct** | none, extruder wired to the mainboard | CAN | one CAN adapter for the Hydra | mainboard, Hydra |
| **B. All CAN** | a CAN board | CAN | one adapter that can also power the carriage board (a UTOC-1 does) | mainboard, Hydra, that board |
| **C. Carriage CAN, Hydra USB** | a CAN board | USB | one adapter for the carriage board only (a U2C does) | mainboard, Hydra, that board |
| **D. All USB** | a USB board | USB | none | mainboard, Hydra, that board |

The wiring for each is in [Wiring and power](../wiring/README.md) as schemes A, B
and C, with the pinouts, the fusing and the termination rules.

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
anything that stops the job. The conversion is refused when it would remove a
stepper with the stock toolhead board. Full page: [Start from the config you
already have](bring-your-own-config.md).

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

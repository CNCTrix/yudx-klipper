# Pick your build

Which machine are you adding the changer to? Two answers, one command either way.

```bash
python configure.py --list-printers
```

```text
Prebuilt printers - motion, dock side and mount come with the name:
  1  Voron 2.4 / Formbot 2.4 kit (CoreXY, docks on the gantry)
  2  Voron Trident (CoreXY, fixed gantry, moving bed)
  3  Sovol SV08 (CoreXY, docks on the gantry)
  4  Monolith gantry on a V2.4 frame (flying gantry)
  5  Monolith gantry on a Trident frame (fixed gantry, moving bed)
  0  New build - you provide the parts (type, size, wiring)
```

The three named machines are shortcuts for owners of that printer. They are not
required and they are not the supported list: no printer is preferred. `0` plus
the four questions below fits any frame, and `--printer "Any name"` works too.

## Prebuilt: one number

**Prebuilt printer.** If the menu lists your machine, `--printer 1` (or its name,
for example `--printer voron-24`) is the whole machine question. The name decides
the motion, which side of the frame the docks hang on and the dock mount, so
nothing else is asked about the frame. If your printer is not listed, use
`--printer 0` below; that is the normal way in.

```bash
python configure.py --out ~/yudx-build --printer 1 \
  --interface can --hydra <hydra-uuid>
```

## New build: your parts

`--printer 0` for a machine that is not in the menu - your own frame, a
conversion, or a CoreXY nobody has listed. The name is free text, so
`--printer "VzBot 330"` works too, and the four questions below are what the
menu would otherwise have answered for you:

| Question | How to answer it from your own machine | The flag |
|---|---|---|
| **What motion?** | `[printer] kinematics` in your own `printer.cfg` | `--kinematics corexy` or `monolith` |
| **How many XY motors?** | Count them: two (AB) or four (AWD). The package takes the same copy either way | `--xy-drive ab` or `awd` |
| **How big is it?** | The build area on the spec sheet, `position_max` in your config, or a tape measure | `--size 350x350` |
| **Where do the docks park?** | Does the whole gantry climb on its Z motors? Then the docks ride it. Does the bed rise while the gantry stays put? Then they bolt to the frame | `--dock-style gantry` or `fixed`; `--dock-mount` overrides |

```bash
python configure.py --out ~/yudx-build --printer 0 \
  --kinematics corexy --xy-drive ab --size 350x350 --dock-style gantry \
  --interface can --hydra <hydra-uuid>
```

The build area is what the dock row is checked against: eight 40 mm docks need
at least 280 mm of X travel, and a row that cannot fit is reported before anything
is installed.

## Both paths: the wiring

| Question | How to answer it from your own machine | The flag |
|---|---|---|
| **What sits on the carriage?** | Follow the YUDX extruder's stepper wires. If they run to the printer mainboard through the umbilical, nothing does. If they end at a small board on the carriage, that board does - and whether it is wired CAN or USB | `--toolhead-board none`, `can` or `usb` |
| **Which bus is the Hydra on?** | The cable from the Hydra to the host: `can0` through an adapter, or USB | `--hydra-bus can` or `usb` |

No board, adapter or host is chosen here: whatever you already own fits, and the
pins, MCU IDs and dock row come from your own config or your own board's pinout.
When one of them is missing, the tool prints what it is, why the copy needs it and
where to find it - in the terminal and in `BUILD_SHEET.txt`. Prefer being asked?
`--wizard` prints the same menu and asks only what your answer left open - the
machine, your mainboard, then the wiring and the IDs. A board with a table in
`machines/boards.json` fills the changer's seven pins, so a printer whose
mainboard has a table there ends with nothing left to type.

The answers are also four letters: `--build a`, `--build b`, `--build c`,
`--build d`. `--list-builds` prints the four with the two choices behind each
one.

## The four builds

The letters are combinations, not products. Any CAN board on the carriage does
the job of B or C and any USB board the job of D; the adapter column is
whatever your host and boards need. The Mellow Fly Tool-Lite and the UTOC-1/U2C are
the parts this repository is built around, not requirements.

Two more choices sit beside the build letter, and neither changes it:

- **The carriage board.** A **Mellow Fly Tool-Lite**, or none at all on the
  direct umbilical — both are described in
  [Wiring](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none).
- **What heats the hotends.** One Pulsar3D Hydra, which every build above
  assumes, or four Mellow Fly Micro 4 boards, two hotends each, in
  [the alternative rear board set](../board-sets/mellow-micro4-x4/README.md).

| Build | Carriage board | Hydra | Adapter the buses need | Firmware builds |
|---|---|---|---|---|
| **A. Direct** | none - YUDX extruder wired to the mainboard | CAN | one CAN adapter for the Hydra (UTOC-1 or U2C, for example) | mainboard, Hydra |
| **B. All CAN** | a CAN board on the carriage (the Tool-Lite here) | CAN | one CAN adapter that can also power the carriage board (a UTOC-1 does) | mainboard, Hydra, that board |
| **C. Carriage CAN, Hydra USB** | a CAN board on the carriage (the Tool-Lite here) | USB | one CAN adapter for the carriage board only (a U2C does) | mainboard, Hydra, that board |
| **D. All USB** | a USB board on the carriage | USB | none | mainboard, Hydra, that board |

`--toolhead-board tool-lite` names Mellow's board, and `--toolhead-board can` is
the same build for any other CAN board: use `can` when the board on your
carriage is an EBB, an SB2209 or anything else.

The wiring for each is in [Wiring and power](../wiring/README.md) as schemes A, B
and C; the wiring page has the pinouts, the fusing and the termination rules.
Which firmware each board needs is in
[Interfaces](interfaces.md#firmware-reminder).

### The dock mount, if yours is different

`--dock-mount` wins over `--dock-style`, so a flying-gantry machine with the
docks on the front extrusion is `--dock-style gantry --dock-mount
frame_front_top`. With neither flag it keeps the shipped `frame_front_top`
default, and the run prints what it settled on:

```text
machine: new build - AB XY motors, monolith kinematics, dock mount flying_gantry
```

The same run writes `BUILD_SHEET.txt` into the output folder - your machine, your
dock row as you passed it, every placeholder still open, and the six steps in
order. It is built from the values that produced the configs, so the sheet cannot
disagree with them:

```text
Machine
  kinematics: corexy   dock style: gantry   dock mount: flying_gantry
Fill these in before starting Klipper
  __PROBE_PIN__
Then, in this order
  4. Measure and save the row: SET_DOCK_ROW X=.. Y=.. Z=.. PITCH=..
```

Converting an existing printer is the same command plus the conversion pass on its
own config, which is the section after this one.

### The menu is five names, not a list of supported printers

| # | Machine | Motion | Docks |
|---|---|---|---|
| 1 | Voron 2.4 / Formbot 2.4 kit | corexy | ride the flying gantry, no dock height |
| 2 | Voron Trident | corexy | fixed gantry, bed moves in Z, dock height absolute |
| 3 | Sovol SV08 | corexy | ride the flying gantry, no dock height |
| 4 | Monolith gantry on a V2.4 frame | monolith | ride the flying gantry, no dock height |
| 5 | Monolith gantry on a Trident frame | monolith | fixed gantry, bed moves in Z, dock height absolute |

Everything else is `--printer 0` and the four flags above, which is the normal way
in. The four combinations keep keys of their own (`corexy-gantry`, `corexy-fixed`,
`monolith-gantry`, `monolith-fixed`) for scripts, but they are answers, not menu
items - nobody owns a printer called "corexy-fixed".

Monolith is the Monolith3D gantry platform, which LDO sells as milled kits for a
V2.4 frame and a Trident frame, so it appears in both rows. Bed-slingers,
CoreXZ and delta machines are out of scope: the changer needs a CoreXY or Monolith
gantry with either the gantry moving in Z or the bed doing it. Both AB (two XY
motors) and AWD (four) are the same package; nothing here cares which.

### Naming one you will reuse

Only if you want the machine to have a name and be reusable: one entry, no code.
Copy this into `machines/printers.json`, add `"prebuilt": true` and it joins the
menu with the next `--list-printers`; leave that line out and `--printer` still
accepts the key for scripts. Either way the name works straight away.

```json
"my-printer": {
  "label": "VzBot 330 with a Monolith gantry",
  "kinematics": "monolith",
  "style": "gantry",
  "dock_mount": "flying_gantry",
  "note": "gantry moves in Z, docks ride with it"
}
```

`kinematics` is `corexy` or `monolith`; `style` is `gantry`, `fixed` or `null`, and
the mount must be the one that style implies. What no profile decides: the dock
row, nozzle offsets, wiper and park positions, and the seven pins - the row is
measured on the machine in [step 8](testers.md#step-by-step).

## One command per build

The build letter carries the wiring; the rest is your machine.

```bash
# A. Direct wiring, Hydra on CAN
python configure.py --out ~/yudx-build --build a --hydra <hydra-uuid>

# B. A CAN board on the carriage, Hydra on CAN
python configure.py --out ~/yudx-build --build b --hydra <hydra-uuid>   --toolhead <carriage-board-uuid>

# C. A CAN board on the carriage, Hydra on USB
python configure.py --out ~/yudx-build --build c --hydra /dev/serial/by-id/<hydra>   --toolhead <carriage-board-uuid>

# D. Hydra and the carriage board both on USB
python configure.py --out ~/yudx-build --build d --hydra /dev/serial/by-id/<hydra>   --toolhead /dev/serial/by-id/<carriage-board>

# the same as B, without naming a board brand
python configure.py --out ~/yudx-build --toolhead-board can --hydra <hydra-uuid>   --toolhead <carriage-board-uuid>
```

Add `--kinematics monolith --dock-style fixed` (or a `--printer` name), and
`--dock-z` when the bed moves. Add `--tools 4`, `--dock-x`, `--dock-y`, `--pitch`
and `--pitch-y` when you already know the row.

The ID form follows the bus, and the tool refuses the wrong one rather than
writing it: a CAN UUID is the twelve hex characters `canbus_query.py can0` prints,
a USB ID is the `/dev/serial/by-id/...` path `ls /dev/serial/by-id/` prints.

Any other combination is one flag away - `--toolhead-board none|can|tool-lite|usb` with
`--hydra-bus can|usb`. That includes the two the four builds leave out: no
toolhead board with a USB Hydra, and a USB toolhead board on a CAN Hydra.

Prefer being asked? `--wizard` prompts for the machine, the dock style, the
mainboard, the build and the IDs, then writes the same folder. The mainboard
question takes any name; one with a pin table fills the seven pins, and a blank
answer leaves them to `--pin` as before.

## Every flag, once

All of them are in `python configure.py --help`. Nothing here needs a worksheet.

| Flag | Default | What it does |
|---|---|---|
| `--out DIR` | required | where the finished copy is written; required unless `--list-printers` |
| `--printer NUMBER\|NAME` | `custom` | a menu number (`1`-`5`), a prebuilt name, or `0` for a new build |
| `--list-printers` | off | print the menu - five prebuilt machines and a new build - then exit |
| `--xy-drive ab\|awd` | `ab` | two or four XY motors: the copy is the same, and a new build records it on the sheet |
| `--size XxY` | unset | build area in mm, e.g. `--size 350x350`; checks the dock row fits |
| `--kinematics` | `corexy` | `corexy` or `monolith`; named in the summary and on the build sheet |
| `--dock-style` | unset | `gantry` = docks ride the Z-moving gantry; `fixed` = fixed gantry, bed moves in Z |
| `--dock-mount MOUNT` | preset, else `frame_front_top` | `flying_gantry`, `fixed_gantry` or `frame_front_top`; wins over `--dock-style` |
| `--tools N` | 8 | tools, 1 to the number of shipped tool files (8 today) |
| `--dock-x MM` | 10 | X of the T0 dock centre |
| `--dock-y MM` | 0 | Y of the T0 dock centre |
| `--dock-z MM` | unset | dock height, one value for the row; ignored for `flying_gantry`, required for the two frame mounts |
| `--pitch MM` | 40 | dock spacing along X |
| `--pitch-y MM` | 0 | dock spacing along Y |
| `--interface` | `can` | `can`, `usb`, `mixed` or `direct`: which `[mcu]` blocks are written |
| `--build LETTER` | unset | `a`, `b`, `c` or `d`: the wiring table above in one flag |
| `--toolhead-board` | from `--build` or `--interface` | `none`, `can`, `tool-lite` or `usb`; wins over both. `tool-lite` is Mellow's Fly Tool-Lite; the older `flylite` spelling is still accepted |
| `--hydra-bus` | from `--build` or `--interface` | `can` or `usb`; wins over both |
| `--list-builds` | off | print the four builds and what they leave out, then exit |
| `--wizard` | off | print the menu, then ask only what your answer left open (new build: motion, XY motors, size, docks; both: mainboard, wiring and IDs) |
| `--hydra ID` | placeholder | Hydra CAN UUID, or its `/dev/serial/by-id/` path for USB |
| `--toolhead ID` | placeholder | toolhead board CAN UUID or USB path; unused by `direct` |
| `--pin NAME=VALUE` | none | fill one `__NAME__`; repeatable, and what you re-run with |
| `--force` | off | replace `--out` if it already exists |

It exits 0 when the copy is complete and 2 while placeholders remain, so it can
gate a script. Every run also writes `BUILD_SHEET.txt` next to the configs.

## The one thing you fill in next

The copy exits 2 the first time, and that is deliberate: it names the pins only
you know.

```text
Re-run with --pin NAME=VALUE for each one, then install.
  __PROBE_PIN__  __PART_FAN_PIN__  __HOTEND_FAN_PIN__
  __E_STEP_PIN__  __E_DIR_PIN__  __E_ENABLE_PIN__  __E_UART_PIN__
```

Seven pins, once. On build A they are mainboard pins (`PA0`, `PE5`, ...); on
builds B and C they are the carriage board's (`toolhead:gpio22` on a Tool-Lite);
on build D they belong to the USB board you fitted.

Most of the time you do not type them at all: `--mainboard <your board>` fills
every pin from `machines/boards.json` when the table knows your board (run
`--list-mainboards` to see the keys), and converting an existing printer fills
them from the pins its old toolhead used. Any other board name is accepted
too: it fills nothing, says so, and asks for the same seven pins, which are
the same seven on every board. AB and AWD are the same job as well - this
package leaves the X/Y motors, drivers and endstops to your own config. Add
the rest and run the same command again with
`--force`, and it finishes with "No placeholders left":

```bash
python configure.py --out ~/yudx-build --interface can --hydra <hydra-uuid> \
  --toolhead <carriage-board-uuid> --dock-mount flying_gantry --force \
  --pin PROBE_PIN=toolhead:gpio22 --pin PART_FAN_PIN=toolhead:gpio13 \
  --pin HOTEND_FAN_PIN=toolhead:gpio14 --pin E_STEP_PIN=toolhead:gpio24 \
  --pin E_DIR_PIN=toolhead:gpio23 --pin E_ENABLE_PIN=toolhead:gpio29 \
  --pin E_UART_PIN=toolhead:gpio25
```

## Then: new build, or a printer you already have

- **New build** - the folder `--out` wrote is the whole toolchanger configuration.
  Copy it to `~/printer_data/config/toolchanger/`, put your board definitions in
  `printer.cfg`, and add `[include toolchanger/*.cfg]`. Continue at
  [Step 4 on the tester page](testers.md#step-by-step).
- **Existing working printer** - convert its config first, in one pass, so the
  stock toolhead and everything that used it is commented out:

  ```bash
  python "Printer Config Converter/check_conflicts.py" ~/printer_data/config
  python "Printer Config Converter/convert_config.py"  ~/printer_data/config
  python "Printer Config Converter/check_conflicts.py" converted
  ```

  Both headings of the last command should say "none". Then put the `--out`
  folder beside it as above. The conversion page explains every line it touched:
  [Converting an existing printer](../conversion/README.md).

## Start from the config you already have

Prebuilt, kit or custom build: the intake is the same. Read the printer's own
config first, then convert and build on top of it. Nothing about the board, the
drivers or the motors is assumed.

```bash
python "Printer Config Converter/inspect_config.py" ~/printer_data/config
python "Printer Config Converter/convert_config.py" ~/printer_data/config --out ~/yudx-copy
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --build b --hydra <hydra-uuid> --toolhead <carriage-board-uuid>
```

The first command writes `MACHINE_INVENTORY.txt`: kinematics, AB or four-motor
XY, Z motors, dock style, exactly which sections the changer replaces, and
anything that stops the job. The conversion is refused when it would remove a
stepper with the stock toolhead board. Full page:
[Start from the config you already have](bring-your-own-config.md).

## If you have no printer.cfg yet

Building a machine from scratch? Generate the printer side first, then add the
changer on top. [`CNCTrix/corexy-klipper-config-gen`](https://github.com/CNCTrix/corexy-klipper-config-gen)
is the matching generator: it writes a complete printer.cfg for a CoreXY or
Monolith frame - mainboard, drivers, motors, endstops, probe, bed, `essential_macros.cfg`,
wiring and a bill of materials - from a guided form or the command line.

```bash
# 1. generate the machine (its own repo, its own instructions)
git clone https://github.com/CNCTrix/corexy-klipper-config-gen
python corexy-klipper-config-gen/generate.py --help

# 2. remove the stock toolhead from what it wrote
python "Printer Config Converter/convert_config.py" ~/printer_data/config

# 3. add the changer to the converted copy
python configure.py --out ~/yudx-build --build b --hydra <hydra-uuid>   --toolhead <carriage-board-uuid>
```

Step 2 is the one that makes this work, and it is tested against that generator's
own golden configs: the converter disables the sections that belong to the stock
toolhead (`[mcu toolhead]`, `[extruder]`, its `[tmc2209 extruder]`, `[probe]`,
`[fan]`, `[heater_fan hotend_fan]`, `[adxl345]` when the accelerometer was on the
toolhead) and adds the include. Re-running the conflict checker afterwards reports
no shared sections and no shared macros, because the generator keeps its start and
end macros in `essential_macros.cfg` and this package defines none of them.

The slicer side needs no edit either: the generator and most stock configs call
`PRINT_START` and `PRINT_END`, and this package ships those two as aliases that
forward to `START_PRINT` and `END_PRINT`. Copy the **converted** `essential_macros.cfg`
too - keeping the original next to the changer leaves two `PRINT_START` macros and
Klipper refuses to load.

That split is deliberate: the generator owns the machine, this package owns the
changer. Neither one is a second Klipper.

## The rest is one page, not one setting

Milestones, order and the parts that need a terminal:
[For testers](testers.md). Docks, nozzle offsets and the wiper are measured on the
machine, in steps 8 and 9 of that page - no worksheet, no list of single changes.

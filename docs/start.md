# Pick your build

Three choices decide everything else: what sits on the carriage, how the Hydra
reaches the host, and where the docks park. Answer those and this page gives you one command, the parts you
need, and the two or three steps that follow. There is no per-setting
worksheet, and if you would rather be asked than type flags, `--wizard` asks the
three questions below and writes the same folder.

| Your choice | The options | What it decides |
|---|---|---|
| **Toolhead** | YUDX extruder wired straight to the mainboard, or the optional Mellow Fly Lite on the carriage | whether there is a second (third) MCU |
| **Hydra bus** | CAN, or USB | what you flash, and whether you need a USB-to-CAN adapter |
| **Host** | Raspberry Pi 4/5, BTT CB1/CB2, CM4/CM5, a Linux PC | the Pi has no CAN, so a CAN bus needs an adapter |

The table is also a flag: `--build a`, `--build b`, `--build c`, `--build d`.
`--list-builds` prints the four with the two choices behind each one.

## The four builds

| Build | Toolhead board | Hydra | Adapter you also need | Firmware builds |
|---|---|---|---|---|
| **A. Direct** | none - YUDX extruder wired to the mainboard | CAN | UTOC-1 or U2C | mainboard, Hydra |
| **B. Fly Lite, all CAN** | Mellow Fly Lite | CAN | UTOC-1 (it also feeds the Fly Lite 24 V) | mainboard, Hydra, Fly Lite |
| **C. Fly Lite on CAN, Hydra on USB** | Mellow Fly Lite | USB | U2C, for the toolhead only | mainboard, Hydra, Fly Lite |
| **D. All USB** | a USB toolhead board - not the Fly Lite | USB | none | mainboard, Hydra, that board |

The wiring for each is in [Wiring and power](../wiring/README.md) as schemes A, B
and C; the wiring page has the pinouts, the fusing and the termination rules.
Which firmware each board needs is in
[Interfaces](interfaces.md#firmware-reminder).

## Describe your machine

Two things decide the build: the motion, and where the docks park. Custom frames,
modified kits and conversions are described on the command line, and that is the
normal way in. The catalogue is a shortcut for machines somebody already named -
it is not the list of machines the changer supports.

### Your own build, or a conversion

Most CoreXY and Monolith machines are not in any list. Two flags describe yours:

```bash
python configure.py --out ~/yudx-build --printer custom \
  --kinematics monolith --dock-style gantry \
  --interface can --hydra <hydra-uuid> --toolhead <flylite-uuid>
```

| Flag | Values | What it does |
|---|---|---|
| `--kinematics` | `corexy`, `monolith` | names the motion in the build summary |
| `--dock-style` | `gantry`, `fixed` | sets the mount: `flying_gantry` or `fixed_gantry` |

`--dock-mount` wins over both, so a flying-gantry machine with the docks on the
front extrusion is `--dock-style gantry --dock-mount frame_front_top`. With neither
flag it keeps the shipped `frame_front_top` default, and the run prints what it
settled on:

```text
machine: custom build - monolith kinematics, dock style gantry, mount flying_gantry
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

### Or start from a name

If your machine is one of these, the name only pre-fills the dock mount and style. Every
cell is one motion and one docking arrangement:

| | `gantry` - docks ride the gantry that moves in Z | `fixed` - fixed gantry, bed moves in Z |
|---|---|---|
| `corexy` | `corexy-gantry` | `corexy-fixed` |
| `monolith` | `monolith-gantry` | `monolith-fixed` |

| Shortcut | Points at |
|---|---|
| `voron-24`, `sv08` | `corexy-gantry` |
| `voron-trident` | `corexy-fixed` |
| `monolith-24` | `monolith-gantry` |
| `monolith-trident` | `monolith-fixed` |
| `custom` | your own build, from the two flags above |

```bash
python configure.py --list-printers
```

Monolith is the Monolith3D gantry platform, which LDO sells as milled kits for a
V2.4 frame and a Trident frame, so it appears in both columns. Bed-slingers,
CoreXZ and delta machines are out of scope: the changer needs a CoreXY or Monolith
gantry with either the gantry moving in Z or the bed doing it.

The file is validated as it loads: a kinematics outside `corexy` and `monolith`, a
style outside `gantry` and `fixed`, or a mount that disagrees with the style stops
the tool and names the entry.

### Naming one you will reuse

Only if you want the machine to have a name and be reusable: one entry, no code.
Copy this into `machines/printers.json` and `--printer` accepts it straight away.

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

# B. Fly Lite and Hydra both on CAN
python configure.py --out ~/yudx-build --build b --hydra <hydra-uuid>   --toolhead <flylite-uuid>

# C. Fly Lite on CAN, Hydra on USB
python configure.py --out ~/yudx-build --build c --hydra /dev/serial/by-id/<hydra>   --toolhead <flylite-uuid>

# D. Hydra and the toolhead board both on USB
python configure.py --out ~/yudx-build --build d --hydra /dev/serial/by-id/<hydra>   --toolhead /dev/serial/by-id/<toolhead-board>
```

Add `--kinematics monolith --dock-style fixed` (or a `--printer` name), and
`--dock-z` when the bed moves. Add `--tools 4`, `--dock-x`, `--dock-y`, `--pitch`
and `--pitch-y` when you already know the row.

The ID form follows the bus, and the tool refuses the wrong one rather than
writing it: a CAN UUID is the twelve hex characters `canbus_query.py can0` prints,
a USB ID is the `/dev/serial/by-id/...` path `ls /dev/serial/by-id/` prints.

Any other combination is one flag away - `--toolhead-board none|flylite|usb` with
`--hydra-bus can|usb`. That includes the two the four builds leave out: no
toolhead board with a USB Hydra, and a USB toolhead board on a CAN Hydra.

Prefer being asked? `--wizard` prompts for the machine, the dock style, the build
and the IDs, then writes the same folder.

## Every flag, once

All of them are in `python configure.py --help`. Nothing here needs a worksheet.

| Flag | Default | What it does |
|---|---|---|
| `--out DIR` | required | where the finished copy is written; required unless `--list-printers` |
| `--printer NAME` | `custom` | a profile from `machines/printers.json`; pre-fills the dock mount and style |
| `--list-printers` | off | print every profile and the two motions, then exit |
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
| `--toolhead-board` | from `--build` or `--interface` | `none`, `flylite` or `usb`; wins over both |
| `--hydra-bus` | from `--build` or `--interface` | `can` or `usb`; wins over both |
| `--list-builds` | off | print the four builds and what they leave out, then exit |
| `--wizard` | off | ask the machine, dock style, build and IDs on a terminal, then run |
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
builds B and C they are the Fly Lite's (`toolhead:gpio22`, ...); on build D they
belong to the USB toolhead board you fitted.

Most of the time you do not type them at all: `--mainboard btt_octopus` (or
`fly_lite`, `spider_v2_2` - see `--list-mainboards`) fills every pin from
`machines/boards.json`, and converting an existing printer fills them from the
pins its old toolhead used. Any other board name is accepted too: it fills
nothing, says so, and asks for the same seven pins, which are the same seven
on every board. AB and AWD are the same job as well - this package leaves the
X/Y motors, drivers and endstops to your own config. Add the rest and run the same command again with
`--force`, and it finishes with "No placeholders left":

```bash
python configure.py --out ~/yudx-build --interface can --hydra <hydra-uuid> \
  --toolhead <flylite-uuid> --dock-mount flying_gantry --force \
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
    --out ~/yudx-build --build b --hydra <hydra-uuid> --toolhead <flylite-uuid>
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
python configure.py --out ~/yudx-build --build b --hydra <hydra-uuid>   --toolhead <flylite-uuid>
```

Step 2 is the one that makes this work, and it is tested against that generator's
own golden configs: the converter disables the sections that belong to the stock
toolhead (`[mcu toolhead]`, `[extruder]`, its `[tmc2209 extruder]`, `[probe]`,
`[fan]`, `[heater_fan hotend_fan]`, `[adxl345]` when the accelerometer was on the
toolhead) and adds the include. Re-running the conflict checker afterwards reports
no shared sections and no shared macros, because the generator keeps its start and
end macros in `essential_macros.cfg` and this package defines none of them.

The slicer side needs no edit either: the generator and Voron-derived configs call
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

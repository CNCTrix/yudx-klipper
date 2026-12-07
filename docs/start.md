# Pick your build

Three choices decide everything else: what sits on the carriage, how the Hydra
reaches the host, and where the docks park. Answer those and this page gives you one command, the parts you
need, and the two or three steps that follow. There is no per-setting worksheet.

| Your choice | The options | What it decides |
|---|---|---|
| **Toolhead** | YUDX extruder wired straight to the mainboard, or the optional Mellow Fly Lite on the carriage | whether there is a second (third) MCU |
| **Hydra bus** | CAN, or USB | what you flash, and whether you need a USB-to-CAN adapter |
| **Host** | Raspberry Pi 4/5, BTT CB1/CB2, CM4/CM5, a Linux PC | the Pi has no CAN, so a CAN bus needs an adapter |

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

Run it from the repository root. Fill in the IDs with what `ls
/dev/serial/by-id/` (USB) or `~/klipper/scripts/canbus_query.py can0` (CAN) prints.

```bash
# A. Direct wiring, Hydra on CAN
python configure.py --out ~/yudx-build --interface direct \
  --hydra <hydra-uuid> --dock-mount flying_gantry

# B. Fly Lite and Hydra both on CAN
python configure.py --out ~/yudx-build --interface can \
  --hydra <hydra-uuid> --toolhead <flylite-uuid> --dock-mount flying_gantry

# C. Fly Lite on CAN, Hydra on USB
python configure.py --out ~/yudx-build --interface mixed \
  --hydra /dev/serial/by-id/<hydra> --toolhead <flylite-uuid> --dock-mount flying_gantry

# D. Both on USB
python configure.py --out ~/yudx-build --interface usb \
  --hydra /dev/serial/by-id/<hydra> --toolhead /dev/serial/by-id/<toolhead-board> --dock-mount flying_gantry
```

`--dock-mount` is `flying_gantry` if the docks ride on the gantry, `fixed_gantry`
for a moving-bed printer, or `frame_front_top`; the three are described in
[Hardware](hardware.md#where-the-docks-can-go). Add `--tools 4` for a four-tool
set-up, and `--dock-x`, `--dock-y`, `--dock-z`, `--pitch` and `--pitch-y` when
you already know the row.

Your Hydra on USB with direct wiring is the one combination the command does not
write for you: use `--interface usb`, then delete the `[mcu toolhead]` block it
writes, because there is no toolhead board. The blocks are also in
[`mcu/`](../mcu/README.md) if you would rather paste them yourself.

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
| `--tools N` | 8 | tools, 1 to 32 |
| `--dock-x MM` | 10 | X of the T0 dock centre |
| `--dock-y MM` | 0 | Y of the T0 dock centre |
| `--dock-z MM` | unset | dock height, one value for the row; ignored for `flying_gantry`, required for the two frame mounts |
| `--pitch MM` | 40 | dock spacing along X |
| `--pitch-y MM` | 0 | dock spacing along Y |
| `--interface` | `can` | `can`, `usb`, `mixed` or `direct`: which `[mcu]` blocks are written |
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
belong to the USB toolhead board you fitted. Add them and
run the same command again with `--force`, and it finishes with "No placeholders
left":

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

## The rest is one page, not one setting

Milestones, order and the parts that need a terminal:
[For testers](testers.md). Docks, nozzle offsets and the wiper are measured on the
machine, in steps 8 and 9 of that page - no worksheet, no list of single changes.

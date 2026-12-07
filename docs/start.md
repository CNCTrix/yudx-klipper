# Pick your build

Two choices decide everything else: what sits on the carriage, and how the Hydra
reaches the host. Answer those and this page gives you one command, the parts you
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
| **D. All USB** | Mellow Fly Lite | USB | none | mainboard, Hydra, Fly Lite |

The wiring for each is in [Wiring and power](../wiring/README.md) as schemes A, B
and C; the wiring page has the pinouts, the fusing and the termination rules.
Which firmware each board needs is in
[Interfaces](interfaces.md#firmware-reminder).

## Say which printer you have

`--printer` takes a machine profile from `machines/printers.json`, or `custom`.
The profile supplies the one choice that follows from the machine itself - where
the docks mount - and `--list-printers` prints every profile with its reasoning:

```bash
python configure.py --list-printers
```

| Profile | Machine | Z moves | Dock mount it presets |
|---|---|---|---|
| `custom` | your own build, or a printer being converted | your call | none - you pass `--dock-mount` |
| `voron-24` | Voron 2.4, Formbot 2.4 kit | gantry | `flying_gantry` |
| `voron-trident` | Voron Trident | bed | `fixed_gantry` |
| `sv08` | Sovol SV08 | gantry | `flying_gantry` |
| `corexy-gantry` | CoreXY or CoreXZ with a Z-moving gantry: V-Core 4, VzBot, Mercury One, and their copies | gantry | `flying_gantry` |
| `corexy-movebed` | CoreXY with a Z-moving bed and a fixed gantry: the Trident class | bed | `fixed_gantry` |
| `bed-slinger` | Cartesian bed-slinger: Ender 3 and its copies | bed | `fixed_gantry` |
| `cartesian-gantry` | Cartesian with a Z-moving gantry, as some enclosed bed-slingers have | gantry | `flying_gantry` |

Three named machines and four motion families cover the printers people convert;
`custom` is the eighth. A name that is not a profile stops with the list of
profiles, and `--dock-mount` always wins over the profile when you pass both.

### Adding your own printer

One entry, no code. Copy this into `machines/printers.json`, changing the values to
your machine, and `--printer` accepts it immediately:

```json
"my-printer": {
  "label": "RatRig V-Core 4, 500 mm",
  "kinematics": "corexy",
  "z_motion": "gantry",
  "dock_mount": "flying_gantry",
  "note": "gantry moves in Z, docks ride with it"
}
```

`dock_mount` is `flying_gantry`, `fixed_gantry`, `frame_front_top` or `null`; the
three are described in [Hardware](hardware.md#where-the-docks-can-go).

What no profile decides: the dock row, nozzle offsets, wiper and park positions,
and the seven pins. The row is measured on the machine in
[step 8](testers.md#step-by-step).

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
  --hydra /dev/serial/by-id/<hydra> --toolhead /dev/serial/by-id/<flylite> --dock-mount flying_gantry
```

`--dock-mount` is `flying_gantry` if the docks ride on the gantry, `fixed_gantry`
for a moving-bed printer, or `frame_front_top`; the three are described in
[Hardware](hardware.md#where-the-docks-can-go). Add `--tools 4` for a four-tool
set-up, and `--dock-x`, `--dock-y`, `--dock-z` and `--pitch` when you already know
the row.

Your Hydra on USB with direct wiring is the one combination the command does not
write for you: use `--interface usb`, then delete the `[mcu toolhead]` block it
writes, because there is no toolhead board. The blocks are also in
[`mcu/`](../mcu/README.md) if you would rather paste them yourself.

## The one thing you fill in next

The copy stops with an error the first time, and that is deliberate: it names the
pins only you know.

```text
Re-run with --pin NAME=VALUE for each one, then install.
  __PROBE_PIN__  __PART_FAN_PIN__  __HOTEND_FAN_PIN__
  __E_STEP_PIN__  __E_DIR_PIN__  __E_ENABLE_PIN__  __E_UART_PIN__
```

Seven pins, once. On build A they are mainboard pins (`PA0`, `PE5`, ...); on
builds B, C and D they are the Fly Lite's (`toolhead:gpio22`, ...). Add them and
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

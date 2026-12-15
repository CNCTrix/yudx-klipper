# Adding Your Printer Config to the YUDX-Klipper Repo

This document explains exactly what configurations you need to add to your
repository checkout of `Mellow-3D/klipper-docs` (or your fork) so the YUDX
tool-changer can be configured for your specific printer.

## Overview

The YUDX Klipper config is **printer-agnostic** — it does not come with any
prebuilt printer configurations. You must:

1. Copy your existing printer's `printer.cfg` and all included files into the
   `Printer Config Converter/my_printer/` folder
2. Run the converter to produce a YUDX-ready config
3. Fill in the blanks (USB serial IDs, CAN UUIDs, dock positions, pin mappings)
4. Copy the converted config to your printer's `~/printer_data/config/`

## Step-by-Step Workflow

### Step 1: Gather Your Printer's Config Files

From your printer's web interface (Mainsail: `Machine → Configuration files`;
Fluidd: Configuration icon), download:

| File | Required | Source |
|------|----------|--------|
| `printer.cfg` | Yes | Mainsail/Fluidd Machine → Configuration files |
| Any `.cfg` files included by `printer.cfg` | Yes | Same page — look for `[include ...]` lines |
| Any subfolders referenced by includes | Yes, if present | Same page |

**Do NOT copy:** G-code files, slicer profiles, webcam settings, `moonraker.conf`,
`klippy.env`, or virtual env files.

### Step 2: Place Files in `Printer Config Converter/my_printer/`

Place all downloaded files into this folder. The folder structure should look like:

```
Printer Config Converter/my_printer/
├── printer.cfg                    ← Required (your main config)
├── macros.cfg                     ← If included by printer.cfg
├── sovol-macros.cfg               ← If included by printer.cfg
├── timelapse.cfg                  ← If included by printer.cfg
├── options/                       ← If printer.cfg includes a subfolder
│   ├── probe/
│   │   └── stock.cfg
│   └── thermistor/
│       └── pico.cfg
└── other_custom_files.cfg         ← Any other included files
```

### Step 3: Run the Inspection

From the repo root:

```bash
cd ~/yudx-klipper
python "Printer Config Converter/inspect_config.py" my_printer
```

This creates:
- `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` — human-readable
- `Printer Config Converter/inspection/machine.json` — machine-readable for `configure.py`

The report tells you:
- Kinematics (CoreXY, Monolith, etc.)
- XY drive type (AB = 2 motors, AWD = 4 motors)
- Dock style (flying_gantry vs fixed_gantry)
- Z motor count
- What the changer will replace (stock toolboard, extruder, fans, probe)
- What information is still missing (dock style, travel, etc.)

### Step 4: Check for Conflicts

```bash
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

This lists every section and macro name that both your config and the YUDX
toolchanger define. Each conflicting item must be resolved before conversion.

Common conflicts:
- `[extruder]` — your stock extruder will be replaced by the YUDX shared extruder
- `[fan]` — the toolchanger provides its own fan sections
- `[heater_fan hotend_fan]` — provided by `00_config.cfg`
- `[save_variables]` — keep only one copy (yours or ours, not both)
- `START_PRINT`, `END_PRINT`, `T0`–`T7` macros — replaced by Klipper versions
- `PAUSE`, `RESUME`, `CANCEL_PRINT` — replaced if using `07_recovery.cfg`

### Step 5: Convert the Config

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
```

This writes `Printer Config Converter/converted/` with:
- Your original config with conflicting sections commented out
- `[include toolchanger/*.cfg]` added to `printer.cfg`
- A `CONVERSION_REPORT.txt` listing every change

### Step 6: Review the Conversion Report

Open `Printer Config Converter/converted/CONVERSION_REPORT.txt` and verify:
- All expected sections were commented out
- The include line was added correctly
- Nothing important was accidentally removed

If something was commented out that you need to keep, edit the converted file
directly and uncomment it.

### Step 7: Copy the Converted Config to Your Printer

Copy the entire `converted/` folder to your printer's `~/printer_data/config/`
folder alongside your existing `printer.cfg`. Then add:

```ini
[include toolchanger/*.cfg]
```

to your `printer.cfg` (the converter usually adds this automatically).

### Step 8: Fill in the Placeholders

Every `__PLACEHOLDER__` in the converted config must be replaced with real values:

| Placeholder | What to Fill | Where to Find It |
|-------------|--------------|------------------|
| `__HYDRA_USB_ID__` | Hydra USB serial path | `ls /dev/serial/by-id/` |
| `__HOTEND_1_2_USB_ID__` | Micro-4 board #1 USB path | `ls /dev/serial/by-id/` (one board at a time) |
| `__HOTEND_3_4_USB_ID__` | Micro-4 board #2 USB path | Same as above |
| `__HOTEND_5_6_USB_ID__` | Micro-4 board #3 USB path | Same as above |
| `__HOTEND_7_8_USB_ID__` | Micro-4 board #4 USB path | Same as above |
| `__TOOLHEAD_CAN_UUID__` | Fly Tool-Lite CAN UUID | `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` |
| `__PROBE_PIN__` | Your probe GPIO pin | Your mainboard pinout |
| `__PART_FAN_PIN__` | Your part cooling fan pin | Your mainboard pinout |
| `__HOTEND_FAN_PIN__` | Your hotend fan pin | Your mainboard pinout |
| `__E_STEP_PIN__` | Extruder stepper step pin | Your mainboard pinout |
| `__E_DIR_PIN__` | Extruder stepper dir pin | Your mainboard pinout |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin | Your mainboard pinout |
| `__E_UART_PIN__` | Extruder stepper UART pin | Your mainboard pinout |

Run `configure.py` again after filling all placeholders — it will tell you if
any remain.

## Two Build Scenarios

### Scenario A: Prebuilt Printer (SV08, Voron, Ender, etc.)

Your printer came with its own mainboard and toolhead. The converter:

1. Comments out your stock `[extruder]`, `[heater_fan]`, `[fan]`, `[probe]`
2. Comments out your stock toolhead MCU (`[mcu extra_mcu]`, etc.)
3. Adds `[mcu Hydra]` or `[mcu HOTEND_1_2]` etc. for the YUDX heater boards
4. Adds `[mcu toolhead]` if you're using the Fly Tool-Lite CAN
5. Adds `[include toolchanger/*.cfg]` to your `printer.cfg`

### Scenario B: New Build (Custom CoreXY)

You wrote your own `printer.cfg` from scratch. The converter:

1. Keeps your `[printer]`, `[stepper_x/y/z]`, endstops, bed heater, leveling
2. Adds the YUDX heater board `[mcu]` blocks
3. Adds the `[mcu toolhead]` if using Fly Tool-Lite CAN
4. Adds `[include toolchanger/*.cfg]` to your `printer.cfg`

In both cases, you must fill in the USB serial IDs and CAN UUID after compilation.

---

## Example: Prebuilt Printer (SV08-style)

**Before (`printer.cfg`):**
```ini
[mcu]
serial: /dev/serial/by-id/usb-Klipper_stm32f103xe_XXXXXXXX-if00
restart_method: command

[extruder]
step_pin: PA8
dir_pin: !PB8
enable_pin: !PB11
heater_pin: PB9
sensor_pin: PA5
sensor_type: Generic 3950
min_temp: 0
max_temp: 270
max_power: 1.0
min_extrude_temp: 170
control: pid

[tmc2209 extruder]
uart_pin: PB10
interpolate: True
run_current: 0.8
sense_resistor: 0.150

[fan]
pin: PB11
max_power: 1.0

[heater_fan]
pin: PB9
heater: extruder
heater_temp: 50.0
fan_speed: 0.2

[probe]
pin: ^PA2
```

**After Conversion (`converted/printer.cfg`):**
```ini
[mcu]
serial: /dev/serial/by-id/usb-Klipper_stm32f103xe_XXXXXXXX-if00
restart_method: command

# [extruder] -- commented out by YUDX toolchanger
# [dir_pin: !PB8] ...
# [heater_pin: PB9] ...
# [sensor_pin: PA5] ...

#[tmc2209 extruder]
# [uart_pin: PB10] ...

#[fan]
# pin: PB11
# max_power: 1.0

#[heater_fan]
# pin: PB9
# heater: extruder
# heater_temp: 50.0
# fan_speed: 0.2

#[probe]
# pin: ^PA2
# ...

[mcu Hydra]
serial: /dev/serial/by-id/usb-Klipper_stm32f446xx_AAAAAAAA-if00

[mcu toolhead]
canbus_uuid: 1a2b3c4d5e6f

[include toolchanger/*.cfg]
```

---

## Files You Should NOT Add to `my_printer/`

| File | Reason |
|------|--------|
| `moonraker.conf` | Not needed for Klipper config conversion |
| `*.gcode` files | G-code is not config |
| `*.png`, `*.jpg`, etc. | Images are not config |
| `printer_data.cfg` | Not a standard Klipper file |
| `*.py` files | Python scripts are not Klipper config |

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `inspect_config.py` says "no printer.cfg found" | Make sure `printer.cfg` is directly in `my_printer/`, not in a subfolder |
| `convert_config.py` says "section already exists" | You have a duplicate `[mcu]` or `[extruder]` — remove the stock one |
| `convert_config.py` says "section references removed board" | Your stock toolhead MCU `[mcu extra_mcu]` is referenced by other sections — move those sections to the mainboard first |
| `configure.py` says `__HYDRA_USB_ID__` placeholder remains | You forgot to fill in the USB serial ID for your Hydra board |
| `configure.py` says `__TOOLHEAD_CAN_UUID__` placeholder remains | You forgot to run `canbus_query.py can0` and fill in the UUID |

---

## Files in This Folder

| File | Purpose |
|------|---------|
| `README.md` | This guide |
| `example_printer.cfg` | Example prebuilt printer config (SV08-style) |
| `example_new_build.cfg` | Example new build config (custom CoreXY) |

These examples are **not** your printer config — replace them with your actual `printer.cfg` and included files before running the converter.

---

## Next Steps After Conversion

1. Copy `converted/` folder to `~/printer_data/config/` on your printer
2. Add `[include toolchanger/*.cfg]` to your `printer.cfg` (if not already added)
3. Fill in all `__PLACEHOLDER__` values
4. `FIRMWARE_RESTART` in Klipper
5. Fix any `Toolchanger: Error:` messages
6. Run `SET_DOCK_ROW X=.. Y=.. Z=.. PITCH=..` to set dock positions
7. Run `TEST_DOCK TOOL=0 DRY=1` to verify dock movement
8. Run `CHANGE_TOOL TOOL=1` for first tool change test
9. Run `HOME` and test printing

---

## Support

If the converter reports an error you don't understand:
1. Copy the full error message
2. Copy your `printer.cfg` (remove personal UUIDs if concerned)
3. Open an issue at: https://github.com/CNCTrix/yudx-klipper/issues
4. Include your printer model and what you were trying to do
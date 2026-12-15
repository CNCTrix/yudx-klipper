# Adding Your Printer Config to the YUDX Changer

This page explains how to add your existing printer configuration to this project,
what files to copy, what to exclude, and what the converter will modify automatically.

## Overview

The YUDX tool-changer config is **not printer-specific**. It works with any
CoreXY or Monolith printer that uses Klipper. To add your printer:

1. **Copy** your printer's config files into `Printer Config Converter/my_printer/`
2. **Run** the converter to generate a YUDX-compatible config
3. **Review** the conversion report for any conflicts
4. **Fill in** the remaining placeholders (device IDs, pin numbers, etc.)
5. **Copy** the converted config to your printer's `~/printer_data/config/`

---

## Step 1: What Files to Copy

Copy these files from your printer's `~/printer_data/config/` folder into
`Printer Config Converter/my_printer/`:

| File | Required? | Where to Find It |
|------|-----------|------------------|
| `printer.cfg` | Yes | Mainsail/Fluidd → Configuration files → `printer.cfg` |
| Any `.cfg` files included by `printer.cfg` | Yes | Same page — look for `[include ...]` lines |
| Subfolders referenced by includes | Yes, if present | Same page |

### Do NOT Include

| File | Reason |
|------|--------|
| `moonraker.conf` | Not part of Klipper config |
| `*.gcode` files | These are print files, not config |
| `*.png`, `*.jpg`, etc. | Images are not config |
| `klippy.env/` | Python virtual environment, not config |
| `*.py` files | Python scripts are not Klipper config |
| `printer.cfg` from a *different* printer | Must be YOUR printer's config |

### Example File Layout

```
Printer Config Converter/my_printer/
├── printer.cfg              ← Your main config (required)
├── macros.cfg               ← If included by printer.cfg
├── sovol-macros.cfg         ← If included by printer.cfg
├── options/                 ← If printer.cfg includes a subfolder
│   ├── probe/
│   │   └── stock.cfg
│   └── thermistor/
│       └── pico.cfg
└── other_custom_files.cfg   ← Any other included files
```

---

## Step 2: Run the Inspection

From the repo root:

```bash
python "Printer Config Converter/inspect_config.py" my_printer
```

This writes:
- `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` — human-readable
- `Printer Config Converter/inspection/machine.json` — machine-readable

The report tells you:
- Kinematics (CoreXY, Monolith, etc.)
- XY drive type (AB = 2 motors, AWD = 4 motors)
- Dock style and mount
- Z motor count
- Stock toolboard (what will be removed)
- What the changer will replace (extruder, hotend fan, toolhead fan, probe)
- Any reason the conversion might be blocked

---

## Step 3: Check for Conflicts

```bash
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

This lists every section and macro name that both your config and the YUDX
toolchanger define. Each conflicting item must be resolved before conversion.

Common conflicts:

| Conflict | What It Means | What to Do |
|----------|-------------|------------|
| `[extruder]` | Your stock extruder will be replaced | The converter comments this out automatically |
| `[fan]` | Your fan config will be replaced | The toolchanger provides its own fan config |
| `[heater_fan hotend_fan]` | Same | Same |
| `[save_variables]` | Keep only one copy | Delete one of the two |
| `START_PRINT`, `END_PRINT`, `T0`-`T7` macros | Replaced by toolchanger versions | The converter handles this |
| `PAUSE`, `RESUME`, `CANCEL_PRINT` | Replaced if `07_recovery.cfg` is enabled | Same |

Nothing is changed yet — this is just a report. Review each conflict before
proceeding.

---

## Step 4: Convert the Config

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
```

This writes `Printer Config Converter/converted/` with:

- Your original config with conflicting sections **commented out** (not deleted)
- `[include toolchanger/*.cfg]` added to your `printer.cfg`
- A `CONVERSION_REPORT.txt` listing every change

### What Gets Commented Out

| Section/Section Type | What Happens | Why |
|----------------------|--------------|-----|
| `[extruder]` | Commented out | The YUDX toolchanger provides its own `[extruder]` |
| `[tmc2209 extruder]` | Commented out | Same reason |
| `[fan]` | Commented out | The toolchanger provides its own `[fan]` |
| `[heater_fan hotend_fan]` | Commented out | Same |
| `[save_variables]` | Keep only one copy | If both your config and the toolchanger have this, keep one |
| `START_PRINT`, `END_PRINT`, `T0`-`T7` macros | Commented out | The toolchanger provides its own tool macros |
| `PAUSE`, `RESUME`, `CANCEL_PRINT` | Commented out if `07_recovery.cfg` is enabled | Same |

### What Stays Untouched

| Section | Reason |
|---------|--------|
| `[printer]` | Your kinematics, velocities, accelerations |
| `[stepper_x]`, `[stepper_y]`, `[stepper_z]` | Your motors |
| `[stepper_x1]`, `[stepper_y1]`, etc. | Extra motors (AWD printers) |
| `[bed_mesh]`, `[quad_gantry_level]`, `[z_tilt]` | Bed leveling |
| `[input_shaper]` | Input shaping |
| `[exclude_object]` | Object exclusion |
| Your display configs | Your screen setup |

---

## Step 5: Review the Conversion Report

Open `Printer Config Converter/converted/CONVERSION_REPORT.txt` and check:

- Did all expected sections get commented out?
- Was the include line added correctly?
- Did anything important get commented out by mistake?

If something was commented out that you need to keep, edit the converted file
directly and uncomment it.

---

## Step 6: Copy to Your Printer

Copy the entire `converted/` folder to your printer's `~/printer_data/config/`
folder alongside your existing `printer.cfg`.

Then add one line to your `printer.cfg`:

```ini
[include toolchanger/*.cfg]
```

---

## Step 7: Fill in the Placeholders

Every `__PLACEHOLDER__` in the converted config must be replaced:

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
| `__HOTEND_FAN_PIN__` | Your hotend fan GPIO pin | Your mainboard pinout |
| `__E_STEP_PIN__` | Extruder stepper step pin | Your mainboard pinout |
| `__E_DIR_PIN__` | Extruder stepper dir pin | Your mainboard pinout |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin | Your mainboard pinout |
| `__E_UART_PIN__` | Extruder stepper UART pin | Your mainboard pinout |

Run `configure.py` again after filling all placeholders — it will tell you if
any remain.

---

## Step 7: Restart Klipper

```bash
# On your printer host:
sudo systemctl restart klipper
```

Then check for any `Toolchanger: Error:` messages and fix them before
proceeding.

---

## Prebuilt vs. New Build Printer

### Prebuilt Printer (SV08, Voron, Ender, etc.)

Your printer came with its own mainboard and toolhead. The converter:

1. Comments out your stock `[extruder]`, `[heater_fan]`, `[fan]`, `[probe]`
2. Comments out your stock toolhead MCU (`[mcu extra_mcu]`, etc.)
3. Adds `[mcu Hydra]` or `[mcu HOTEND_1_2]` etc. for the YUDX heater boards
4. Adds `[mcu toolhead]` if you're using the Fly Tool-Lite CAN
5. Adds `[include toolchanger/*.cfg]` to your `printer.cfg`

### New Build (Custom CoreXY)

You wrote your own `printer.cfg` from scratch. The converter:

1. Keeps your `[printer]`, `[stepper_x/y/z]`, endstops, bed heater, leveling
2. Adds the YUDX heater board `[mcu]` blocks
3. Adds `[mcu toolhead]` if you're using Fly Tool-Lite CAN
4. Adds `[include toolchanger*.cfg]` to your `printer.cfg`

In both cases, you must fill in the USB serial IDs and CAN UUID after
compilation.

---

## Example Printer Configs

Two example configs are provided in `Printer Config Converter/examples/`:

| File | Description |
|------|-------------|
| `example_printer.cfg` | Prebuilt printer (SV08-style) with stock extruder, bed heater, fans, probe |
| `example_new_build.cfg` | New build (custom CoreXY) with USB MCU, USB toolhead |

These are examples only — replace them with your actual `printer.cfg` and
included files before running the converter.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `inspect_config.py` says "no printer.cfg found" | Make sure `printer.cfg` is directly in `my_printer/`, not in a subfolder |
| `convert_config.py` says "section already exists" | You have a duplicate `[mcu]` or `[extruder]` — remove the stock one |
| `convert_config.py` says "section references removed board" | Your stock toolhead MCU `[mcu extra_mcu]` is referenced by other sections — move those sections to the mainboard first |
| `configure.py` says `__HYDRA_USB_ID__` placeholder remains | You forgot to fill in the USB serial ID for your Hydra board |
| `configure.py` says `__TOOLHEAD_CAN_UUID__` placeholder remains | You forgot to run `canbus_query.py can0` and fill in the UUID |
| `configure.py` says `__PROBE_PIN__` placeholder remains | You forgot to fill in your probe GPIO pin |

---

## Recovery: If Something Goes Wrong

If your printer doesn't start after conversion:

1. **Copy your backup back:**
   ```bash
   # On your printer
   cd ~/printer_data
   rm -rf config
   tar -xzf printer-backup-YYYYMMDD-HHMM.tar.gz
   ```

2. **Restart Klipper:**
   ```bash
   sudo systemctl restart klipper
   ```

3. **Verify it works:**
   - Connect to Mainsail/Fluidd
   - Home the printer
   - Test a simple move

4. **Then try the conversion again** with the lessons learned from the first attempt.

---

## Frequently Asked Questions

**Q: Can I convert multiple printers?**
A: Yes. Copy each printer's config into separate folders under `my_printer/`, run the converter for each one separately.

**Q: What if I have multiple `[mcu]` sections?**
A:** The converter keeps only the unnamed mainboard `[mcu]`. All other `[mcu NAME]` sections (stock toolboard, etc.) are commented out. If your extra motors are on a separate MCU, move those sections to the mainboard first.

**Q: What if I have a toolboard already?**
A:** If your toolboard MCU is named something other than the mainboard (e.g., `[mcu extra_mcu]`), it will be commented out. The YUDX toolchanger provides its own toolhead MCU (`[mcu toolhead]`).

**Q: Can I undo the conversion?**
A:** Yes. Since you backed up your original `printer.cfg` and all included files, just copy them back over the converted versions and restart Klipper.

---

## Files in This Folder

| File | Purpose |
|------|---------|
| `README.md` | This guide |
| `example_printer.cfg` | Example prebuilt printer (SV08-style) — replace with your actual config |
| `example_new_build.cfg` | Example new build (custom CoreXY) — replace with your actual config |

**These examples are not your printer config.** Replace them with your actual `printer.cfg` and included files before running the converter.

---

## Support

If the converter reports an error you don't understand:

1. Copy the full error message
2. Copy your `printer.cfg` (remove personal UUIDs if concerned)
3. Open an issue at: https://github.com/CNCTrix/yudx-klipper/issues
4. Include your printer model and what you were trying to do
# Adding Your Printer Configuration — Read This First

## ⚠️ BACK UP BEFORE YOU START — READ THIS FIRST

Before you copy any configuration from your printer into this repository,
**you must back up your existing working configuration.** If something goes
wrong during the conversion, you will need your original files to get your
printer running again.

### Why You Must Back Up

Converting your printer to the YUDX toolchanger config:

1. **Removes your stock `[extruder]` section** — your current extruder is replaced by the YUDX shared extruder
2. **Comments out your stock toolhead MCU** — any `[mcu ...]` section that is not your mainboard will be commented out
3. **Comments out `[fan]` and `[heater_fan hotend_fan]`** — these are replaced by the toolchanger's versions
4. **Comments out existing `START_PRINT`, `END_PRINT`, `T0`-`T7` macros** — these are replaced by the toolchanger's versions
5. **Comments out `PAUSE`, `RESUME`, `CANCEL_PRINT`** if you enable the optional recovery config

If you do not have a backup, you will not be able to print with your original configuration until you manually recreate everything.

### How to Back Up (Do This First)

**Option A — From Mainsail/Fluidd (Recommended)**

1. Open your printer's web interface (Mainsail or Fluidd)
2. Go to **Machine → Configuration files** (Mainsail) or **Configuration** (Fluidd)
3. Select **all** files and folders in `/printer_data/config/`
4. Click **Download** (or Download ZIP)
5. Save the downloaded folder to your computer with a name like `printer-backup-YYYY-MM-DD`
6. **Do not delete this backup** until you have successfully printed with the YUDX toolchanger

**Option B — From SSH**

```bash
# On your printer host
cd ~
tar -czf printer-backup-$(date +%Y%m%d-%H%M).tar.gz printer_data/config/
scp printer-backup-$(date +%Y%m%d-%H%M).tar.gz <your-computer>:~/
```

**Option C — From the printer's SD card**

If your printer uses an SD card:
1. Power off the printer
2. Remove the SD card
3. Copy the entire `printer_data/config/` folder to your computer
4. Keep this copy safe

---

## What Files to Copy Into This Repository

After you have backed up your config, copy the following files from your printer's `~/printer_data/config/` folder into `Printer Config Converter/my_printer/`:

### Required Files

| File | Where to Find It | Why Needed |
|------|-----------------|------------|
| `printer.cfg` | Mainsail/Fluidd → Configuration files | Your main Klipper configuration |
| Any `.cfg` file included by `printer.cfg` | Look for `[include ...]` lines in `printer.cfg` | The converter needs to see all included files to find conflicts |

### Do NOT Include

| File | Reason |
|------|--------|
| `moonraker.conf` | Not part of Klipper config |
| `*.gcode` files | These are print files, not config |
| `*.png`, `*.jpg`, etc. | Images are not config |
| `klippy.env` | Python virtual environment, not config |
| `variables.cfg` | This is created by Klipper at runtime; the converter will create its own |

### Example: What Your `my_printer/` Folder Should Look Like

```
Printer Config Converter/my_printer/
├── README.md                      ← This file (already here)
├── printer.cfg                    ← YOUR main config (copy from printer)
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

---

## What the Converter Does to Your Config

When you run `convert_config.py`, here is exactly what happens:

### What Gets Modified (Commented Out, Not Deleted)

| Section/Section Type | What Happens | Why |
|----------------------|--------------|-----|
| `[extruder]` | Commented out | The YUDX toolchanger provides its own `[extruder]` (shared across all tools) |
| `[tmc2209 extruder]` | Commented out | Same reason |
| `[fan]` | Commented out | The toolchanger provides its own `[fan]` |
| `[heater_fan hotend_fan]` | Commented out | The toolchanger provides its own |
| `[save_variables]` | Keep only one copy | If both your config and the toolchanger have this, one must go |
| `START_PRINT` macro | Commented out | The toolchanger provides its own `START_PRINT` |
| `END_PRINT` macro | Commented out | Same |
| `T0`-`T7` macros | Commented out | The toolchanger provides its own tool macros |
| `PAUSE`, `RESUME`, `CANCEL_PRINT` | Commented out (if `07_recovery.cfg` is enabled) | The toolchanger provides its own pause/resume |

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

## Step-by-Step Conversion Process

### Step 1: Copy Your Config Files

Copy your printer's `printer.cfg` and all included files into:

```
Printer Config Converter/my_printer/
```

### Step 2: Inspect Your Config

Run this from the repo root:

```bash
python "Printer Config Converter/inspect_config.py" my_printer
```

This reads your config and tells you:
- What kinematics you have (CoreXY, Monolith, etc.)
- How many XY motors (AB = 2, AWD = 4)
- What dock style you have
- What sections the YUDX changer will replace
- Any problems that will stop conversion

### Step 3: Check for Conflicts

```bash
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

This lists every section and macro name that both your config and the YUDX toolchanger define. Review each conflict:

| Conflict | What It Means | What to Do |
|----------|---------------|------------|
| `[extruder]` | Your stock extruder will be replaced | The converter comments this out automatically |
| `[fan]` | Your fan config will be replaced | The toolchanger provides its own fan config |
| `START_PRINT` macro | Your start macro will be replaced | The toolchanger provides its own `START_PRINT` |

### Step 4: Convert the Config

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
```

This writes `Printer Config Converter/converted/` with:
- Your original config with conflicting sections **commented out** (not deleted)
- `[include toolchanger/*.cfg]` added to your `printer.cfg`
- A `CONVERSION_REPORT.txt` listing every change

### Step 5: Review the Conversion Report

Open `Printer Config Converter/converted/CONVERSION_REPORT.txt` and check:

- Did the right sections get commented out?
- Was the include line added?
- Did anything important get commented out by mistake?

If something was commented out that you need to keep, edit the converted file directly and uncomment it.

### Step 6: Copy to Your Printer

Copy the entire `converted/` folder to your printer's `~/printer_data/config/` folder alongside your existing `printer.cfg`.

### Step 7: Fill in the Placeholders

Every `__PLACEHOLDER__` in the converted config must be replaced:

| Placeholder | What to Put |
|-------------|-------------|
| `__HYDRA_USB_ID__` | Hydra USB serial path (`ls /dev/serial/by-id/`) |
| `__HOTEND_1_2_USB_ID__` | Micro-4 board #1 USB path |
| `__HOTEND_3_4_USB_ID__` | Micro-4 board #2 USB path |
| `__HOTEND_5_6_USB_ID__` | Micro-4 board #3 USB path |
| `__HOTEND_7_8_USB_ID__` | Micro-4 board #4 USB path |
| `__TOOLHEAD_CAN_UUID__` | Fly Tool-Lite CAN UUID (`canbus_query.py can0`) |
| `__PROBE_PIN__` | Your probe GPIO pin |
| `__PART_FAN_PIN__` | Your part cooling fan pin |
| `__HOTEND_FAN_PIN__` | Your hotend fan pin |
| `__E_STEP_PIN__` | Extruder stepper step pin |
| `__E_DIR_PIN__` | Extruder stepper dir pin |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin |
| `__E_UART_PIN__` | Extruder stepper UART pin |

Run `configure.py` again after filling all placeholders — it will tell you if any remain.

### Step 8: Restart Klipper and Test

On your printer:

```bash
# Restart Klipper
sudo systemctl restart klipper

# Check for errors
M115  # or check Mainsail/Fluidd console
```

Fix any `Toolchanger: Error:` messages before proceeding.

### Step 9: Set Up Dock Positions

```bash
# Home the printer
G28

# Move to dock 1 by hand using Mainsail/Fluidd Move panel
# Then save:
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40

# Replace X, Y, Z, PITCH with your actual measured values
```

---

## What NOT to Include in `my_printer/`

| File Type | Example | Reason |
|-----------|---------|--------|
| G-code files | `*.gcode` | Not configuration |
| Slicer profiles | `*.slice`, `*.ini` | Not Klipper config |
| Images | `*.png`, `*.jpg` | Not config |
| Python env | `klippy.env/` | Virtual environment, not config |
| Moonraker config | `moonraker.conf` | Separate from Klipper config |
| System configs | `*.service`, `*.conf` | System files, not Klipper |

---

## Recovery: If Something Goes Wrong

If your printer does not start after conversion:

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

## Files in `my_printer/`

| File | Purpose |
|------|---------|
| `README.md` | This guide |
| `example_printer.cfg` | Example prebuilt printer (SV08-style) |
| `example_new_build.cfg` | Example new build (custom CoreXY) |

These examples are **not** your printer config — replace them with your actual `printer.cfg` and included files before running the converter.

---

## Common Questions

**Q: Can I convert multiple printers?**
A: Yes. Copy each printer's config into separate folders under `my_printer/`, run the converter for each one separately.

**Q: Can I convert multiple configs at once?**
A: No. Run `convert_config.py` once per printer config folder.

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
| `example_printer.cfg` | Example prebuilt printer (SV08-style) — **replace with your actual config** |
| `example_new_build.cfg` | Example new build (custom CoreXY) — **replace with your actual config** |

**These examples are not your printer config.** Replace them with your actual `printer.cfg` and included files before running the converter.

---

## Support

If the converter reports an error you don't understand:

1. Copy the full error message
2. Copy your `printer.cfg` (remove personal UUIDs if concerned)
3. Open an issue at: https://github.com/CNCTrix/yudx-klipper/issues
4. Include your printer model and what you were trying to do
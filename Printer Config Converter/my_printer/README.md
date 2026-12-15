# Printer Config Converter — Your Config Folder

This folder is where you put YOUR printer's configuration files so the converter
can analyze them and produce a YUDX-ready configuration.

## What to Put Here

Copy ALL of the following from your printer's Klipper configuration:

| File/Folder | Where to Find It | Required? |
|-------------|-----------------|-----------|
| `printer.cfg` | Mainsail/Fluidd → Machine → Configuration files | **Required** |
| Any `.cfg` files included by `printer.cfg` | Same page, look for `[include ...]` lines | **Required** |
| Any subfolders referenced by includes | Same page | If present |

**Do NOT include:** G-code files, slicer profiles, webcam settings, timelapse settings.

## How to Get Your Config

### From Mainsail/Fluidd (Web Interface)
1. Open your printer's web interface
2. Navigate to Machine → Configuration files (Mainsail) or Configuration icon (Fluidd)
3. Click `printer.cfg`, then download it
4. Save it here as `printer.cfg`
5. Download each included `.cfg` file and place it here too

### From SSH (Terminal)
```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

## Two Ways to Configure

### Option A: Prebuilt CoreXY Printer (SV08, Voron, etc.)
If you bought a prebuilt printer:
- Copy your existing `printer.cfg` here from your current printer
- The converter will identify what needs to change
- Stock toolhead MCU is removed and replaced by the YUDX heater boards
- Stock extruder is replaced by the YUDX shared extruder on the toolhead

### Option B: New Build (Custom CoreXY/Monolith)
If you built your own printer:
- Write your own `printer.cfg` with mainboard, steppers, endstops, bed, leveling
- Add the changer on top with `[include toolchanger/*.cfg]`
- The converter reads what you wrote and builds the changer on top

## Running the Conversion

From the repo root:

```bash
# Step 1: Inspect your config (read-only, changes nothing)
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"

# Step 2: See what conflicts exist
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"

# Step 3: Convert (writes converted copy)
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"

# Step 4: Review the converted output
ls "Printer Config Converter/converted/"
cat "Printer Config Converter/converted/CONVERSION_REPORT.txt"
```

## What the Converter Does

**Automatically removes (comments out):**
- Your old `[extruder]` section and its TMC section
- `[fan]` and `[fan_generic hotend_fan]` (replaced by toolhead configs)
- `[save_variables]` (keep only one copy — delete ours or keep yours)
- Existing `START_PRINT`, `END_PRINT`, `T0`-`T7` macros
- `PAUSE`, `RESUME`, `CANCEL_PRINT` (if optional file enabled)
- The stock toolhead MCU board and everything that depended on it

**Never touches:**
- `[printer]`, `[stepper_x/y/z]`, endstops, bed heater, leveling
- Your motion configuration
- Your macros (unless they conflict with toolchanger macros)

**You must manually fill in:**
- `[mcu]` serial IDs for your heater boards (`ls /dev/serial/by-id/`)
- CAN UUID for Fly Tool-Lite CAN board (`canbus_query.py can0`)
- Dock positions (`SET_DOCK_ROW X=.. Y=.. Z=.. [PITCH=..]`)
- Nozzle offsets for each tool
- Pin assignments for stepper, fans, probe

## Files NOT to Include

Do **NOT** copy these into `my_printer/`:
- G-code files (`.gcode`)
- Slicer profiles
- Webcam settings
- Timelapse settings
- Moonraker configs (`moonraker.conf`)
- Klipper service files

## Privacy

`my_printer/` and `converted/` are Git-ignored. Your device IDs, UUIDs, and Wi-Fi names will NOT be committed to GitHub.

## Example Files

Two starting examples are in `../examples/` (not in this folder):

- [example_prebuilt_printer.cfg](../examples/example_prebuilt_printer.cfg) — Example prebuilt printer (SV08-style)
- [example_new_build.cfg](../examples/example_new_build.cfg) — Example new build (custom CoreXY)

These are examples only. Replace them with your actual printer config before running the converter.

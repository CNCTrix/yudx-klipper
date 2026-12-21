# Printer Config Converter — Your Config Folder

This folder is where you put YOUR printer's configuration files so the converter
can analyze them and produce a YUDX-ready converted copy.

## Get the repository folder

These are plain files; nothing is installed.
[Download ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip)
(or on [GitHub](https://github.com/CNCTrix/yudx-klipper), **Code → Download ZIP**)
and extract it — the folder is usually `yudx-klipper-main` — or clone
`https://github.com/CNCTrix/yudx-klipper.git` to create `yudx-klipper/`. Open a
terminal in that folder (the one containing `configure.py`). The steps below
call it the repository folder.

## Back up first

Before you copy anything, save the original printer configs to a folder
**outside this repository**. Choose any folder you like; for example
`~/Desktop/yudx-printer-backup` (on Windows,
`%USERPROFILE%\Desktop\yudx-printer-backup`). Include `printer.cfg`, every
included `.cfg` file and `variables.cfg`. Keep the backup until the first
successful print. Do not store the backup in this folder.

## What to put here

Copy the files your configuration uses from this table:

| File/Folder | Where to find it | Required? |
|-------------|-----------------|-----------|
| `printer.cfg` | Mainsail/Fluidd → Machine → Configuration files | **Always** |
| Any `.cfg` files included by `printer.cfg` | Same page, look for `[include ...]` lines | **Always** |
| Any subfolders referenced by includes | Same page | If present |
| `variables.cfg` | `~/printer_data/config/` on the printer | Keep the printer's file always; copy it here only if your config uses a saved-variables path other than `~/printer_data/config/variables.cfg` |
| `manifest.json` | Generator bundle root | Only for a generator bundle; `configure.py --from-config` can read it instead of `machine.json` |

Do **NOT** include G-code files, slicer profiles, webcam settings or timelapse
settings. Moonraker configs are not part of the Klipper config conversion.

## How to get your config

### From Mainsail/Fluidd (web interface)

1. Open your printer's web interface.
2. Go to Machine → Configuration files (Mainsail) or the configuration icon
   (Fluidd).
3. Click `printer.cfg` and download it. Save it as `printer.cfg` in this folder.
4. Download each included `.cfg` file and subfolder, and place them here with the
   same relative paths.

### From SSH (terminal)

From the [repository folder](#get-the-repository-folder) (the downloaded or
cloned folder containing `configure.py`):

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* \
    "Printer Config Converter/my_printer/"
```

A missing included file stops the analysis. Copy `mainsail.cfg` and every macro
file that `printer.cfg` includes.

## Two starts, one conversion

### Option A: prebuilt CoreXY printer

Copy the existing `printer.cfg` and included files here. The converter finds the
stock toolhead MCU, stock extruder, probe, fans and clashing macros, and comments
them out in the converted copy. The YUDX toolhead replaces the stock toolhead
with its own sections in `toolchanger/`.

### Option B: new build (custom CoreXY/Monolith)

Write your own `printer.cfg` with mainboard, steppers, endstops, bed and leveling
first. Then run the same conversion on a copy. Do not add
`[include toolchanger/*.cfg]` by hand before converting; `convert_config.py` adds
the include line to the converted copy.

## Running the conversion

From the [repository folder](#get-the-repository-folder) (the downloaded or
cloned folder containing `configure.py`):

```bash
# 1. Read the config (changes nothing)
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"

# 2. Report clashes (advisory, changes nothing)
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"

# 3. Convert a separate copy
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" \
    --out ~/yudx-converted

# 4. Read the report and the list of disabled blocks
cat ~/yudx-converted/CONVERSION_REPORT.txt

# 5. Build all eight hotend files for this machine
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --build b \
    --hydra /dev/serial/by-id/<hydra> --toolhead <tool-lite-uuid>
```

## What the converter does

**It writes a converted copy. Original files are not modified.**

**Automatically comments out in the copy:**

- your old `[extruder]` section and its TMC block
- `[fan]`, `[fan_generic hotend_fan]`, stock `[heater_fan]` / `[heater_fan hotend_fan]` and `[probe]`
- existing `START_PRINT`, `END_PRINT`, `T0`-`T7` and other clashing macros
- `PAUSE`, `RESUME`, `CANCEL_PRINT` if they clash with the package
- the stock toolhead MCU board and every section whose pins used it
- `[save_variables]` — the package supplies one with
  `filename: ~/printer_data/config/variables.cfg`; keep only one live block and
  check the path if your printer used a custom one

**Keeps:**

- `[printer]`, `[stepper_x/y/z]`, endstops, bed heater and leveling
- your motion configuration
- your macros that do not clash with the package
- plugin sections such as `[gcode_shell_command]`, `[probe_pressure]` and
  `[z_offset_calibration]`

**Tells you what to do in `CONVERSION_REPORT.txt`:**

- remove `# ` from every line of a disabled block only if you need that block
- do **not** restore the stock toolhead MCU, extruder, probe or fan blocks;
  YUDX supplies the new toolhead design
- fix or remove any macro that still names a removed board

**You must manually fill in:**

- MCU serial IDs and the Tool-Lite CAN UUID
- dock positions and height
- nozzle offsets for each tool
- wiper points and park coordinates
- any pin the build sheet still lists as open

`configure.py` writes all eight hotend files `tool_0.cfg` through `tool_7.cfg` by
default, with their `_VARS_Tn` and `Tn` macro variables. Use `--tools N` if you
install fewer tools. Compatible values from your config are carried; old
extruder values and old disabled-macro variables are not. The full rules are in
[Add Your Printer Config](../../docs/bring-your-own-config.md).

## Privacy

`my_printer/` and `converted/` are Git-ignored. Your device IDs, UUIDs and
Wi-Fi names will not be committed to GitHub.

## Example files

Two starting examples are in `../examples/` (not in this folder):

- [example_prebuilt_printer.cfg](../examples/example_prebuilt_printer.cfg) — example prebuilt printer (SV08-style)
- [example_new_build.cfg](../examples/example_new_build.cfg) — example new build (custom CoreXY)

These are examples only. Replace them with your actual printer config before
running the converter.

# Step 5 — Add the include line to `printer.cfg`

**Scripts in this step:** none. This is a Klipper configuration edit, not a
Python script and not a G-code console command. Open `printer.cfg` in the
Mainsail/Fluidd Configuration files editor (or in a text editor on your PC and
upload the saved file).

Klipper loads the package through one line in `printer.cfg`:

```ini
[include toolchanger/*.cfg]
```

Pick **one** of the two options below. Do not do both. Both end at the same
pre-start checks and continue at Step 6.

## Option A — Add the include line by hand

Use this option for a new build when you install your own or generated
`printer.cfg` directly, without a converted copy from the conversion steps.

**1. Open your printer's `printer.cfg`.** Use the Mainsail/Fluidd
Configuration files editor, or open a local copy in a text editor on your PC
and upload the saved file.

**2. Add the line at the bottom of `printer.cfg`.**

```ini
[include toolchanger/*.cfg]
```

If you will install the folder under another name in Step 6
(`configure.py --folder NAME`), use `[include NAME/*.cfg]` instead.

**3. Save the file.** The generated `printer_snippet.txt` and `BUILD_SHEET.txt`
from Step 6 repeat the exact line for your folder. `printer_snippet.cfg` in the
repository is a text reference file, not a script; it repeats the default line
and the `[stepper_z]` probe notes. With placeholders still present, Klipper is
not expected to start cleanly until Step 6 is done.

## Option B — Let the conversion steps add it

Use this option when you ran the conversion steps (inspect, convert, check) on
your machine `printer.cfg`, as Step 4 Path 1 tells a new build to do. Existing
printers always use this option.

**1. Use the converted copy.** `convert_config.py` already added the include
line to the converted copy's file that holds `[printer]`. If you chose
`--folder NAME` for the conversion, the line already names your folder. Do not
edit the running `printer.cfg`, and do not add a second include line.

**2. Check the line.** Open the converted `printer.cfg` (in `~/yudx-converted`,
or `Printer Config Converter/converted/` if you did not pass `--out`) and
confirm one `[include toolchanger/*.cfg]`, or `[include NAME/*.cfg]` for your
folder name. `configure.py` writes the exact line, named for your folder, into
`printer_snippet.txt` and `BUILD_SHEET.txt` in its build folder. It does not
edit `printer.cfg`.

**3. Install the converted copy.** Copy the converted `.cfg` files into
`~/printer_data/config/` together with the finished folder from Step 6, as
described in [Add Your Printer Config](bring-your-own-config.md).

## Check before starting Klipper

These are all configuration edits, not commands to run in a terminal or the
console.

- **One `[save_variables]` only.** The package defines one in
  `toolchanger/00_config.cfg` at `~/printer_data/config/variables.cfg`. If your
  own config also has one, keep only one block and preserve the existing
  `variables.cfg` file (it holds dock positions, offsets, Z trims and the
  current tool).
- **Keep `[pause_resume]`.** It must be live in `printer.cfg` or the converted
  copy because `07_recovery.cfg` renames `PAUSE` and `RESUME`.
- **Z probe endstop.** In the printer's own `[stepper_z]`, set
  `endstop_pin: probe:z_virtual_endstop` and a negative `position_min` at least
  as low as the negative `[probe] z_offset`. `printer_snippet.cfg` has the
  exact lines.
- **Do not probe with a hotend mounted.** Never home Z, run QGL/Z tilt or bed
  mesh with a tool loaded; the Omron button sits above the nozzle tip. Run
  `PARK_TOOL` first and confirm `TOOLCHANGER_STATUS` shows `current=T-1`.
  (`PARK_TOOL` and `TOOLCHANGER_STATUS` are Klipper console commands explained
  in Step 7.)

Step 6 fills the remaining placeholders.

---

**Continue to next step:** [Step 6 — Fill the placeholders](getting-started-step-06.md)

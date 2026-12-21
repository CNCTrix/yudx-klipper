# Add Your Printer Config

This page turns a **copy** of an existing Klipper printer configuration into a
YUDX-ready converted copy. It works for any CoreXY or Monolith printer already
running standard Klipper.

- The converter never edits your original files or the running printer; it writes
  a **separate converted copy**. Back up first and keep the backup until the
  first successful print.
- Closed-source printers must first reach standard Klipper (vendor root or SSH,
  mainline reflash, community firmware, or a new controller).
- **New build:** write a working `printer.cfg` first — mechanics from
  [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer),
  the machine side (board, steppers, endstops, bed) from your own config — then
  run the six steps as for an existing printer.
- `configure.py` writes all eight hotend files (`tool_0.cfg` through `tool_7.cfg`)
  by default and fills compatible values from your config. Pick the final heater
  and carriage setup from [the six combinations](../README.md#the-six-combinations).

## Before you start

- **Python 3.8 or newer**, with no extra packages. The helpers are Python scripts,
  not PowerShell scripts; they run on Windows (PowerShell or `cmd`), macOS and
  Linux.
- Run the Python commands below from the repository root (the two board-ID
  commands in Step 5 run on the printer host). Below, `python` means Python 3 —
  use `python3` on macOS/Linux if `python` is not found.
- `"$HOME"` works in PowerShell and bash/zsh. In `cmd.exe`, use `%USERPROFILE%`
  instead. Keep paths with spaces in quotes.
- Each command below is one line, so it works in all three terminals.
- Do not commit vendor configs; `Printer Config Converter/my_printer/` and
  `converted/` are Git-ignored.

## Step 1 — Back up the original config

Choose one folder **outside this repository**, for example
`~/Desktop/yudx-printer-backup` (`%USERPROFILE%\Desktop\yudx-printer-backup` on
Windows). Save the complete `~/printer_data/config/` folder, including every
included `.cfg` file and `variables.cfg`.

From Mainsail/Fluidd: **Machine → Configuration files** (Fluidd: the
configuration icon), select all files and **Download** into that folder. Or from
a terminal:

Linux/macOS or the printer host:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz ~/printer_data/config/
```

Windows PowerShell (printer over SSH):

```powershell
New-Item -ItemType Directory -Force "$HOME/Desktop/yudx-printer-backup" | Out-Null
scp -r user@printer-host:~/printer_data/config "$HOME/Desktop/yudx-printer-backup/"
```

Replace `user@printer-host` with your printer's SSH login. `variables.cfg` holds
saved dock positions, offsets and Z trims. Keep the backup until you have printed
successfully with the YUDX changer.

## Step 2 — Copy your config into `my_printer/`

Download `printer.cfg` and every file it includes (`[include ...]`), keeping
subfolders, into `Printer Config Converter/my_printer/`. Macro packs are included
from `printer.cfg`; the analysis needs them to name clashes. Also copy
`variables.cfg` if your config uses a custom saved-variables path. Do not copy
G-code files, slicer profiles or webcam settings.

From a terminal:

```bash
scp -r user@printer-host:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

Replace `user@printer-host`. A missing included file stops Step 3: copy
`mainsail.cfg` and every macro `.cfg` file too. If your config already includes a
YUDX toolchanger, stop here and do not convert twice.

## Step 3 — Read the config

Run from the repository root:

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

This is read-only; it changes nothing. It writes:

- `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` — readable inventory
- `Printer Config Converter/inspection/machine.json` — machine data used by
  `configure.py` in Step 5

The inventory reports the kinematics, AB or AWD XY motors, Z motors, dock style
and mount, the stock toolhead board and the sections the changer replaces
(extruder, fans, probe, accelerometer), plus probe, heaters, fans, missing
sections (`[pause_resume]`, `[bed_mesh]`) and unset board IDs. Board IDs are shown
only as set/placeholder, never by value.

Check the verdict at the bottom:

- `ready` — continue to Step 4. Note anything under "What this config does not
  say"; you will supply it in Step 5 or on the machine.
- `stop` or out of scope (Cartesian, CoreXZ, delta, hybrid/IDEX) — fix what it
  names first. See
  [When the intake stops, and why](#when-the-intake-stops-and-why).

If your folder is a generator bundle with `manifest.json`, the inventory also
prints the bundle summary; `configure.py --from-config` can read that
`manifest.json` directly instead of `machine.json`.

## Step 4 — Convert a separate copy

> **Macro package?** If your config uses Demon Klipper Essentials,
> jschuh/klipper-macros, Ellis Print Tuning Guide or similar, read
> [Macro packages from other printers](#macro-packages-from-other-printers)
> before converting.

Run:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" --out "$HOME/yudx-converted"
```

Add `--dry-run` to see the changes without writing. `--out` must be outside the
source folder; without it the copy goes to `Printer Config Converter/converted/`.
Your `my_printer/` files and the live printer are never modified.

The converted folder gets:

- clashing sections and macros **commented out, not deleted**: stock `[extruder]`
  and its TMC block, `[fan]`, stock `[heater_fan]`/`[heater_fan hotend_fan]`,
  `[probe]`, `[save_variables]`, and macros YUDX also defines (`START_PRINT`,
  `END_PRINT`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`,
  `UNLOAD_FILAMENT`, and `PAUSE`/`RESUME` when `07_recovery.cfg` is used);
- the stock toolhead MCU commented out — whatever its name (`extra_mcu`,
  `EBBCan`, `SB2209`, ...) — along with every section whose live pins name it, and
  dependent blocks such as a `[resonance_tester]` whose accelerometer went with
  it;
- any old toolchanger include replaced by `[include toolchanger/*.cfg]` in the
  file that holds `[printer]`; `--folder NAME` changes the folder name;
- **plugin sections kept as they are** (`[gcode_shell_command]`,
  `[probe_pressure]`, `[z_offset_calibration]`, ...) unless they use a removed
  board; your motion, bed, endstop and leveling settings stay unchanged;
- every change listed in `CONVERSION_REPORT.txt`.

Before writing, the converter re-reads its output. It **refuses** if removing the
stock toolhead board would also remove a stepper, carriage or TMC block (the
printer would lose an axis). Rewire those motors/endstops to the mainboard and
rerun. `--allow-motion-removal` is an advanced override for after you have
checked the converted copy yourself: it skips the check but does not move pins or
fix anything. See
[Advanced: stock toolhead board carries motion sections](start.md#advanced-stock-toolhead-board-carries-motion-sections).

Now read `"$HOME/yudx-converted/CONVERSION_REPORT.txt"` line by line. Disabled
blocks start with `# YUDX converter: disabled [...]` and `# ` on every line:

- **Restore only blocks that are not part of the stock toolhead** (for example a
  custom macro or printer-specific section) by removing `# ` from every line of
  that block: header, options and macro body.
- **Do not restore** the stock toolhead MCU, stock `[extruder]`, stock probe,
  stock fans or stock print macros. YUDX supplies its own toolhead design,
  extruder, probe, fans and print macros.
- **Keep exactly one `[save_variables]`.** The package supplies one using
  `~/printer_data/config/variables.cfg`. If your config used a different path,
  copy that file or change the package block before installing.
- **Fix macros still naming a removed board.** The report lists them as warnings;
  they will fail when run. Move the pin to the mainboard/Tool-Lite or remove the
  macro.

Then check the converted copy for remaining clashes:

```bash
python "Printer Config Converter/check_conflicts.py" "$HOME/yudx-converted"
```

The sections and macros headings should say `none`; the include line
`[include toolchanger/*.cfg]` is expected. This command only reports and changes
nothing.

## Step 5 — Build the YUDX config

First collect the real board IDs on the printer host (power one board at a
time):

```bash
ls /dev/serial/by-id/
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

`ls` lists every USB board (the Hydra and Micro 4 heater boards, and the
mainboard); you only need the heater board paths for the command below.
`canbus_query.py` prints the Fly Tool-Lite's 12-character CAN UUID, and only the
Tool-Lite answers it. Copy the full `/dev/serial/by-id/...` path, never
`/dev/ttyUSB0` or `/dev/ttyACM0`, which move between reboots.

Then build the YUDX config. The example below is one Hydra heater board + Fly
Tool-Lite on the carriage (build B); replace the two example IDs with the values
you just found:

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" --out "$HOME/yudx-build" --build b --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 --toolhead 0a1b2c3d4e5f
```

Use the flags for your setup from
[the six combinations](../README.md#the-six-combinations):

- **One Hydra:** `--hydra ...`; direct wiring is `--build a`, Fly Tool-Lite is
  `--build b` plus `--toolhead ...`.
- **Four Micro 4 boards:** `--heater-board micro4` with `--toolhead-board none`
  or `--toolhead-board tool-lite`; pass each board's USB path with
  `--pin HOTEND_1_2_USB_ID=...` through `--pin HOTEND_7_8_USB_ID=...`.
- **Your own heater outputs:** `--heater-board own --own-boards FILE` (see
  [MCU options](../mcu/README.md#your-own-heater-boards)).

`--from-config` reads the machine facts from `machine.json`: kinematics, dock
style/mount and travel, and fills all eight hotend files `tool_0.cfg` through
`tool_7.cfg` by default, with their `[extruderN]`, dock fans, `_VARS_Tn` and `Tn`
macro variables. It refuses a stopped inventory or an out-of-scope machine. It
writes `BUILD_SHEET.txt` next to the configs; "Detected from your config" shows
what came from your machine.

### What is kept, filled and left open

`--from-config` carries compatible values from your config:

| Value | Rule |
|---|---|
| `nozzle_diameter`, `filament_diameter` | carried, in every tool file |
| `microsteps` | carried on the one shared extruder |
| `min_temp`, `max_temp` | kept only when stricter: `min_temp` if higher, `max_temp` if lower than the copy's 270 °C. Use `--set max_temp=...` to raise it deliberately |
| `max_extrude_cross_section`, `max_extrude_only_distance` | carried when your config states them |

Old extruder values are deliberately dropped because they belonged to the
extruder that comes off: `rotation_distance`, `gear_ratio`, PID numbers,
`pressure_advance`, thermistor type and old driver `run_current`. The sheet lists
each one and why. Variables from disabled stock macros are not carried either;
edit the YUDX variables in the built `toolchanger/` folder (`_TOOLHEAD_CFG` in
`00_config.cfg`, `_VARS_Tn` and `Tn` in `tool_N.cfg`), listed in the
[glossary](glossary.md#6-settings-you-can-edit).

For pins:

- Build B fills the Fly Tool-Lite's seven pins automatically.
- Direct wiring (build A) takes the donor's mainboard pins from `--from-config`
  when available; `--mainboard NAME` fills the rest from `machines/boards.json`
  (`btt_octopus`, `btt_manta_m8p_v1_1`, `btt_manta_m8p_v2_0`, `spider_v2_2`;
  `--list-mainboards` prints all tables and sources).
- `--pin NAME=VALUE` always wins and fills one placeholder (use the bare pin
  name, no `toolhead:` prefix).
- Any open placeholder is printed with what it is and how to find it.
  `configure.py` exits non-zero while one remains; Klipper will not start until
  every `__...__` is real. `BUILD_SHEET.txt` repeats the list under "What each
  blank is, and how to find it".

### Any mainboard, AB or AWD

Neither limits compatibility:

- **Mainboard.** `--mainboard` accepts any name. If `machines/boards.json` has no
  table for it, the run fills nothing from the board, says so, and asks for the
  pins with `--pin`. To add a board, copy an entry in `machines/boards.json` and
  take the pins from its pinout diagram, naming the source. The seven changer
  pins are the same signals on every board.
- **AB or AWD.** The package never defines your X/Y steppers, endstops,
  `[carriage]` or `[printer] kinematics`; those stay in your config, so two XY
  motors and four are the same job. The only AWD rule is the Step 4 guard: do not
  remove a toolhead board that drives motion motors.

### Fewer than eight tools

Add `--tools N` (1-8). Only `tool_0.cfg` through the requested tool files are
copied, and macros follow `variable_tool_count`. The dock row still has to fit:
at the default 40 mm pitch, eight docks need 280 mm past the first dock; the
sheet warns if the row does not fit. Use fewer tools or a shorter pitch.

## Step 6 — Install the converted copy and keep the backup

1. Keep the backup folder from Step 1 until the first successful print.
2. Copy the converted config files into `~/printer_data/config/` on the printer,
   next to `printer.cfg`, and copy the built `toolchanger/` folder from
   `$HOME/yudx-build` into `~/printer_data/config/` too. Keep the folder named
   `toolchanger` unless you built with `--folder NAME`; the include line must
   match it.
3. Check that only one `[save_variables]` is live and its `filename` points to
   your `variables.cfg`, or to the path your config uses. Preserve your existing
   `variables.cfg`; it holds dock positions, offsets, Z trims, pressure advance
   and the current tool.
4. Restart Klipper and confirm `Config Check [OK]`. Fix every
   `Toolchanger: Error:` line before moving anything.
5. Set `endstop_pin: probe:z_virtual_endstop` and a negative `position_min` at
   least as low as the negative `[probe] z_offset` in the printer's own
   `[stepper_z]`. **Never home Z, run QGL/Z tilt or mesh with a hotend mounted:**
   the Omron button sits above the nozzle tip. Run `PARK_TOOL` first and confirm
   `TOOLCHANGER_STATUS` shows `current=T-1`.
6. Continue with [Start here](getting-started.md) steps 7-10: measure the dock
   row with `SET_DOCK_ROW`, calibrate the Omron `z_offset` and nozzle offsets,
   verify the values, make a cold first tool change and do the heating
   measurement.

[Files and installation](files.md) lists every file and where it goes. If
something fails, see [Troubleshooting](troubleshooting.md).

## Macro packages from other printers

YUDX defines its own `START_PRINT`, `END_PRINT` (with `PRINT_START`/`PRINT_END`
aliases), `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`,
`UNLOAD_FILAMENT` and `PAUSE`/`RESUME` when `07_recovery.cfg` is used. If your
config defines the same name, the converter comments your old one out in the
converted copy — it is not deleted, but the YUDX macro is the one that runs.

- **Demon Klipper Essentials:** defines `PRINT_START` and `START_PRINT` as
  error-raising macros. Do not use Demon's versions with YUDX; use YUDX's
  `START_PRINT`. Non-clashing Demon macros (bed fans, chamber heater, etc.) can
  stay if they do not reference a removed board.
- **jschuh/klipper-macros:** defines `LOAD_FILAMENT` and `UNLOAD_FILAMENT` (same
  names as YUDX). Do not restore those two; use YUDX's versions. Its lowercase
  `print_start`/`print_end` and `park` do not clash with YUDX names.
- **Ellis Print Tuning Guide:** `Parking` does not clash with `PARK_TOOL`; its
  Pause/Resume macros may clash depending on their exact names. Check
  `CONVERSION_REPORT.txt` and remove or fix any macro that clashes or names a
  removed board.

Keep custom macros that do not clash — homing, filament, LCD or other helper
macros stay in the converted copy. Do not bring in macro packs that re-define
`T0`–`T7`, `START_PRINT`/`END_PRINT`, `CHANGE_TOOL`, `PARK_TOOL`,
`LOAD_FILAMENT` or `UNLOAD_FILAMENT`; duplicate definitions stop Klipper.

**The rule:** if your config and YUDX define the same macro name, YUDX's version
runs. Restore an old macro only after confirming it does not clash.

## When the intake stops, and why

- **An include file is missing.** `inspect_config.py` stops if `printer.cfg`
  includes files that are not beside it (`mainsail.cfg`, `macros/*.cfg`, ...).
  Copy every included `.cfg` file into
  `Printer Config Converter/my_printer/` and run Step 3 again. A `PRINT_START`
  hidden in an unread file could otherwise survive conversion and collide with
  YUDX's macro.
- **A motion section would be removed.** On some printers the stock toolhead
  board also carries steppers, endstops or a TMC block. The converter refuses
  rather than leave an axis unpowered. Rewire those motors/endstops to the
  mainboard and rerun; `--allow-motion-removal` only skips the check, it does not
  rewrite pins. See
  [the SKR example](start.md#advanced-stock-toolhead-board-carries-motion-sections).
- **`X travel not stated`.** The stock config has commented out every
  `position_max`. Measure the travel or pass `--travel-x` and `--travel-y` to
  `configure.py`; `--from-config` reads the travel from the inventory when it
  found it.
- **`[pause_resume]` or `[bed_mesh]` missing.** `07_recovery.cfg` renames
  `PAUSE`/`RESUME`, so Klipper stops with `Existing command PAUSE not found`
  without `[pause_resume]`. Add `[pause_resume]` to `printer.cfg` (or the
  converted copy). `[bed_mesh]` is not added by the package; add it with
  `mesh_min`, `mesh_max` and `probe_count` to use `BED_MESH_CALIBRATE` and saved
  meshes.
- **Board IDs not set.** Power one board at a time and use the two commands in
  Step 5. The inventory reports them only as `missing` or `placeholder`, never as
  a value.
- **Not supported.** Cartesian, CoreXZ, delta, cross-gantry and IDEX/hybrid
  configs are out of scope by design; the inventory says so. Docks, dock height
  and nozzle offsets are measured on the machine with `SET_DOCK_ROW`,
  `SAVE_TOOL_OFFSET` and the calibration macros, not decided by a script.

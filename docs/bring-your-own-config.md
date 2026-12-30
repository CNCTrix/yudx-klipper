# Add Your Printer Config

This page turns a **copy** of an existing Klipper printer configuration into a
YUDX-ready converted copy. It works for any CoreXY or Monolith printer already
running standard Klipper.

In plain terms: get a copy of this repository folder onto a computer with
Python (there is **nothing to install**), back up the printer's config, copy the
printer's config files into `Printer Config Converter/my_printer/` inside that
folder, run the helper scripts from that folder, then copy the results to the
printer. The section [Before you start](#before-you-start) shows how to get and
open the folder.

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

**No installation is needed.**
[Download ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip)
(or on [GitHub](https://github.com/CNCTrix/yudx-klipper) choose **Code →
Download ZIP**), then extract it, or clone it:

```bash
git clone https://github.com/CNCTrix/yudx-klipper.git
```

The extracted ZIP folder is usually `yudx-klipper-main`; the clone creates
`yudx-klipper`. Open a terminal inside that folder (the one containing
`configure.py`). On Windows, Shift+right-click the folder and choose **Open
PowerShell window here** or **Open in Terminal**; on macOS use **Services → New
Terminal at Folder**; on Linux use **Open in Terminal**.

The Python commands below use paths relative to that folder, so run them from
this terminal. They are plain files, not commands installed on your computer;
if Python says it cannot open the file, the terminal is in the wrong folder.
The two board-ID commands at the start of Step 5 run on the printer host over
SSH instead.

Then check:

- **Python 3.8 or newer**, with no extra packages. Check it with
  `python --version` (on macOS/Linux, use `python3 --version` if `python` is not
  found). Below, `python` means Python 3.
- `"$HOME"` works in PowerShell and bash/zsh. In `cmd.exe`, use `%USERPROFILE%`
  instead. Keep paths with spaces in quotes.
- Each command below is one line, so it works in PowerShell, `cmd`, bash and zsh.
- Do not commit vendor configs; `Printer Config Converter/my_printer/` and
  `converted/` are Git-ignored.

## What every configuration needs

Every converted printer needs the following. Conditional rows apply only when
that setup or feature is used; the six hardware combinations are listed in
[Step 5](#step-5--build-the-yudx-config).

| Item | Needed | Exact requirement |
|---|---|---|
| Working config | Always | A standard Klipper `printer.cfg` and every file it includes, with relative paths and subfolders kept, all in `Printer Config Converter/my_printer/`. |
| Backup | Always, before editing | A complete copy of the original config folder, including included `.cfg` files and `variables.cfg`, in a folder outside this repository; keep it until the first successful print. |
| Tooling | Steps 3-5 | Python 3.8 or newer (no extra packages) and the repository folder obtained in [Before you start](#before-you-start); keep the terminal inside that folder. |
| `variables.cfg` | Always keep; copy only for a custom path | Leave the printer's existing file in place. Copy it into `my_printer/` only if your config's saved-variables path is not `~/printer_data/config/variables.cfg`. |
| Heater board IDs and pins | Always | One Hydra: one full `/dev/serial/by-id/...` path. Four Micro 4: four full `/dev/serial/by-id/...` paths. Own outputs: an `--own-boards FILE` JSON naming each board (optional `id_key`) and every tool's heater, thermistor and dock-fan pin, plus one USB path per board. |
| Carriage board ID and pins | Always | Tool-Lite (build B): its 12-character CAN UUID, plus a USB-to-CAN adapter (U2C/UTOC-1/UTOC-3) or the mainboard CAN port. Direct wiring (build A): no CAN device; seven mainboard changer pins (`E_STEP_PIN`, `E_DIR_PIN`, `E_ENABLE_PIN`, `E_UART_PIN`, `PART_FAN_PIN`, `HOTEND_FAN_PIN`, `PROBE_PIN`) from the donor config, `--mainboard NAME` or `--pin`. |
| Machine shape and docks | Always | Kinematics (`corexy` or `monolith`), AB or AWD XY, travel X/Y, dock style and mount, dock row T0 X/Y and pitch, dock direction (`Y+` shipped unless set), and dock Z for fixed/frame docks. `--from-config` fills detected kinematics, dock style/mount and travel; pass missing shape flags. Set dock row values with the flags or measure them on the machine with `SET_DOCK_ROW`. |
| Required Klipper sections | Always / only if used | `[pause_resume]` in `printer.cfg` or the converted copy (required with `07_recovery.cfg`). `[bed_mesh]` with `mesh_min`, `mesh_max` and `probe_count` only when using `BED_MESH_CALIBRATE` or saved meshes; the package does not add it. |
| Z endstop | Always | In the printer's own `[stepper_z]`: `endstop_pin: probe:z_virtual_endstop` and a negative `position_min` at least as low as the negative `[probe] z_offset`. |
| Installed output | Step 6 | Converted `.cfg` files from Step 4 and the built folder from Step 5 beside `printer.cfg`; `00_config.cfg` through `09_guards.cfg` and `tool_0.cfg` through `tool_7.cfg` (or fewer with `--tools N`); no live `__...__` placeholders; one live `[save_variables]` pointing at `variables.cfg`; include line matching the folder name. |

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
subfolders, into `Printer Config Converter/my_printer/`. Macro packages are
included from `printer.cfg`; the analysis needs them to name clashes. The
step-by-step way to add a macro package is in
[Step 4](getting-started-step-04.md#macro-packages-optional). Also copy
`variables.cfg` if your config uses a custom saved-variables path. Do not copy
G-code files, slicer profiles or webcam settings.

From the terminal opened inside the repository folder, run:

```bash
scp -r user@printer-host:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

Replace `user@printer-host`. A missing included file stops Step 3: copy
`mainsail.cfg` and every macro `.cfg` file too. If your config already includes a
YUDX toolchanger, stop here and do not convert twice.

## Step 3 — Read the config

In that same repository-folder terminal, run:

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
> jschuh/klipper-macros, Ellis Print Tuning Guide or similar, add its files and
> `[include ...]` lines to `my_printer/` and `printer.cfg` before converting as
> in [Step 4](getting-started-step-04.md#macro-packages-optional), then read
> [Macro packages from other printers](#macro-packages-from-other-printers).

In the same terminal, run:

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

Back in the repository-folder terminal, build the YUDX config. Start every
command with
`--from-config "Printer Config Converter/inspection/machine.json" --out "$HOME/yudx-build"`
and add exactly the flags and IDs for your row. The example below is row 4
(one Hydra + Fly Tool-Lite): replace the two example IDs with the values you
just found.

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" --out "$HOME/yudx-build" --build b --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 --toolhead 0a1b2c3d4e5f
```

These are the six combinations from
[the README](../README.md#the-six-combinations). Each row lists every flag,
ID and pin that configuration needs:

| # | Heater board | Carriage | Flags | IDs and pins to supply | Hardware |
|---|---|---|---|---|---|
| 1 | Your own outputs | Direct wiring | `--heater-board own --own-boards FILE --toolhead-board none` | One `--pin <ID_KEY>=/dev/serial/by-id/...` per board named in `FILE` (`id_key`, default `<NAME>_USB_ID`); seven mainboard pins | Your heater boards with eight heater, thermistor and dock-fan connections; mainboard outputs for the shared extruder, toolhead/part fans and probe; size PSU and branch fuses for your outputs |
| 2 | Your own outputs | Fly Tool-Lite CAN | `--heater-board own --own-boards FILE --toolhead-board tool-lite --toolhead <UUID>` | Same board IDs as row 1; Tool-Lite pins fill automatically | Same heater boards; Fly Tool-Lite plus CAN adapter or mainboard CAN port |
| 3 | One Hydra | Direct wiring | `--build a --hydra /dev/serial/by-id/...` | Hydra USB path; seven mainboard pins | One Hydra (one shared 5 A fuse); no CAN |
| 4 | One Hydra | Fly Tool-Lite CAN | `--build b --hydra /dev/serial/by-id/... --toolhead <UUID>` | Hydra USB path and Tool-Lite CAN UUID; Tool-Lite pins fill automatically | One Hydra (one shared 5 A fuse); Fly Tool-Lite plus CAN adapter or mainboard CAN port |
| 5 | Four Micro 4 | Direct wiring | `--heater-board micro4 --toolhead-board none` | `--pin HOTEND_1_2_USB_ID=...`, `--pin HOTEND_3_4_USB_ID=...`, `--pin HOTEND_5_6_USB_ID=...`, `--pin HOTEND_7_8_USB_ID=...`; seven mainboard pins | Four Micro 4 boards, 7.5 A or 10 A fuse per board, one USB 2.0 hub; no CAN |
| 6 | Four Micro 4 | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite --toolhead <UUID>` | Same four USB paths as row 5 plus Tool-Lite CAN UUID; Tool-Lite pins fill automatically | Four Micro 4 boards, 7.5 A or 10 A fuse per board, USB 2.0 hub; Fly Tool-Lite plus CAN adapter or mainboard CAN port |

On direct wiring (rows 1, 3 and 5), the seven mainboard pins are filled from
your donor config when it states them, otherwise from `--mainboard NAME`
(`btt_octopus`, `btt_manta_m8p_v1_1`, `btt_manta_m8p_v2_0`, `spider_v2_2`;
`--list-mainboards` prints every table and source) or seven `--pin` flags.
Build B fills the Fly Tool-Lite pins automatically.

All six also need the machine shape and dock row: `--kinematics corexy|monolith`,
`--xy-drive ab|awd`, `--size XxY` or `--travel-x`/`--travel-y`, `--dock-style gantry|fixed`,
`--dock-mount flying_gantry|fixed_gantry|frame_front_top`, `--dock-x`, `--dock-y`,
`--pitch` (and `--pitch-y` if the row runs in Y), `--dock-z` for fixed or frame-mounted docks, and
`--dock-direction X+|X-|Y+|Y-` (shipped `Y+`). `--from-config` fills kinematics,
dock style/mount and travel when it detected them; add any flag it did not find.
Dock row defaults are not measured values: set them with the flags or measure
them on the machine with `SET_DOCK_ROW` in Step 6 before a tool change.
`--tools N` (1-8) builds fewer tools.
`--part-fans 2` uses two mainboard part-cooling outputs and needs
`--pin PART_FAN2_PIN=...` (direct wiring only; the Tool-Lite has only two fan
outputs total, so its blowers share one). Use the same `--folder NAME` here and
with `inspect_config.py`/`convert_config.py` when not installing as
`toolchanger/`.

`--from-config` reads the machine facts from `machine.json` (or a generator
bundle's `manifest.json`): kinematics, dock style/mount and travel. It fills all
eight hotend files `tool_0.cfg` through `tool_7.cfg` by default, with their
`[extruderN]`, dock fans, `_VARS_Tn` and `Tn` macro variables. It refuses a
stopped inventory or an out-of-scope machine. It writes `BUILD_SHEET.txt` next
to the configs; "Detected from your config" shows what came from your machine.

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
  when available; `--mainboard NAME` fills the rest from `machines/boards.json`.
  The tables cover all 19 boards in the `yudx-klipper-config-gen` catalog, plus
  `tool_lite`: `btt_octopus` (also `octopus_v1_1`), `octopus_pro_v1_0`,
  `octopus_pro_v1_1`, `octopus_max_ez`, `btt_manta_m8p_v1_1` (also
  `manta_m8p_v1_1`), `btt_manta_m8p_v2_0` (also `manta_m8p_v2_0`),
  `manta_m8p_v1_0`, `spider` (v1.x), `spider_v2_2`, `spider_v3_0`,
  `spider_king`, `kraken`, `leviathan_v1_2`, `monster8_v1_0`, `monster8_v2_0`,
  `mellow_super8`, `mellow_super8_pro`, `mellow_super8_hv`,
  `mellow_flyboard_407zg`; `--list-mainboards` prints all tables and sources.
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
- **AWD and the E socket.** On some mainboards (Octopus V1.1/Pro, Manta M8P
  v1.0/v1.1/v2.0, Kraken, Spider/Spider v2.2/v3.0) AWD reuses the extruder's E
  socket for the second X and Y motors. On a direct-wiring build (`--build a`, `--xy-drive awd`) with one
  of those boards, `configure.py` leaves the four E pins (`__E_STEP_PIN__`,
  `__E_DIR_PIN__`, `__E_ENABLE_PIN__`, `__E_UART_PIN__`) blank, prints a terminal
  `warning:`, and notes it in `BUILD_SHEET.txt`. Fit a Fly Tool-Lite carriage
  board (`--build b`) to drive the extruder, or pass verified `--pin` values.
  Explicit `--pin` still wins. Boards whose table does not mark this are filled
  as usual.

**Board-specific notes:**

- **BigTreeTech Kraken.** The Kraken table fills the seven changer pins. Its
  stock drivers are TMC5160 on SPI, so the table's `E_UART_PIN` is the extruder
  driver CS pin PD4, not a UART pin. Use `[tmc5160 extruder]` with `cs_pin: PD4`
  and the board SPI bus (sclk PC6, mosi PC8, miso PC7); the commented
  `[tmc2209 extruder]` example in `toolchanger/tool_0.cfg` does not apply to
  this board. On AWD the Kraken reuses the E socket as on the Octopus.
- **Mellow Super 8 / Super 8 Pro / Super 8 HV.** These boards use TMC2208 UART
  drivers, not TMC2209. On a direct-wiring build the shared extruder driver
  block is `[tmc2208 extruder]` with the same `uart_pin` and settings as the
  commented `[tmc2209 extruder]` example in `toolchanger/tool_0.cfg`. Do not
  use `[tmc2209 extruder]` for a TMC2208; Klipper's `tmc2208` and `tmc2209`
  are distinct drivers.

### Fewer than eight tools

Add `--tools N` (1-8). Only `tool_0.cfg` through the requested tool files are
copied, and macros follow `variable_tool_count`. The dock row still has to fit:
at the default 40 mm pitch, eight docks need 280 mm past the first dock; if it
does not fit the machine's travel, `configure.py` prints a terminal `warning:`
and writes a matching `fit:` row in `BUILD_SHEET.txt`. Use fewer tools or a
shorter pitch.

## Step 6 — Install the converted copy and keep the backup

1. Keep the backup folder from Step 1 until the first successful print.
2. Copy the converted `.cfg` files from Step 4 into `~/printer_data/config/` on
   the printer, keeping their relative paths, next to `printer.cfg`. Copy the
   built folder from `$HOME/yudx-build` as `~/printer_data/config/toolchanger/`
   (or the `--folder NAME` you chose). It must contain `00_config.cfg` through
   `09_guards.cfg` and `tool_0.cfg` through `tool_7.cfg` — or only `tool_0.cfg`
   through `tool_{N-1}.cfg` with `--tools N`. `BUILD_SHEET.txt` and
   `printer_snippet.txt` are reference files, not includes. The include line in
   the file holding `[printer]` must match the folder name, and `configure.py`
   must have exited 0 with no live `__...__` placeholder left.
3. Check that exactly one `[save_variables]` is live and its `filename` points to
   your `variables.cfg`, or to the path your config uses. Preserve your existing
   `variables.cfg`; it holds dock positions, offsets, Z trims, pressure advance
   and the current tool. Copy it into `my_printer/` only if its path differs from
   `~/printer_data/config/variables.cfg`.
4. Make sure `[pause_resume]` is live in `printer.cfg` or the converted copy
   (required by `07_recovery.cfg`). Add `[bed_mesh]` with `mesh_min`, `mesh_max`
   and `probe_count` only if you use `BED_MESH_CALIBRATE` or saved meshes; the
   package does not add it. Restart Klipper and confirm `Config Check [OK]`. Fix
   every `Toolchanger: Error:` line before moving anything.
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

To add a macro package before conversion, follow the macro-package step in
[Step 4](getting-started-step-04.md#macro-packages-optional). In short: copy
the package `.cfg` files into `Printer Config Converter/my_printer/`, keep a
live `[include ...]` line for each in `printer.cfg`, then run the conversion.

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

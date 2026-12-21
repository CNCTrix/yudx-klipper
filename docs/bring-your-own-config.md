# Add Your Printer Config to the YUDX Changer

The YUDX tool-changer config is **printer-agnostic** — it ships no complete
printer configurations of its own. You must add your own printer's
configuration so the converter knows what hardware you have and what to replace.

For a new build, a Klipper config for your CoreXY or Monolith printer,
mainboard and size can be that donor. No single brand is the default; any other
CoreXY/Monolith config can be the donor too, with no catalogue needed.
Closed-source printers must first reach standard Klipper (vendor root or SSH,
mainline reflash, community firmware or a new controller). Do not copy vendor
configs into this repository; keep them in the backup folder. Download a donor
config into `Printer Config Converter/my_printer/`, select the size and board,
set the board serial, and follow this page. Then set the shape with the generic
flags (`--kinematics`, `--xy-drive`, `--size`, `--dock-style`, `--dock-mount`)
or use `--from-config`.

The converter writes a **converted copy**. It never rewrites the running
printer's files. Your original files stay unchanged.

## ⚠️ BACK UP BEFORE YOU START

Choose one folder on your computer, **outside this repository**, for the
original configurations. You can use any folder you choose. For example:
`~/Desktop/yudx-printer-backup` (on Windows,
`%USERPROFILE%\Desktop\yudx-printer-backup`). Do not save the backup in
`Printer Config Converter/my_printer/` or anywhere inside the repository.

Save the complete `~/printer_data/config/` folder, including every included
`.cfg` file and `variables.cfg`. If something goes wrong, you need the original
files to print with the original configuration again. Keep the backup until you
have printed successfully with the YUDX toolchanger.

```bash
mkdir -p ~/Desktop/yudx-printer-backup
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data/config/
```

From Mainsail/Fluidd, you can also open **Machine → Configuration files**,
select all files in `~/printer_data/config/`, and click **Download**. Save them
to the backup folder you chose.

The detailed backup commands are in
[Back up first](../README.md#back-up-first).

## How the conversion works

Six stages, in order:

1. Back up the original configurations.
2. Copy your config and all included files into
   `Printer Config Converter/my_printer/`.
3. Read the config with `inspect_config.py`.
4. Convert a **separate copy** with `convert_config.py`.
5. Build the YUDX configuration for that machine with `configure.py --from-config`.
6. Install the converted copy and keep the backup.

The stock toolhead is different from the YUDX toolhead. The converter comments
out the stock toolhead board, stock extruder, probe, fans and clashing macros in
the copy. The YUDX toolhead and its eight hotend files come from `toolchanger/`.
The converter does not merge the old toolhead into the new design.

## Step 1 — copy your config into `my_printer/`

Download `printer.cfg` (Mainsail: **Machine → Configuration files**; Fluidd:
the configuration icon) plus every file it includes. Macro packs are included
from `printer.cfg`, and the analysis needs them to name the clashes. Keep
subfolders. Copy them into `Printer Config Converter/my_printer/`, or use the
terminal on the printer host:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* \
    "Printer Config Converter/my_printer/"
```

Also copy `variables.cfg` if your printer uses a custom saved-variables path.
G-code files, slicer profiles and webcam settings are not needed.

A missing included file stops the intake. For example, `mainsail.cfg` or a
macro folder that is not beside the config cannot be read. Copy every included
`.cfg` file into the same folder before you run the next command.

## Step 2 — read the config

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

It writes `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` and
`machine.json`, and changes nothing. It follows `[include]` lines inside the
same config folder, so a split config is read whole, and its "replaces" list is
the one the converter acts on — including a hotend wired to the mainboard. It
reports:

| It reports | Read from |
|---|---|
| kinematics | `[printer] kinematics` |
| XY drive: AB (2 motors) or AWD (4) | `[stepper x]/[stepper y]` or the four-motor `[stepper a0]/[a1]/[b0]/[b1]` + `[carriage]` form |
| dock style and mount | `[quad_gantry_level]` means the docks ride the moving gantry; `[z_tilt]` means a fixed gantry and a Z-moving bed |
| Z motor count | `[stepper_z]`, `[stepper z]`, and their `z1..z3` |
| stock toolhead board | every `[mcu NAME]` that is not the unnamed mainboard |
| what the changer replaces | the sections pinned to that board: extruder, hotend fan, part fan, probe, accelerometer |
| probe, heaters, fans | the sections themselves |

Klipper spells the four-motor CoreXY kinematics `generic_cartesian`; the
inventory reads the carriages rather than the label and reports `corexy`. MCU
identifiers are reported as **set** or **placeholder**, never by value, so an
inventory can be shared safely.

Under **What this config does not say, and how to supply it**, the inventory
also lists every fact it could not read — the dock style when there is no
`[quad_gantry_level]` or `[z_tilt]`, a missing `position_max`, an absent probe, a
missing `[pause_resume]` or `[bed_mesh]` section, a board ID that is not set,
pins that name a board defined in another file — and what to do about each one.

## If the folder carries a bundle `manifest.json`

When a bundle's `manifest.json` sits beside the config, step 2 adds one block
to the inventory, so a generated machine leads straight into this builder
instead of needing a second document:

| Line it prints | What it tells you |
|---|---|
| `printer:` | your printer name, or `custom build` |
| `shape:`, `build area:`, `mainboard:` | what the bundle already designed |
| `changer:` | the eight-hotend row, or that the bundle is single-toolhead |
| `bundle covers:` / `package adds:` | the split: the generator never writes an extruder, probe, dock or tool macro |
| `remove:` | `nothing` when the include is already there, else the section list step 3 acts on |
| `dock mounting:` | where the docks go, read from the frame shape |
| **Still to get for the changer** | the rear heater board, the carriage board, the hotends with their fans and probe, the eight docks, the wiring |

The block is also in `machine.json` under `bundle`, so a later step reads the
same facts. A bundle that already has the include needs no step 3.

## Step 3 — convert a separate copy, with a guard

> **⚠️ Macro packages:** If your existing printer uses a macro package (Demon
> Klipper Essentials, jschuh/klipper-macros, Ellis Print Tuning Guide, etc.), check
> [the macro compatibility notes](#macro-packages-from-other-printers) before
> converting. YUDX defines its own `START_PRINT`, `END_PRINT`, `PARK_TOOL`, `T0`–`T7`,
> `CHANGE_TOOL`, `LOAD_FILAMENT` and `UNLOAD_FILAMENT`. Macros with the same names
> in your config will be commented out by the converter.

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" \
    --out ~/yudx-converted
```

Add `--dry-run` to see every change without writing. The include goes into
whichever file holds `[printer]`, not one assumed to be `printer.cfg`; `--out`
refuses to sit inside the source folder, so a re-run cannot convert its own
output. Keep `--out` outside the source folder.

The converter does not modify the files in `my_printer/` or the files on the
printer. It writes the converted folder (`~/yudx-converted` above, or
`Printer Config Converter/converted/` by default) and `CONVERSION_REPORT.txt`.

In the converted copy it:

- comments out sections and macros the package also defines: `[extruder]`,
  its TMC block, `[fan]`, `[heater_fan]` / `[heater_fan hotend_fan]`, `[probe]`,
  `[save_variables]`,
  `T0`-`T7`, `PRINT_START`/`PRINT_END` and the other clashing macro names;
- comments out the stock toolhead MCU — whatever it is called, `extra_mcu`,
  `EBBCan`, `SB2209` — and every section whose live pins name it, so the stock
  toolhead and everything it carried come out of the copy;
- comments out what only existed for those sections: a `[resonance_tester]`
  whose accelerometer went with the toolhead, and a TMC block whose stepper is
  gone;
- replaces any old `[include …toolchanger…]` or `[include …generated…]` line,
  and adds `[include toolchanger/*.cfg]` to the file that holds `[printer]`
  unless that exact line is already live. `--folder NAME` changes the folder
  name in that line;
- writes every change to `CONVERSION_REPORT.txt`.

It re-reads its output before writing: a live section the changer also defines,
or a live pin on a removed board, stops the run with the file and section
named. Your motion, bed and leveling copy unchanged.

The conversion is **refused** when removing the stock toolhead board would also
remove a stepper, a carriage or its TMC block. On an AWD machine whose second X
and Y motors sat on the toolhead board, commenting those sections out would
leave a printer that drives half its axes. Move those motors to the mainboard
and run it again.

Or pass `--allow-motion-removal` once you have checked the converted copy
yourself. This is an **advanced override** — you take responsibility for making
sure your `printer.cfg` is correct before you import it:

- Every section the converter removes was read from your config. If a Z motor,
  endstop, heater or fan lived on the stock toolhead board and nothing else
  drives it, the converted config cannot move that axis. Rewire it to the
  mainboard or the Tool-Lite first.
- `--allow-motion-removal` skips the safety check but changes nothing else. It
  does not move pins, fix endstops, or add missing sections. You must verify
  the converted copy with `check_conflicts.py` and read every line of
  `CONVERSION_REPORT.txt` before installing.

**Example — SKR 1.3 / SKR 1.4 with Fly Tool-Lite CAN.** Some SKR builds wire
the three Z motors to the stock toolhead board and the shared extruder to a
separate driver. For the YUDX changer, move the Z motors to the SKR mainboard
(so `[stepper_z]`, `[stepper_z1]` and `[stepper_z2]` stay on the mainboard
MCU), keep the shared extruder stepper, hotend fan, part fan and Omron probe
on the Fly Tool-Lite CAN board, then run:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" \
    --out ~/yudx-converted --allow-motion-removal
```

The converter removes the stock toolhead MCU (which no longer carries motion
sections after your rewire) and writes the YUDX toolchanger files with the
extruder, fans and probe on `toolhead:` pins through the Tool-Lite CAN. Wire
and pin assignments are yours to get right — this package does not guess them.

See [the SKR examples](https://github.com/CNCTrix/yudx-klipper/tree/main/Virtual%20Testing/examples/voron2_skr13/)
for a stock config that triggers this refusal, and [the SKR14_EXPMOT example](https://github.com/CNCTrix/yudx-klipper/tree/main/Virtual%20Testing/examples/trident_skr14_expmot/)
for one that converts cleanly with an expander board.

### Read the report and decide what to uncomment

Open `CONVERSION_REPORT.txt` and check every line. Disabled blocks are marked
with `# YUDX converter: disabled [...]` and have `# ` at the start of every
line. They are not deleted.

- **Restore a block that is not part of the stock toolhead** (for example a
  printer-specific heater or a helper section you still need) only after you
  check it does not clash with YUDX. Remove `# ` from every line of that block:
  the header, its options, and every line of a macro body.
- **Do not restore the stock toolhead MCU, stock `[extruder]`, stock probe,
  stock fans or stock print macros.** The YUDX design uses its own toolhead
  sections and provides its own extruder, probe, fans and print macros. Restoring
  the old toolhead creates two designs in one config.
- **Plugin sections stay as they are.** Sections such as `[gcode_shell_command]`,
  `[probe_pressure]`, `[z_offset_calibration]` and other printer-fork plugins
  are copied unchanged when they do not use a removed board. Keep the firmware
  that runs them.
- **Macros still naming a removed board are listed as warnings.** They stay in
  the copy, but they fail when they run. Move their pin to the mainboard or the
  Tool-Lite, or remove the macro.
- **Keep exactly one `[save_variables]`.** The package supplies one in
  `toolchanger/00_config.cfg` with
  `filename: ~/printer_data/config/variables.cfg`. The converter comments your
  old `[save_variables]` block in the copy. If your config used a different
  path, copy that file or change the package block to match it before you
  install.

Then confirm the converted copy has no clashes:

```bash
python "Printer Config Converter/check_conflicts.py" "~/yudx-converted"
```

The sections and macros headings should read "none". The include line
`[include toolchanger/*.cfg]` is expected there.

## Step 4 — build the YUDX config for that machine

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --build b \
    --hydra /dev/serial/by-id/<hydra> --toolhead <tool-lite-uuid>
```

`--from-config` fills the kinematics, dock style and travel from the inventory
and writes a **Detected from your config** block into `BUILD_SHEET.txt`, so the
sheet says where the machine description came from. An inventory that stopped
(motion risk, a changer already installed, an include file missing) or an
out-of-scope machine (Cartesian, CoreXZ, delta) is refused here too.

### All eight hotends and their files

The package supplies **all eight YUDX hotend files**, `tool_0.cfg` through
`tool_7.cfg`. Upstream's Klipper example starts with `tool_0.cfg`, `tool_1.cfg`
and a `tool_X.cfg` template; `configure.py` copies the complete eight-tool set
by default. Use `--tools 1..8` only if you install fewer hotends.

Each `tool_N.cfg` carries the matching `[extruder]` / `[extruderN]` block
(heater pin, thermistor pin, thermistor type, PID, temperature limits), its
`[heater_fan dock_fan_tN]`, its `_VARS_Tn` macro (dock, offsets, wipe, standby,
hall and LED variables) and its `Tn` macro (spool and colour variables). All
macro variables that work with this design are in `toolchanger/`; edit them
there, not in an old stock macro.

`--from-config` carries the values your config already set when they are
compatible:

| Value | What happens |
|---|---|
| `nozzle_diameter`, `filament_diameter` | carried, in every tool file |
| `microsteps` | carried, on the one shared extruder |
| `min_temp` | carried when it is higher than the copy's (a stricter guard) |
| `max_temp` | carried when it is lower than the copy's 270 °C, never higher |
| `max_extrude_cross_section`, `max_extrude_only_distance` | carried when your config states them |

A machine whose config allowed 305 °C keeps the copy's 270 and the output says
so; `--set max_temp=305` raises it when the toolhead is rated for it. `--set`
takes any of the names above.

What described the extruder being removed is deliberately left out: the old
`rotation_distance`, `gear_ratio`, PID numbers, `pressure_advance`, thermistor
type and driver `run_current` belong to hardware that comes off, and copying them
onto the YUDX toolhead would be a wrong number that looks right. The sheet lists
each one with why it was dropped, so nothing is lost silently.

Variables from old stock macros that the converter disabled do not carry
either. They belong to the blocked old toolhead and print flow. A custom macro
that does not clash stays in your converted copy with its own variables intact.
The YUDX global variables are in `_TOOLHEAD_CFG` in `toolchanger/00_config.cfg`;
the per-tool variables are in `_VARS_Tn` and `Tn` in `tool_0.cfg` through
`tool_7.cfg`. The editable variables are listed in
[the glossary](glossary.md#6-settings-you-can-edit), and the upstream name map
is in [Where this package fits](upstream.md#upstreams-klipper-example-and-this-package).

The build follows the donor. A config that wired the extruder, fans and probe to
the **mainboard** is build A, and the sheet lists the pins those sections used as
ready `--pin NAME=value` lines — free once the stock toolhead goes. They are
offered, not applied: check that nothing else uses them first. A config with
sections on a carriage board stays build B, and the sheet names that board and
the `--build a` to pass if it is coming off. Build B means you fit the Fly
Tool-Lite, because that is the only carriage board this package supports; a
donor whose board comes off and is not replaced is build A.

`--from-config` also takes a bundle `manifest.json`, so a generated machine feeds
the same intake without writing `printer.cfg` first: `selection.wiring` decides
the build (a direct bundle is build A), and its build area becomes the travel
unless a flag states one. A manifest whose `schema_version` is not the one this
copy reads is refused, as are an unknown `selection.xy_drive` and an unsupported
`selection.kinematics`; correct the manifest or regenerate the bundle. Explicit
flags still win.

A pin recovered from the donor keeps its `^`, `~` or `!` marker only when the copy
writes the same one. When the two differ, the part itself changed — an inductive
probe with `~!` is not this changer's switch with `^` — so the pin is left open
with a warning that names the bare pin to pass, and the sheet still asks for it.

What it still does not decide, because only your machine can: dock row, dock
height, nozzle offsets, wiper points and park coordinates. Those are steps 7 and
8 of [Start here](getting-started.md).

**The changer's own pins are filled for you, from two sources.** The pins your old
toolhead used come from the sections the changer replaces, and the sheet lists
them under **Filled for you**. `--mainboard <your board>` fills the rest from
`machines/boards.json`; with a Fly Tool-Lite on the carriage (build B) its seven
pins are filled from the built-in Tool-Lite table automatically.
`--list-mainboards` prints every key, the pins it fills
and the file they came from, and a board with no verified pins fills nothing and
says so. An explicit `--pin` beats both, and with a board table and a converted
config the two reach *No placeholders left* with nothing typed but the two board
IDs. Every open placeholder prints what it is, why the copy cannot start, how to
find it and where to read next; the sheet repeats that under **What each blank
is, and how to find it**, and guessed facts under **Facts this run had to guess**.

### Any mainboard, AB or AWD

Neither decides whether a machine can take the changer.

- **Mainboard.** `--mainboard` takes any name. One without a table in
  `machines/boards.json` is not an error: the run fills nothing from the board,
  says so under **Facts this run had to guess**, and carries on. The seven pins
  are the same seven on every board — the table only saves you looking them up.
  Pass `--pin` for what the donor did not free, or add your board: copy an entry
  (`label`, `role`, `fans`, `source`, `pins`) and take the pins from that board's
  pinout diagram, naming the document in `source`.
- **AB or AWD.** The package never defines `[stepper_x]`, `[stepper_y]`, the
  second pair, `[carriage]`, `[printer] kinematics` or the endstops — those stay
  in your config, so two XY motors and four are the same job. The one AWD rule is
  the step 3 guard above.

## Step 5 — install the converted copy and keep the backup

1. Keep the original backup folder you chose in the backup step. Do not delete
   it until the first successful print with the YUDX toolchanger.
2. Put the converted config files and the built `toolchanger/` folder in
   `~/printer_data/config/`, next to `printer.cfg` (or replace the old config
   files with the converted copy after checking the backup opens). Keep the
   folder named `toolchanger` unless you built with `--folder NAME`, and make the
   include line match it.
3. Check that only one `[save_variables]` is live and that its `filename` points
   to your printer's `variables.cfg`, or to the path your config uses.
4. Restart Klipper and confirm `Config Check [OK]`. Then continue with
   [Start here](getting-started.md) steps 8-10.

[Files and installation](files.md) lists every file and where it goes.

## The two ways in

**Your working printer.** Steps 1-5. Nothing is assumed except CoreXY or
Monolith with a fixed or flying gantry; board, drivers and motors stay.

**A new custom build.** Write a working `printer.cfg` first — mechanics from
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer),
the machine side (board, drivers, AB or AWD, endstops, probe, bed) from your own
config — then run steps 1-5. A generator bundle carries `manifest.json`, which
`configure.py --from-config` reads directly.

## When the intake stops, and why

A CAN toolhead board usually carries more than the hotend. On many CoreXY kits
the **X endstop** sits on that board (`endstop_pin: EBB:PB6`), because the board
is right there at the end of the gantry. The changer replaces that board, so the
conversion removes the endstop with it — and that config is refused rather than
produced:

```text
Refusing: this conversion would disable sections the machine needs to move:
  [stepper_x] - uses endstop_pin on the removed stock toolhead MCU EBB
```

Rewire that endstop to the mainboard, then run the conversion again. Every other
refusal in this class reads the same way: the section, the key, and the board.

A verdict of `ready` means every file the config includes was read. Two cases to
know before you trust one:

- **`stop: an include file is missing`** — the config includes files that are not
  beside it (`mainsail.cfg`, `macros/*.cfg`). Macros and sections in those files
  are invisible to the analysis, so copy them into the folder and run it again. A
  `PRINT_START` in an unseen file would otherwise survive conversion and collide
  with this package's own. This stops the run: a config half read cannot be
  reported as ready.
- **`X travel not stated`** — `position_max` is missing or commented out, which is
  how vendor templates ship. The fit line is then absent from the sheet. Pass
  `--travel-x` and `--travel-y`, or let `--from-config` read the travel the
  inventory found.

## Fewer than eight tools

The changer holds up to eight; a smaller machine uses fewer, with nothing to
disable.

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --tools 3 --build b \
    --hydra /dev/serial/by-id/<hydra> --toolhead <tool-lite-uuid>
```

Only `tool_0..tool_2.cfg` are copied. The machine gets no `[extruder3..7]`, no
Hydra heater outputs wired to nothing and no `T3..T7` macros, and every macro
works from `variable_tool_count`, so `T0..T2` behave as on an eight-tool build.

The row still has to fit: eight docks at 40 mm pitch reach 280 mm past the first
dock. The sheet states whether it fits and the run warns when it does not; fewer
tools or a shorter pitch is the fix.

## What "universal" does not mean

- **Bed-slingers, CoreXZ, deltas, cross-gantry and IDEX/hybrid designs** are out
  of scope by design; the inventory says so instead of generating a config that
  cannot dock.
- **Board pin names** are not guessed: `machines/boards.json` holds the boards
  this repository could verify, and any other board is accepted by name and asked
  pin by pin.
- **Nothing is measured for you.** Dock positions, dock height and nozzle offsets
  come off the machine with `SET_DOCK_ROW` and the calibration macros.
- **Board IDs are not discovered by the config.** `ls /dev/serial/by-id/` prints
  each USB path and `canbus_query.py can0` prints the Tool-Lite's CAN UUID, one
  board at a time: a machine with several boards powered at once can swap two IDs
  silently.
- **A machine that already has a toolchanger** stops at step 2; never convert twice.

## Macro packages from other printers

Your existing printer may use a macro package (for example Demon Klipper Essentials, jschuh/klipper-macros, or Ellis Print Tuning Guide macros). These define macros like `PRINT_START`, `PRINT_END`, `PARK`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT` — names that YUDX also uses. Pulling them in unchanged will cause conflicts.

### What the converter does

The converter comments out macros that clash with YUDX definitions:

| YUDX macro | What it does | Conflicts with |
|---|---|---|
| `START_PRINT` | Starts a print — homes, levels, meshes, heats, mounts initial tool | `PRINT_START` (Demon), `print_start` (jschuh) |
| `END_PRINT` | Parks tool, turns off heaters, moves to safe spot | `PRINT_END` (Demon), `print_end` (jschuh) |
| `PARK_TOOL` | Docks mounted tool | `PARK` (jschuh), `Parking` (Ellis) |
| `T0`–`T7` | Mount tool 0–7 | — |
| `CHANGE_TOOL TOOL=n` | Dock mounted tool, mount Tn | — |
| `LOAD_FILAMENT [TOOL=n]` | Heat and load filament | `LOAD_FILAMENT` (jschuh) |
| `UNLOAD_FILAMENT [TOOL=n]` | Heat and unload filament | `UNLOAD_FILAMENT` (jschuh) |

The converter comments out any macro in your config that has the same name as a YUDX macro. The commented-out macro stays in your converted copy — it is **not deleted**. You can restore it later by removing the `# ` from every line, but only if you are sure it does not clash with YUDX.

### What to do about conflicts

**Do not pull in macro packages that define T0–T7, PRINT_START/PRINT_END, CHANGE_TOOL, PARK_TOOL, LOAD_FILAMENT, or UNLOAD_FILAMENT.** YUDX provides its own versions of these. Having two definitions causes a Klipper config error.

**Do keep** custom macros that don't clash — homing macros, custom print-start routines, filament macros, LCD macros, etc. Those can stay in the converted copy.

### Known macro packages

| Package | Conflict with YUDX | What to do |
|---|---|---|
| **3DPrintDemon/Demon_Klipper_Essentials_Unified** | Defines `PRINT_START` and `START_PRINT` as error-raising macros that tell you to use `DEMON_START` instead. Also defines many internal `_` macros (mostly safe). | Do not use Demon's `PRINT_START`/`START_PRINT` with YUDX. Use YUDX's `START_PRINT` instead. The Demon macros that don't clash (bed fans, chamber heater, pressure advance test, etc.) can stay if they don't reference removed boards. |
| **jschuh/klipper-macros** | Defines `LOAD_FILAMENT` and `UNLOAD_FILAMENT` — same names as YUDX. Also defines `print_start`/`print_end` (lowercase, no clash), `park` (no clash with `PARK_TOOL`). | Remove `LOAD_FILAMENT` and `UNLOAD_FILAMENT` from your copy before installing. Use YUDX's versions instead. |
| **AndrewEllis93/Print-Tuning-Guide** / **ellis3dp.com** | Defines `Parking`, `Pause/Resume`, `TEST_SPEED`, etc. `Parking` doesn't clash with `PARK_TOOL`. `Pause/Resume` may clash with YUDX's `PAUSE`/`RESUME` depending on exact names. | Check `CONVERSION_REPORT.txt` for clashes. Remove any macro that names a removed board or clashes with a YUDX macro. |

### How to find conflicts

After step 3 (convert), read `CONVERSION_REPORT.txt`. Every disabled block is marked with `# YUDX converter: disabled [...]`. Look for:

- Macros you expected to see that are now commented out
- Macros naming a board that was removed (stock toolhead, stock extruder, stock probe)
- Macros naming a YUDX macro that was also commented out

Then run:

```bash
python "Printer Config Converter/check_conflicts.py" "~/yudx-converted"
```

Any remaining clashes will be listed there. Fix them before installing.

### The rule

**YUDX's macros win.** If your config and YUDX define the same macro name, YUDX's version is the one that runs. Your old version is commented out, not deleted — you can restore it later if you decide you don't need YUDX's version, but only after checking it does not clash.

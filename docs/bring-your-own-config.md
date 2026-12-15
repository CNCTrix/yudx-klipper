# Add Your Printer Config to the YUDX Changer

The YUDX tool-changer config is **printer-agnostic** — it does not come with any
prebuilt printer configurations. You must add your own printer's configuration
so the converter knows what hardware you have and what to replace.

## ⚠️ BACK UP BEFORE YOU START

**Before you copy anything, back up your existing printer configuration.** The
converter modifies your `printer.cfg` by commenting out sections that conflict
with the YUDX toolchanger (your old `[extruder]`, `[fan]`, `[probe]`, your
stock toolhead MCU, etc.). If something goes wrong, you need your original
files to get your printer printing again.

### How to back up

**From Mainsail/Fluidd (web interface):**
- Open your printer's web interface → Machine → Configuration files
- Select all files in `~/printer_data/config/`
- Click **Download** to save them to your computer

**From SSH:**
```bash
cd ~
tar -czf printer-backup-$(date +%Y%m%d-%H%M).tar.gz printer_data/config/
scp printer-backup-*.tar.gz <your-computer>:~/
```

**Keep this backup until you've successfully printed with the YUDX toolchanger.**

## Start from the config you already have

The changer is not tied to a printer, a board or a kit. It needs the dock row
and the way the gantry moves; motors, drivers, endstops, probe and bed it reads
out of *your* `printer.cfg` and leaves alone. This page is that intake step.

Four steps: inspect, convert, configure, copy. Each heading below is one of
them; the copy step is [files.md](files.md).

## Step 1 — read the config

```bash
python "Printer Config Converter/inspect_config.py" ~/printer_data/config
```

It writes `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` and
`machine.json`, and changes nothing. It follows `[include]` lines inside the same
_config folder_, so a split config is read whole, and its "replaces" list is the
one the converter acts on — including a hotend wired to the mainboard. It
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
inventory can be pasted into an issue.

Under **What this config does not say, and how to supply it**, the inventory also
lists every fact it could not read — the dock style when there is no
`[quad_gantry_level]` or `[z_tilt]`, a missing `position_max`, an absent probe, a
board ID that is not set, pins that name a board defined in another file — and
what to do about each one.

## If the folder carries a bundle `manifest.json`

When a bundle's `manifest.json` sits beside the config, step 1 adds one block to
the inventory, so a generated machine leads straight into this builder instead of
needing a second document:

| Line it prints | What it tells you |
|---|---|
| `printer:` | the prebuilt record you chose, or `custom build` |
| `shape:`, `build area:`, `mainboard:` | what the bundle already designed |
| `changer:` | the eight-hotend row, or that the bundle is single-toolhead |
| `bundle covers:` / `package adds:` | the split: the generator never writes an extruder, probe, dock or tool macro |
| `remove:` | `nothing` when the include is already there, else the section list step 2 acts on |
| `dock mounting:` | where the docks go, read from the frame shape |
| **Still to get for the changer** | the rear heater board, the carriage board, the hotends with their fans and probe, the eight docks, the wiring |

The block is also in `machine.json` under `bundle`, so a later step reads the same
facts. A bundle that already has the include needs no step 2.

## Step 2 — convert, with a guard

```bash
python "Printer Config Converter/convert_config.py" ~/printer_data/config --out ~/yudx-copy
```

Add `--dry-run` to see every change without writing. The include goes into
whichever file holds `[printer]`, not one assumed to be `printer.cfg`; `--out`
refuses to sit inside the source folder, so a re-run cannot convert its own output.

It removes the stock toolhead and everything that only existed for it — a
`[tmc... extruder]` block on the mainboard, and a `[resonance_tester]` whose
accelerometer went with the toolhead — then re-reads its output before writing: a
live section the changer also defines, or a live pin on a removed board, stops the
run with the file and section named. Your motion, bed and leveling copy unchanged.

The conversion is **refused** when removing the stock toolhead board would also
remove a stepper, a carriage or its TMC block. On an AWD machine whose second X
and Y motors sat on the toolhead board, commenting those sections out would leave
a printer that drives half its axes. Move those motors to the mainboard and run
it again, or pass `--allow-motion-removal` once you have checked the copy
yourself.

## Step 3 — build the changer for that machine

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
copy reads is named in the sheet, so a moved field is not mistaken for a machine
fact. Explicit flags still win.

A pin recovered from the donor keeps its `^`, `~` or `!` marker only when the copy
writes the same one. When the two differ, the part itself changed — an inductive
probe with `~!` is not this changer's switch with `^` — so the pin is left open
with a warning that names the bare pin to pass, and the sheet still asks for it.

What it still does not decide, because only your machine can: dock row, dock
height, nozzle offsets, wiper points and park coordinates. Those are steps 8 and
9 of [Start here](getting-started.md).

**The changer's own pins are filled for you, from two sources.** The pins your old
toolhead used come from the sections the changer replaces, and the sheet lists
them under **Filled for you**. `--mainboard <your board>` fills the rest from
`machines/boards.json`; `--list-mainboards` prints every key, the pins it fills
and the file they came from, and a board with no verified pins fills nothing and
says so. An explicit `--pin` beats both, and with a board table and a converted config the two reach
*No placeholders left* with nothing typed but the two board IDs. Every open
placeholder prints what it is, why the copy cannot start, how to find it and
where to read next; the sheet repeats that under **What each blank is, and how to
find it**, and guessed facts under **Facts this run had to guess**.

### The values you already set are kept

`--from-config` also carries the values the copy shares with your config, so a
machine set up for 0.6 nozzles and 16 microsteps comes out saying 0.6 and 16:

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
  the step 2 guard above.

## The three ways in

**A working prebuilt printer.** Steps 1-4. Nothing is assumed except CoreXY or
Monolith with a fixed or flying gantry; board, drivers and motors stay.

**A new custom build.** Write a working `printer.cfg` first — mechanics from
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer),
the machine side (board, drivers, AB or AWD, endstops, probe, bed) from your own
config or generator — then run steps 1-4.

**A kit config you do not want to edit.** Load it unchanged where Klipper sees
it, run step 1, then steps 2-3. The original is never touched; every change is
listed in `CONVERSION_REPORT.txt`.

## When the intake stops, and why

A CAN toolhead board usually carries more than the hotend. On many CoreXY kits
the **X endstop** sits on that board (`endstop_pin: EBB:PB6`), because the board
is right there at the end of the gantry. The changer replaces that board, so the
conversion removes the endstop with it — and that config is refused rather than
produced:

```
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

- **Bed-slingers, CoreXZ and deltas** are out of scope by design; the inventory
  says so instead of generating a config that cannot dock.
- **Board pin names** are not guessed: `machines/boards.json` holds the boards
  this repository could verify, and any other board is accepted by name and asked
  pin by pin.
- **Nothing is measured for you.** Dock positions, dock height and nozzle offsets
  come off the machine with `SET_DOCK_ROW` and the calibration macros.
- **Board IDs are not discovered by the config.** `ls /dev/serial/by-id/` prints
  each USB path and `canbus_query.py can0` prints the Tool-Lite's CAN UUID, one
  board at a time: a machine with several boards powered at once can swap two IDs
  silently.
- **A machine that already has a toolchanger** stops at step 1; never convert twice.

# Start from the config you already have

The changer is not tied to a printer, a board or a kit. What it needs to know is
where the docks are and which way the gantry moves; everything else — motors,
drivers, endstops, probe, bed — it reads out of *your* `printer.cfg` and leaves
alone. This page is that intake step.

```
inspect  ->  convert  ->  configure  ->  copy and include
```

| Step | Command | What it does |
|---|---|---|
| 1 | `inspect_config.py` | reads your config, reports what the changer would add and replace, writes `machine.json` |
| 2 | `convert_config.py` | writes a copy with the stock toolhead commented out and the include added |
| 3 | `configure.py --from-config` | builds the changer for the machine step 1 found, and fills `machine.json`'s answer into the build sheet |
| 4 | copy + `[include toolchanger/*.cfg]` | see [files.md](files.md) |

## Step 1 — read the config

```bash
python "Printer Config Converter/inspect_config.py" ~/printer_data/config
```

It writes `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` and
`machine.json`, and changes nothing. It follows `[include]` lines inside the same
_config folder_, so a config split across files is read whole, and its "replaces"
list is the same list the converter acts on — including a hotend wired to the
mainboard rather than to a toolhead board. The inventory answers the questions
the changer would otherwise ask you:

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
inventory reads the carriages rather than the label and reports `corexy`.

MCU identifiers are reported as **set** or **placeholder**, never by value, so an
inventory can be pasted into an issue.

Under **What this config does not say, and how to supply it**, the inventory also
lists every fact it could not read — the dock style when there is no
`[quad_gantry_level]` or `[z_tilt]`, a missing `position_max`, an absent probe, a
board ID that is not set, pins that name a board defined in another file — and
what to do about each one.

## If the folder came from the generator

When `manifest.json` from [`CNCTrix/yudx-config-gen`](https://github.com/CNCTrix/yudx-config-gen)
sits beside the config, step 1 adds one block to the inventory, so a generated
machine leads straight into this builder instead of needing a second document:

| Line it prints | What it tells you |
|---|---|
| `printer:` | the prebuilt record you chose, or `custom build` |
| `shape:`, `build area:`, `mainboard:` | what the bundle already designed |
| `changer:` | the eight-hotend row, or that the bundle is single-toolhead |
| `bundle covers:` / `package adds:` | the split: the generator never writes an extruder, probe, dock or tool macro |
| `remove:` | `nothing` when the include is already there, else the section list step 2 acts on |
| `dock mounting:` | where the docks go, read from the frame shape |
| **Still to get for the changer** | the rear heater board, the carriage board, the hotends with their fans and probe, the eight docks, the wiring |

The block is also in `machine.json` under `bundle`, so a later step can read the
same facts. A bundle with the include needs step 2 skipped: keep it as it is.

## Step 2 — convert, with a guard

```bash
python "Printer Config Converter/convert_config.py" ~/printer_data/config --out ~/yudx-copy
```

Add `--dry-run` to see every change without writing anything. The include is
added to whichever file holds `[printer]`, not to a file assumed to be called
`printer.cfg`; `--out` refuses to sit inside the source folder, so a second run
cannot convert its own output.

It removes the stock toolhead and everything that only existed for it - a
`[tmc... extruder]` block that sat on the mainboard (where no pin names the
removed board) and a `[resonance_tester]` whose accelerometer went with the
toolhead included - then re-reads its own output before writing: a live section
the changer also defines, or a live pin on a board it removed, stops the run
with the file and section named. Your `[printer]`, steppers, their drivers,
endstops, bed and leveling are copied unchanged.

The conversion is **refused** when removing the stock toolhead board would also
remove a stepper, a carriage or its TMC block. That happens on an AWD machine
whose second X and Y motors were put on the toolhead board because the mainboard
had no free driver slots; commenting out those sections would leave a printer
that loads and drives half its axes. Move those motors to the mainboard and run
it again, or pass `--allow-motion-removal` once you have checked the copy
yourself.

## Step 3 — build the changer for that machine

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --build b --hydra <hydra-uuid> --toolhead <carriage-board-uuid>
```

`--from-config` fills the kinematics and dock style from the inventory and writes
a **Detected from your config** block into `BUILD_SHEET.txt`, so the sheet says
where the machine description came from. When the donor's extruder, fans and
probe were wired to the **mainboard**, the sheet lists the pins they used as
ready `--pin NAME=value` lines — those pins are free once the stock toolhead
goes, and they are the values a direct build (no toolhead board) needs. They are
offered, not applied: check nothing else uses them first. It also accepts a bundle `manifest.json`
from `CNCTrix/yudx-config-gen` or its `corexy-klipper-config-gen` ancestor, so a generated machine feeds the same
intake without emitting `printer.cfg` first: its `selection.wiring` decides the
build (a direct bundle is build A, not a carriage board), and its build area
becomes the travel unless a flag states one. A manifest whose `schema_version`
is not the one this copy reads is named in the sheet, so a moved field is not
mistaken for a machine fact. Explicit flags still win. An inventory that stopped
(motion risk, a changer already installed, an include file missing) or an
out-of-scope machine (a Cartesian, a CoreXZ or a delta) is refused here too.
CoreXY with two XY motors (AB) or four (AWD) is the whole scope.

A pin recovered from the donor keeps its `^`, `~` or `!` marker only when the
file writes the same one. When the two differ, the part itself changed: an
inductive probe with `~!` is not this changer's switch with `^`. The pin is then
left open with a warning that names the bare pin to pass, so the sheet still
asks for it instead of the copy carrying a wrong one.

What it still does not decide, because only your machine can: dock row, dock
height, nozzle offsets, wiper points, park coordinates. Those are step 8 and 9 of
[For testers](testers.md).

### The pins are filled in for you

The changer's own pins are not a lookup you have to do. Two sources fill them
before anything is asked of you:

- **The pins your old toolhead used.** `--from-config` applies every pin the
  intake found on the sections the changer replaces, because those sections are
  exactly what comes off. The sheet lists them under **Filled for you**, with
  the section that used to hold them.
- **The mainboard pin table.** `--mainboard <your board>` fills the rest from
  `machines/boards.json`. `--list-mainboards` prints every key, the pins it
  fills and the file its pins were taken from. A board this repo has no
  verified pins for fills nothing and says so, rather than guessing.

An explicit `--pin` always wins over both. With a board table and a converted
config the two together reach *No placeholders left* with nothing typed by hand
but the two CAN UUIDs.

### The values you already set are kept

Pins are not the only thing your config already answers. `--from-config` also
carries the values the copy shares with it, so a machine set up for 0.6 nozzles
and 16 microsteps comes out of the conversion saying 0.6 and 16:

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
each one with why it was dropped, so the conversion never loses a value silently.

### Any mainboard, AB or AWD

Neither decides whether a machine can take the changer.

- **Mainboard.** `--mainboard` takes any name. One without a table in
  `machines/boards.json` is not an error: the run fills nothing from the board,
  says so in the build sheet under **Facts this run had to guess**, and carries
  on. The seven pins are the same seven on every board — the table only saves
  you looking them up. Pass `--pin` for what the donor config did not free, or
  add your board to the table: copy an entry (`label`, `role`, `fans`, `source`,
  `pins`) and take the pins from that board's pinout diagram, naming the
  document in `source`. `--list-mainboards` prints the shape.
- **AB or AWD.** The package never defines `[stepper_x]`, `[stepper_y]`, the
  second pair, `[carriage]`, `[printer] kinematics` or the endstops — those stay
  in your config, untouched, so two XY motors and four are the same job. The
  inventory reports which you have and the build sheet writes it down. The one
  AWD-specific rule is the guard in step 2: if the second X and Y motors were
  put on the toolhead board, removing that board would disable half the axes, so
  the conversion refuses instead of producing it.

### Every blank is explained, in the sheet and on screen

`configure.py` never leaves a blank without saying what it is. Each one prints,
and is written into `BUILD_SHEET.txt` under **What each blank is, and how to find
it**:

- **what** the pin or ID actually is,
- **why** the copy cannot start without it,
- **how to find it** - the board header or pad, the page with the board's pin
  table, or the command that prints the ID,
- **where to read more**, by page.

The same is true of the facts the machine description could not supply. When the
dock style, the travel or the dock height had to be guessed, the sheet lists the
guess under **Facts this run had to guess, and how to settle each**, with the
symptom to look for on the printer (does the gantry climb, or the bed) and the
flag or macro that settles it.

The build is chosen from the donor too. If the config wired the extruder, fans
and probe straight to the mainboard, the copy is build A and the sheet says so;
if sections sit on a carriage board, it stays build B and the sheet says which
board and what to pass (`--build a`) if that board is coming off.

## The three ways in

**A working prebuilt printer.** Steps 1–4 above. Nothing about the printer is
assumed except that it is CoreXY or Monolith with a fixed or flying gantry; its
board, drivers and motors stay exactly as they were.

**A new custom build.** Get a working `printer.cfg` first: the mechanical build
comes from [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer),
and the machine side — board, drivers, AB or AWD, endstops, probe, bed — from
[CNCTrix/yudx-config-gen](https://github.com/CNCTrix/yudx-config-gen)
if you want it generated rather than copied from a kit. Answer its changer
question and it writes the include line too, so that copy goes straight to the
pins; leave the changer off and run steps 1–4 on the result. The inventory is
the same either way, which is the point.

**A kit or vendor config you do not want to edit.** Load it unchanged where
Klipper can see it (for example `~/printer_data/config/printer.cfg`), run step 1
to see what it found, then steps 2–3. The converter never touches the original;
the copy is what you install, and every change it made is listed in
`CONVERSION_REPORT.txt`.

## When the intake stops, and why

A CAN toolhead board usually carries more than the hotend. On many CoreXY kits
the **X endstop** sits on that board (for example `endstop_pin: EBB:PB6`) because
the board is right there at the end of the gantry. The changer replaces that board, so
the conversion removes the endstop with it — and that config is refused rather
than produced:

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
  are invisible to the analysis, so copy them into the folder and run it again.
  A `PRINT_START` living in an unseen file would otherwise survive conversion
  and collide with this package's own. This stops the run: a config half read
  cannot be reported as ready.
- **`X travel not stated`** — `position_max` is missing or commented out, which
  is how vendor templates ship. The dock row cannot be checked against the
  machine until it is known; the fit line is simply absent from the sheet. Pass
  `--travel-x` and `--travel-y`, or let `--from-config` read the travel the
  inventory found.

## Fewer than eight tools

The changer holds up to eight. A smaller machine simply uses fewer — there is
nothing to disable.

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --tools 3 --build b --hydra <hydra-uuid> --toolhead <carriage-board-uuid>
```

Only `tool_0..tool_2.cfg` are copied. The machine gets no `[extruder3..7]`, no
Hydra heater outputs wired to nothing, and no `T3..T7` macros, and every macro
works from `variable_tool_count`, so `T0..T2` behave exactly as they do on an
eight-tool build.

The row still has to fit the machine: eight docks at 40 mm pitch reach 280 mm
past the first dock's offset. When the inventory has your `position_max`, the
build sheet states whether the row fits and the run warns when it does not —
fewer tools or a shorter pitch is the fix, and the sheet never quietly lets the
row run off the axis.

## What "universal" does not mean

- **Bed-slingers, CoreXZ and deltas** are out of scope by design, and the
  inventory says so instead of generating a config that cannot dock.
- **Board pin names** are not guessed. The inventory reports what your config
  uses; `configure.py` fills only the changer's own placeholders, and the
  analysis of which pins those are is the same for every machine: probe, part
  fan, hotend fan and the four extruder pins per tool. `machines/boards.json`
  carries tables for the boards this repository could verify; any other board
  is accepted by name and asked about pin by pin, so the repo never invents a
  pin it cannot point at in that board's own documentation.
- **Nothing is measured for you.** Dock positions, dock height and nozzle
  offsets come off the machine with `SET_DOCK_ROW` and the calibration macros;
  there is no automatic probing of where a dock actually is.
- **CAN IDs are not discovered by the config.** `canbus_query.py` prints them; a
  machine with several boards powered at once can swap two UUIDs silently, which
  is why the sheet says one board at a time.
- **A machine that already has a toolchanger** stops at step 1. Do not convert
  it twice.

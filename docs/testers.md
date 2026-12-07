# For testers

This package has not been run on a physical printer yet. It is going out to a
pre-release test group, and this page is what joining involves, in plain
language and in the order you actually do it.

This page is kept current. The build it installs is `v0.1.0-test`, pinned for the
whole test window, so the instructions may gain clarifications while the
download itself stays the same.

That order is the order of the machine, not the order of the files: build it,
wire it, flash the boards, then put the settings on, then test. Installing the
settings first does not work - they name boards and pins that only exist once
the wiring and firmware are done.

## What a conversion does to the printer

The YUDX changer is a new toolhead, not an add-on. The printer's stock toolhead
comes off - the extruder, the hotend and, on a machine that has one, its toolhead
board and the wiring that fed it - and the YUDX extruder goes into that same spot
on the same carriage. Its heater and thermistor are wired to the Hydra; its
stepper, fans and probe go either to the mainboard directly or to a board on
the carriage - the optional Mellow Fly Lite in this kit, any CAN or USB board
in the same place on another machine.

The printer's own configuration loses the stock toolhead with it: the `[mcu ...]`
section for the toolhead board whatever it is called (`extra_mcu` on the SV08,
`EBBCan` or `SB2209` on a Voron kit), the `[extruder]` block, its `[fan]` and its
TMC section, the old `[probe]`, and every other section that uses pins from the
board you just removed. Those blocks are commented out, never deleted, so any of
them can be brought back - but leaving them live means Klipper will not start,
because they name hardware that is no longer on the machine.

The mainboard, bed, steppers, endstops and leveling stay as they are. This is
what the converter does automatically and what
[converting an existing printer](../conversion/README.md) walks through by hand;
[Printer Config Converter](../Printer%20Config%20Converter/README.md) explains
the tool. Which of the four builds you are making - direct wiring, a CAN board
on the carriage or a USB one, and the Hydra's bus - is one choice on
[Pick your build](start.md), and it ends in a single command.

## The eight milestones

The shape of the whole job, so you can see how far you are. These are the
checkpoints; the numbered steps further down are the work that reaches them.

1. **The machine is built**.
2. **The Hydra is wired, fused and grounded**.
3. **The boards are flashed and their IDs written down**.
4. **The settings are on the printer and no blank is left**.
5. **The dock row is set from your own measurements**.
6. **The values that differ between machines are checked**.
7. **The first tool change passes, cold**.
8. **All eight heaters run and the current is measured**.

Then you report what happened.

Steps 2 and 3 are the ones people skip, and then Klipper will not start. Neither
can be done from the printer's web page.

## What you are signing up for

- **About two hours** for the install, the first tool change and the heating
  check, if the machine is already wired and flashed. Wiring and firmware add
  most of a day - careful work, not difficult work.
- **A browser on the same network as the printer,** and the printed machine.
- **A clamp meter** rated for at least 10 A. One measurement needs it, and it is
  the most useful number in the whole exercise.
- **A machine you can afford to have offline.** Nothing here has printed
  anything. Do not try it the night before a deadline.

Expect it to have mistakes. Finding them is the job, and a report that says
"it broke here" is a success, not a failure.

## The two moments that need a terminal

1. **Finding each board's ID.** The Hydra (and the toolhead board, if you have
   one) is identified by a long hex number that Klipper can only read with a
   command on the printer's own computer. There is no button for it in the web
   page.
2. **Flashing the boards.** Building the firmware is `make menuconfig` and
   `make`, then flashing each board. This is a terminal job, and step 3 below
   walks it.

Everything after step 3 is clicking. If you have never opened a terminal, ask
whoever gave you this package to do steps 2 and 3 with you - it is about twenty
minutes - and you can carry on alone afterwards. If your printer already runs
Klipper and the boards are flashed for the connection you are using, you may not
need a reflash at all; do not reflash a board that already matches.

## What this package does not cover

- **Building the machine.** The printed parts, bill of materials, CAD, CNC
  parts and the step-by-step assembly guide are in the upstream YUDX
  repository: [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer).
  Build and install the changer from there first; this package starts where that
  finishes.
- **Fitting the Hydra.** The board's mounting, connectors and revision
  differences are documented by its maker, [Pulsar3D's Hydra hardware
  reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md).
- **A slicer profile.** Use your own, plus the two changes in
  [Print flow](printing.md) when you get to the first print.

## Step by step

These twelve steps are the work; the eight milestones above are the checkpoints
they add up to.

### 1. Start from an assembled machine

If the changer is still in pieces,
build it first: the [upstream YUDX
repository](https://github.com/dumplinglab/YUDX-tool-changer) has the STLs to
print, the bill of materials, the CAD and the assembly instruction PDF. A kit is
also sold ready to assemble -
[YUDX Tool Changer Extruder Kit on
AliExpress](https://www.aliexpress.com/item/3256813129964405.html) comes in
basic, expansion and all-inclusive versions - but check what is in the box
against the published bill of materials, because kit contents change between
sellers and revisions. Come back when the tool changer moves freely by hand, all
eight docks are fitted where the assembly guide puts them (in one of the three
mountings in [Hardware](hardware.md#where-the-docks-can-go) - the
`variable_dock_mount` line in the settings says which), and the printer homes
and moves under its existing configuration. A Klipper conversion cannot fix a
mechanical problem, and it will hide one.

### 2. Wire it, with the power off

[Wiring and power](../wiring/README.md) has
the three schemes: the stock direct wiring with no toolhead board, a CAN board
on the carriage (the Fly Lite with a UTOC in this kit), and USB-and-power with
no CAN bus at all. Whichever you
pick, before any power goes on:

- every 24 V branch is fused, and the Hydra's own 5 A heater fuse is fitted and
  not bypassed;
- there is one ground reference, not two - a ground loop causes faults that look
  like firmware bugs;
- if you are using CAN, with everything off the meter reads about 60 Ω across
  CAN_H and CAN_L. That is two 120 Ω terminators, which is correct. ~120 Ω
  means one is missing, ~40 Ω means there is a third.

Do not skip the last one if you are on CAN. It is thirty seconds and it rules
out the most common "Unable to connect" cause.

### 3. Flash the boards, then write down their IDs

This is the long terminal
step. Choose the connection first - CAN, USB, mixed, or the stock direct wiring
- in [MCU options](../mcu/README.md), because it is fixed when the firmware is
built, not in the settings file. A stock machine needs two builds (mainboard and
Hydra); a fitted toolhead board adds a third.

Then, with one board plugged in at a time, read its ID:

```bash
# CAN
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0

# USB
ls /dev/serial/by-id/
```

Write down which ID belongs to which board - the two are otherwise
indistinguishable. Copy the **full** USB path; never `/dev/ttyUSB0`, which moves
between reboots.

### 4. Download the settings

On a computer, not the phone app, get
[the test zip](https://github.com/CNCTrix/yudx-klipper/releases/download/v0.1.0-test/yudx-klipper-0.1.0-test.zip).
This is the file attached to the release, and it is frozen for the test window:
the settings inside will not change while the group is testing, and any
clarification of these instructions goes to this page, not to the download.
Right-click and choose **Extract All** on Windows, or double-click it on a Mac.
Open the folder `yudx-klipper-0.1.0-test`; inside it is `toolchanger`, and that
folder is the settings.

### 5. Put the folder on the printer

Open your printer's web page - the same
address you use to start prints, something like `192.168.1.50`. That is Mainsail
or Fluidd. If your printer only has a touchscreen and no web page, this package
cannot be installed that way yet - say so in the issue rather than fighting it.

In Mainsail click **Machine**, then **Configuration**; in Fluidd it is the
file/folder icon in the left bar. Right-click in the list (or use **Create
folder**) and make a folder called exactly `toolchanger` - lowercase, no spaces.
Open it and drag the extracted files straight into the browser window. Wait
until they have all finished uploading.

### 6. Tell Klipper to use them

Click your own `printer.cfg` (not the one in
the new folder), click **Edit**, go to the very bottom, and add one line:

```ini
[include toolchanger/*.cfg]
```

Click **Save & Restart**. If it refuses to start, that is expected - the
settings still have blanks in them. Nothing is broken yet.

### 7. Fill the blanks

In each file in `toolchanger`, press Ctrl+F (Cmd+F on a
Mac) and search for two underscores: `__`. A blank is a whole token shaped
`__NAME__` - a name with two underscores on each side - and every one of those
has to be replaced with a real value. There are two kinds: board and pin names,
which are documented in the [wiring guide](../wiring/README.md), and the board
IDs you wrote down in step 3.

Three things look like blanks and are not, so leave them alone:

- the `__PLACEHOLDER__` in the header comment at the top of
  `00_config.cfg` - it is the warning, not a blank;
- the `__DOCK_SENSOR_T0_PIN__` … `__DOCK_SENSOR_T7_PIN__` lines inside the
  commented-out optional dock-sensor blocks in `tool_0.cfg` … `tool_7.cfg` -
  they are notes for a later feature, and a comment cannot stop Klipper;
- `T{ t }__SPOOL_ID` in `02_setup.cfg`, which is the name of a saved variable,
  not a blank.

If you used `configure.py` with `--pin`, it fills these for you and tells you
when none are left. Either way, when every real blank is filled, click
**Restart Klipper** (the circular arrow, top right) and it should come up ready.

### 8. Find where the docks are

No file can know this - it depends where the
docks ended up on your printer. You need one hotend fitted to the carriage for
it, and the printer homed first (**Home** on the Dashboard, or `G28` in the
console box at the bottom of the screen).

Fit the first tool (T0) into the carriage by hand. Then use the **Move** panel
in Mainsail/Fluidd - the arrow buttons and the 1 / 10 / 100 mm step buttons
beside them - to move the carriage in X and Y, and up and down in Z, until the
tool is sitting in the first dock exactly the way it sits when you place it
there by hand. Use 10 mm to get close, then 1 mm. Nothing is printing, so the
printer moves only when you press something.

Which height you need depends on where the docks are bolted. The
`variable_dock_mount` line in `toolchanger/00_config.cfg` says so, and there
are three choices:
`'flying_gantry'` (the docks ride on the moving gantry and travel up and down
with it), `'fixed_gantry'` (the gantry does not move, the bed moves in Z, and
the docks are bolted to the frame) and `'frame_front_top'` (docks on the front
of the frame near the top, the shipped default). With `'flying_gantry'` there
is no dock height to read or save; with either of the other two it is required.

Above those buttons the printer shows its position - X, Y and Z. Write all three
down: that is the middle of the first dock, and the height the docks sit at.
Then type this in the console box, with your own numbers, and press Enter:

```
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

- `X` and `Y` are the middle of the first dock.
- `Z` is the dock height you just read. All eight docks are on the same rail,
  so they share one height - that is why there is one Z, not eight. With
  `'flying_gantry'` leave it out: the docks move with the head, so there is no
  height to save.
- `PITCH` is the distance from the middle of dock 1 to the middle of dock 2,
  measured along the rail. Measure it with a ruler, or dock the carriage in
  dock 2 by hand and subtract the two X values. **The 40 in the example is only
  a starting value, not a fact about your machine: if your docks are 45 mm
  apart, type 45.** A row that is not evenly spaced is set one dock at a time
  instead, with `SET_DOCK TOOL=n X=… Y=…` for each; add `Z=…` to the first one
  and the height is saved for all of them.

It answers with eight lines, one per tool, then a `Dock row saved:` line
repeating the row it stored. For a frame-mounted row it refuses to save without
a Z, because a row with no height would try to change tools at printing height.
Until the row is saved, changing tools is refused with a message about the
dock not being calibrated - that is the safety catch working, not a fault.

If one dock is slightly off - the tool does not latch, or it enters at an
angle - do not change the whole row for it. Take the tool off the carriage and
type:

```
TOOL_ALIGN_START TOOL=1
```

The carriage travels to that dock's approach point and, on a frame-mounted row,
drops to dock height; with `'flying_gantry'` it stays at whatever Z it is at.
Nudge it into the dock with the **Move** panel until it is perfect, then type:

```
TOOL_ALIGN_DONE TOOL=1
```

That saves the position it is standing at, height included - on a gantry-mounted
row only X and Y are saved, because there is no dock height. Repeat for each
dock that needs it.

### 9. Check the values that vary

[Per-printer verification](verify.md) lists
the things that are different on your machine from anyone else's: pins, stop
positions, temperatures. It is a checklist, not a read, and it comes before the
first tool change - a value that is right for someone else's machine can stop
yours.

### 10. First tool change, cold

Work through [First tool change](first-change.md)
one dock at a time, with your hand near the stop button. It says what to type,
what the machine should do, and what each error message means. Do not print
anything until it passes end to end.

### 11. The heating measurement

[Hardware validation runbook](validation.md)
is the full sequence; if you only do one thing from it, do the heating part:
start all eight hotends and hold the clamp meter around the wire that feeds
them, and write down the highest number it shows. The settings assume it stays
under about 5 amps. Your reading either backs that up or proves it wrong.

### 12. Report back

Report with the [hardware validation
form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml).
It opens a report already shaped for the answers, so every tester's comes back
the same way: your printer and boards, what your heaters are rated at, the
Klipper version (`cd ~/klipper` then `git describe --tags --always`), the build,
which steps you did, and what happened versus what the page said should happen.
If something fails, copy the text out of the console box and paste it - a photo
of a screen cannot be searched or compared.

Everyone in the group is on the same build, `v0.1.0-test`, and it does not
change while the group is testing, so your report and the next tester's describe
the same files. If this page ever disagrees with the build you downloaded, say so
in the report instead of downloading again.

Stopping halfway is fine: "it got to the fourth tool and then did this" is a
good report.

## Things that look like bugs and are not

- **Tool changes refused, "dock is not calibrated".** You have not run
  `SET_DOCK_ROW` yet. See step 8.
- **Tool changes refused, "dock height is not set".** The row was saved without
  a Z on a frame-mounted setup. Re-run `SET_DOCK_ROW` with the dock height in
  it; the change is refused rather than made at printing height. This message
  never appears with `variable_dock_mount: 'flying_gantry'`.
- **The dock row is off the bed.** The shipped row is a placeholder (Y = 0, and
  no height), so the standoff point can be outside the axis limits. Saving your
  real row fixes it; the bounds check says which coordinate and which limit.
- **Klipper refuses to start right after step 6.** There are still `__`
  placeholders in the files: step 7 is not finished, nothing is broken. The
  error names the file and the line.
- **`_TCH_POWER_STATUS` says heaters are queued, not ramping.** Only two heat
  at once by design, to stay inside the shared 5 A budget; the rest start as
  those two reach target.

## Credits

This package stands on other people's work. The full list, with licences, is in
[References and acknowledgements](references.md); these are the ones you will meet
while installing it.

- **YUDX tool changer and upstream macros** -
  [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer),
  GPL-3.0. The machine, the STLs and the assembly guide are theirs.
- **Klipper** - [Klipper3d/klipper](https://github.com/Klipper3d/klipper) and the
  [documentation](https://www.klipper3d.org/).
- **Pulsar3D Hydra** -
  [Pulsar3D-Official/Hydra](https://github.com/Pulsar3D-Official/Hydra), the
  eight-hotend controller.
- **Mellow Fly Lite** - [Mellow-3D on GitHub](https://github.com/Mellow-3D), the
  optional CAN toolhead board.
- **Katapult** - [Arksine/katapult](https://github.com/Arksine/katapult), the
  bootloader used when flashing.
- **Moonraker** - [moonraker.readthedocs.io](https://moonraker.readthedocs.io/),
  **Mainsail** - [mainsail-crew/mainsail](https://github.com/mainsail-crew/mainsail),
  **Fluidd** - [fluidd-core/fluidd](https://github.com/fluidd-core/fluidd).
- **Spoolman** - [Donkie/Spoolman](https://github.com/Donkie/Spoolman), for the
  spool macros.
- **OrcaSlicer** - [OrcaSlicer/OrcaSlicer](https://github.com/OrcaSlicer/OrcaSlicer),
  for the tool-order post-processing.
- **KAMP** -
  [kyleisah/Klipper-Adaptive-Meshing-Purging](https://github.com/kyleisah/Klipper-Adaptive-Meshing-Purging),
  linked rather than copied.

This package is **GPL-3.0**, because `01_core.cfg` derives from dumplinglab's
macros. See [LICENSE](../LICENSE).

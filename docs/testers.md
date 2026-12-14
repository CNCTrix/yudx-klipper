# For testers

This is the instruction manual for installing the YUDX changer and checking it
on your own printer. It is written to be followed in order, one step at a time.

The build it installs is `v0.1.4-test`. That download is fixed for the test
window, so the files stay the same; if these instructions gain a clarification,
it appears on this page, not in the download. This build adds the choice of
running four Mellow Fly Micro 4 heater boards on USB instead of a CAN chain, and
it corrects the hub note: any USB 2.0 hub will do. `v0.1.3-test`, `v0.1.2-test`,
`v0.1.1-test` and `v0.1.0-test` stay in place for anyone who already started on
them; they differ only in what changed since.

If a name in a step is new to you, the [glossary](glossary.md) says what the real
item is and what it does.

## What you need

- The changer built and fitted, moving freely by hand.
- A web browser on the same network as the printer (Mainsail or Fluidd).
- About two hours for steps 4 to 12. Wiring and firmware, steps 2 and 3, add
  most of a day the first time.
- A clamp meter rated for at least 10 A, for step 11.
- Your printer already working under Klipper. The changer is added to a printer
  that prints; it does not replace the machine's own configuration.

## The twelve steps

1. **Start from an assembled machine.** Build the changer first, then come back.
2. **Wire it, with the power off.** Fuses, one ground, and the CAN check.
3. **Flash the boards, then write down their IDs.** The one long terminal step.
4. **Download the settings.** The zip attached to the release.
5. **Put the folder on the printer.** Upload `toolchanger` through the web page.
6. **Tell Klipper to use them.** One include line in your own `printer.cfg`.
7. **Fill the blanks.** Pins and board IDs, or let `configure.py` fill them.
8. **Find where the docks are.** Measure the row, then save it.
9. **Check the values that vary.** A short checklist before anything moves.
10. **First tool change, cold.** One dock at a time, hand near the stop button.
11. **The heating measurement.** One number from a clamp meter.
12. **Report back.** The form asks for what you already wrote down.

Each step below says what to do and what you should see. If a step does not
match, stop there and report it: a report that ends at step 6 is useful, and it
is better than guessing.

## What a conversion does to the printer

The YUDX changer replaces the printer's toolhead: the stock extruder, hotend
and probe, and on a machine that has one, the board on the carriage and the
wiring that fed it. The YUDX extruder goes in the same place. Its heater and
thermistor come from the Hydra; its stepper, fans and probe are wired to the
mainboard, or to a board on the carriage.

The printer's configuration loses the stock toolhead with it: the `[mcu ...]`
section for the carriage board whatever it is called (`extra_mcu`, `EBBCan`,
`SB2209`), the `[extruder]` block, its `[fan]`, its driver block and the old
`[probe]`, plus anything else that used a pin from the board you removed. The
converter comments these out rather than deleting them, so nothing is lost, but
they have to be off: they name parts that are no longer there.

Everything else stays: the mainboard, steppers, endstops, bed, leveling and
your own macros. [Converting an existing printer](../conversion/README.md)
walks that through by hand, and [Printer Config
Converter](../Printer%20Config%20Converter/README.md) explains the tool that
does it for you. Which of the four builds you are making - direct wiring, a CAN
board on the carriage or a USB one, and the Hydra's bus - is one choice on
[Pick your build](start.md), and it ends in one command.

## Two steps need a terminal

Step 3 is the terminal step: building and flashing the firmware is
`make menuconfig`, `make` and a flash command per board, and reading a board's
ID is a command on the printer's own computer. There is no button for either in
the web page.

If you have never opened a terminal, ask whoever gave you this package to sit
with you for steps 2 and 3. That is about twenty minutes, and the rest is
clicking. If your boards are already flashed for the connection you are using,
you may not need to flash them again: leave a board alone if it already matches.

## The layouts you can build

Two choices are yours, and the pages above are written for one of each. Check
yours before step 2, because both change the wiring page you follow.

**1. What heats the eight hotends.** Four answers. Any of them works, because
the macros look for `[extruderN]` and `[dock_fan_tN]`, not for a board.

| Rear board | What it is | Read |
|---|---|---|
| **Your own heater control** | any board or boards that give eight heater outputs and eight thermistor inputs; you write the `[mcu]` blocks and the pins | [MCU options](../mcu/README.md) |
| **One Pulsar3D Hydra** (the shipped example) | eight heaters, eight thermistors, eight dock fans and the controller fan on one board; 5 V dock fans; one LED per dock; one board to flash, on CAN or USB | [Wiring](../wiring/README.md), this page as written |
| **Four Mellow Fly Micro 4 boards** | two hotends per board, 24 V dock fans, two LEDs chained per board, no controller fan; four boards to flash, one 5 A heater fuse each | [4 × Mellow Fly Micro 4](../board-sets/mellow-micro4-x4/README.md) |

**2. What sits on the carriage.**

| Carriage board | What it is | Read |
|---|---|---|
| **Mellow Fly Tool-Lite CAN** (shown as the shipped example) | the board this package's seven pins were written for. The screw-terminal version is the **Fly Tool-Lite KF CAN**: one board | [Wiring](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |
| **Nothing - direct wiring** | the seven signals run to your printer mainboard | [MCU options](../mcu/direct.cfg.example) |

Steps 4 to 12 and every macro are the same in every combination of heater
boards and carriage wiring. Four things do differ, so check them on your build:

- **Pass the layout to `configure.py`** for the Micro 4 set:
  `--heater-board micro4`. It writes that set's `[mcu]` blocks, drops the Hydra
  board and its fan, and moves each tool's heater, thermistor and dock fan to
  its own board. `own` writes nothing and stops at `mcu/`.
- **Dock fans are 24 V fans** on the four-board set. The note in the shipped
  tool files about a 5 V fan and a fan-voltage selector does not apply there.
- **The probe stays on `^toolhead:gpio22`**, and the switch is wired normally
  closed.
- **One `[save_variables]`, one `[probe]`, one `[fan]`** — the package's, not
  the old ones. The four-board set replaces the whole `[mcu Hydra]` block and
  the dock LED blocks as well.

Neither the four-board set nor the Tool-Lite has been loaded on hardware or
flashed. Both load in virtual Klipper; the board set page has the commands.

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

The twelve steps, in order. Each one ends with something you can check before
moving to the next.

### 1. Start from an assembled machine

If the changer is still in pieces,
build it first: the [upstream YUDX
repository](https://github.com/dumplinglab/YUDX-tool-changer) has the STLs to
print, the bill of materials, the CAD and the assembly instruction PDF. The same
changer is sold ready to assemble as one all-inclusive kit -
[YUDX tool changer kit on
AliExpress](https://a.aliexpress.com/_mOCdVkR). The listing opens on **Basic
kit**, so choose **All-inclusive kit** in its Color list, then check what is in
the box against the published bill of materials before you start, because kit
contents change between sellers and revisions. Come back when the tool changer moves freely by hand, all
eight docks are fitted where the assembly guide puts them (in one of the three
mountings in [Hardware](hardware.md#where-the-docks-can-go) - the
`variable_dock_mount` line in the settings says which), and the printer homes
and moves under its existing configuration. A Klipper conversion cannot fix a
mechanical problem, and it will hide one.

Check the electronics while they are still in their boxes: [What arrives](parts.md)
says what each way holds, what to look at on each board, and what no box
contains. A fault found now belongs to the seller; the same fault after a flash
is yours.

### 2. Wire it, with the power off

[Wiring and power](../wiring/README.md) has
the three schemes: the stock direct wiring with no toolhead board, a CAN board
on the carriage (the Tool-Lite with a UTOC-1 in this kit), and USB-and-power with
no CAN bus at all. Whichever you
pick, before any power goes on:

- every 24 V branch is fused, and the Hydra's own 5 A heater fuse is fitted and
  not bypassed;
- there is one ground reference, not two - a ground loop causes faults that look
  like firmware bugs;
- if you are using CAN, with everything off the meter reads about 60 Ω across
  CAN_H and CAN_L. That is two 120 Ω terminators, which is correct. ~120 Ω
  means one is missing, ~40 Ω means there is a third.

The CAN check takes thirty seconds and rules out the most common connection
problem, so it is worth doing every time.

### 3. Flash the boards, then write down their IDs

Set the host up once before this step: [Host setup](host-setup.md) installs
Katapult and brings `can0` up at 1 000 000 bit/s. Every scan command below needs
it, and so does every flash command on the board pages.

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
indistinguishable. Copy the full USB path rather than `/dev/ttyUSB0`, which changes between
reboots.

If a board stops answering later - in this step or a month from now -
[Recovery](recovery.md) gives the check order and the replacement steps.

### 4. Download the settings

On a computer, not the phone app, get
[the test zip](https://github.com/CNCTrix/yudx-klipper/releases/download/v0.1.4-test/yudx-klipper-0.1.4-test.zip).
This is the file attached to the release, and it is frozen for the test window:
the settings inside will not change while the group is testing, and any
clarification of these instructions goes to this page, not to the download.
Right-click and choose **Extract All** on Windows, or double-click it on a Mac.
Open the folder `yudx-klipper-0.1.4-test`; inside it is `toolchanger`, and that
folder is the settings.

### 5. Put the folder on the printer

Open your printer's web page - the same
address you use to start prints, something like `192.168.1.50`. That is Mainsail
or Fluidd. If your printer only has a touchscreen and no web page, this package
cannot be installed that way yet - say so in the issue rather than fighting it.

In Mainsail click **Machine**, then **Configuration**; in Fluidd it is the
file/folder icon in the left bar. Right-click in the list (or use **Create
folder**) and make a folder called `toolchanger` - lowercase, no spaces. Open it
and drag the extracted files straight into the browser window. Wait until they
have all finished uploading.

The folder name is yours to choose. If you keep the settings in `yudx` instead,
every other page says `yudx` where it says `toolchanger`, and the include line in
the next step is `[include yudx/*.cfg]`. `configure.py --folder yudx` writes that
line for you on its build sheet. One name, used everywhere, is the only rule.

### 6. Tell Klipper to use them

Click your own `printer.cfg` (not the one in
the new folder), click **Edit**, go to the very bottom, and add one line:

```ini
[include toolchanger/*.cfg]
```

Click **Save & Restart**. Klipper will not start yet, and that is expected: the settings still have
blanks. Nothing is broken.

### 7. Fill the blanks

In each file in `toolchanger`, press Ctrl+F (Cmd+F on a
Mac) and search for two underscores: `__`. A blank is a whole token shaped
`__NAME__` - a name with two underscores on each side - and every one of those
has to be replaced with a real value. There are two kinds: board and pin names,
which are documented in the [wiring guide](../wiring/README.md), and the board
IDs you wrote down in step 3.

Two things look like blanks and are not, so leave them alone:

- the `__PLACEHOLDER__` in the header comment at the top of
  `00_config.cfg` - it is the warning, not a blank;
- the `__DOCK_SENSOR_T0_PIN__` … `__DOCK_SENSOR_T7_PIN__` lines in
  `optional/hall_sensors.cfg.example` - that file is an example for a later
  feature, and Klipper never reads it;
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
repeating the row it stored. A frame-mounted row is not saved without a Z: a row
with no height would try to change tools at printing height.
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
one dock at a time, with your hand near the stop button. It says what to type, what the
machine should do, and what each error message means. Print something small
once it passes end to end.

### 11. The heating measurement

[Hardware validation runbook](validation.md)
is the full sequence; if you only do one thing from it, do the heating part:
start all eight hotends and hold the clamp meter around the wire that feeds
them, and write down the highest number it shows. The settings assume it stays
under about 5 amps. Your reading either backs that up or proves it wrong.

That figure is the one-Hydra build, where eight heaters share one fuse. On the
four-board set the fuse is per board, and the copy states its own limit in
`_TCH_POWER_STATUS`; [validation](validation.md) reads both the same way.

### 12. Report back

Report with the [hardware validation
form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml).
It opens a report already shaped for the answers, so every tester's comes back
the same way: your printer and boards, what your heaters are rated at, the
Klipper version (`cd ~/klipper` then `git describe --tags --always`), the build,
which steps you did, and what happened versus what the page said should happen.
If something fails, copy the text out of the console box and paste it - a photo
of a screen cannot be searched or compared.

Everyone in the group is on the same build, `v0.1.4-test`, and it does not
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
- **Mellow Fly Tool-Lite** - [Mellow-3D on GitHub](https://github.com/Mellow-3D), the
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

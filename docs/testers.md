# For testers

This is the manual for installing the YUDX changer on your own printer and
checking it. Follow it in order. If a name is new to you, the
[glossary](glossary.md) says what the real item is.

The build it installs is `v0.1.5-test`. That zip is fixed for the test window, so
clarifications appear on this page, not in the download. `v0.1.4-test` back to
`v0.1.0-test` stay where they are.

### What the download really contains

`v0.1.5-test` is the older layout. Its `00_config.cfg` ships `[mcu Hydra]` with
`canbus_uuid: __HYDRA_CAN_UUID__`, so **the Hydra is a CAN board in that zip**.
It has these settings:

| In the `v0.1.5-test` zip | What it means |
|---|---|
| `[mcu Hydra]` `canbus_uuid:` | the Hydra is a CAN node and needs an adapter, 120 Ω and a UUID |
| `[mcu toolhead]` `canbus_uuid:` | the Fly Tool-Lite, also on CAN |
| four Micro 4 boards | one CAN chain by default; `--heater-bus usb` writes four `serial:` paths instead |
| `--interface can\|usb\|mixed\|direct` | which `[mcu]` blocks are written |
| `--hydra-bus can\|usb`, `--heater-bus can\|usb` | the bus each board uses |
| `--build a`, `b`, `c`, `d` | the four wiring combinations |

### What the USB-only layout is, and where it lives

The USB-only layout is on `main`: `[mcu Hydra]` is one
`/dev/serial/by-id/` path, the four Micro 4 boards are four paths through one
USB 2.0 hub, your own boards are paths too, and the Fly Tool-Lite CAN is the only
CAN device. Its flags are `--build a|b` and `--toolhead-board none|tool-lite`;
`--interface`, `--hydra-bus` and `--heater-bus` no longer exist there.

**No test build carries it yet.** It reaches testers in the next build cut from
`main`, not in `v0.1.5-test`. So a report against `v0.1.5-test` describes the CAN
Hydra layout, and the steps below say where the two builds differ.

## What you need

- The changer built and fitted, moving freely by hand.
- A web browser on the same network as the printer (Mainsail or Fluidd).
- About two hours for steps 4 to 12. Steps 2 and 3 add most of a day the first
  time.
- A clamp meter rated for at least 10 A, for step 11.
- Your printer already working under Klipper: the changer is added to a printer
  that prints, and does not replace the machine's own configuration.

## The twelve steps

Assemble, wire, flash and read the IDs, download, install, include, fill the
blanks, set the docks, check the values, first tool change, measure, report. Each
step below says what to do and what you should see. If one does not match, stop
there and report it: a report that ends at step 6 is useful.

The report form asks for a **milestone** rather than a step, because two
milestones cover several steps. This is the mapping; the steps below are the
detail inside each one.

| Milestone | What it means | Steps |
|---|---|---|
| 0 | still building or wiring the machine | 1-2 |
| 1 | machine built and assembled | 1 |
| 2 | wired, fused and grounded | 2 |
| 3 | boards flashed, IDs written down | 3 |
| 4 | settings installed, no blanks left | 4-7 |
| 5 | dock row saved from measurements | 8 |
| 6 | per-printer values checked | 9 |
| 7 | first cold tool change passed | 10 |
| 8 | all eight heaters run and measured | 11 |

## What a conversion does to the printer

The YUDX changer replaces the stock toolhead: its extruder, hotend and probe, and
the board on the carriage with its wiring on a machine that has one. The YUDX
extruder goes in the same place, heated by the Hydra or your heater boards; its
stepper, fans and probe go to the mainboard or to a carriage board.

The config loses what used that board: its `[mcu ...]` whatever the name
(`extra_mcu`, `EBBCan`, `SB2209`), the `[extruder]`, its `[fan]`, its driver and
the old `[probe]`. The converter comments them out rather than deleting them.
Everything else stays: mainboard, steppers, endstops, bed, leveling, your macros.
[Converting an existing printer](../conversion/README.md) walks it through by
hand; [the converter](../Printer%20Config%20Converter/README.md) does it for you.

## The layouts you can build

Two choices decide which page steps 2, 3 and 7 follow: what heats the hotends,
and what sits on the carriage. Find your row, then do the steps in order.

The commands below are the `main` layout, which is the one the next test build
will carry.

| Heater board | Nothing on the carriage | Fly Tool-Lite CAN |
|---|---|---|
| **your own outputs** | `--heater-board own --toolhead-board none` | `--heater-board own --toolhead-board tool-lite` |
| **one Pulsar3D Hydra** (shipped) | `--build a` | `--build b` |
| **four Micro 4 boards** | `--heater-board micro4 --toolhead-board none` | `--heater-board micro4 --toolhead-board tool-lite` |

In the `v0.1.5-test` zip the same commands run, but the Hydra's block stays
`canbus_uuid:`: add `--hydra-bus usb`, or pass `--build c` or `d`, to give the
Hydra a `serial:` line, and add `--heater-bus usb` to write the four Micro 4
boards as `serial:` blocks.

Where each one is written down: [the Hydra](../board-sets/pulsar3d-hydra/README.md),
[the four Micro 4 boards](../board-sets/mellow-micro4-x4/README.md), [your own
boards](../mcu/README.md), and [the carriage
board](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none). The machine
questions — motion, size, docks — are in [Pick your build](start.md).

The macros look for `[extruderN]` and `[dock_fan_tN]`, not for a board, so the
steps do not change. Pass your layout to `configure.py`, so it writes the right
`[mcu]` blocks: `--heater-board micro4` writes the four rear boards and moves
each tool's heater, thermistor and dock fan; `--heater-board own` writes nothing
and stops at `mcu/`.

On `main`, every heater board is a USB device. Only the carriage board uses CAN,
and only when you fit the Fly Tool-Lite: it reaches the host through a USB-to-CAN
adapter (BTT U2C or Mellow FLY-UTOC-1) or through the mainboard's own CAN port. In
the `v0.1.5-test` zip the Hydra is on CAN as well, so that build needs an adapter
unless you move the Hydra to USB with its own flag.

On the four-board set:

- **USB only.** Four `/dev/serial/by-id/` paths, named `HOTEND_1_2` to
  `HOTEND_7_8`, through one USB 2.0 hub. Each board runs from its 24 V input, so
  the port carries data only, and cables of about 1 m are far inside the 5 m
  limit.
- **Dock fans are 24 V fans**, so the 5 V fan note does not apply.
- **The probe stays on `^toolhead:gpio22`**, wired normally closed.
- **One `[save_variables]`, one `[probe]`, one `[fan]`** — the package's, not the
  old ones.

Neither the four-board set nor the Tool-Lite has been loaded on hardware or
flashed. Both load in virtual Klipper; [the board
set](../board-sets/mellow-micro4-x4/README.md) has the commands.

## What this package does not cover

- **Building the machine:** printed parts, bill of materials, CAD and the
  assembly guide are upstream,
  [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer).
  Build it there first; this package starts where that finishes.
- **Fitting the boards:** mounting, connectors and revisions belong to the
  makers, [Pulsar3D's Hydra
  reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
  and the [Micro 4 board set](../board-sets/mellow-micro4-x4/README.md).
- **A slicer profile:** use your own plus the two changes in
  [Print flow](printing.md).

## Step by step

### 1. Start from an assembled machine

If the changer is still in pieces, build it first: the [upstream YUDX
repository](https://github.com/dumplinglab/YUDX-tool-changer) has the STLs, bill
of materials, CAD and assembly PDF. The same changer sells ready to assemble as
one all-inclusive kit ([AliExpress](https://a.aliexpress.com/_mOCdVkR)): the
listing opens on **Basic kit**, so pick **All-inclusive kit** in its Color list,
then check the box against the published bill of materials, because contents
change between sellers and revisions. [Where this package fits](upstream.md) shows
which files come from the repository and which come from this one.

Come back when the changer moves freely by hand, all eight docks are fitted where
the assembly guide puts them (one of the three mountings in
[Hardware](hardware.md#where-the-docks-can-go) — `variable_dock_mount` says
which), and the printer homes and moves under its existing configuration. A
Klipper conversion cannot fix a mechanical problem, and it will hide one.

Check the electronics while still boxed: [What arrives](parts.md) says what each
way holds and what no box contains. A fault found now belongs to the seller;
after a flash it is yours.

### 2. Wire it, with the power off

[Wiring and power](../wiring/README.md) has the two schemes: direct wiring with
nothing on the carriage, and the Fly Tool-Lite CAN with a U2C or UTOC-1 adapter.
Before any power goes on:

- every 24 V branch is fused, and every heater board's fuse is fitted and not
  bypassed;
- there is one ground reference, not two — a ground loop causes faults that look
  like firmware bugs;
- every heater board has its USB cable, and the hub is near the boards with one
  cable each to the host; the port carries data only, because each board runs
  from its own 24 V branch;
- **with a Fly Tool-Lite,** the meter reads about 60 Ω across CAN_H and CAN_L of
  that one link with everything off: two 120 Ω terminators. ~120 Ω means one is
  missing, ~40 Ω means a third. Thirty seconds, and it rules out the most common
  connection problem. No other link in this package uses CAN.
- **four Micro 4 boards:** one 24 V branch and one 5 A fuse per board, 24 V dock
  fans, and one USB cable each. [The board
  set](../board-sets/mellow-micro4-x4/README.md#before-you-power-it-on) has the
  order.

### 3. Flash the boards, then write down their IDs

Set the host up first: [Host setup](host-setup.md) fetches `flashtool.py` and
brings `can0` up at 1 000 000 bit/s. Every scan and flash command needs it. Your
boards arrive with Katapult already on them, so nothing on that page builds it.

This is the long terminal step. On `main`, every heater board takes **USB**
firmware; the Fly Tool-Lite takes **CAN** firmware. [MCU options](../mcu/README.md)
shows the two `[mcu]` arrangements, because the firmware build fixes the
interface, not the settings file. One build per board.

On the `v0.1.5-test` zip, the Hydra is the exception: that build's Hydra takes
**CAN** firmware, so flash it for CAN and give `--hydra` a UUID. The two builds
differ here and nowhere else in this step. There is no button for any of this: if
you have never opened a terminal, ask whoever gave you this package to sit with
you for steps 2 and 3 — about twenty minutes, and the rest is clicking. A board
already flashed for your connection needs no new flash.

Then, with one board plugged in at a time, read its ID:

```bash
# USB: the Hydra, every Micro 4, and your own heater boards
ls /dev/serial/by-id/

# CAN: the Fly Tool-Lite only
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Write down which ID belongs to which board — the two are otherwise
indistinguishable. Copy the full USB path rather than `/dev/ttyUSB0`, which
changes between reboots.

- **One Hydra:** plug it in, read its path, write it down. Unplug it before the
  next board.
- **Four Micro 4 boards:** leave all four on the hub and run
  `ls /dev/serial/by-id/`. You get four `usb-Klipper_rp2040_...-if00` paths;
  unplug one board and check that exactly one line goes away. Write each path
  next to its board: `HOTEND_1_2`, `HOTEND_3_4`, `HOTEND_5_6`, `HOTEND_7_8`.
- **The Fly Tool-Lite:** bring the CAN link up first, then scan with only that
  board powered. It answers as `Katapult`/`CanBoot` with one UUID. Write it next
  to `toolhead`, and flash it over the same link.

A board that stops answering later is covered by [Recovery](recovery.md).

### 4. Download the settings

On a computer, not the phone app, get
[the test zip](https://github.com/CNCTrix/yudx-klipper/releases/download/v0.1.5-test/yudx-klipper-0.1.5-test.zip).
It is the file attached to the release and frozen for the test window.
Right-click and choose **Extract All** on Windows, or double-click it on a Mac.
Open the folder `yudx-klipper-0.1.5-test`; inside it is `toolchanger`, and that
folder is the settings.

### 5. Put the folder on the printer

Open your printer's web page — the address you use to start prints, something
like `192.168.1.50`. That is Mainsail or Fluidd. If your printer only has a
touchscreen and no web page, this package cannot be installed that way yet; say
so in the issue rather than fighting it.

In Mainsail click **Machine**, then **Configuration**; in Fluidd it is the
file/folder icon in the left bar. Right-click in the list (or use **Create
folder**) and make a folder called `toolchanger` — lowercase, no spaces. Open it
and drag the extracted files into the browser window. Wait until they have all
finished uploading.

The name is yours: `yudx` works too, if every page then says `yudx` and the
include line is `[include yudx/*.cfg]`; `configure.py --folder yudx` writes that
line on the build sheet. One name everywhere is the only rule.

### 6. Tell Klipper to use them

Click your own `printer.cfg` (not the one in the new folder), click **Edit**, go
to the very bottom, and add one line:

```ini
[include toolchanger/*.cfg]
```

Click **Save & Restart**. Klipper will not start yet, and that is expected: the
settings still have blanks. Nothing is broken.

### 7. Fill the blanks

In each file in `toolchanger`, press Ctrl+F (Cmd+F on a Mac) and search for two
underscores: `__`. A blank is a whole token shaped `__NAME__`, and every one has
to be replaced: board and pin names (documented in the [wiring
guide](../wiring/README.md)) and the board IDs from step 3.

Three things look like blanks and are not:

- the `__PLACEHOLDER__` in the header comment of `00_config.cfg` — the warning,
  not a blank;
- the `__DOCK_SENSOR_*` lines in `optional/hall_sensors.cfg.example`, an example
  Klipper never reads;
- `T{ t }__SPOOL_ID` in `02_setup.cfg`, the name of a saved variable.

`configure.py --pin` fills them for you and tells you when none are left. For the
four-board set, `--heater-board micro4` writes the four `[mcu]` blocks and names
their blanks: `--pin HOTEND_1_2_USB_ID=/dev/serial/by-id/...`, and the same for
the other three boards. The Tool-Lite's blank is its CAN UUID. When every real blank is filled, click **Restart Klipper** (circular
arrow, top right) and it should come up ready.

### 8. Find where the docks are

No file can know this — it depends where the docks ended up. You need one hotend
fitted to the carriage, and the printer homed first (**Home**, or `G28` in the
console box).

Fit T0 into the carriage by hand. Use the **Move** panel in Mainsail/Fluidd —
arrow buttons and the 1 / 10 / 100 mm steps — to move X, Y and Z until the tool
sits in the first dock exactly as it does when you place it there by hand. Start
at 10 mm, then 1 mm. Nothing is printing, so the printer moves only when you
press something.

`variable_dock_mount` in `toolchanger/00_config.cfg` says which height you need:
`'flying_gantry'` (docks ride the moving gantry, so there is no height to save),
`'fixed_gantry'` (gantry fixed, bed moves in Z, docks on the frame) or
`'frame_front_top'` (docks on the front of the frame, the shipped default). The
last two need the height.

Above those buttons the printer shows X, Y and Z. Write all three down: the middle
of the first dock and the height the docks sit at. Then type this in the console
box, with your own numbers, and press Enter:

```
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

- `X` and `Y` are the middle of the first dock.
- `Z` is the height you just read. All eight docks share one rail and one height;
  with `'flying_gantry'` leave it out.
- `PITCH` is the distance from the middle of dock 1 to the middle of dock 2 along
  the rail. Measure it with a ruler, or dock in dock 2 by hand and subtract the
  two X values. **The 40 is only a starting value: if your docks are 45 mm apart,
  type 45.** A row with uneven spacing is set one dock at a time instead, with
  `SET_DOCK TOOL=n X=… Y=…`; add `Z=…` to the first one and the height is saved
  for all of them.

It answers with eight lines, one per tool, then a `Dock row saved:` line. A
frame-mounted row is not saved without a Z, because a row with no height would
change tools at printing height. Until the row is saved, changing tools is
refused with a message about the dock not being calibrated — the safety catch
working, not a fault.

One dock slightly off — the tool does not latch, or enters at an angle — needs
its own position. Take the tool off the carriage and type:

```
TOOL_ALIGN_START TOOL=1
```

The carriage travels to that dock's approach point and, on a frame-mounted row,
drops to dock height. Nudge it in with the **Move** panel until it is perfect,
then type:

```
TOOL_ALIGN_DONE TOOL=1
```

That saves the position it stands at, height included — on a gantry-mounted row
only X and Y. Repeat for each dock that needs it.

### 9. Check the values that vary

[Per-printer verification](verify.md) lists what is different on your machine:
pins, stop positions, temperatures. It is a checklist, not a read, and it comes
before the first tool change — a value that is right for someone else's machine
can stop yours.

### 10. First tool change, cold

Work through [First tool change](first-change.md) one dock at a time, with your
hand near the stop button. It says what to type, what should happen, and what each
error means. Print something small once it passes end to end.

### 11. The heating measurement

[Hardware validation runbook](validation.md) is the full sequence. If you do only
one thing from it, do the heating part: start all eight hotends, hold the clamp
meter around the wire feeding them, and write down the highest number. The
settings assume it stays under about 5 amps; your reading backs that up or proves
it wrong.

That is the one-Hydra build, where eight heaters share one fuse. On the four-board
set each board has its own 5 A fuse for two heaters, so no fuse sees more than
about 96 W. Every heater board is on USB in both cases, so a clip round the live
feed measures the heaters, not a CAN cable.

### 12. Report back

Report with the [hardware validation
form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml):
it asks for your printer and boards, heater ratings, Klipper version (`cd
~/klipper`, then `git describe --tags --always`), the build, which steps you did,
and what happened against what the page said. On a failure, copy the console text
and paste it — a photo cannot be searched or compared.

Everyone is on `v0.1.5-test`, which does not change while the group tests, so your
report and the next tester's describe the same files. If this page disagrees with
your download, say so in the report instead of downloading again. Stopping
halfway is fine: "it got to the fourth tool and then did this" is a good report.

## Things that look like bugs and are not

- **"Dock is not calibrated".** You have not run `SET_DOCK_ROW` yet: step 8.
- **"Dock height is not set".** A frame-mounted row was saved without a Z. Re-run
  `SET_DOCK_ROW` with the height; the move is refused rather than made at
  printing height. Never appears with `variable_dock_mount: 'flying_gantry'`.
- **The dock row is off the bed.** The shipped row is a placeholder (Y = 0, no
  height), so the standoff can lie outside the axis limits. Saving your real row
  fixes it; the bounds check names the coordinate and the limit.
- **Klipper refuses to start right after step 6.** `__` placeholders remain: step
  7 is unfinished, nothing is broken. The error names the file and the line.
- **`_TCH_POWER_STATUS` says heaters are queued.** Only two heat at once by
  design, to stay inside the shared 5 A budget; the rest start as those reach
  target.

## Credits

The full list, with licences, is in [References and
acknowledgements](references.md). This package is **GPL-3.0**, because
`01_core.cfg` derives from [dumplinglab's YUDX
macros](https://github.com/dumplinglab/YUDX-tool-changer). See [LICENSE](../LICENSE).

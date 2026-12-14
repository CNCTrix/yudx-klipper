# Print flow, slicer and Spoolman

## `START_PRINT`: idle staging and just-in-time preheat

`START_PRINT` works out which tools the print uses:

1. Per-tool slicer temperatures — `EXTRUDER_TEMP`, `EXTRUDER1_TEMP` … and
   `T0_TEMP`, `T1_TEMP` … A tool counts as used when its value is > 0, and every
   used tool heats to *its own* temperature.
2. If none are supplied, `TOOLS=`, `FILAMENTS=` or `COLORS=` is used instead,
   and those tools wait at `variable_idle_temp` (`STANDBY_TEMP` applies only with
   `STANDBY_ALL=1`).
3. `TOOLS_ORDER=0,2,1,…` gives the real sequence, so the next tool is preheated
   before its `T` command arrives.

| Hotend state | Target |
|---|---|
| Not used in this print | Off |
| Used, waiting between passes | Its own `standby_temp`, else `variable_idle_temp` (170 °C) |
| Next in `TOOLS_ORDER` | Its slicer temperature |
| Currently mounted | Its slicer temperature |

Every used tool is queued to its standby temperature through the power
scheduler, and the initial tool goes straight to its slicer temperature. The
standby value is the tool's own `standby_temp` (set with `SET_STANDBY_TEMP`)
when above 0, otherwise `variable_idle_temp`; `SET_STANDBY_TEMP TOOL=n TEMP=…`
sets and persists it, `TEMP=0` clears it. A lower standby oozes less (PLA at
150 °C), a higher one shortens the next reheat. Any value is safe: the latch
E-moves are not temperature-gated (`min_extrude_temp` is 0), so a parked tool
can sit well below 170 °C.

After **every** change, `_TCH_PREHEAT_NEXT` moves the next tool in
`TOOLS_ORDER` to its slicer temperature at the **front** of the queue, so it is
ready when its `T` command arrives. The tool that was just docked drops back to
`variable_idle_temp` unless it is the next one. `_TCH_POST_DOCK_COOL` drops a
just-docked tool back to its standby temperature - its own `standby_temp` when
that is above 0, otherwise `variable_idle_temp` - and leaves it at the print
temperature when `TOOLS_ORDER` shows it is next. Nothing is switched fully off
mid-print.

The scheduler (`_TCH_HEAT_TICK`) caps live draw at `variable_max_watts` (100 W)
and at `variable_max_ramping` (two) ramps. A ramp is charged only for the extra
over holding; when holding leaves no room, one ramp may still start under
`variable_hard_watts` (115 W, below the fuse limit). The initial tool is heated
through the same scheduler (`SCHEDULE_HEAT … PRIORITY=1`), so a cold start
cannot switch on three heaters at once. Check the real figures with
`_TCH_POWER_STATUS`.

`STANDBY_ALL=1` holds every used tool at its slicer temperature from the start
(or at `STANDBY_TEMP`, default 180, when no per-tool value is given). That can
exceed the heater budget (the Hydra's 120 W, or your board set's limit): check
`_TCH_POWER_STATUS` before using it.

Machine start G-code (the post-processor appends `TOOLS_ORDER` and the per-tool
temperatures):

```text
START_PRINT BED_TEMP={bed_temperature_initial_layer_single} INITIAL_TOOL={initial_extruder} EXTRUDER_TEMP={first_layer_temperature[initial_extruder]}
```

`END_PRINT` parks the mounted tool **first** — the latch needs the tool mounted,
not hot — then cancels the queue and turns the heaters and fans off.

## OrcaSlicer: automatic `TOOLS_ORDER`

OrcaSlicer has no placeholder for "the tool used N layers from now", and
`next_extruder` is only available at the swap itself, too late to heat.
`optional/orca_tools_order.py` reads the exported G-code instead:

1. It scans the `T` commands to recover the real tool sequence (repeats kept).
2. It reads the `M104`/`M109` lines around each change for that tool's slicer
   temperature.
3. It rewrites only the `START_PRINT` line, adding `TOOLS_ORDER=…` and
   `T<n>_TEMP=…`.

Setup:

1. **Print settings → Others → Post-processing scripts** (Advanced mode), one
   entry with both quoted paths:

   ```text
   "C:\Path\To\python.exe" "C:\Path\To\yudx-klipper\optional\orca_tools_order.py"
   ```

2. Put the `START_PRINT` line above in **Printer settings → Machine start
   G-code**. Do not add `TOOLS_ORDER` by hand; the script does it.
3. Export. For non-Bambu printers the script runs on export, so check the
   `START_PRINT` line near the top of the exported `.gcode` — it should end with
   `TOOLS_ORDER=0,2,1,… T0_TEMP=…`.

Without the script, pass `TOOLS_ORDER` by hand. If it is missing,
`_TCH_PREHEAT_NEXT` falls back to the first used tool that is not mounted, which
can preheat the wrong tool on prints with more than two.

### Preheat lead time

`TOOLS_ORDER` alone starts the next tool heating at the *previous* change, one
pass before it is needed — 30–55 s from 170 °C to 250 °C at 48 W, more than a
short pass. So the script also inserts `PREHEAT_TOOL TOOL=n TEMP=…` ahead of
each change, placed by estimated print seconds: `G0`/`G1` are timed from length
and feedrate, dwells added, and motion time multiplied by `--time-scale`
(default 1.6) for acceleration. Nothing is inserted before `START_PRINT`.

```text
"…\python.exe" "…\orca_tools_order.py" --lead 60
```

`--lead 0` disables the inserted lines. 45–60 s covers 170 → 250 °C at 48 W; a
larger lead preheats earlier but keeps the tool hot on its dock for longer.

## The first print with eight tools

A cold change tests the mechanism; a print tests the scheduler, the preheat
lead, the offsets and the dock after the last layer. Start with **two tools**,
not eight: slice a model about 20 mm across and 3 mm tall, and paint one band to
T1. Two tools show the swap without hiding which one failed.

1. **Check the exported line.** `START_PRINT` near the top of the `.gcode` ends
   with `TOOLS_ORDER=0,1` and both temperatures; if not, the post-processor did
   not run. **Watch the first layer:** a step or a scrape when T1 takes over is a
   nozzle-offset fault, so re-measure with `SAVE_TOOL_OFFSET`.
2. **Watch the swap.** The tool docks, the next arrives hot, the head returns. A
   cold arrival means the preheat did not fire: check the `PREHEAT_TOOL` lines in
   the export, and raise `--lead` if the pass is short.
3. **Watch the purge and the end.** Each tool primes on its `SET_WIPE_POS` strip
   (a tool with no wiper skips the pickup wipe with a console line), and
   `END_PRINT` docks the tool before it turns the heaters off. A tool left on
   the carriage means the end sequence did not finish.

A failed change mid-print: `PAUSE`, put the tool back by hand, `CLEAR_PAUSE`.
[Recovery](recovery.md) covers a board that dropped off the bus, which looks the
same until you read the log. Then paint more of the model, up to all eight, and
run `TOOLCHANGE_DEMO SAMPLES=20` again before the long print.

## Spoolman: material and colour per hotend

Every `Tn` macro has `variable_spool_id` and `variable_color`. With Spoolman in
`moonraker.conf` (see `optional/spoolman_moonraker.conf.example`), Mainsail and
Fluidd offer a spool picker **per hotend** with that spool's material and colour.
Selecting `Tn` calls `SET_ACTIVE_SPOOL ID=<spool_id>`, so usage is charged to the
right spool, and the choice is saved as `Tn__SPOOL_ID` and restored on startup.
Commands: `SET_TOOL_SPOOL TOOL=n ID=<id>`, `CLEAR_TOOL_SPOOL TOOL=n`,
`SET_ACTIVE_SPOOL ID=<id>`, `CLEAR_ACTIVE_SPOOL`. Without Spoolman, leave
`spool_id` as `None` and set `variable_color` by hand.

Mainsail or Fluidd in a browser already gives you the console and a spool
picker, so a screen is a convenience. All three screens below read the same
Spoolman data through Moonraker, so the record is the same whichever one you
fit.

## The display: one of three screens

Fit KlipperScreen, GuppyScreen or HelixScreen on the Raspberry Pi that runs
Klipper and Moonraker. All three show temperatures and the console, and list the
Spoolman spools through Moonraker. GuppyScreen needs 64-bit Raspberry Pi OS.
They differ in what they do for each dock.

| | KlipperScreen | GuppyScreen | HelixScreen |
|---|---|---|---|
| Tool selector | one per extruder (`T0` to `T7`) | none: controls `T0` only | one per dock, with the colour of its spool |
| Spool for each dock | no per-dock picker | no per-dock picker | link a spool to each dock, then it is shown |
| Active spool on `Tn` | set by `SET_TOOL_SPOOL` | set by `SET_TOOL_SPOOL` | set by `SET_TOOL_SPOOL` |

Spoolman stores the material, the colour and the weight left on each spool, so a
colour chip on each tool shows what is in each dock and how much is left. To load
by colour, open the spool list, pick the spool you loaded, and link it to that
dock.

KlipperScreen and GuppyScreen have no per-dock picker, and their Spoolman panel
sets one spool for the whole printer. Give each dock its spool from the console
with `SET_TOOL_SPOOL TOOL=n ID=<id>`. The next `Tn` then charges that spool, and
the screen shows it as the active one.

GuppyScreen's extruder panel is fixed to `[extruder]` (T0), so it cannot select
or heat the other seven tools. The other heaters show only if you list them
under `monitored_sensors`. KlipperScreen lists all eight extruders, with a
`T0` to `T7` button in the Extrude panel.

### HelixScreen

HelixScreen lists one tool per dock on this machine with no extra setting. It
counts the extruder heaters Klipper reports, and this package reports eight:
`[extruder]` and `[extruder1]` to `[extruder7]`, each with a heater and a
thermistor. Their names become `T0` to `T7`.

You get a tool selector for the eight docks, and the colour and material of the
spool linked to each one. Link the spools in HelixScreen so the screen shows
them, and set the active spool with `SET_TOOL_SPOOL` so each `Tn` charges the
right one.

HelixScreen does not switch the active spool on this machine. Each `Tn` template
contains the text `SET_ACTIVE_SPOOL`, and HelixScreen reads that text and leaves
the active spool to the macros. It does this even when `variable_spool_id` is
`None` and the call never runs. So the macros own the active spool: set each dock
with `SET_TOOL_SPOOL`, or with the per-hotend picker in Mainsail or Fluidd.

Do not install `klipper-toolchanger` to make the panel appear. It registers its
own `[tool]` objects and `SELECT_TOOL`, and takes the `T<n>` names away from the
macros here. The panel appears without it.

Spoolman is the one store all three screens read; Moonraker has no second one.

Links: [Spoolman](https://github.com/Donkie/Spoolman) ·
[HelixScreen](https://helixscreen.org/guide/filament-tracking/) ·
[GuppyScreen](https://github.com/ballaswag/guppyscreen) ·
[KlipperScreen](https://klipperscreen.readthedocs.io/)

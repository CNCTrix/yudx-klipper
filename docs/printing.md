# Print flow, slicer and Spoolman

## `START_PRINT`: idle staging and just-in-time preheat

`START_PRINT` works out which tools the print uses:

1. Per-tool slicer temperatures — `EXTRUDER_TEMP`, `EXTRUDER1_TEMP` … and
   `T0_TEMP`, `T1_TEMP` … A tool counts as used when its value is > 0. These are
   reused for priming and preheat, so every tool heats to *its own* slicer
   temperature.
2. If none are supplied, `TOOLS=`, `FILAMENTS=` or `COLORS=` is used instead
   (those tools then wait at `variable_idle_temp`; the `STANDBY_TEMP` argument
   is used only with `STANDBY_ALL=1`).
3. `TOOLS_ORDER=0,2,1,…` gives the real sequence, so the next tool can be
   preheated before its `T` command arrives.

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

The scheduler (`_TCH_HEAT_TICK`) estimates live draw from each heater's PWM and
caps it at `variable_max_watts` (100 W), with `variable_max_ramping` (two) as a
hard count limit. A ramp is charged only for the extra it adds over holding, and if
holding alone leaves no room, one ramp may still start under
`variable_hard_watts` (115 W, below the fuse limit) so a many-tool print never
stalls its preheat queue. The initial
tool is heated through the same scheduler (`SCHEDULE_HEAT … PRIORITY=1`), so a
cold start cannot switch on three heaters at full power at once. Confirm the
real figures with `_TCH_POWER_STATUS`.

`STANDBY_ALL=1` is an opt-in override that holds every used tool at its
slicer temperature from the start (or at `STANDBY_TEMP` default 180, when
the print supplies no per-tool temperature). That can exceed the heater budget
(the Hydra's 120 W, or the limit your board set states) — check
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

`TOOLS_ORDER` alone starts the next tool heating at the *previous* change, which
gives it only one pass to climb — 30–55 s from 170 °C to 250 °C at 48 W, more
than a short pass. The script therefore also inserts
`PREHEAT_TOOL TOOL=n TEMP=…` ahead of each change, placed by estimated print
seconds: each `G0`/`G1` is timed from its length and feedrate, dwells are added,
and motion time is multiplied by `--time-scale` (default 1.6) to allow for
acceleration. Nothing is inserted before `START_PRINT`.

```text
"…\python.exe" "…\orca_tools_order.py" --lead 60
```

`--lead 0` disables the inserted lines. 45–60 s covers 170 → 250 °C at 48 W; a
larger lead preheats earlier but keeps the tool hot on its dock for longer.

## The first print with eight tools

A cold tool change tests the mechanism. A print tests the whole chain: the
scheduler, the preheat lead, the offsets and the dock after the last layer.

Start with **two tools**, not eight. Slice a small model, about 20 mm across and
3 mm tall, and give one band of it to T1 with your slicer's tool painting. Two
tools prove the swap without hiding which tool caused a fault.

1. **Check the exported line.** The `START_PRINT` line near the top of the
   `.gcode` ends with `TOOLS_ORDER=0,1` and both temperatures. If it does not,
   the post-processor did not run — see the setup above.
2. **Watch the first layer.** T0 prints it. A visible step or a scrape when T1
   takes over is a **nozzle offset** fault: re-measure with
   `SAVE_TOOL_OFFSET` before you print again.
3. **Watch the swap itself.** At the change, the tool docks, the next one is
   already at its slicer temperature, and the head returns to the print. A tool
   that arrives cold means the preheat did not fire: check that the exported
   line also carries the `PREHEAT_TOOL` lines, and raise `--lead` if the pass is
   short.
4. **Watch the purge and prime.** Each tool primes on the strip set by
   `SET_WIPE_POS`; a tool with no saved wiper skips its pickup wipe with a
   console line, by design.
5. **Watch the end.** `END_PRINT` docks the mounted tool first, then turns the
   heaters off. A tool left on the carriage means the end sequence did not
   finish.

If a change fails mid-print, do not fight it with the console: `PAUSE`, then
`CLEAR_PAUSE` after you have put the tool back by hand.
[Recovery](recovery.md) covers a board that dropped off the bus, which looks the
same as a failed macro until you read the log.

Only after two tools print cleanly: paint more of the model, up to all eight, and
run `TOOLCHANGE_DEMO SAMPLES=20` again before the long print you care about.

## Spoolman: material and colour per hotend

Every `Tn` macro has `variable_spool_id` and `variable_color`. With Spoolman
enabled in `moonraker.conf` (see `optional/spoolman_moonraker.conf.example`),
Mainsail and Fluidd detect those variables and offer a spool picker **per
hotend**, showing that spool's material and colour on the tool's button.

- Selecting `Tn` calls `SET_ACTIVE_SPOOL ID=<spool_id>`, so usage is charged to
  the right spool.
- Assignments are saved as `Tn__SPOOL_ID` and restored on startup.
- From gcode, the console or a screen: `SET_TOOL_SPOOL TOOL=n ID=<id>`,
  `CLEAR_TOOL_SPOOL TOOL=n`, `SET_ACTIVE_SPOOL ID=<id>`, `CLEAR_ACTIVE_SPOOL`.

Without Spoolman, leave `spool_id` as `None` — the macros skip the call — and
set `variable_color` by hand if you want coloured tool buttons.

A browser-based Mainsail or Fluidd already gives you the console and the spool
picker, so a touch screen is a convenience, not a requirement. HelixScreen,
GuppyScreen and KlipperScreen all show Spoolman inventory; none of them can
assign a spool *per tool* for a macro-based changer, so use `SET_TOOL_SPOOL`
(HelixScreen's per-tool panel only appears for changers it recognises). Tracking
itself is unaffected: Moonraker and Spoolman keep the ledger, the screen is only
a window onto it.

Links: [Spoolman](https://github.com/Donkie/Spoolman) ·
[HelixScreen](https://helixscreen.org/guide/filament-tracking/) ·
[GuppyScreen](https://github.com/ballaswag/guppyscreen) ·
[KlipperScreen](https://klipperscreen.readthedocs.io/)

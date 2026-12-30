# First tool change

The first move of a tool turns a guessed coordinate into a crash. Do this once,
on a cold machine, before the first print. Every step says what to type and what
to expect; stop at the first error, because the message names the tool and the
reason and nothing here is fast enough to surprise you.

The speeds are the shipped defaults (`variable_docking_speed: 60`,
`variable_travel_speed: 120`, `variable_extruder_speed: 30` in `_TOOLHEAD_CFG`).
Lower them for the first run.

## Before the first move

- Klipper starts with no config errors: check `klippy.log` or the status in
  Mainsail/Fluidd after a restart.
- Every `__PLACEHOLDER__` is gone; [configure.py](../configure.py) exits 0 only
  then.
- The dock row is saved from a carriage you jogged into dock 1 by hand:
  `SET_DOCK_ROW X=… Y=… Z=… [PITCH=…]`, X/Y being the **centre of the T0 dock**,
  Z the **dock height**, PITCH the **measured** distance between neighbours.
  Gantry docks (`variable_dock_mount: 'flying_gantry'`) travel with the head, so
  `SET_DOCK_ROW X=… Y=… [PITCH=…]` is enough. Changes are refused until it has
  run, and (for frame mounts) refused without a height.
- The nozzle can reach the standoff; the macro compares the standoff and push
  points against the axis limits and names the tool, coordinate and limits.
- Nothing is on the bed or under the toolhead.

## The checklist

**1. Home.** `G28`

Make sure **no hotend is mounted** first (`TOOLCHANGER_STATUS` shows no tool,
`current=T-1`; run `PARK_TOOL` if one is mounted). Never home Z, run QGL / Z tilt
or run bed mesh with a tool loaded — the nozzle sits below the Omron button and
would hit the bed before the switch triggers. `START_PRINT` refuses to start
with a tool mounted, and `PROBE`, `PROBE_CALIBRATE` and `PROBE_ACCURACY` also
refuse while a tool is mounted.

Expect all axes homed. Z homes on the Omron D2F-01 bed switch, not a separate
probe. With a negative `[probe] z_offset`, Z displays that negative value at
the trigger; `position_min` in `[stepper_z]` must be at least as negative.

**2. Read the state.** `TOOLCHANGER_STATUS`

Expect a header with tool count, dock direction, clearance and push distance, then
one line per tool with its dock coordinate and nozzle offset. A dock from the row
is marked `(row)`. Wipers are not listed.

**3. Dry-run one dock.** `TEST_DOCK TOOL=1 DRY=1`

Expect two lines:

```
TEST_DOCK T1 start=(…) push=(…) dry=1
TEST_DOCK T1 done
```

It travels to the standoff and back with no gear moves. Watch that the path is
clear and the coordinates match the dock you expect.

**4. Exercise the latch, cold.** `TEST_DOCK TOOL=1`

Same two lines with `dry=0`, plus the gear open/close E-moves. This works cold by
design: `min_extrude_temp` is 0, and the latch is a mechanical one-way bearing,
not a temperature-gated extrusion.

**5. Mount the tool.** `T1`

Expect a pickup and a return to where you were. Raises Z first, then travels above
the print.

**6. Park it.** `PARK_TOOL`

Expect the tool to dock and the state to show no tool mounted.

**7. Walk every dock.** `TEST_ALL_TOOLS`

Picks up T0 through T7, parks, and reports each one. If one dock needs a nudge,
stop and fix that dock before going further.

**8. Save a wiper (optional).** `SET_WIPE_POS TOOL=1 X=… Y=… [DIR=Y-]`

Until a tool's wiper is saved, its pickup wipe is skipped with a console message
rather than run at an unset coordinate. `DIR` is the direction the nozzle drags
away from the row: `Y-` by default.

**9. Record the nozzle offset.** `SAVE_TOOL_OFFSET TOOL=1 X=… Y=… Z=…`

T0 is the reference; its offsets are normally zero. Every change re-applies the
mounted tool's offset, so check them again after updating the package.

**10. Check the heat budget.** `_TCH_POWER_STATUS`

With two tools at temperature, compare the estimate against what you expect.
The shipped Hydra copy defaults to `max_ramping: 2`, `max_watts: 100` and
`hard_watts: 115`. The generated Micro 4 copy sets `max_ramping: 4`,
`max_watts: 200` and `hard_watts: 220`, because each board has its own fuse and
two boards at a time are allowed.
`variable_max_watts` is the soft budget for concurrent ramps and
`variable_hard_watts` the ceiling one ramp may start under. `variable_ramp_band`
is the temperature margin below target that still counts as ramping.

**11. Stress it.** `TOOLCHANGE_DEMO SAMPLES=20`

Twenty random changes. Upstream validated 2000 on the mechanism; twenty catches a
dock you tuned badly.

## If a step stops

- **"dock is not calibrated"** - run `SET_DOCK_ROW`, or `SET_DOCK TOOL=n X=… Y=…`
  for a dock off the row.
- **"dock height is not set"** - a frame-mounted row has no Z. Re-run
  `SET_DOCK_ROW X=… Y=… Z=…`, or `TOOL_ALIGN_DONE TOOL=n` with the carriage at
  dock height. Never appears with `variable_dock_mount: 'flying_gantry'`.
- **"outside the axis limits"** - the standoff or push point is unreachable. Fix
  the dock X/Y or `variable_dock_clearance`.
- **An extrusion error on a gear move** - check `min_extrude_temp: 0` is in the
  extruder sections you actually load. Editing the repository is not editing the
  copy your printer includes.
- **The tool does not latch** - check `variable_dock_direction` and
  `variable_push_distance`, then use `TOOL_ALIGN_START TOOL=n` / `TOOL_ALIGN_DONE`
  to set that dock from the carriage position.

## After the first change

Re-run `TEST_ALL_TOOLS` after editing any dock, and note the values you saved.
Docks, wipers, standby temperatures and offsets persist in `variables.cfg`;
`SET_DOCK_ROW` clears per-tool dock overrides.

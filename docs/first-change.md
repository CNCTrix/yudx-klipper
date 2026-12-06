# First tool change

The first move of a tool is the moment a guessed coordinate turns into a crash.
Do this once, on a cold machine, before the first print. Every step says what to
type and what you should see. Stop at the first error: the message names the
tool and the reason, and nothing here is fast enough to surprise you.

The speeds used below are the shipped defaults
(`variable_docking_speed: 60`, `variable_travel_speed: 120`,
`variable_extruder_speed: 30` in `_TOOLHEAD_CFG`). Lower them for the first run
if you want more time to watch.

## Before the first move

- Klipper starts with no config errors. Check `klippy.log`, or the Klipper
  status in Mainsail/Fluidd, after a restart with the new `printer.cfg`.
- Every `__PLACEHOLDER__` is gone. If you used [configure.py](../configure.py),
  it exits 0 only when none remain.
- The dock row is saved, from a carriage you jogged into dock 1 by hand:
  `SET_DOCK_ROW X=… Y=… Z=… [PITCH=…]`, where X/Y is the **centre of the T0
  dock**, Z is the **dock height**, and PITCH is the **measured** distance
  between neighbouring docks. Docks that ride the gantry (`variable_dock_mount:
  'flying_gantry'`) need no Z, because they travel with the head; there,
  `SET_DOCK_ROW X=… Y=… [PITCH=…]` is enough. This marks all eight as calibrated.
  Tool changes are refused until it has been run, and (for frame mounts)
  refused without a height, so a fresh install cannot drive into a placeholder
  or enter a dock at printing height.
- The nozzle can reach the dock standoff. The dock macro compares the standoff
  and push points against the axis limits and names the tool, the coordinate
  and the limits if one is out of range.
- Nothing is on the bed and nothing is under the toolhead.

## The checklist

**1. Home.** `G28`

Expect all axes homed. Z homes on the Omron D2F-01 bed switch, not a separate
probe.

**2. Read the state.** `TOOLCHANGER_STATUS`

Expect a header line with the tool count, dock direction, clearance and push
distance, then one line per tool giving its dock coordinate and nozzle offset.
A dock that comes from the row is marked `(row)`. Wipers are not listed here.

**3. Dry-run one dock.** `TEST_DOCK TOOL=1 DRY=1`

Expect two lines:

```
TEST_DOCK T1 start=(…) push=(…) dry=1
TEST_DOCK T1 done
```

It travels to the standoff and back with no gear moves. Watch that the path is
clear and the coordinates match the dock you expect.

**4. Exercise the latch, cold.** `TEST_DOCK TOOL=1`

Same two lines with `dry=0`, plus the gear open/close E-moves. This works on a
cold tool by design: `min_extrude_temp` is 0, and the latch is a mechanical
one-way bearing, not a temperature-gated extrusion.

**5. Mount the tool.** `T1`

Expect a pickup and a return to the position you were at. Raises Z first, then
travels above the print.

**6. Park it.** `PARK_TOOL`

Expect the tool to dock and the state to show no tool mounted.

**7. Walk every dock.** `TEST_ALL_TOOLS`

Picks up T0 through T7, parks, and reports each one. If a single dock needs a
nudge, stop and fix that dock before going further.

**8. Save a wiper (optional).** `SET_WIPE_POS TOOL=1 X=… Y=… [DIR=Y-]`

Until a tool's wiper is saved, its pickup wipe is skipped with a console
message rather than run at an unset coordinate. `DIR` is the direction the
nozzle drags away from the dock row: `Y-` by default.

**9. Record the nozzle offset.** After calibration, `SAVE_TOOL_OFFSET TOOL=1 X=… Y=… Z=…`

T0 is the reference; its offsets are normally zero. Every change re-applies the
mounted tool's offset, so check them again after updating the package.

**10. Check the heat budget.** `_TCH_POWER_STATUS`

With two tools at temperature, compare the estimated total against what you
expect. `variable_max_watts` is the soft budget for concurrent ramps and
`variable_hard_watts` is the ceiling a single ramp may start under.

**11. Stress it.** `TOOLCHANGE_DEMO SAMPLES=20`

Twenty random changes. Upstream validated 2000 on the mechanism; twenty is
enough to catch a dock you tuned badly.

## If a step stops

- **"dock is not calibrated"** — run `SET_DOCK_ROW`, or `SET_DOCK TOOL=n X=… Y=…`
  for a dock that is not on the row.
- **"dock height is not set"** — a frame-mounted row has no Z. Re-run
  `SET_DOCK_ROW X=… Y=… Z=…` with the dock height, or `TOOL_ALIGN_DONE TOOL=n`
  while the carriage is at dock height. This message never appears with
  `variable_dock_mount: 'flying_gantry'`.
- **"outside the axis limits"** — the standoff or push point is unreachable.
  Fix the dock X/Y or `variable_dock_clearance`.
- **An extrusion error on a gear move** — check `min_extrude_temp: 0` is present
  in the extruder sections you are actually loading. Editing the repository is
  not the same as editing the copy your printer includes.
- **The tool does not latch** — check `variable_dock_direction` and
  `variable_push_distance`, then use `TOOL_ALIGN_START TOOL=n` /
  `TOOL_ALIGN_DONE` to set that dock from the carriage position.

## After the first change

Re-run `TEST_ALL_TOOLS` after editing any dock, and keep a note of the values
you saved. Docks, wipers, standby temperatures and offsets persist in
`variables.cfg`; `SET_DOCK_ROW` clears per-tool dock overrides.

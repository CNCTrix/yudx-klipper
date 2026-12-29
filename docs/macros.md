# Macro reference

## Useful setup macros (in `02_setup.cfg`)

| Command | Purpose |
|---|---|
| `_TCH_HELP` | Print the command list |
| `TOOLCHANGER_STATUS` | Show dock positions, offsets and current tool |
| `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…] [PITCH_Y=…] [TOOLS=…]` | Set/save the dock row from T0's centre, the dock height and the measured spacing. `Z`, `PITCH` and `PITCH_Y` each fall back to the value already saved, so a frame-mounted row needs the height the first time only; `TOOLS=0,2` limits which docks are reset to the row. |
| `SET_DOCK TOOL=n X=… Y=… [Z=…]` | Set/save one tool's dock, overriding the row; `Z` also saves the shared dock height |
| `SAVE_TOOL_OFFSET TOOL=n [X=0] [Y=0] [Z=0]` | Save nozzle offsets after calibration; an axis you leave out is saved as 0 |
| `TEST_DOCK TOOL=n [DRY=0]` | Exercise a single dock move; `DRY=1` is the dry run |
| `TEST_TOOL TOOL=n [COUNT=1] [PAUSE_MS=500]` | Load and unload one tool repeatedly, then finish with no tool mounted |
| `OPEN_GEARS` / `CLOSE_GEARS` | Manually open/close the extruder gears |
| `SCHEDULE_HEAT TOOLS=1,2 [TARGETS=…\|TEMP=180] [PRIORITY=0]` | Queue tools for power-aware heating; `PRIORITY=1` puts them at the front (used by JIT preheat) |
| `START_STANDBY TOOLS=1,2 [TARGETS=…\|TEMP=180]` | Queue tools for heating; the scheduler enforces the watt budget |
| `STOP_STANDBY` | Cancel the heating queue (started heaters keep their targets) |
| `HEAT_STATUS` | Show estimated watts, ramping/holding/queued heaters and scheduler state |
| `_TCH_POWER_STATUS` | Read-only: per-heater PWM, estimated watts and total — use to verify the real draw |
| `PREHEAT_TOOL TOOL=n [TEMP=…]` | Just-in-time preheat of one tool (used by the JIT scheduler and by slicer gcode lines) |
| `STAGGER_HEAT [TEMP=180] [DELAY=120]` | Blocking staggered heating — commissioning only |
| `COOL_ALL` | Turn all tool heaters off |
| `RESET_TOOL_STATE` | Declare "no tool mounted" without moving |
| `SET_WIPE_POS TOOL=n X=… Y=… [DIR=Y-]` | Set/save a tool's dock wiper point and wipe direction (used after every pickup and on RESUME) |
| `SET_STANDBY_TEMP TOOL=n TEMP=…` | Set/save a tool's standby temperature; `0` restores the global `variable_idle_temp` fallback |
| `SET_TOOL_SPOOL TOOL=n ID=ID` | Assign a Spoolman spool to a hotend |
| `CLEAR_TOOL_SPOOL TOOL=n` | Remove a spool assignment |
| `SET_ACTIVE_SPOOL ID=ID` / `CLEAR_ACTIVE_SPOOL` | Set / clear Spoolman tracking |

Dock positions and offsets saved with `SET_DOCK` / `SAVE_TOOL_OFFSET` are
persisted in `save_variables` and restored automatically on startup.

## Tool selection and print lifecycle

| Command | Purpose |
|---|---|
| `T0` … `T7` | Mount that tool: the per-tool macro calls `CHANGE_TOOL TOOL=n`, then sets the Spoolman active spool when one is assigned. No parameters. |
| `CHANGE_TOOL TOOL=n` | Dock the mounted tool and mount Tn; `TOOL=-1` docks without picking up a new tool. `TOOL` is the only parameter and must be given (`-1` to T7). |
| `PARK_TOOL` | Dock the mounted tool; the same as `CHANGE_TOOL TOOL=-1`. No parameters. |
| `SET_CURRENT_TOOL TOOL=n` | Declare a tool mounted by hand: saves it as the current tool, zeroes the gcode offset and does not move. `TOOL=-1` declares none. |
| `PRINT_START` / `PRINT_END` | Aliases that forward every parameter to `START_PRINT` / `END_PRINT`, for slicers and generated bundles that call those names. |
| `END_PRINT [X=0] [Y=0] [Z=20]` | Park the still-hot tool, stop the heating queue, switch off bed and tool heaters and the part fan, then move to `X`/`Y` at height `Z`. The defaults come from `variable_park_x`, `variable_park_y` and `variable_park_z`. |
| `CLEAR_PAUSE` | Clear the host's pause state and the toolchanger crash flag; Klipper's own `CLEAR_PAUSE` still runs (this macro renames it to `BASE_CLEAR_PAUSE`). |

`START_PRINT` reads `BED_TEMP=60`, `EXTRUDER_TEMP=220`, `INITIAL_TOOL=0`,
`TOOLS_ORDER=''`, `ADAPTIVE_MESH=0`, `PRIME=0`, `STANDBY_ALL=0`,
`STANDBY_TEMP=180` and the per-tool temperatures. When none of those is above 0
it falls back to `TOOLS=1`, then `FILAMENTS=` and `COLORS=`, and clamps the count
to the number of tools. It refuses to start while a tool is mounted, because Z
homing, QGL / Z tilt and bed mesh use the Omron and must run with no hotend
loaded. [`printing.md`](printing.md) says what it does with each tool.

Every macro whose name starts with `_` is internal: the macros above call them,
and you should not run them by hand. The two exceptions, meant to be typed, are
listed above: `_TCH_HELP` and `_TCH_POWER_STATUS`.

## Probe safety guards (in `09_guards.cfg`)

The Omron button sits above the nozzle tip, so probing with a hotend mounted
would hit the bed first. `[probe]` is always defined, so these Klipper commands
always exist and are wrapped safely with `rename_existing`:

| Command | Purpose |
|---|---|
| `PROBE` | Refuse while a tool is mounted, then call Klipper's original `PROBE`. |
| `PROBE_CALIBRATE` | Refuse while a tool is mounted, then call Klipper's original `PROBE_CALIBRATE`. Do not use it for the Omron probe with a hotend loaded; use the paper method in [offset calibration](offset-calibration.md). |
| `PROBE_ACCURACY` | Refuse while a tool is mounted, then call Klipper's original `PROBE_ACCURACY`. |

The guard reads the saved `current_tool_id`. Run `PARK_TOOL` or
`RESET_TOOL_STATE` to clear it. The rule follows BBox-Launchpad. `G28`,
QGL / Z tilt and `BED_MESH_CALIBRATE` are not wrapped here because those
commands come from optional sections; `START_PRINT` still refuses a mounted
tool before it homes, levels or builds a mesh.

The opt-in `optional/level_guards.cfg.example` wraps `QUAD_GANTRY_LEVEL`,
`Z_TILT_ADJUST`, `SCREWS_TILT_CALCULATE` and `BED_MESH_CALIBRATE`. The first
three refuse while a tool is mounted. `BED_MESH_CALIBRATE` parks the mounted
tool with `PARK_TOOL` first when `variable_park_before_mesh` in `_TCH_LEVEL_GUARD`
is `True` (the default). It refuses when the axes are not homed and names
`RESET_TOOL_STATE`. Set `variable_park_before_mesh: False` to make
`BED_MESH_CALIBRATE` refuse while a tool is mounted, like the other three.

## Additional macro suites

### Tier 1 — daily use

| Command | Purpose |
|---|---|
| `CLEAN_NOZZLE` | Wipe the mounted nozzle on its dock wiper strip. No heating logic — wiping hot or cold is the operator's call. |
| `PRIME_LINES [TOOLS=0,2] [INITIAL_TOOL=0] [TEMP=…]` | Mount, wipe at the dock wiper, and prime each tool at its own slicer temperature; the initial tool is primed last. |
| `TOOLCHANGE_DEMO [SAMPLES=20]` | Random tool-change stress test. |
| `TEST_ALL_TOOLS [PAUSE_MS=500]` | Pick up every tool in order, then park. |
| `TEST_TOOL TOOL=n [COUNT=1] [PAUSE_MS=500]` | Load and unload one tool repeatedly, then finish with no tool mounted. |
| `TOOL_ALIGN_START TOOL=n` | Park and travel to a dock for manual jogging. |
| `TOOL_ALIGN_DONE TOOL=n` | Save the current X/Y (and, on frame-mounted rows, the shared dock height) as that dock's position. |
| `TOOL_ALIGN_TEST TOOL=n` | Dry-run the dock path after alignment. |
| `PAUSE [X=0] [Y=0] [Z=20]` / `RESUME` | PAUSE lifts Z by `Z` (relative), moves to `X`/`Y`, then **docks the still-hot tool** (the dock's silicone leakage blocker catches ooze; the nozzle never hovers over the part). RESUME re-mounts it, wipes and purges at the dock wiper, restores heater targets through the scheduler and restarts the JIT preheat, then returns to the exact paused position. Defined in `07_recovery.cfg`. |
| `CANCEL_PRINT` | Stop the heating queue, park the tool (the latch E-moves work on a cold tool, because `min_extrude_temp` is 0), cool every heater and reset the print/crash state. Defined in `07_recovery.cfg`. |

**Every pickup is followed by a wipe at that dock's wiper strip.** Each tool
stores its wiper point and direction (`SET_WIPE_POS`); the wipe runs 18 mm that
way, three passes at 250 mm/s, at the Z in `04_nozzle.cfg`. It is shorter than
the row spacing, so it never sweeps the neighbouring dock, and it is skipped with
a console message until a wiper is saved. `variable_wipe_on_pickup: False` in
`_TOOLHEAD_CFG` turns it off. `PRIME_LINES` (`PRIME=1` on `START_PRINT`) primes
at the prime tower instead; mid-print purges happen at the dock wiper, never
over the part. All coordinates need printer-specific values.

### Tier 2 — after calibration

| Command | Purpose |
|---|---|
| `SET_TOOL_Z_ADJUST TOOL=n DELTA=0.05` | Add a Z trim to one tool and persist it. |
| `SET_TOOL_PA TOOL=n ADVANCE=0.04` | Set per-tool pressure advance; applied after every tool change. |
| `SET_TOOL_LED TOOL=n [R=0.2] [G=0.8] [B=0.2] [W=0.0] [SAVE=0]` | Light only the active tool's dock LED. Without R, G and B it uses that tool's saved colour; `SAVE=1` stores the colour in `_VARS_Tn` and `variables.cfg`, so it survives a restart. The copy sets `led_layout` for the LED wiring: `per_dock` (one LED on its own output for each dock), `two_in_series` (two LEDs in series on one board output), or `none`. `W` sets the white chip and is sent only when `led_white` is `True`; the Micro 4 set turns that on because its LEDs are RGBW, and a GRB LED ignores `W` with a message. |
| `LOAD_FILAMENT [TOOL=n] [TEMP=220] [AMOUNT=50]` | Heat and load filament. If TOOL=n is not mounted, a real tool change is performed first. |
| `UNLOAD_FILAMENT [TOOL=n] [TEMP=220] [DISTANCE=50] [STAGED=1]` | Heat and unload filament; 40-59 mm. Staged retract (default) keeps the gear clamp engaged; `STAGED=0` does one continuous pull. |
| `UNLOAD_ALL [TOOLS=0,2] [TEMP=220] [DISTANCE=50] [STAGED=1] [PARK=1]` | Unload each selected tool in turn, then turn every tool heater off and park the last tool. With no `TOOLS=` it does every tool. It refuses to run while a print is printing or paused, or before the axes are homed. Adapted from PrintStructor's toolchanger macro set for the YUDX row. |
| `FILAMENT_REMOVE [TOOL=n] [TEMP=220] [DISTANCE=150] [STAGED=1]` | Explicit full-filament removal for spool replacement/hotend service - a different operation from a normal unload. |

`variable_cmd_after_docking` calls `_APPLY_TOOL_SETTINGS`, which applies the
stored pressure advance and dock LED on every tool change. PA values are saved
and restored on startup. **Note:** a single retract past ~3 mm starts opening
the YUDX gears; the macros use `variable_extruder_open_dist` (5 mm) for the
full open move — intentional when unloading. During a print or pause, a pickup
leaves `variable_print_unretract_short` (1.0 mm default) out of its closing
gear move to reduce ooze; unloads and changes outside a print close fully.

[`integrations/README.md`](../integrations/README.md) covers optional KAMP
(`ADAPTIVE_MESH=1`), `[exclude_object]` and per-tool filament motion sensors.
Per-tool pressure advance above is built in.

### Tier 3 — hardware-dependent (optional examples)

`optional/calibration.cfg.example` has guarded hooks for external tool-offset
systems; they report "not installed" unless the matching macro exists. They
recognise `CALIBRATE_TOOL_OFFSETS` (viesturz), `CALIBRATE_ALL_OFFSETS`
(jwellman80), `NUDGE_CALIBRATE_ALL_TOOLS_XY` / `NUDGE_CALIBRATE_RING_XY` and
`BEACON_CALIBRATE_ALL_TOOLS_Z` (PrintStructor), plus custom `TOOLS_CALIBRATE`,
`NUDGE_CALIBRATE` and `TOOL_Z_CALIBRATE` hooks. The projects and licences are in
[References and acknowledgements](references.md).
`optional/m104_m109_override.cfg.example` adds `M104/M109 T=<tool>` wrappers —
only if your slicer needs them.
`optional/filament_motion.cfg.example` adds `TOGGLE_FILAMENT_SENSORS ENABLE=1|0`
to switch every per-tool filament sensor on or off, and enables only the
mounted tool's sensor after each change.
`optional/hall_sensors.cfg.example` adds `QUERY_DOCK_SENSORS`, which prints the
state of every dock sensor you configured; no macro reads it for tool detection.
Rounded dock paths (from the toolchanger projects) are not used here: the
active macros send plain `G0`.

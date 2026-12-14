# Macro reference

## Useful setup macros (in `02_setup.cfg`)

| Command | Purpose |
|---|---|
| `_TCH_HELP` | Print the command list |
| `TOOLCHANGER_STATUS` | Show dock positions, offsets and current tool |
| `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…] [PITCH_Y=0] [TOOLS=…]` | Set/save the dock row from T0's centre, the dock height and the measured spacing. `Z` falls back to the saved dock height, so a frame-mounted row needs it the first time only; `TOOLS=0,2` limits which docks are reset to the row. |
| `SET_DOCK TOOL=n X=… Y=… [Z=…]` | Set/save one tool's dock, overriding the row; `Z` also saves the shared dock height |
| `SAVE_TOOL_OFFSET TOOL=n [X=0] [Y=0] [Z=0]` | Save nozzle offsets after calibration; an axis you leave out is saved as 0 |
| `TEST_DOCK TOOL=n [DRY=1]` | Exercise a single dock move |
| `OPEN_GEARS` / `CLOSE_GEARS` | Manually open/close the extruder gears |
| `SCHEDULE_HEAT TOOLS=1,2 [TARGETS=…\|TEMP=180] [PRIORITY=1]` | Queue tools for power-aware heating; `PRIORITY=1` puts them at the front (used by JIT preheat) |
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
| `END_PRINT [X=0] [Y=0] [Z=20]` | Park the still-hot tool, stop the heating queue, switch off bed and tool heaters and the part fan, then move to `X`/`Y` at height `Z`. |
| `CLEAR_PAUSE` | Clear the host's pause state and the toolchanger crash flag; Klipper's own `CLEAR_PAUSE` still runs (this macro renames it to `BASE_CLEAR_PAUSE`). |

`START_PRINT` reads the slicer values `BED_TEMP=60`, `EXTRUDER_TEMP=220`,
`INITIAL_TOOL=0`, `TOOLS_ORDER=''`, `ADAPTIVE_MESH=0`, `PRIME=0`,
`STANDBY_ALL=0` and `STANDBY_TEMP=180`, plus per-tool temperatures
(`EXTRUDER_TEMP`, `EXTRUDER1_TEMP` … and `T0_TEMP`, `T1_TEMP` …). When no
per-tool value is above 0, it falls back to `TOOLS=1`, then `FILAMENTS=` and
`COLORS=`, and clamps the count to the number of tools. See
[`printing.md`](printing.md) for what it does with each tool.

Macros whose names start with `_` — `_TOOLHEAD_CFG`, `_VARS_T0` … `_VARS_T7`,
`_CONFIG_CHECK_END`, `_PRINT_CONFIG_ERROR`, `_TOOLCHANGER_DOCK_LOAD_TOOL`,
`_APPLY_TOOL_SETTINGS`, `_TCH_NOZZLE_CFG`, `_TCH_PRINT_STATE`,
`_TCH_WIPE_AT_DOCK`, `_TCH_RESUME_PREP`, `_TCH_HEAT_STATE`,
`_TCH_PREHEAT_NEXT`, `_TCH_POST_DOCK_COOL`, `_TCH_PA`, `_TCH_CRASH_STATE`,
`_TCH_CRASH_PAUSE`, `_TCH_CRASH_RESUME`, `_TCH_CANCEL_CLEANUP`,
`_TOOLCHANGER_CONFIG_CHECK`, `_TCH_RESTORE_STATE`, `_TCH_HEAT_TICK`,
`_TCH_HOTEND_FAN_TICK`, `_TCH_TEST_ASSERT_TEMP` and `_TCH_TEST_ASSERT_QUEUE` —
are internal: the
macros above call them, and you should not run them by hand. `_TCH_HELP` and
`_TCH_POWER_STATUS` are the two exceptions, listed above because they are
meant to be typed.

## Additional macro suites

### Tier 1 — daily use

| Command | Purpose |
|---|---|
| `CLEAN_NOZZLE` | Wipe the mounted nozzle on its dock wiper strip. No heating logic — wiping hot or cold is the operator's call. |
| `PRIME_LINES [TOOLS=0,2] [INITIAL_TOOL=0] [TEMP=…]` | Mount, wipe at the dock wiper, and prime each tool at its own slicer temperature; the initial tool is primed last. |
| `TOOLCHANGE_DEMO [SAMPLES=20]` | Random tool-change stress test. |
| `TEST_ALL_TOOLS [PAUSE_MS=500]` | Pick up every tool in order, then park. |
| `TOOL_ALIGN_START TOOL=n` | Park and travel to a dock for manual jogging. |
| `TOOL_ALIGN_DONE TOOL=n` | Save the current X/Y (and, on frame-mounted rows, the shared dock height) as that dock's position. |
| `TOOL_ALIGN_TEST TOOL=n` | Dry-run the dock path after alignment. |
| `PAUSE [X=0] [Y=0] [Z=20]` / `RESUME` | PAUSE lifts Z by `Z` (relative), moves to `X`/`Y`, then **docks the still-hot tool** (the dock's silicone leakage blocker catches ooze; the nozzle never hovers over the part). RESUME re-mounts it, wipes and purges at the dock wiper, restores heater targets through the scheduler and restarts the JIT preheat, then returns to the exact paused position. Defined in `07_recovery.cfg`. |
| `CANCEL_PRINT` | Stop the heating queue, park the tool (the latch E-moves work on a cold tool, because `min_extrude_temp` is 0), cool every heater and reset the print/crash state. Defined in `07_recovery.cfg`. |

Wiping is automatic: **every pickup is followed by a wipe at that dock's
wiper strip**. Each tool stores its own wiper point and direction
(`SET_WIPE_POS TOOL=n X=… Y=… DIR=Y-`); the wipe travels 18 mm in that
direction, three passes at 250 mm/s, at the Z in `04_nozzle.cfg`. The wipe
travel is shorter than the row spacing (the shipped example spaces docks
40 mm apart - use your measured pitch), so a wipe never sweeps across the
neighbouring dock, and a wipe is skipped with a console message until the
tool's wiper has been saved. Disable wiping entirely with `variable_wipe_on_pickup: False`
in `_TOOLHEAD_CFG` if the dock approach is not clear on a given machine.
`PRIME_LINES` is opt-in from `START_PRINT` with `PRIME=1`, and primes at
the shared prime tower — a start-of-print device at bed height.
Mid-print purges (e.g. after RESUME) happen at the dock wiper instead,
never over the part. All coordinates need printer-specific values.

### Tier 2 — after calibration

| Command | Purpose |
|---|---|
| `SET_TOOL_Z_ADJUST TOOL=n DELTA=0.05` | Add a Z trim to one tool and persist it. |
| `SET_TOOL_PA TOOL=n ADVANCE=0.04` | Set per-tool pressure advance; applied after every tool change. |
| `SET_TOOL_LED TOOL=n [R=0.2] [G=0.8] [B=0.2] [W=0.0] [SAVE=1]` | Light only the active tool's dock LED. Without R, G and B it uses that tool's saved colour; `SAVE=1` stores the colour in `_VARS_Tn` and `variables.cfg`, so it survives a restart. The copy sets `led_layout` for the LED wiring: `per_dock` (one LED on its own output for each dock), `two_in_series` (two LEDs in series on one board output), or `none`. `W` sets the white chip and is sent only when `led_white` is `True`; the Micro 4 set turns that on because its LEDs are RGBW, and a GRB LED ignores `W` with a message. |
| `LOAD_FILAMENT [TOOL=n] [TEMP=220] [AMOUNT=50]` | Heat and load filament. If TOOL=n is not mounted, a real tool change is performed first. |
| `UNLOAD_FILAMENT [TOOL=n] [TEMP=220] [DISTANCE=50] [STAGED=1]` | Heat and unload filament; 40-59 mm. Staged retract (default) keeps the gear clamp engaged; `STAGED=0` does one continuous pull. |
| `FILAMENT_REMOVE [TOOL=n] [TEMP=220] [DISTANCE=150] [STAGED=1]` | Explicit full-filament removal for spool replacement/hotend service - a different operation from a normal unload. |

`variable_cmd_after_docking` calls `_APPLY_TOOL_SETTINGS`, which applies the
stored pressure advance and dock LED on every tool change. PA values are saved
and restored on startup. **Note:** a single retract past ~3 mm starts opening
the YUDX gears; the macros use `variable_extruder_open_dist` (5 mm) for the
full open move — intentional when unloading.

See [`integrations/README.md`](../integrations/README.md) for optional KAMP
adaptive bed mesh (`ADAPTIVE_MESH=1` on `START_PRINT`), `[exclude_object]`,
and per-tool inline filament motion sensors. Per-tool pressure advance above
is already built in and needs no extra files.

### Tier 3 — hardware-dependent (optional examples)

`optional/calibration.cfg.example` provides guarded hooks for external
tool-offset alignment systems. They report "not installed" unless the
corresponding external macro exists.
`optional/m104_m109_override.cfg.example` adds `M104/M109 T=<tool>` wrappers —
enable only if the Klipper/slicer combination requires them. Rounded dock
paths require `rounded_path.py` from the toolchanger projects and are not
used here; the active macros use plain `G0`.

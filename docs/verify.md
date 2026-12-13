# Per-printer verification

## What to verify for a specific printer

The package defines **no printer motion configuration**: there is no
`[printer]`, no kinematics, no X/Y/Z steppers, no bed heater, no endstops and
no probing setup. Those stay in each machine's own `printer.cfg`. The add-on
only owns the toolchanger hardware. The example files assume 8 hotends with a
Hydra and a toolhead board on CAN; [Pick your build](start.md) has the other
three builds, and [direct.cfg.example](../mcu/direct.cfg.example) is the one
with no toolhead board, where every `toolhead:` pin moves to the mainboard.
Adapt the quantity and board types as needed.

Verify and edit these values for each machine:

- The MCU placeholders for the chosen interface in
  [mcu/](../mcu/README.md): `__HYDRA_CAN_UUID__` / `__TOOLHEAD_CAN_UUID__` for CAN,
  or `__HYDRA_USB_ID__` / `__TOOLHEAD_USB_ID__` for USB. A mixed setup uses one
  of each. If you have no toolhead board, delete the `[mcu toolhead]` block and
  re-pin the `toolhead:` references to mainboard pins — see
  [direct.cfg.example](../mcu/direct.cfg.example). Otherwise verify the
  toolhead board pin names. For the Mellow Fly Tool-Lite CAN the pin map and
  the UTOC-1 wiring order are in
  [wiring/README.md](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none);
  note that the two 4-pin connectors have different pin orders.
- The dock row: `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…]` (T0's dock centre, the dock
  height, and the measured spacing between neighbours) sets all eight docks and
  persists them. The height is one value for the row, because the docks share a
  rail; a frame-mounted row saved without it is refused, and so is a tool
  change. `variable_dock_mount` in `_TOOLHEAD_CFG` says which of the three
  mountings you have, and only the first ignores the height:
  - `variable_dock_mount: 'flying_gantry'` - the docks ride on the moving
    gantry and travel with it in Z, so there is no dock height to set.
  - `variable_dock_mount: 'fixed_gantry'` - a fixed gantry with a bed that
    moves in Z, docks bolted to the frame; the row's Z is the absolute height.
  - `variable_dock_mount: 'frame_front_top'` (shipped) - docks on the front of
    the frame near the top, StealthChanger style; the row's Z is absolute too.

  A tool whose dock is off the row gets its own `SET_DOCK TOOL=n X=… Y=…`,
  which overrides the row for that tool only; re-run `SET_DOCK_ROW` to clear
  the overrides. Tool changes are refused until the row has been saved, so a
  fresh install cannot drive into a guessed coordinate. Also check
  `variable_dock_direction`, `variable_dock_clearance`, `variable_push_distance`
  and the speed lines (within the machine's `max_velocity` / `max_accel`).
- The Omron probe pin (`toolhead:__PROBE_PIN__`) and its `z_offset`
  (`PROBE_CALIBRATE`), plus `[stepper_z] endstop_pin: probe:z_virtual_endstop`
  in `printer.cfg`.
- Safe park coordinates for `START_PRINT`, `END_PRINT` and `PAUSE` (they
  default to `X0 Y0`), and the same in `optional/pause_resume.cfg.example` if
  that file is enabled. `CANCEL_PRINT` takes no coordinates - it docks the tool.
- Dock wiper point and wipe direction for every tool
  (`SET_WIPE_POS TOOL=n X=… Y=… [DIR=Y-]`), the wipe travel, pass count and
  Z (`variable_wipe_dist` / `_times` / `_z` in `04_nozzle.cfg`) and the
  prime-tower coordinates (`variable_prime_x/y/z`). Until a tool's wiper is saved,
  its pickup wipe is skipped rather than run at an unset coordinate.
- `variable_max_watts`, `variable_hard_watts` and `variable_heater_watts`
  in `_TCH_HEAT_STATE` (`02_setup.cfg`) — the scheduler's estimate of the
  heater budget. On the shipped Hydra that is 120 W shared by eight hotends;
  a Micro 4 or Tool-Lite build has its own limit, and its copy says which.
  `variable_max_watts` (100 W) is the
  soft budget for concurrent ramps; `variable_hard_watts` (115 W) is the
  ceiling one ramp may still start under when several tools are already
  holding.
  Run `_TCH_POWER_STATUS` with all used tools at target and confirm the
  measured total before changing these.
- `variable_idle_temp` in `_TOOLHEAD_CFG` (`00_config.cfg`) — 170 °C by
  default, used when a tool has no `variable_standby_temp` of its own.
  Set a per-tool value with `SET_STANDBY_TEMP TOOL=n TEMP=…` (`0` clears
  it). During a print a used tool is held at this temperature, so it does
  draw power; a tool the print does not use stays off. A low value buys
  ooze control and heater headroom, and it does not block a change,
  because the latch E-moves are not temperature-gated.
- The OrcaSlicer post-processing script in
  [`optional/orca_tools_order.py`](../optional/orca_tools_order.py) — confirm
  the exported `.gcode` has a `TOOLS_ORDER=…` parameter on its
  `START_PRINT` line, that per-tool `Tn_TEMP` values look right, and that
  `PREHEAT_TOOL` lines appear ahead of the tool changes (`--lead`, default
  45 s).
- **Unload retract test (pending):** with a tool mounted, retract
  5/10/20/40 mm in one move and confirm the gear clamp releases at 5 mm —
  that is already past the ~3 mm point where the one-way bearing locks.
  That is why `UNLOAD_FILAMENT` uses the staged retract (2.5 mm steps with a
  0.5 mm reset) and `FILAMENT_REMOVE` is the explicit full-pull operation.
- The Mellow Fly Tool-Lite pin map for `toolhead:__E_STEP_PIN__`,
  `__E_DIR_PIN__`, `__E_ENABLE_PIN__`, `__E_UART_PIN__`,
  `__PART_FAN_PIN__`, `__HOTEND_FAN_PIN__` and `__PROBE_PIN__`.
- The bed-leveling macro names: `QUAD_GANTRY_LEVEL`, `Z_TILT_ADJUST` and
  `BED_CALIBRATION` are auto-detected, so a machine without one of them
  simply skips that step. Where present, they use the Omron D2F-01 bed
  switch, with no separate bed probe.
- Calibrate `rotation_distance` once for the shared extruder — see
  "Extruder calibration — `rotation_distance`" in [hardware.md](hardware.md).
  Then tune PID values and verify `sensor_type` per tool/hotend.

Once those values are set, run the
[hardware validation runbook](validation.md) from the beginning: it is the
sequence that turns "configured" into "validated", and it names the expected
reading at every step.

### Conflicts to remove from each base `printer.cfg`

Klipper rejects duplicate section names:

- Any existing `[extruder]` and its TMC section — this set supplies all
  eight, with the stepper on the toolhead board if fitted, otherwise on the
  printer mainboard.
- `[fan]` and `[fan_generic hotend_fan]` — supplied by `00_config.cfg`.
- `[save_variables]` — keep only one copy.
- Existing `START_PRINT`, `END_PRINT`, and `T0`–`T7` macros.
- `PAUSE`, `RESUME`, `CANCEL_PRINT` if the optional file is enabled.

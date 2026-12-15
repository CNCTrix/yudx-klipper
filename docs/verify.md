# Per-printer verification

## What to verify for a specific printer

The package defines **no printer motion configuration**: no `[printer]`, no
kinematics, no X/Y/Z steppers, no bed heater, no endstops, no probing. Those stay
in each machine's own `printer.cfg`; the add-on owns the toolchanger hardware only.
The example files assume 8 hotends on one Hydra, with a Fly Tool-Lite on the
carriage; [Pick your build](start.md) has the other combinations, and
[direct.cfg.example](../mcu/direct.cfg.example) is the one with no toolhead board,
where every `toolhead:` pin moves to the mainboard. Change the count and the board
types as needed.

Verify and edit these values for each machine:

- **MCU placeholders** for the boards you have, in [mcu/](../mcu/README.md):
  `__HYDRA_USB_ID__` for the Hydra, `__HOTEND_1_2_USB_ID__` … `__HOTEND_7_8_USB_ID__`
  for the four Micro 4 boards, and `<NAME>_USB_ID` for your own boards. Every
  heater board is a USB device, so each one names a `/dev/serial/by-id/` path.
  The Tool-Lite is the only CAN board and its blank is `__TOOLHEAD_CAN_UUID__`.
  With no toolhead board, delete `[mcu toolhead]` and re-pin the `toolhead:`
  references to mainboard pins - see
  [direct.cfg.example](../mcu/direct.cfg.example).
  Otherwise verify the board's pin names. For the Mellow Fly Tool-Lite CAN the pin
  map and the UTOC-1 wiring order are in
  [wiring/README.md](../wiring/README.md#the-toolhead-board-fly-tool-lite-or-none);
  the two 4-pin connectors have different pin orders.
- **The dock row:** `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…]` (T0's dock centre, the
  dock height, the measured spacing) sets all eight and persists them. The height
  is one value for the row because the docks share a rail; a frame-mounted row
  saved without it is refused, and so is a tool change.
  `variable_dock_mount` in `_TOOLHEAD_CFG` says which mounting you have, and only
  the first ignores the height:
  - `variable_dock_mount: 'flying_gantry'` - docks ride the moving gantry and
    travel with it in Z, so there is no dock height.
  - `variable_dock_mount: 'fixed_gantry'` - fixed gantry, bed moves in Z, docks
    bolted to the frame; the row's Z is absolute.
  - `variable_dock_mount: 'frame_front_top'` (shipped) - docks on the front of the
    frame near the top, StealthChanger style; the row's Z is absolute too.

  A dock off the row gets its own `SET_DOCK TOOL=n X=… Y=…`, which overrides the
  row for that tool only; re-run `SET_DOCK_ROW` to clear the overrides. Changes are
  refused until the row is saved, so a fresh install cannot drive into a guessed
  coordinate. Also check `variable_dock_direction`, `variable_dock_clearance`,
  `variable_push_distance` and the speed lines (within the machine's `max_velocity`
  / `max_accel`).
- **The Omron probe pin** (`toolhead:__PROBE_PIN__` with a Tool-Lite, a bare
  mainboard pin without one) and its `z_offset` (`PROBE_CALIBRATE`), plus
  `[stepper_z] endstop_pin: probe:z_virtual_endstop` in `printer.cfg`.
- **Safe park coordinates** for `START_PRINT`, `END_PRINT` and `PAUSE` (they
  default to `X0 Y0`), and the same in `optional/pause_resume.cfg.example` if that
  file is enabled. `CANCEL_PRINT` takes no coordinates - it docks the tool.
- **Dock wiper** point and direction for every tool (`SET_WIPE_POS TOOL=n X=… Y=…
  [DIR=Y-]`), the wipe travel, pass count and Z (`variable_wipe_dist` / `_times` /
  `_z` in `04_nozzle.cfg`), and the prime-tower coordinates
  (`variable_prime_x/y/z`). Until a tool's wiper is saved, its pickup wipe is
  skipped rather than run at an unset coordinate.
- **`variable_max_watts`, `variable_hard_watts` and `variable_heater_watts`** in
  `_TCH_HEAT_STATE` (`02_setup.cfg`) - the scheduler's heater budget. On the
  shipped Hydra that is 120 W shared by eight hotends; a Micro 4 or own-board
  build has its own limit, and its copy says which. `variable_max_watts` (100 W)
  is the soft budget for concurrent ramps; `variable_hard_watts` (115 W) is the
  ceiling one ramp may still start under when several tools are already holding.
  Run `_TCH_POWER_STATUS` with all used tools at target and confirm the measured
  total before changing these. On the four Micro 4 build, each board's branch
  fuse (7.5 A or 10 A at 24 V) is the hard limit for its two heaters — confirm
  measured draw stays under it.
- **Bed heater type — AC or DC.** Check whether your bed heater is AC mains-powered
  (controlled by relay/SSR, draws **0 A** from the 24 V PSU) or DC 24 V (draws
  **8.3–12.5 A** from the 24 V PSU for 200–300 W). This is critical for PSU
  sizing: an AC bed heater removes the entire bed load from the 24 V calculation,
  allowing a smaller PSU (500 W–600 W vs 800 W–1000 W for a DC bed). See
  [PSU sizing](../../wiring/README.md#psu-sizing-retrofit-vs-new-build) for the
  per-option totals.
- **`variable_idle_temp`** in `_TOOLHEAD_CFG` (`00_config.cfg`) - 170 °C by default,
  used when a tool has no `variable_standby_temp` of its own. Set a per-tool value
  with `SET_STANDBY_TEMP TOOL=n TEMP=…` (`0` clears it). During a print a used tool
  is held at this temperature, so it does draw power; an unused tool stays off. A
  low value buys ooze control and heater headroom, and it does not block a change,
  because the latch E-moves are not temperature-gated.
- **The OrcaSlicer post-processing script**
  ([`optional/orca_tools_order.py`](../optional/orca_tools_order.py)) - confirm the
  exported `.gcode` has a `TOOLS_ORDER=…` parameter on its `START_PRINT` line, that
  per-tool `Tn_TEMP` values look right, and that `PREHEAT_TOOL` lines appear ahead
  of the tool changes (`--lead`, default 45 s).
- **Unload retract test (pending):** with a tool mounted, retract 5/10/20/40 mm in
  one move and confirm the gear clamp releases at 5 mm - already past the ~3 mm
  where the one-way bearing locks. That is why `UNLOAD_FILAMENT` uses the staged
  retract (2.5 mm steps with a 0.5 mm reset) and `FILAMENT_REMOVE` is the explicit
  full pull.
- **The toolhead pin map** for `toolhead:__E_STEP_PIN__`, `__E_DIR_PIN__`,
  `__E_ENABLE_PIN__`, `__E_UART_PIN__`, `__PART_FAN_PIN__`, `__HOTEND_FAN_PIN__`
  and `__PROBE_PIN__` - on the Tool-Lite, or on the mainboard with no carriage
  board.
- **Bed-leveling macros:** `QUAD_GANTRY_LEVEL`, `Z_TILT_ADJUST` and
  `BED_CALIBRATION` are auto-detected, so a machine without one skips that step.
  Where present they use the Omron D2F-01 bed switch, with no separate bed probe.
- **Calibrate `rotation_distance`** once for the shared extruder - see "Extruder
  calibration - `rotation_distance`" in [hardware.md](hardware.md). Then tune PID
  and verify `sensor_type` per tool.

Once those are set, run the [hardware validation runbook](validation.md) from the
beginning: it turns "configured" into "validated" and names the expected reading
at every step.

### Conflicts to remove from each base `printer.cfg`

Klipper rejects duplicate section names:

- Any existing `[extruder]` and its TMC section - this set supplies all eight, with
  the stepper on the Tool-Lite if fitted, otherwise on the printer mainboard.
- `[fan]` and `[fan_generic hotend_fan]` - supplied by `00_config.cfg`.
- `[save_variables]` - keep only one copy.
- Existing `START_PRINT`, `END_PRINT` and `T0`-`T7` macros.
- `PAUSE`, `RESUME`, `CANCEL_PRINT` if the optional file is enabled.

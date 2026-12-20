# Worked example: a prebuilt printer → YUDX

Starting point: the bundled snapshot of a prebuilt printer in
`Virtual Testing/examples/`. One real stock config, kept as a sample; yours will
differ. Work on a **copy**, never on the running printer.

This is the case where the factory toolhead has its own small MCU. A printer
with one mainboard and no toolhead board is the
[other worked example](single-board-printer.md).

## 1. Remove the factory toolhead MCU

```ini
[mcu]            # mainboard
[mcu extra_mcu]  # factory toolhead
```

Delete the toolhead `[mcu ...]` block, whatever your printer calls it, and every
reference to it. In the snapshot those references are:

| Section | Line to remove / re-pin |
|---|---|
| `[adxl345]` | `cs_pin: extra_mcu:PB12` |
| `[temperature_sensor Toolhead_Temp]` | `sensor_mcu: extra_mcu` |
| `[probe_pressure]` | `pin: extra_mcu:PB6` |
| `[extruder]` | `step_pin`, `dir_pin`, `enable_pin`, `heater_pin`, `sensor_pin` |
| `[tmc2209 extruder]` | `uart_pin` |
| `[multi_pin fan_pins]` | `pins: extra_mcu:PA7, extra_mcu:PB1` |
| `[heater_fan hotend_fan]` | `pin`, `tachometer_pin` |

Your list will differ; the rule does not: no live pin may name a board you
removed, and the converter refuses to finish if one does.

To keep the accelerometer, move `[adxl345]` to the Tool-Lite's LIS2DW or to a
mainboard pin. Otherwise remove `[adxl345]` and `[resonance_tester]`.

## 2. Remove stock sections the package replaces

From the copied `printer.cfg`:

- `[thermistor my_thermistor_e]` (only the removed extruder used it)
- `[extruder]`, `[tmc2209 extruder]`, `[verify_heater extruder]`
- `[probe]`, `[probe_pressure]`
- `[multi_pin fan_pins]`, `[fan]`, `[heater_fan hotend_fan]`
- `[save_variables]`, or keep the stock block and delete ours: one only

Keep the bed thermistor and `[heater_bed]`, all steppers and their TMCs,
`[printer]`, `[quad_gantry_level]`, `[bed_mesh]`, `[homing_override]`,
`[input_shaper]`, `[virtual_sdcard]`, `[pause_resume]`, `[exclude_object]`,
`[gcode_arcs]`, and display or LED sections.

In the printer's own `[stepper_z]`, replace the stock endstop with:

```ini
endstop_pin: probe:z_virtual_endstop
position_min: -5
```

The package's `[probe]` then supplies Z homing, QGL and bed mesh. The Omron
button sits above the nozzle, so `[probe] z_offset` is negative and
`position_min` must be at least as negative as `z_offset` (for example `-5`).
Do **not** run `PROBE_CALIBRATE` with a hotend loaded; measure the offset with
the T0 paper method in [offset calibration](../docs/offset-calibration.md).
Never home Z, level or mesh with a tool mounted: run `PARK_TOOL` and check
`TOOLCHANGER_STATUS` shows `current=T-1` first.

## 3. Remove stock macros that collide

From the copied `Macro.cfg`, delete `START_PRINT`, `END_PRINT`, `CANCEL_PRINT`,
`PAUSE`, `RESUME`, `CLEAN_NOZZLE`, `LOAD_FILAMENT` and `UNLOAD_FILAMENT` — the
package supplies each one.

Keep `QUAD_GANTRY_LEVEL`, `BED_MESH_CALIBRATE`, `G34`, `BEEP`,
the LED helpers, `_plr_temperature_wait` and the M109/M190 wrappers, unless you
enable `optional/m104_m109_override.cfg.example` instead. If your stock macro
file defines a `PROBE_CALIBRATE` wrapper, do not use it for the YUDX Omron; the
nozzle extends below the button and would hit the bed first. Set `[probe]`
`z_offset` with the T0 paper method in [offset calibration](../docs/offset-calibration.md)
instead.

Run `python "Printer Config Converter/check_conflicts.py" <your-copy>` again: it
should report no clashes.

## 4. Add YUDX

1. Copy `toolchanger/` next to `printer.cfg`.
2. Add `[include toolchanger/*.cfg]`.
3. In `00_config.cfg` keep `[mcu Hydra]` and give it the Hydra's USB path; keep
   `[mcu toolhead]` only if the Tool-Lite is fitted, and give it the Tool-Lite's
   CAN UUID. There is no `extra_mcu` in the result.
4. Fill the placeholders, then set docks, offsets, wipers and park positions.

## 5. Final MCU map

| Section | Board | Dictionary for the virtual test |
|---|---|---|
| `[mcu]` | your mainboard (the snapshot is an STM32F103) | `stm32f103.dict` |
| `[mcu Hydra]` | Hydra, STM32F446 | `stm32f446.dict` |
| `[mcu toolhead]` | Tool-Lite, RP2040 — optional | `rp2040.dict` |

The dictionary must match the chip on **your** board. Read it from the firmware
you built: an STM32F446 mainboard needs `stm32f446.dict`.

```text
DICTIONARY stm32f103.dict Hydra=stm32f446.dict
DICTIONARY stm32f103.dict Hydra=stm32f446.dict toolhead=rp2040.dict
```

The first line is direct wiring, the second one with the Tool-Lite.

## 6. Verify

Load the converted copy with `Virtual Testing/REAL_PRINTER.md`, then run the
commissioning steps in the main README.

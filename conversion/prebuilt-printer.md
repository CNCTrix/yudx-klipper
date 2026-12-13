# Worked example: a prebuilt printer → YUDX

Starting point: the bundled snapshot of a prebuilt printer in
`Virtual Testing/examples/`. It is one real stock config, kept as a sample. Your
own printer will differ. Work on a **copy**, never on your running printer.

This is the case where the factory toolhead has its own small MCU. A printer
with one mainboard and no toolhead board is the
[other worked example](single-board-printer.md).

## 1. Remove the factory toolhead MCU

A prebuilt printer with a toolhead board has two MCU blocks:

```ini
[mcu]            # mainboard
[mcu extra_mcu]  # factory toolhead
```

The factory toolhead comes off in a YUDX conversion. Delete that `[mcu ...]`
block, whatever your printer calls it, and every reference to it. In the
bundled snapshot those references are:

| Section | Line to remove / re-pin |
|---|---|
| `[adxl345]` | `cs_pin: extra_mcu:PB12` |
| `[temperature_sensor Toolhead_Temp]` | `sensor_mcu: extra_mcu` |
| `[probe_pressure]` | `pin: extra_mcu:PB6` |
| `[extruder]` | `step_pin`, `dir_pin`, `enable_pin`, `heater_pin`, `sensor_pin` |
| `[tmc2209 extruder]` | `uart_pin` |
| `[multi_pin fan_pins]` | `pins: extra_mcu:PA7, extra_mcu:PB1` |
| `[heater_fan hotend_fan]` | `pin`, `tachometer_pin` |

Your list will differ. The rule is the same: no live pin may name a board you
removed. The converter refuses to finish if one does.

If you want to keep the accelerometer, move `[adxl345]` to the Tool-Lite's
onboard LIS2DW or to a mainboard pin instead. Otherwise remove `[adxl345]` and
`[resonance_tester]`.

## 2. Remove stock sections replaced by YUDX

From the copied `printer.cfg`, delete:

- `[thermistor my_thermistor_e]` (only used by the removed extruder)
- `[extruder]`, `[tmc2209 extruder]`, `[verify_heater extruder]`
- `[probe]`, `[probe_pressure]`
- `[multi_pin fan_pins]`, `[fan]`, `[heater_fan hotend_fan]`
- `[save_variables]` — or keep the stock block and delete ours in
  `00_config.cfg`; either way there must be only one

Keep the bed thermistor section and `[heater_bed]`, all steppers/TMCs,
`[printer]`, `[quad_gantry_level]`, `[bed_mesh]`, `[homing_override]`,
`[input_shaper]`, `[virtual_sdcard]`, `[pause_resume]`, `[exclude_object]`,
display/LED sections and `[gcode_arcs]`.

In the printer's own `[stepper_z]`, replace its stock endstop with:

```ini
endstop_pin: probe:z_virtual_endstop
```

YUDX's `[probe]` then supplies Z homing, QGL and bed mesh.

## 3. Remove stock macros that collide

From the copied `Macro.cfg`, delete these — YUDX supplies replacements:

- `START_PRINT`, `END_PRINT`, `CANCEL_PRINT`
- `PAUSE`, `RESUME`
- `CLEAN_NOZZLE`
- `LOAD_FILAMENT`, `UNLOAD_FILAMENT`

Keep `QUAD_GANTRY_LEVEL`, `PROBE_CALIBRATE`, `BED_MESH_CALIBRATE`, `G34`,
`BEEP`, LED helpers, `_plr_temperature_wait` and the M109/M190 wrappers unless
you enable our `optional/m104_m109_override.cfg.example` instead.

Run `python "Printer Config Converter/check_conflicts.py" <your-copy>` again — it should
report no remaining clashes.

## 4. Add YUDX

1. Copy `toolchanger/` next to `printer.cfg`.
2. Add `[include toolchanger/*.cfg]`.
3. In `toolchanger/00_config.cfg`, keep `[mcu Hydra]`; add `[mcu toolhead]`
   only if you fitted the Tool-Lite. There is no `extra_mcu` in the result.
4. Replace placeholders and set dock positions, offsets, wipers and park
   coordinates.

## 5. Final MCU map

| Section | Board | Dictionary for virtual test |
|---|---|---|
| `[mcu]` | your printer's mainboard (the snapshot is an STM32F103) | `stm32f103.dict` |
| `[mcu Hydra]` | Hydra, STM32F446 | `stm32f446.dict` |
| `[mcu toolhead]` | Tool-Lite, RP2040 — optional | `rp2040.dict` |

The dictionary must match the chip on **your** board. Read it from the firmware
you built, not from this table: an STM32F446 mainboard needs
`stm32f446.dict`.

For direct wiring, the test dictionary line is:

```
DICTIONARY stm32f103.dict Hydra=stm32f446.dict
```

With the Tool-Lite:

```
DICTIONARY stm32f103.dict Hydra=stm32f446.dict toolhead=rp2040.dict
```

## 6. Verify

Use `Virtual Testing/REAL_PRINTER.md` with the converted copy to confirm Klippy
loads it without errors, then follow the hardware commissioning steps in the
main README.

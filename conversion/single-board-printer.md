# Worked example: a kit or a new build → YUDX

Starting point: the bundled single-file configs in `Virtual Testing/examples/`.
One is a flying-gantry machine, one has a fixed gantry and a moving bed. Both
are configs for **one mainboard** and no toolhead board. Work on a copy.

This is the case with no factory toolhead MCU. A prebuilt printer whose toolhead
has its own small board is the [other worked example](prebuilt-printer.md).

## 1. Remove the stock extruder side

Delete:

- `[extruder]` and `[tmc2209 extruder]`
- `[fan]` and `[heater_fan hotend_fan]`
- `[probe]` — YUDX supplies the Omron `[probe]`

Keep `[controller_fan controller_fan]`; it cools the electronics, not the
toolhead.

## 2. Change Z homing to the YUD probe

The bundled snapshots use physical Z endstops. YUDX uses a single Omron D2F-01
switch as the Z probe; its button touches the bed and the nozzle extends below
it. Change the `[stepper_z]` endstop to:

```ini
endstop_pin: probe:z_virtual_endstop
position_min: -5
```

Keep `[quad_gantry_level]` on a flying-gantry machine or `[z_tilt]` on a fixed
gantry, `[bed_mesh]` if present, and `[safe_z_home]` — they will use the YUDX
probe. Never home Z, level or mesh with a hotend mounted: run `PARK_TOOL` and
check `TOOLCHANGER_STATUS` shows `current=T-1` first. The T0 paper method sets
the negative `[probe] z_offset`, and `position_min` must be at least as negative
as `z_offset` ([offset calibration](../docs/offset-calibration.md)).

## 3. Remove or replace stock print macros

The snapshots define `PRINT_START` and `PRINT_END`. YUDX uses `START_PRINT`
and `END_PRINT`, so the names don't clash, but the behaviour does. Remove both
stock macros. Keep any park or gantry macro you still call yourself.

Delete any `M104`/`M109` wrappers if you enable our
`optional/m104_m109_override.cfg.example`.

## 4. Add YUDX

1. Copy `toolchanger/` next to `printer.cfg`.
2. Add `[include toolchanger/*.cfg]`.
3. In `toolchanger/00_config.cfg`, keep `[mcu Hydra]`; add `[mcu toolhead]`
   only if you fitted the Tool-Lite. There is no `extra_mcu` to remove here.
4. Replace every placeholder, set dock positions, offsets, wipers and park
   coordinates. Set `variable_tool_count: 8` unless you install fewer tools.

## 5. Final MCU map

| Section | Board | Dictionary for virtual test |
|---|---|---|
| `[mcu]` | your mainboard, one board | `stm32f446.dict` in the snapshots |
| `[mcu Hydra]` | Hydra, STM32F446 | `stm32f446.dict` |
| `[mcu toolhead]` | Tool-Lite, RP2040 — optional | `rp2040.dict` |

The dictionary must match the chip on **your** board, not the snapshot. The two
bundled files happen to use an STM32F446 mainboard.

Direct wiring:

```
DICTIONARY stm32f446.dict Hydra=stm32f446.dict
```

With the Tool-Lite:

```
DICTIONARY stm32f446.dict Hydra=stm32f446.dict toolhead=rp2040.dict
```

## 6. Verify

Run `python "Printer Config Converter/check_conflicts.py" <your-copy>` — it should report
no clashes. Then follow `Virtual Testing/REAL_PRINTER.md` and the hardware
commissioning steps in the main README.

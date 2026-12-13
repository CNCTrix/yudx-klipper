# Worked example: Voron 2.4 / Trident → YUDX

Starting points: `Virtual Testing/examples/voron2_octopus/printer.cfg` and
`Virtual Testing/examples/trident_octopus/printer.cfg`. Both are single-file
configs for a BigTreeTech Octopus (STM32F446). Work on a copy.

## 1. Remove the stock extruder side

Delete:

- `[extruder]` and `[tmc2209 extruder]`
- `[fan]` and `[heater_fan hotend_fan]`
- `[probe]` — YUDX supplies the Omron `[probe]`

Keep `[controller_fan controller_fan]`; it cools the electronics, not the
toolhead.

## 2. Change Z homing to the YUD probe

The Voron snapshots use physical Z endstops (`PG6`, `PG9`, `PG10`). YUDX uses a
single nozzle-contact Omron switch as the Z probe. Change the `[stepper_z]`
endstop to:

```ini
endstop_pin: probe:z_virtual_endstop
```

Keep `[quad_gantry_level]` (Voron 2.4) or `[z_tilt]` (Trident), `[bed_mesh]`
if present, and `[safe_z_home]` — they will use the YUDX probe.

## 3. Remove or replace stock print macros

The snapshots define `PRINT_START` and `PRINT_END`. YUDX uses `START_PRINT`
and `END_PRINT`, so the names don't clash, but the behaviour does. Remove both
stock macros (Voron 2.4 also has `PARK` and `G32`; keep `G32` if you use it).

Delete any `M104`/`M109` wrappers if you enable our
`optional/m104_m109_override.cfg.example`.

## 4. Add YUDX

1. Copy `toolchanger/` next to `printer.cfg`.
2. Add `[include toolchanger/*.cfg]`.
3. In `toolchanger/00_config.cfg`, keep `[mcu Hydra]`; add `[mcu toolhead]`
   only if you fitted the Tool-Lite. The Voron has no toolhead MCU in stock
   form, so there is no `extra_mcu` to remove here.
4. Replace every placeholder, set dock positions, offsets, wipers and park
   coordinates. Set `variable_tool_count: 8` unless you install fewer tools.

## 5. Final MCU map

| Section | Board | Dictionary for virtual test |
|---|---|---|
| `[mcu]` | Octopus mainboard, STM32F446 | `stm32f446.dict` |
| `[mcu Hydra]` | Hydra, STM32F446 | `stm32f446.dict` |
| `[mcu toolhead]` | Tool-Lite, RP2040 — optional | `rp2040.dict` |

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

# Hardware configuration

Power distribution, USB routing, the Tool-Lite's CAN link, grounding and
termination are in [wiring/README.md](../wiring/README.md). This page covers
dock mounting, fans, the Z probe, nozzle offsets, stepper calibration —
everything you set on the physical machine.

## Where the docks can go

Three mounting options. `variable_dock_mount` in `00_config.cfg` tells Klipper
which one:

| Mount | What it means | `variable_dock_mount` |
|-------|-------------|-----------------------|
| **Flying gantry** | Docks ride the moving gantry; no Z height needed | `'flying_gantry'` |
| **Fixed gantry** | Gantry stays put; bed moves in Z; docks bolt to frame | `'fixed_gantry'` |
| **Frame front top** | Docks bolt to front extrusion of gantry | `'frame_front_top'` (default) |

With `flying_gantry`, dock height is not needed — the docks move with Z.
For `fixed_gantry` or `frame_front_top`, you **must** save a Z height:
`SET_DOCK_ROW X=.. Y=.. Z=.. [PITCH=..]`.

Whatever you choose, docks must clear the gantry, toolhead and umbilical through
full travel, and a docked tool must clear the bed and the part at dock height.

---

## Fans

| Fan | What it cools | Trigger | Notes |
|-----|-------------|---------|-------|
| `dock_fan_t0`…`t7` | Parked hotend | heater > 50 °C | 24 V on Micro-4 boards |
| `hotend_fan` | Mounted hotend heater | above `variable_hotend_fan_on_temp` (50 °C default), off below `variable_hotend_fan_off_temp` (45 °C default) | Runs while tool is mounted |
| `heater_fan` (Hydra only) | Hydra board | any heater active | Hydra's own fan |

Each Micro-4 board's dock fans are **24 V** — do not confuse with the Hydra's 5 V
fan rail. The Hydra's 5 V rail feeds its dock fans and LEDs; do not exceed 5 A
or backfeed it from another supply.

---

## Z probe — Omron D2F-01 microswitch

The toolhead has one Omron D2F-01 microswitch mounted on the **bottom of the
toolhead**, with the switch button facing the bed. The **button itself touches
the bed** — not the nozzle. The nozzle extends below the Omron button, so:

- Z homing, `QUAD_GANTRY_LEVEL` / `Z_TILT_ADJUST`, and `BED_MESH_CALIBRATE`
  are done **with no hotend loaded** in the toolhead.
- The Omron triggers at the same Z height regardless of which nozzle is
  loaded (or if no nozzle is loaded at all).
- Each nozzle's offsets relative to T0 are measured once with the sexball
  method and saved with `SAVE_TOOL_OFFSET`.

> **Never home Z, run `QUAD_GANTRY_LEVEL` / `Z_TILT_ADJUST`, or run
> `BED_MESH_CALIBRATE` with a hotend mounted.** The nozzle would hit the bed
> before the Omron button triggers. Run `PARK_TOOL` (or remove the tool by hand
> and run `RESET_TOOL_STATE`) and check `TOOLCHANGER_STATUS` shows
> `current=T-1` first. `START_PRINT` refuses to start with a tool mounted,
> and the `PROBE`, `PROBE_CALIBRATE` and `PROBE_ACCURACY` wrappers in
> `09_guards.cfg` refuse while a tool is mounted. The opt-in
> `optional/level_guards.cfg.example` adds the same guard to leveling and mesh
> commands; its `BED_MESH_CALIBRATE` wrapper parks a mounted tool first by
> default.

`[probe]` in `00_config.cfg` uses `^toolhead:gpio22` (Tool-Lite) or a bare mainboard
pin (direct wiring). The printer's `[stepper_z]` needs:

```ini
[stepper_z]
endstop_pin: probe:z_virtual_endstop
position_min: -5
```

Because the Omron button is above the nozzle tip, `[probe] z_offset` is
**negative** (the trigger point is below the Z=0 nozzle reference). Do **not**
use `PROBE_CALIBRATE` with a hotend loaded: it cannot work with this geometry
because the nozzle reaches the bed first. Measure the Omron-to-T0 offset once
with the T0 paper method in [offset calibration](offset-calibration.md) and set
the negative value in `[probe] z_offset`. Set `position_min` at least as
negative as `z_offset` (for example `-5`) so QGL, Z tilt and bed mesh can
descend to the trigger. Then measure the per-tool offsets on the sexball and
save them with `SAVE_TOOL_OFFSET`.

### Optional: Cartographer V4 eddy probe

The Omron section above applies to the shipped config. A Cartographer V4 can
replace it on a Fly Tool-Lite CAN build: the V4 takes 5 V from the Tool-Lite
`Probe/servo/BLTouch` header and joins the Tool-Lite CAN pair in parallel. See
[Cartographer V4 eddy probe](cartographer-v4.md) for the wiring and setup. Keep
the no-tool probing rule above, and measure the per-tool offsets on the sexball.

---

## How the latch works (and why `min_extrude_temp` is 0)

The YUDX extruder has one stepper motor that does both filament feeding and
tool changing through a **one-way bearing** in the drive gear:

- First ~3 mm of retraction: normal filament feed
- Past ~3 mm: the bearing locks, the pinion drives a rack that swings the
  extruder assembly sideways, opening the drive gears — **tool unlocks**
- Extruding clamps it back shut

This is purely mechanical and works **cold**. That's why `min_extrude_temp: 0`
on every extruder — you do not need to heat a hotend to unlatch it. The macros
heat first (`LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `FILAMENT_REMOVE`, `PRIME_LINES`)
so typed commands are warm, but the latch itself works at room temperature.

---

## Nozzle offsets

Docking is self-aligning, so nozzle offsets are small but never zero. T0 is the
reference (offsets normally stay 0); each tool keeps its own
`variable_nozzle_offset_x/y/z` in its `tool_N.cfg` and `_VARS_Tn` macro, applied by
`SET_GCODE_OFFSET` on every tool change.

Calibrate and save with:

```gcode
SAVE_TOOL_OFFSET TOOL=n X=.. Y=.. Z=..
```

The offsets are measured as the difference between each tool's toolhead
coordinates and T0's when both nozzles touch the same sexball point; they are
applied with `SET_GCODE_OFFSET` on every tool change and persisted in
`variables.cfg` (no `SAVE_CONFIG` needed). See [offset calibration](offset-calibration.md)
for the full procedure. Only one offset system may be active at a time; keep
the built-in `SAVE_TOOL_OFFSET` unless you deliberately replace it.

---

## Extruder calibration — rotation_distance

Klipper does not use "E-steps/mm." Feed is set by:

```
rotation_distance × gear_ratio × microsteps
```

The gear ratio is a hardware fact: **46:10, 21:24** — keep it as shipped.
Only `rotation_distance` is measured.

All eight tools share the **same stepper** (T1–T7 borrow it through
`SYNC_EXTRUDER_MOTION`), so you calibrate **once** in `[extruder]` in
`tool_0.cfg`. Do not copy another printer's value — measure yours:

1. Mount a tool and heat it to printing temperature.
2. `SET_PRESSURE_ADVANCE EXTRUDER=extruder ADVANCE=0`
3. Mark filament 100–150 mm above the inlet, then `M83` and `G1 E100 F300`
4. Measure how far filament actually moved
5. `new = old × (100 / measured)`
6. `SET_ROTATION_DISTANCE EXTRUDER=extruder DISTANCE=<new>`
7. Save in `tool_0.cfg` and re-save pressure advance

Background: [Klipper extruder calibration guide](https://www.klipper3d.org/Config_Reference.html#extruder)

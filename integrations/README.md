# Optional integrations

These are **opt-in**. The core package needs none of them, and nothing here
changes tool changing unless you enable it. Each one wants extra hardware or an
external GPL-3.0 project.

## 1. KAMP adaptive bed mesh — recommended

[KAMP](https://github.com/kyleisah/Klipper-Adaptive-Meshing-Purging), GPL-3.0,
probes only the area the print uses. It works with the YUDX Omron probe, which
is already configured as Klipper's `[probe]` on `toolhead:gpio22`.

**Why the Omron works for KAMP:** The Omron button is mounted on the bottom of
the toolhead and touches the bed directly. It triggers at the same Z height
regardless of which nozzle is loaded, so KAMP gets a consistent bed reference
without per-nozzle probe offsets.

You need KAMP on the host (its `KAMP_Settings.cfg` and `Adaptive_Meshing.cfg`,
installed as KAMP says), `[exclude_object]` in `printer.cfg`, and object labels
in the slicer (OrcaSlicer: **Label objects**, or `EXCLUDE_OBJECT_DEFINE` in the
G-code).

In `printer.cfg`:

```ini
[exclude_object]

[include KAMP/KAMP_Settings.cfg]
[include KAMP/Adaptive_Meshing.cfg]
```

In the slicer's start G-code, add `ADAPTIVE_MESH=1` to `START_PRINT`:

```text
START_PRINT BED_TEMP=... INITIAL_TOOL=0 ADAPTIVE_MESH=1
```

`START_PRINT` then calls `BED_MESH_CALIBRATE` when `ADAPTIVE_MESH=1` and KAMP is
loaded, and `BED_CALIBRATION` when that macro exists instead. No package file is
overwritten. Do not load another macro that defines `BED_MESH_CALIBRATE` at the
same time: Klipper reports a duplicate macro name.

`[exclude_object]` alone is harmless without KAMP, and the conversion tools
ignore it. The bundled test base config already has it.

## 2. Per-tool pressure advance — built in

No external project. `toolchanger/06_maintenance.cfg` holds `_TCH_PA` with
`variable_pa_t0` … `variable_pa_t7`, `SET_TOOL_PA TOOL=n ADVANCE=0.04`, and
`_APPLY_TOOL_SETTINGS`, which runs from `variable_cmd_after_docking` after every
change and applies the saved value to the right `[extruderN]`. The values are
saved in `variables.cfg` and restored at startup; tune each hotend on a real
print, because filament and hotends differ.

## 3. Per-tool motion and runout sensors — hardware optional

Use `optional/filament_motion.cfg.example` only if **every** tool has its own
sensor, **inline before the shared extruder**. One sensor at the extruder or the
hotend cannot tell which tool ran out.

The example defines eight `[filament_motion_sensor]` sections, enables only the
mounted tool's after a change, disables the other seven so a parked spool cannot
pause a print, provides `TOGGLE_FILAMENT_SENSORS ENABLE=1|0` to switch every
sensor at once, and gives `_TCH_FILAMENT_RUNOUT` as a hook to override. Copy it
into your install folder (`toolchanger/` by default) as a `.cfg` file so the
wildcard includes it - one `[include ...]` line instead also works, not both -
and replace
`Hydra:SW1` … `Hydra:SW8` with real pins; with dock hall sensors, pick different
ones. It starts with `pause_on_runout: False` so you can test the wiring; switch
to `True` once the sensor triggers correctly.

## Licence note

KAMP is GPL-3.0, as is this package. We **link** to it and keep only our two-line
hook. If you copy its files onto a printer, keep its licence and credit the
author.

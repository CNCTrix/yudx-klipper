# Optional integrations

These are **opt-in**. The core YUDX package does not require any of them.
Each one either needs extra hardware or an external GPL-3.0 project. Nothing
here changes basic tool changing unless you enable it.

## 1. KAMP adaptive bed mesh — recommended

[KAMP](https://github.com/kyleisah/Klipper-Adaptive-Meshing-Purging) is a
GPL-3.0 Klipper project that probes only the area the print actually uses. It
works with the YUDX Omron probe.

### Requirements

- KAMP installed on the host (KAMP's own `KAMP_Settings.cfg` and
  `Adaptive_Meshing.cfg`, installed per its instructions)
- `[exclude_object]` in `printer.cfg`
- Slicer object labels enabled (OrcaSlicer: **Label objects** / `EXCLUDE_OBJECT_DEFINE` in the G-code)

### Enable

In `printer.cfg`:

```ini
[exclude_object]

[include KAMP/KAMP_Settings.cfg]
[include KAMP/Adaptive_Meshing.cfg]
```

In OrcaSlicer Machine start G-code, add `ADAPTIVE_MESH=1` to `START_PRINT`:

```text
START_PRINT BED_TEMP=... INITIAL_TOOL=0 ADAPTIVE_MESH=1
```

`START_PRINT` now checks for a `BED_MESH_CALIBRATE` macro. When
`ADAPTIVE_MESH=1` and KAMP is loaded, it calls that macro; otherwise it uses
`BED_CALIBRATION` if present. No YUDX file is overwritten.

Do not load any other macro that defines `BED_MESH_CALIBRATE` at the same
time — Klipper will report a duplicate macro name.

## 2. `exclude_object` — required for KAMP

Add this to `printer.cfg`:

```ini
[exclude_object]
```

It is harmless without KAMP and is also ignored by the conversion tools. The
bundled virtual-test base config already includes it.

## 3. Per-tool pressure advance — already built in

No external project is needed. `toolchanger/06_maintenance.cfg` has:

- `_TCH_PA` with `variable_pa_t0` … `variable_pa_t7`
- `SET_TOOL_PA TOOL=n ADVANCE=0.04`
- `_APPLY_TOOL_SETTINGS`, called from `variable_cmd_after_docking` after
  **every** tool change, which applies the saved value to the correct
  `[extruderN]`

Assignments are saved in `variables.cfg` and restored on startup. Tune each
hotend with a real print; values are per-tool because filament and hotends
differ.

## 4. Per-tool filament motion / runout sensors — hardware optional

Use `optional/filament_motion.cfg.example` only if **every** tool has its own
sensor placed **inline in the filament path before the shared extruder**. A
single sensor at the extruder or at the hotend cannot tell which tool ran out.

The example:

- defines eight `[filament_motion_sensor]` sections, one per tool
- enables only the mounted tool's sensor after every change
- disables the other seven so a parked spool cannot pause a print
- provides `_TCH_FILAMENT_RUNOUT` as a hook; override it for a custom action

Rename the file to `.cfg`, add an explicit `[include ...]` to `printer.cfg`,
and replace `Hydra:SW1` … `Hydra:SW8` with your real GPIO pins. If you also use
dock hall sensors, pick different pins.

Start with `pause_on_runout: False` in the example so you can test the wiring;
switch to `True` only after confirming the sensor triggers correctly.

## Licence note

KAMP is GPL-3.0, as is this package. We **link** to KAMP and include only our
own two-line hook; we do not copy KAMP's code. If you copy KAMP files onto a
printer, keep its licence and credit the author.

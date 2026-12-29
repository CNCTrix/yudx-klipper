# Nozzle Offset Calibration

The YUDX changer needs **two separate calibrations**. They measure different
things and are stored in different places:

| Calibration | What it measures | Where it is stored |
|---|---|---|
| **Machine Z reference** | Omron trigger height relative to the T0 nozzle tip, plus the gantry and bed reference | `[probe] z_offset` in the installed `toolchanger/00_config.cfg`, plus any bed mesh you save in Klipper |
| **Per-hotend offsets** | T1–T7 X/Y/Z positions relative to T0, measured on the YUDX sexball | `variables.cfg`, through `SAVE_TOOL_OFFSET` |

T0 is the reference tool. Its per-hotend offsets stay 0; T1–T7 are measured
relative to T0 and inherit the machine Z reference. Both sets of values
persist across restarts.

---

## Warning: no hotend during Z homing or probing

> **Never home Z, run `QUAD_GANTRY_LEVEL` / `Z_TILT_ADJUST`, or run
> `BED_MESH_CALIBRATE` with a hotend mounted.** The Omron button is above the
> nozzle tip, so with a tool loaded the nozzle hits the bed before the switch
> triggers. The same applies on startup and after a restart.

Before any Z homing, leveling or mesh:

- Run `PARK_TOOL` to dock a mounted tool, or remove it by hand and run
  `RESET_TOOL_STATE`.
- Check `TOOLCHANGER_STATUS`: with no tool mounted it shows `current=T-1`.
- `START_PRINT` refuses to start while a tool is mounted, so it cannot home,
  level or mesh with a hotend loaded.
- `PROBE`, `PROBE_CALIBRATE` and `PROBE_ACCURACY` also refuse while a tool is
  mounted.

---

## How the Omron probe works

The YUDX toolhead has one Omron D2F-01 microswitch mounted on the **bottom of
the toolhead**, with the switch button facing the bed. The **button itself
touches the bed** — not the nozzle.

- The Omron triggers at the **same Z height regardless of which nozzle is
  loaded** (or if no nozzle is loaded at all).
- The nozzle extends **below** the Omron button. That is why you cannot home Z
  or probe with a hotend mounted — the nozzle would hit the bed before the
  switch triggers.
- Z homing, QGL / bed tilt, and bed mesh are done **with no hotend loaded**,
  using the Omron as the bed reference.

Because the button is above the T0 nozzle tip, the `[probe] z_offset` value is
**negative**. Klipper reports `Z = z_offset` at the moment the probe triggers,
with `Z = 0` meaning the T0 nozzle tip is on the bed. When the button touches
the bed, the T0 nozzle would sit that distance **below** the bed, so the
reported value is negative. Measure the positive paper distance and store it
with a minus sign.

---

## Step 1: Home, level and mesh (no hotend loaded)

Do this every time the machine starts, before loading any tool. `START_PRINT`
runs the same sequence automatically.

With **no hotend in the toolhead** (`TOOLCHANGER_STATUS` shows `current=T-1`):

1. Home X and Y: `G28 X Y`
2. Home Z on the Omron: `G28 Z` — the Omron button touches the bed. With the
   shipped `z_offset: 0.0`, Z reads 0.0 at the trigger. With a negative
   `z_offset` already set, Z reads that negative value at the trigger; that is
   expected.
3. Level: `QUAD_GANTRY_LEVEL` (flying gantry) or `Z_TILT_ADJUST` (fixed gantry
   / moving bed). These run again at the start of every print.
4. Build the bed mesh: `BED_MESH_CALIBRATE`.

Do not save the mesh with `SAVE_CONFIG` yet. Measure `[probe] z_offset` in
Step 3 first, then rebuild the mesh and save it so the saved mesh belongs to
the final offset.

The machine now knows where the bed is relative to the Omron button, but it
does not yet know where the T0 nozzle tip is.

---

## Step 2: Check `[stepper_z]` before calibrating Z

In the printer's own `[stepper_z]` section, set both lines:

```ini
[stepper_z]
endstop_pin: probe:z_virtual_endstop
position_min: -5
```

`position_min` must be **at least as negative as your `z_offset`** (more
negative allows lower travel). With a negative `z_offset`, the Omron trigger
sits below Z=0; if `position_min` stays at 0, `QUAD_GANTRY_LEVEL`,
`Z_TILT_ADJUST` and `BED_MESH_CALIBRATE` cannot descend far enough to trigger
the Omron. `-5` covers offsets down to -5 mm; use a larger negative number if
your measured offset is more negative than that.

Do not use `PROBE_CALIBRATE` for this probe. It expects a probe that triggers
before the nozzle reaches the bed; with the Omron above the nozzle, a loaded
hotend hits the bed first. The paper method below replaces it.

---

## Step 3: Probe z_offset — Omron to T0 nozzle (done once)

Make sure the dock row is already calibrated (see [Step 7 — Find where the
docks are](getting-started-step-07.md)) so `T0` can
pick up T0.

1. In your installed `toolchanger/00_config.cfg`, confirm `[probe]` has
   `z_offset: 0.0` for the first measurement. Restart Klipper if you changed
   it.
2. With **no tool mounted**, home X/Y and Z on the Omron:
   `G28 X Y`, then `G28 Z`. Z reads 0.0 at the Omron trigger.
3. Raise to a safe working height, for example `G0 Z20 F300`.
4. Mount T0 with `T0`. Put a sheet of paper on the bed under the T0 nozzle
   (use the Move panel or small `G0 Z...` steps). Lower slowly until the
   nozzle just drags on the paper. Stop and record the displayed Z as
   `Z_touch` (it is positive, for example `2.4`).
5. Park T0 with `PARK_TOOL`.
6. In your installed `toolchanger/00_config.cfg`, set `[probe] z_offset` to the
   **negative** of that reading:

   ```ini
   [probe]
   z_offset: -2.4
   ```

   If you already have a non-zero `z_offset` and are re-measuring, use
   `new_z_offset = old_z_offset - Z_touch` instead (ignoring paper thickness).
7. Save the file and run `FIRMWARE_RESTART`. With no tool mounted, home (`G28`)
   and run the Step 1 leveling and mesh once so the saved mesh uses the new
   `z_offset`. If you use a saved mesh, run `BED_MESH_PROFILE SAVE=default`
   (if your printer needs it) and `SAVE_CONFIG` now. `SAVE_CONFIG` writes
   pending Klipper config changes (such as the mesh); it does not write
   `variables.cfg` and does not save a hand edit to `[probe] z_offset`.

The paper adds about 0.1 mm. Fine-tune the first layer with your slicer's Z
offset, or trim one nozzle's saved Z offset with
`SET_TOOL_Z_ADJUST TOOL=n DELTA=...`. `SET_TOOL_Z_ADJUST` changes the per-tool
offset, not the machine `z_offset`. Do not change the sign or re-run
`PROBE_CALIBRATE`.

Check the new value: with no tool mounted, `G28 Z` should trigger on the Omron
and show the negative `z_offset`. Moving to `G0 Z0` lifts the carriage by the
offset so that T0's nozzle is at bed height.

This is measured **once**. It does not change unless you remount T0 or change
the Omron position.

---

## Step 4: Nozzle offsets — sexball method (T1–T7 relative to T0)

With the machine homed, leveled and the Omron Z reference in place, T0 remains
the reference tool. Raise to a safe height (for example `G0 Z20 F300`) before
picking up any tool.

1. Install the sexball on the bed at a fixed position.
2. Mount T0 with `T0`, then jog the carriage until the T0 nozzle just touches
   the reference point on the top of the sexball. Record the displayed toolhead
   coordinates as `X0`, `Y0`, `Z0`. T0 stays the zero reference (its saved
   offsets remain 0, 0, 0).
3. Mount T1 with `T1`. If T1 already has saved offsets (when re-measuring),
   clear them first with `SAVE_TOOL_OFFSET TOOL=1 X=0 Y=0 Z=0`, then re-select
   it (`T0`, then `T1`) so the old offset does not shift the coordinates you
   read. Jog until the T1 nozzle just touches the **same** point on the sexball,
   and record `X1`, `Y1`, `Z1`.
4. The offsets are the differences between the toolhead coordinates that put
   each nozzle on the same point:

   ```
   offset_x = X1 - X0
   offset_y = Y1 - Y0
   offset_z = Z1 - Z0
   ```

   For example, if T0 touched the sexball at `X0=100.0 Y0=200.0 Z0=10.0` and
   T1 touched it at `X1=98.8 Y1=200.0 Z1=10.3`, save
   `X=-1.2 Y=0 Z=0.3`. Those numbers are passed to `SET_GCODE_OFFSET` on every
   tool change. A T1 nozzle that sits to the right of T0 needs a negative X
   offset; a T1 nozzle that sits lower than T0 needs a positive Z offset.
5. Save that tool:

   ```
   SAVE_TOOL_OFFSET TOOL=1 X=-1.2 Y=0 Z=0.3
   ```

   Always pass all three axes; an axis you leave out is saved as 0.
6. Repeat for tools 2–7, clearing any old saved offsets before measuring as in
   step 3. On a fresh install the saved offsets are all 0, so the displayed
   coordinates are the toolhead coordinates.

`SAVE_TOOL_OFFSET` writes the values to `_VARS_Tn.nozzle_offset_x/y/z` and
persists them to `variables.cfg` through `SAVE_VARIABLE`. They are restored on
startup; `SAVE_CONFIG` is not used for tool offsets.

---

## How Klipper uses the calibrations during printing

1. **Startup, with no tool mounted:** `START_PRINT` homes X/Y/Z on the Omron,
   runs `QUAD_GANTRY_LEVEL` / `Z_TILT_ADJUST`, and builds the bed mesh. The
   mesh and `[probe] z_offset` place T0's nozzle coordinate at bed height.
2. **Load the first tool:** `START_PRINT` heats and mounts the initial tool.
   `CHANGE_TOOL` applies that tool's saved `nozzle_offset_x/y/z` with
   `SET_GCODE_OFFSET`.
3. **Later tool changes:** `T1`…`T7` dock the mounted tool, pick up the new
   tool, and apply its saved offsets the same way. T0 is the reference, so
   T1–T7 inherit the Omron machine reference plus their own sexball offsets. No
   re-homing or re-probing is needed between tool changes.

The bed mesh and `[probe] z_offset` are the machine reference; the sexball
offsets only describe the difference between each tool and T0.

---

## Applying and saving offsets

Once you have measured X, Y, and Z offsets for each tool:

```gcode
# Example: T1's toolhead was X=-1.2 and Z=+0.3 from T0 when both nozzles
# touched the same sexball point.
SAVE_TOOL_OFFSET TOOL=1 X=-1.2 Y=0 Z=0.3
```

`SAVE_TOOL_OFFSET` stores the values in `variables.cfg` and updates
`_VARS_Tn`. It does not move the machine and does not apply a new offset to the
currently mounted tool until the next tool change (or the command below).

To apply an offset to the currently mounted tool immediately:

```gcode
SET_GCODE_OFFSET X=-1.2 Y=0 Z=0.3 MOVE=1
```

`SET_GCODE_OFFSET` has no `TOOL` argument; it always applies to the mounted
tool. `SAVE_CONFIG` saves pending Klipper configuration changes (for example a
saved bed mesh profile). It does not save `variables.cfg` and is not needed
after `SAVE_TOOL_OFFSET`.

---

## Verifying offsets

First confirm the probe offset: with **no tool mounted**, run `G28 Z`. Z should
display the negative `z_offset` at the Omron trigger. Do not run `G28` with a
tool mounted.

Then check every tool's nozzle height at the same point:

1. With no tool mounted, home the printer (`G28`). Raise to a safe height (for
   example `G0 Z20 F300`), then mount T0 with `T0`. Z at the Omron trigger may
   be negative.
2. Place a thin sheet of paper on the bed. Lower T0 slowly until the nozzle
   just touches the paper and record the displayed Z.
3. Park T0 with `PARK_TOOL`. Mount T1 with `T1` and lower to the same XY point
   until it just touches the paper. With T1's offsets applied, the displayed Z
   should match T0's within paper tolerance.
4. Repeat for tools 2–7, parking each tool before mounting the next. Never home
   Z or run leveling/mesh while a tool is mounted.

`TOOLCHANGER_STATUS` lists each tool's saved offsets. After a restart, the same
values should still be shown, which confirms they were saved in
`variables.cfg`.

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Probe fails to trigger or `Move out of range` during QGL / mesh | `position_min` is not below the negative `z_offset` | Set `position_min` in `[stepper_z]` at least as negative as `z_offset` (for example `-5`) |
| Nozzle crashes before Omron triggers | Hotend loaded during Z homing, QGL / Z tilt or bed mesh | Park the tool with `PARK_TOOL`; `START_PRINT` also refuses if a tool is mounted |
| Z shows a negative number at home | Normal for the Omron above the nozzle | Keep the negative `z_offset`; `G0 Z0` lifts to T0 bed height |
| Tool changes slightly off-center | Dock row not calibrated | Run `SET_DOCK_ROW` first ([Step 7](getting-started-step-07.md)) |
| Offset changes after restart | `SAVE_TOOL_OFFSET` was not run | Re-run `SAVE_TOOL_OFFSET` and check `variables.cfg` is the file Klipper loads |
| Offset drifts over time | Mechanical looseness in dock | Tighten dock mounting |
| Offset differs between heat-up cycles | Thermal expansion | Re-check at printing temperature and trim with `SET_TOOL_Z_ADJUST` |
| `PROBE_CALIBRATE` cannot be used | Omron sits above the nozzle | Use the T0 paper method in Step 3 instead |

---

## Related documents

- [Start here](getting-started.md) — full build and installation steps
- [First tool change](first-change.md) — testing docks after offset calibration
- [Hardware validation](validation.md) — measuring and validating the full system
- [Hardware configuration](hardware.md) — Omron probe mount, docks, fans

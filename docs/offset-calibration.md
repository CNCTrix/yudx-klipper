# Nozzle Offset Calibration

Each nozzle in the YUDX changer sits at a slightly different height relative to its dock. After you install all eight hotends, you must measure each nozzle's offset relative to tool 0 (the reference tool) and save it in Klipper so tool changes land at the same XYZ position.

You only need to calibrate once per hotend. The values persist across restarts via `save_variables`.

---

## How the Omron probe works

The YUDX toolhead has one Omron D2F-01 microswitch mounted on the **bottom of the toolhead**, with the switch button facing the bed. The **button itself touches the bed** — not the nozzle. This means:

- The Omron triggers at the **same Z height regardless of which nozzle is loaded** (or if no nozzle is loaded at all).
- The nozzle extends **below** the Omron button, so you **cannot** home Z with a hotend loaded — the nozzle would hit the bed before the switch triggers.
- Z homing, QGL / bed tilt, and bed mesh are done **with no hotend loaded**, using the Omron as the bed reference.

---

## Full calibration sequence

Do these steps in order, once per machine setup.

### Step 1: Machine reference (no hotend loaded)

With **no hotend in the toolhead**:

1. Home X and Y: `G28 X Y`
2. Home Z on the Omron: `G28 Z` — the Omron button touches the bed, setting `Z = 0` at the Omron trigger point.
3. Level: `QUAD_GANTRY_LEVEL` (flying gantry) or `Z_TILT_ADJUST` (fixed gantry / moving bed).
4. Build the bed mesh: `BED_MESH_CALIBRATE`.
5. `SAVE_CONFIG` — locks in the probe offset and mesh.

The machine now knows where the bed is relative to the toolhead, but it does not yet know where any specific nozzle tip is.

### Step 2: Probe z_offset — Omron to T0 nozzle (done once)

1. **Mount T0** in the toolhead.
2. Lower Z slowly until the **T0 nozzle tip** just touches the bed (use the paper method: slight resistance on a sheet of paper). Record that Z.
3. That Z value is the **probe z_offset** — the distance from the Omron trigger point to T0's nozzle tip.
4. In your printer config `[probe]` section, set `z_offset` to that value.
5. `SAVE_CONFIG`.

This is measured **once**. It does not change unless you remount T0 or change the Omron position.

### Step 3: Nozzle offsets — sexball method (T1–T7 relative to T0)

With the bed mesh saved and T0 still mounted:

1. Install the sexball on the bed at a known position.
2. Mount T0. Lower the nozzle until it just touches the top of the sexball. Record this Z as T0's reference (offset = 0).
3. Mount T1. Lower the nozzle until it just touches the sexball at the same position. Record this Z.
4. `offset_z = Z_tool1 - Z_tool0`
5. `SAVE_TOOL_OFFSET TOOL=1 Z=<offset_z>`
6. Repeat for tools 2–7.

XY offsets: move each tool until the nozzle touches the side of the sexball at the same horizontal position, then measure the X/Y offset from T0's position. Save with `SAVE_TOOL_OFFSET TOOL=n X=.. Y=.. Z=..`.

### Step 4: Save everything

```
SAVE_CONFIG
```

All values now live in `variables.cfg` and persist across restarts.

---

## How Klipper uses it during printing

```
Z_target = bed_mesh_height + probe_z_offset (T0) + tool_offset_N
```

- **bed_mesh_height**: from the mesh built with the Omron (machine reference, no hotend).
- **probe_z_offset**: measured once with T0 loaded — how far T0's nozzle sits below the Omron trigger.
- **tool_offset_N**: sexball offset for whichever tool is loaded (T0 = 0, T1–T7 measured relative to T0).

When you run `T1`:
1. Klipper parks T0.
2. Picks up T1.
3. Applies `mesh + probe_z_offset + sexball_offset_T1`.
4. The nozzle lands at the correct height.

No re-homing, no re-probing between tool changes.

---

## Applying and saving offsets

Once you have measured X, Y, and Z offsets for each tool:

```bash
# Example: tool 1 is 1.2 mm to the right and 0.3 mm lower than tool 0
SAVE_TOOL_OFFSET TOOL=1 X=1.2 Y=0 Z=-0.3
```

Offsets are stored in `variables.cfg` and persist across restarts.

To apply a previously saved offset immediately (without restarting Klipper):

```bash
SET_GCODE_OFFSET TOOL=1 X=1.2 Y=0 Z=-0.3 MOVE=1
```

---

## Verifying offsets

After calibrating all tools:

1. Home the printer: `G28`
2. Pick up tool 0: `T0`
3. Move to dock 1 position: `G0 X10 Y=200 Z=200` (or your dock 1 coordinates)
4. Pick up tool 1: `T1`
5. The nozzle should sit at exactly the same X/Y/Z as tool 0 did when it was docked. If it's offset, re-measure that tool's offset.

**Visual check:** Place a thin piece of paper on the bed. Move each tool down until it just touches the paper. All eight nozzles should touch the paper at the same Z height.

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Tool changes slightly off-center | Dock row not calibrated | Run `SET_DOCK_ROW` first |
| Offset changes after restart | `SAVE_TOOL_OFFSET` not run | Re-run and save |
| Offset drifts over time | Mechanical looseness in dock | Tighten dock mounting |
| Offset differs between heat-up cycles | Thermal expansion | Measure at printing temperature |
| Nozzle crashes before Omron triggers | Hotend loaded during Z homing | Home Z with no hotend loaded |

---

## Related documents

- [Start here](getting-started.md) — full build and installation steps
- [First tool change](first-change.md) — testing docks after offset calibration
- [Hardware validation](validation.md) — measuring and validating the full system
- [Hardware configuration](hardware.md) — Omron probe mount, docks, fans

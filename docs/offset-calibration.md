# Nozzle Offset Calibration

Each toolhead in the YUDX changer sits at a slightly different position. After you install all eight hotends, you must measure each nozzle's offset relative to tool 0 (the reference tool) and save it in Klipper so tool changes land at the same XYZ position.

You only need to calibrate once per hotend. The values persist across restarts via `save_variables`.

---

## Prerequisites

Before calibrating offsets:

- [ ] All eight hotends are mounted and wired
- **Step 8** of [Start here](getting-started.md) is complete: `SET_DOCK_ROW X=.. Y=.. Z=.. [PITCH=..]` has been run, so all eight dock positions are known
- Each tool can be picked up and docked reliably (`TOOLCHANGE_DEMO SAMPLES=5` works)
- The bed is level and homed (`G28`)

---

## Method 1: Axiscope (camera under nozzle) — XY calibration

**Best for:** Precise XY measurement without touching the nozzle.

The Axiscope is a camera mounted under the nozzle looking down at the bed. You move the tool to a known mark on the bed, read the pixel coordinates, then move another tool to the same pixel position. The difference between the two tool positions is the XY offset.

### Procedure

1. Mount the Axiscope camera under tool 0's nozzle.
2. Home the printer: `G28`
3. Move tool 0 so the nozzle is centered over a known point on the bed (e.g., a printed crosshair or the edge of a fiducial mark). Record this position: `X0, Y0`.
4. Remove tool 0 and mount tool 1.
5. Move tool 1 so its nozzle is centered over the **same** mark. Record this position: `X1, Y1`.
6. Calculate the offset:
   - `offset_x = X1 - X0`
   - `offset_y = Y1 - Y0`
7. Save the offset:
   ```bash
   SAVE_TOOL_OFFSET TOOL=1 X=<offset_x> Y=<offset_y> Z=0
   ```
8. Repeat for tools 2–7, always measuring against tool 0 (or against the previous tool if you prefer chained measurements, but measuring all against T0 is less error-prone).

---

## Method 2: Omron micro switch in toolhead — Z zeroing

**Best for:** Fast, repeatable Z zeroing without touching the bed.

The YUDX toolhead includes an Omron D2F-01 microswitch on the nozzle. When the nozzle touches a flat surface, the switch triggers. You can use this to set Z zero for each tool without touching the bed with the nozzle itself.

### Procedure

1. With tool 0 mounted, home the printer: `G28`
2. Move tool 0 down until the Omron switch triggers (the probe pin goes high). Record this Z position as tool 0's Z zero.
3. Save tool 0's Z offset (normally 0, since T0 is the reference):
   ```bash
   SAVE_TOOL_OFFSET TOOL=0 X=0 Y=0 Z=0
   ```
4. Mount tool 1. Move it down until its Omron switch triggers. Record this Z position.
5. Calculate the offset: `offset_z = Z_tool1 - Z_tool0`
6. Save it:
   ```bash
   SAVE_TOOL_OFFSET TOOL=1 X=0 Y=0 Z=<offset_z>
   ```
7. Repeat for tools 2–7.

---

## Method 3: Bed touch method — Z zeroing without Omron switch

**Best for:** Printers without a reliable Omron switch, or when you want to verify the Omron reading.

Instead of using the Omron switch, you physically touch the nozzle tip to the bed and use that as Z zero.

### Procedure

1. Home the printer: `G28`
2. Mount tool 0. Move Z down slowly in 0.1 mm increments until the nozzle just touches the bed (you feel slight resistance or see the paper grip if using paper feeler method).
3. Record this Z position as tool 0's Z zero (normally `Z=0`).
4. Mount tool 1. Move Z down until its nozzle just touches the bed at the same XY position.
5. Calculate the offset: `offset_z = Z_tool1 - Z_tool0`
6. Save:
   ```bash
   SAVE_TOOL_OFFSET TOOL=1 X=0 Y=0 Z=<offset_z>
   ```
7. Repeat for tools 2–7.

**Tip:** Use a thin piece of paper between the nozzle and bed. When you feel slight resistance when moving the paper, the nozzle is at bed level. Be consistent — always use the same paper thickness and pressure.

---

## Method 4: Sexball method — per-nozzle calibration

**Best for:** Maximum precision when you have access to the YUDX sexball calibration tool (a steel ball with a known diameter that sits in a socket on the bed).

The sexball method uses a precision ball as a fixed reference point. Each tool touches the ball, and you measure how far each nozzle is from the ball surface.

### Procedure

1. Install the sexball on the bed at a known position.
2. Mount tool 0. Move the nozzle down until it just touches the top of the sexball. Record this Z position.
3. Calculate each subsequent tool's offset relative to tool 0:
   ```bash
   offset_z = Z_toolN - Z_tool0
   ```
4. Save:
   ```bash
   SAVE_TOOL_OFFSET TOOL=n X=0 Y=0 Z=<offset_z>
   ```
5. Repeat for tools 1–7.

For XY offset with sexball: move each tool until the nozzle touches the side of the ball at the same horizontal position, then measure the X/Y offset from tool 0's position.

---

## Method 5: Paper feeler method (alternative)

**Best for:** Quick, no-special-equipment calibration.

1. Put a piece of standard printer paper (~0.1 mm thick) on the bed.
2. Mount tool 0. Move Z down until you feel slight resistance when sliding the paper. This is Z=0 for tool 0.
3. Mount tool 1. Move Z down until you feel the same resistance on the paper.
4. The difference in Z is your offset. Save it.
5. Repeat for all tools.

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

---

## Related documents

- [Start here](getting-started.md) — full build and installation steps
- [First tool change](first-change.md) — testing docks after offset calibration
- [Hardware validation](validation.md) — measuring and validating the full system
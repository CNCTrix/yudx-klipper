# Hardware and calibration

Power distribution, USB routing, the Tool-Lite's one CAN link, grounding and
termination are in [wiring/README.md](../wiring/README.md). This page covers fans,
the Z probe and the two calibrations you run on the machine. Every heater board
is on USB; CAN appears only on the carriage, and only when a Fly Tool-Lite is
fitted.

## Where the docks can go

Three mountings are supported. They differ in one thing the macros must know:
whether the docks move with the gantry in Z. `variable_dock_mount` in
`_TOOLHEAD_CFG` (`00_config.cfg`) selects the one your machine has.

1. **On the flying gantry** (`variable_dock_mount: 'flying_gantry'`). The docks
   ride the moving gantry, so the head and the dock are always level: no Z move
   before docking, and the row needs only X, Y and the pitch. A saved dock
   height is ignored.
2. **On the frame of a fixed-gantry printer**
   (`variable_dock_mount: 'fixed_gantry'`). The gantry does not move and the bed
   moves in Z, so the docks bolt to the frame at the row's height, which is
   absolute and required: `SET_DOCK_ROW X=… Y=… Z=… [PITCH=…]`.
3. **On the front of the frame, near the top** (`variable_dock_mount:
   'frame_front_top'`, the shipped default). StealthChanger-style: the docks
   hang on the front extrusion of a flying-gantry printer, clear of the gantry's
   travel. The docks are fixed to the frame, so the height is absolute and
   required, exactly as in option 2.

Options 2 and 3 run the same motion; only the place differs. On the command
line, `--dock-style gantry` is option 1, `--dock-style fixed` is option 2, and
option 3 is `--dock-mount frame_front_top`, which wins over the style.
`--dock-z` sets the height for options 2 and 3 and is ignored for option 1;
without it the copy loads, but tool changes are refused until
`SET_DOCK_ROW Z=...` runs. Dock 1's X/Y and the pitch are measured the same way
in all three ([Start here](getting-started.md), step 8).

Whatever you pick, the docks must clear the gantry, the toolhead and the
umbilical through full travel, and a docked tool must clear the bed and the part
at dock height.

## Fans

| Fan | Trigger | Notes |
|---|---|---|
| `dock_fan_t0..t7` (Hydra) | that tool's heater > 50 °C | Cools the parked hotend. One 5 V 2-wire fan per dock (no tach); set the Hydra output's voltage selector to 5 V. |
| `hotend_fan` (toolhead) | the **mounted** tool's heater > 50 °C | Driven by `_TCH_HOTEND_FAN_TICK` (45 °C hysteresis, 2 s poll). Parked hotends use their own dock fan. 24 V. |
| `hydra_fan` (Hydra) | any heater active | Provisional — confirm with Pulsar3D whether the board needs forced cooling; the tach lines are commented out. |

The Hydra's 5 V rail is rated 5 A. Eight dock fans (~1 A) plus one lit LED
(~60 mA) leave several amps spare; check the real currents, mind startup inrush,
and never backfeed that rail from another supply.

On the four Micro 4 boards the dock fans are **24 V** fans on that board's
`FAN0`/`FAN1`, so the 5 V rail and its voltage selector apply to the Hydra only.
Each board's own 5 V rail feeds its two chained dock LEDs.

## Z zero, leveling and bed mesh

The **Omron D2F-01 microswitch** under the fan shroud is the Z probe, triggered
by nozzle contact. It provides Z homing, QGL / `Z_TILT_ADJUST` and
`BED_MESH_CALIBRATE`; no inductive, BLTouch-style or eddy probe is fitted.

`[probe]` in `00_config.cfg` defines it (`^toolhead:__PROBE_PIN__` with a
Tool-Lite, a bare mainboard pin with none; normally closed with a pull-up, no
inversion). The printer's own `[stepper_z]` needs
`endstop_pin: probe:z_virtual_endstop`; `printer_snippet.cfg` has the lines.
Calibrate with `PROBE_CALIBRATE`. One switch serves all eight nozzles because
`Tn` applies its own offsets. A `#226` hall sensor is optional and these macros
do not act on it ([Interfaces](interfaces.md) lists what is implemented and what
is not); it is not a bed probe.

## How the latch works, and why `min_extrude_temp` is 0

No second motor releases a head. The same stepper drives filament and tool
change through a **one-way bearing in the drive gear**: the first ~3 mm of
retraction is normal, then the bearing locks and the pinion drives a rack that
swings the extruder open. Extruding clamps it shut. That is why
`variable_extruder_open_dist` is 5 mm and `variable_extruder_close_dist` 6 mm,
and why a deep retract (`UNLOAD_FILAMENT`, `FILAMENT_REMOVE`) can release the
tool.

All of that is mechanical, so it works cold. `min_extrude_temp` guards
*extrusion*, not the latch, so the extruders ship with it at 0; otherwise every
cold change had to heat a hotend to 170 °C first. The cost: Klipper no longer
stops a manual `G1 E…` at room temperature. The macros heat first
(`LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `FILAMENT_REMOVE`, `PRIME_LINES`), so only
typed commands are affected.

## Nozzle offsets

Docking is self-aligning, so offsets are small but never zero. T0 is the
reference; each `_VARS_Tn` carries `variable_nozzle_offset_x/y/z`, applied by
`SET_GCODE_OFFSET` on every change (and re-applied after the change restores the
gcode state — see `01_core.cfg`).

Calibrate by hand with `SAVE_TOOL_OFFSET` and `SET_TOOL_Z_ADJUST`, or align the
docks first with `TOOL_ALIGN_START` / `TOOL_ALIGN_DONE`. Assisted options, none
of which is wired into the active config:

| Tool | Measures | Notes |
|---|---|---|
| [Axiscope](https://github.com/nic335/Axiscope) | XY (and Z with a switch) | Camera under the nozzle with a crosshair; captures T0, then computes each tool's offset. Needs Klipper Tool Changer, Moonraker, a camera. Conflicts with `probe_multi_axis`, so enable one of the two hooks in `optional/calibration.cfg.example`. |
| [Nudge](https://github.com/zruncho3d/nudge) | XY and Z | Low-cost printable contact probe; single-microstep XY, less precise in Z, so keep the Omron for Z. No electronics near the bed. |
| [Sexball](https://stealthchanger.com/hardware/calibration_tools) | XYZ | Sexbolt derivative with an M5 ball; normally-open wiring, so the pin needs `!`. Use a bushing-style Z endstop. |

`optional/calibration.cfg.example` has guarded hooks for any of them. Only one
offset system may be active at a time.

## Extruder calibration — `rotation_distance`

Klipper has no "E-steps/mm": feed is set by `gear_ratio` × `rotation_distance` ×
microsteps. The gear ratio is a hardware fact (`46:10, 21:24`, confirmed by the
CAD) — **keep it as shipped**. Only `rotation_distance` is measured.

All eight tools share the single stepper (T1–T7 borrow it through
`SYNC_EXTRUDER_MOTION`), so you calibrate once, in `[extruder]` in `tool_0.cfg`.
Do not copy the Flashforge AD5X stock value (e.g. 21.9); it belongs to a
different gear train.

1. Mount a tool and heat it to printing temperature. Filament will not move
   through a cold nozzle.
2. Set `SET_PRESSURE_ADVANCE EXTRUDER=extruder ADVANCE=0`, and mark the filament
   100–150 mm above the inlet.
3. `M83`, then `G1 E100 F300`.
4. Measure how far the filament actually moved (`measured`).
5. `new = old × (100 / measured)`.
6. Try it live with `SET_ROTATION_DISTANCE EXTRUDER=extruder DISTANCE=<new>`,
   repeat, then save the value in `tool_0.cfg` and restore your pressure
   advance.

Background and alternatives:
[Ellis' tuning guide](https://ellis3dp.com/Print-Tuning-Guide/articles/extruder_calibration.html).

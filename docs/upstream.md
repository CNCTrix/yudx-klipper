# Where this package fits: the YUDX machine, and the Klipper side

The machine is one project, and the settings are another.

- **The machine:** [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer)
  has the CAD, the STLs, the CNC parts, the bill of materials and the assembly
  PDF.   It also has the G-code for RepRapFirmware, and an early Klipper example.
  Upstream has published mounts for frames such as the **Voron 2.4** and
  **Voron Trident**; the mechanism is not limited to those frames.
  [Printers that fit YUDX](printers.md) covers 40 open-source and adapted CoreXY
  and Monolith families, including closed-source printers with a Klipper
  conversion path, and this package's Klipper side is printer-agnostic. The list
  is examples, not an allow-list: any other CoreXY or Monolith config works with
  `--from-config`.
- **The settings:** this package is the Klipper side for the same machine. It
  ships eight tools, the macros, the docks, the safety checks and the wiring
  pages. It does not own the hardware, and it does not repeat the build steps.

You need both. Build (or buy) the machine first. Then come back here for Klipper.

**Upstream's G-code is for RepRapFirmware.** Its `Gcode/RepRapFirmware/` folder
holds the tool free and tool post macros for that firmware, and its Klipper folder
is an early two-tool example. This package is the Klipper version of the same
machine: the same latch, the same docks, eight tools, written as Klipper macros.
You do not run RepRapFirmware to use it.

## The RepRapFirmware G-code, and the Klipper version

Upstream's RepRapFirmware files are per-tool macros: `tfree0.g` runs when a tool is
parked, `tpost0.g` when it is picked up, and `offest.g` / `disoffest.g` zero the
tool offsets.

| Upstream (RepRapFirmware) | What it does | Klipper version here |
|---|---|---|
| `tfree0.g` | zero the offsets, approach the dock, retract to open the gears, back out, set a standby temperature | `CHANGE_TOOL TOOL=-1` or `PARK_TOOL` (`01_core.cfg`); standby from `SET_STANDBY_TEMP` |
| `tpost0.g` | go to the dock, heat, extrude to close the gears, push into the latch, leave, reset the offsets | `CHANGE_TOOL TOOL=n` or `Tn` (`01_core.cfg`) |
| `offest.g`, `disoffest.g` | zero the eight tool offsets with `G10 Pn X0 Y0 Z0` | not needed: offsets are saved once with `SAVE_TOOL_OFFSET` and kept in `save_variables` |
| per-tool `M104`/`M109` lines | heat and standby temperatures written into each file | `variable_idle_temp`, `SET_STANDBY_TEMP`, and the heating scheduler |

Three differences are worth knowing before you compare the two:

- **Gear travel.** Upstream's files move the extruder 7 or 8 mm in two steps. This
  package opens with `variable_extruder_open_dist` 5 and closes with
  `variable_extruder_close_dist` 6. Use the upstream numbers only if your latch
  needs them, and record why.
- **Offsets.** RepRapFirmware zeroes all eight offsets after every change, so the
  macros carry that step. Klipper keeps one offset per tool, saved on the machine;
  no macro has to zero anything.
- **Temperatures.** Upstream writes 180-220 °C into the change files. Here a parked
  tool falls to its own standby temperature, and 170 °C is the fallback.

## Two ways to get the machine

| Way | What you get | Where |
|---|---|---|
| **A kit** | the changer ready to assemble, all hardware in the box | the seller's listing, linked in [Start here](getting-started.md#1-build-and-fit-the-changer) |
| **Build it** | print the FDM parts, make the CNC and SLS parts, buy the screws, bearings and magnets from the bill of materials | [the repository](https://github.com/dumplinglab/YUDX-tool-changer): `STLs/`, `CNC Parts/`, `CAD/`, [`BOM.xlsx`](https://github.com/dumplinglab/YUDX-tool-changer/blob/main/BOM.xlsx), [assembly PDF](https://github.com/dumplinglab/YUDX-tool-changer/blob/main/YUDX%20Assembly%20Instruction.pdf) |

Whichever way, stop when the changer moves freely by hand and the printer prints
with its own settings. Step 1 of [Start here](getting-started.md#1-build-and-fit-the-changer) says what
that means.

## The mechanism, in five numbers

The latch is a one-way bearing and a rack. A retract opens the gears, and
extruding closes them, so the tool is held by the extruder itself — no solenoid,
no servo, no air.

| Number | Value | Where it lives |
|---|---|---|
| Push into the dock | 1 mm past the approach point | `variable_push_distance` |
| Open the gears | 5 mm of retract | `variable_extruder_open_dist` |
| Close the gears | 6 mm of extrude | `variable_extruder_close_dist` |
| Gear moves happen past | about 3 mm of retract | the mechanism, not a setting |
| Change time | about 4-6 s in this copy | `variable_docking_speed` 60, `variable_travel_speed` 120 |

Upstream quotes about one second per change for its RepRapFirmware build. That
figure comes from its own
speeds and a short travel, and it is reachable here: raise `variable_docking_speed`
and `variable_travel_speed`, then measure again. Start at the shipped values while
the machine is new, and record your own time in step 3.4 of the
[validation runbook](validation.md).

## Upstream's Klipper example, and this package

Upstream ships a two-tool Klipper example in `Gcode/Klipper/` (`tool_0.cfg`,
`tool_1.cfg` and a `tool_X.cfg` template). This package grew out of it, keeps
the compatible variable names, and ships **all eight YUDX hotend files**,
`tool_0.cfg` through `tool_7.cfg`. Each tool file carries its `[extruderN]`,
heater and thermistor pins, dock fan, `_VARS_Tn` and `Tn` macro variables.
`configure.py` copies all eight by default; use `--tools 1..8` for fewer.

| Upstream file | This package |
|---|---|
| `macros.cfg` (config check, tool change) | `00_config.cfg`, `01_core.cfg`, the check in `02_setup.cfg` |
| `toolhead.cfg` (`[gcode_macro _TOOLHEAD_CFG]`) | `00_config.cfg`, same macro name and most variable names |
| `tool_0.cfg`, `tool_1.cfg` | `tool_0.cfg` … `tool_7.cfg` |
| `tool_X.cfg` template | `optional/tool_X.cfg.example` |

### Macro variables that carry into this design

Every upstream variable that works with this design is present here under the
same name, except the dock mount and the unused dummy-extruder option. The
extra YUDX variables (wipers, LEDs, per-tool standby, spool, prime, heating
scheduler and power limits) are in `toolchanger/`; their editable list is in
[the glossary](glossary.md#6-settings-you-can-edit). When you convert an
existing printer, old variables inside a macro that the converter disables do
not carry over; custom macros that do not clash keep their own variables.

| Upstream variable | This package | Note |
|---|---|---|
| `variable_tool_count` | same | number of tools, 8 here |
| `variable_cmd_before_docking` | same | empty by default |
| `variable_cmd_after_docking` | same | default `_APPLY_TOOL_SETTINGS` |
| `variable_dock_fixed_to_gantry` (True/False) | `variable_dock_mount` | `'flying_gantry'`, `'fixed_gantry'` or `'frame_front_top'` |
| `variable_dock_direction` | same | `Y+`, `Y-`, `X+` or `X-` |
| `variable_dock_position_z` | same | dock height; ignored for `flying_gantry` |
| `variable_dock_clearance` | same | travel clearance from the dock |
| `variable_push_distance` | same | 1 mm default |
| `variable_extruder_open_dist` | same | 5 mm default |
| `variable_extruder_close_dist` | same | 6 mm default |
| `variable_extruder_speed` | same | gear open/close speed |
| `variable_docking_speed` | same | speed while engaging the dock |
| `variable_travel_speed` | same | travel speed |
| `variable_z_hop_before_travel` | same | `True` default |
| `variable_z_hop_dist` | same | 5 mm default |
| `variable_retract_before_travel` | same | `True` default |
| `variable_retract_dist` | same | 1 mm default; too much opens the gears |
| `variable_has_hall_sensor` | same | optional; the macros do not use it yet |
| `variable_error_detected` | same | startup config-check state |
| `variable_dock_position` (per tool) | same in `_VARS_Tn`, or `variable_dock_origin` / `variable_dock_pitch` / `variable_dock_set` | one dock row plus per-tool override |
| `variable_nozzle_offset_x/y/z` (per tool) | same | T0 is the 0 reference |
| `variable_use_dummy_extruder` | not used | each tool has its own `[extruderN]`; one shared stepper |
| `min_extrude_temp: 170` | `0` | on purpose: the latch moves cold, so a cold machine can still dock |

New in this package, and not upstream: the heating scheduler, `PAUSE`/`RESUME`
with state capture, per-tool pressure advance and dock LED colour, the shared
`[save_variables]` block, the converter for an existing `printer.cfg`, and the
tester pages. The GPL-3.0 toolchanger projects reviewed for compatible macros
are listed with their credits in [References and acknowledgements](references.md).

## The hall sensor

Upstream's first version used a hall sensor to confirm a tool change. The current
revision dropped it, and upstream plans to bring it back on a branch. This package
ships `variable_has_hall_sensor: False` and an optional file for the sensor
(`optional/hall_sensors.cfg.example`); the macros do not use it. Do not plan a
build around it until upstream says it is back.

## What this package will not do for you

- It will not build, machine, print or wire the machine.
- It will not choose your mainboard, drivers or endstops: those stay in your own
  `printer.cfg`.
- It will not prove a physical result. Nothing here has run on a printer yet;
  [Start here](getting-started.md) and the [validation runbook](validation.md) are how
  that changes.

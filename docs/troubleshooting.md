# Troubleshooting

This page covers issues specific to the YUDX Klipper toolchanger package. If your problem isn't covered here, see the [Klipper troubleshooting guide](https://www.klipper3d.org/Info.html) or search [Klipper GitHub Issues](https://github.com/Klipper3d/klipper/issues).

## Before you ask for help

Check these first:

- **Read `CONVERSION_REPORT.txt`** — every change the converter made is listed there.
- **Run `check_conflicts.py`** — `python "Printer Config Converter/check_conflicts.py" "~/yudx-converted"` reports any remaining clashes.
- **Note the exact step** — which step of [Start here](getting-started.md) did you get stuck on?
- **Copy the exact error message** — paste the full Klipper error, not just "it doesn't work."
- **State your build** — which heater board (Hydra / Micro 4 / own), which carriage (Tool-Lite / direct), which mainboard, and which build size (250/300/350 mm).

---

<details>
<summary>🔧 Configuration conversion</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Converter refuses: "this conversion would disable sections the machine needs to move" | Stock toolhead board carries Z motors, endstops, or other motion sections | Rewire those to the mainboard, or pass `--allow-motion-removal` after checking the copy yourself |
| `[heater_bed] sensor_type` must be specified | `sensor_type` commented out in stock template | Add `sensor_type: temperature_mcu` (or your thermistor type) |
| `position_max` missing on `stepper_x`, `stepper_y`, or `stepper_z` | Build size commented out in stock config | Add `position_max: 250` / `300` / `350` to each stepper section |
| Invalid G-code example | Old macro package uses invalid Klipper syntax | Remove or fix the macro. Motion G-code uses spaces not equals signs for axis parameters. `SET_GCODE_OFFSET` does not accept a tool argument. |
| Macro name conflict: `START_PRINT`, `END_PRINT`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT` | Your old config defines macros with the same names as YUDX | The converter comments them out. Do not restore them — use YUDX's versions instead. |
| `position_min` missing on `[stepper_z]` | Stock config doesn't set it | Add `position_min: -5` (or more negative than your `[probe] z_offset`) |

</details>

---

<details>
<summary>🔌 Klipper won't load</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| `[probe]` pin wrong | Probe pin named for wrong MCU (mainboard pin vs `toolhead:gpioXX`) | Check `toolchanger/00_config.cfg`. Tool-Lite CAN: `toolhead:` prefix. Direct wiring: bare mainboard pin. |
| `[mcu toolhead]` missing or present when it shouldn't be | Tool-Lite CAN build needs `[mcu toolhead]`; direct wiring must not have it | Match `[mcu toolhead]` to your carriage wiring choice |
| Multiple `[save_variables]` blocks | Your old config and YUDX both define one | Keep only one. YUDX supplies one in `toolchanger/00_config.cfg`. Comment out your old one. |
| `include` line missing or wrong path | `configure.py` didn't write the include line, or it points to wrong folder | Verify `[include toolchanger/*.cfg]` (or your `--folder` name) is in your `printer.cfg` |
| `printer.cfg` includes files that don't exist | Macro packs or board definitions in subfolders not copied | Copy every included `.cfg` file into `Printer Config Converter/my_printer/` |
| `printer.cfg` includes `mainsail.cfg` or other vendor files | Stock vendor config included in conversion | Remove vendor includes; they don't belong in YUDX config |

</details>

---

<details>
<summary>🔧 Z homing, QGL / Z tilt, and bed mesh</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Nozzle hits bed before Omron triggers | Hotend mounted during Z homing, QGL/Z tilt, or bed mesh | Run `PARK_TOOL` (or remove tool by hand and run `RESET_TOOL_STATE`), confirm `TOOLCHANGER_STATUS` shows `current=T-1`, then home Z |
| `Move out of range` during QGL or Z tilt | `[stepper_z] position_min` not negative enough for negative `[probe] z_offset` | Set `position_min` in `[stepper_z]` to at least as negative as `z_offset` (e.g. `-5`) |
| Z reads negative at home | Normal — Omron button is above nozzle tip, trigger point is below Z=0 | Expected behavior. `G0 Z0` lifts carriage so T0 nozzle is at bed height |
| `PROBE_CALIBRATE` fails or unsafe | Omron triggers after nozzle reaches bed, not before | Do not use `PROBE_CALIBRATE`. Use T0 paper method (see [offset calibration](offset-calibration.md)) |
| Bed mesh fails to load or loads wrong profile | `BED_MESH_PROFILE LOAD=default` but no saved profile exists | Build mesh first with `BED_MESH_CALIBRATE`, then `BED_MESH_PROFILE SAVE=default` |
| Mesh saved before `[probe] z_offset` measured | Mesh saved with wrong offset | Rebuild mesh after measuring `z_offset`, then `BED_MESH_PROFILE SAVE=default` |
| `Z_TILT_ADJUST` fails: "not enough steppers" | Only one Z stepper configured; Z tilt needs at least two (Z and Z1, or Z, Z1, Z2) | Add additional `[stepper_z1]` / `[stepper_z2]` sections with their own endstops |
| `Z_TILT_ADJUST` doesn't adjust Z properly | Z motors not wired to separate stepper drivers, or endstops not configured per motor | Each Z motor needs its own endstop pin. Verify each `[stepper_z*]` has its own `endstop_pin`. |
| `Z_TILT_ADJUST` moves wrong direction | Z motor direction inverted for one motor | Flip `dir_pin` (add or remove `!`) on the misbehaving Z stepper |
| `Z_TILT_ADJUST` and `QUAD_GANTRY_LEVEL` both configured | Only one leveling method should be active | Remove or comment out the one you're not using. QGL for flying gantry; Z tilt for fixed gantry / moving bed. |
| `QUAD_GANTRY_LEVEL` fails with fixed gantry | QGL expects gantry-mounted docks that move with Z | Use `Z_TILT_ADJUST` instead for fixed gantry / moving bed setups |
| `Z_TILT_ADJUST` fails with flying gantry | Z tilt expects bed-mounted or frame-mounted docks, not gantry-mounted | Use `QUAD_GANTRY_LEVEL` instead for flying gantry setups |

</details>

---

<details>
<summary>🔧 Tool changes</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Tool won't pick up or docks off-center | Dock row not measured or positions wrong | Run `SET_DOCK_ROW X=.. Y=.. Z=.. [PITCH=..]` (Step 8). Frame-mounted docks need a Z height; gantry-mounted docks do not. |
| Tool change is slow or heater waits | Heater scheduler limits heat-ups (Hydra: two at a time; Micro 4: all pairs simultaneous) | Expected behavior based on your heater budget. Do not change heater budget settings unless you understand the power limits. |
| `CHANGE_TOOL` refuses | Current tool not docked properly or dock row not calibrated | Run `SET_DOCK_ROW` first, then `PARK_TOOL` current tool, then `CHANGE_TOOL TOOL=n` |
| Tool pickup misses dock | Dock coordinates inaccurate | Re-measure dock row with `SET_DOCK_ROW`. Check individual dock offsets with `SET_DOCK TOOL=n`. |

</details>

---

<details>
<summary>🔥 Heating</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Heater won't reach temperature | Wrong pin, wrong fuse, wrong thermistor type, or insufficient power budget | Check `heater_pin` and `sensor_pin` in `[extruder]` and `[heater_bed]`. Verify fuse rating (Hydra: 5 A shared; Micro 4: 7.5 A or 10 A per board). Verify PSU can supply total wattage (8 × 48 W = 384 W nameplate, plus bed and motors). |
| Heater overheats or runs away | Wrong thermistor type or bad thermistor wiring | Verify `sensor_type` matches your actual thermistor. Check thermistor seating and wiring. |
| Bed won't heat | Wrong `heater_pin` for bed, or bed fuse blown | Check `[heater_bed] heater_pin`. Verify bed fuse. |
| Only two heaters heat at once on Hydra | Hydra scheduler limits to two heaters at a time (~120 W total) | Expected behavior. This is by design to stay under the shared 5 A fuse. |

</details>

---

<details>
<summary>🔌 Fly Tool-Lite CAN</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Tool-Lite not answering `canbus_query.py can0` | Wrong CAN adapter, wrong baud rate, missing terminators, or board not in bootloader mode | Verify CAN wiring (CAN_H/CAN_L), check ~60 Ω termination at both ends (~120 Ω each), confirm Katapult or Klipper running, check UUID matches `[mcu toolhead]` |
| Extruder, fans, or probe don't work on Tool-Lite | Pin names use `toolhead:` prefix when they should be bare, or vice versa | Tool-Lite CAN: pins are `toolhead:gpioXX`. Direct wiring: pins are bare (e.g. `gpio22`). Check `toolchanger/00_config.cfg` and `tool_0.cfg`. |
| Tool-Lite not showing as CAN node | Board not flashed with CAN firmware, or on USB instead of CAN | Flash Tool-Lite with CAN firmware. Verify `canbus_query.py can0` sees the board. |

</details>

---

<details>
<summary>🎯 Calibration (probe and offsets)</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| `[probe] z_offset` sign wrong | Omron button sits above nozzle tip, so offset is negative | Measure positive paper distance, store as negative value: `z_offset: -2.4` |
| `PROBE_CALIBRATE` used with hotend loaded | Nozzle hits bed before Omron triggers | Do not use `PROBE_CALIBRATE`. Use T0 paper method (see [offset calibration](offset-calibration.md)) |
| Sexball offsets wrong (T1–T7 not aligned with T0) | Dock row not calibrated first, or old offsets not cleared | Run `SET_DOCK_ROW` first. Clear old offsets with `SAVE_TOOL_OFFSET TOOL=n X=0 Y=0 Z=0` before re-measuring. |
| `SAVE_CONFIG` used instead of `SAVE_TOOL_OFFSET` | Confusion between Klipper config saves and tool offset saves | `SAVE_TOOL_OFFSET` writes to `variables.cfg`. `SAVE_CONFIG` writes Klipper config changes only. |
| Tool offsets lost after restart | `SAVE_TOOL_OFFSET` not run, or `SAVE_CONFIG` used instead | Run `SAVE_TOOL_OFFSET TOOL=n X=.. Y=.. Z=..` for each tool. `SAVE_CONFIG` does not save tool offsets. |

</details>

---

<details>
<summary>📦 Macro packages from other printers (Demon, jschuh, Ellis, etc.)</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| `PRINT_START` / `PRINT_END` from old config conflicts with YUDX | Macro package defines same names | Converter comments them out. Use YUDX's `START_PRINT` / `END_PRINT` instead. |
| `LOAD_FILAMENT` / `UNLOAD_FILAMENT` from jschuh conflicts with YUDX | Same macro names | Converter comments them out. Use YUDX's versions. |
| `PARK` from jschuh conflicts with YUDX `PARK_TOOL` | Different macro names for similar action | YUDX uses `PARK_TOOL`. Remove `PARK` from your config. |
| Custom macro references removed toolhead board | Macro names a section on removed stock toolhead MCU | Move pin references to mainboard or Tool-Lite, or remove the macro. |

</details>

---

<details>
<summary>📦 Release zip and downloads</summary>

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Zip doesn't match tagged commit | Zip built from wrong tag or commit | Verify with `maintainers/verify_release_zip.py`. Tag and zip must match byte-for-byte. |
| Missing files in zip | Tag created before files were added | Retag from latest `main` and rebuild zip. |
| Can't find `toolchanger/` folder | Looking in wrong place after unzip | Zip extracts files at top level. `toolchanger/` is directly in the unzipped folder. |

</details>

---

## If none of this helps

Your issue may be a general Klipper problem, not specific to this package. See:

- **Klipper troubleshooting guide:** https://www.klipper3d.org/Info.html
- **Klipper GitHub Issues:** https://github.com/Klipper3d/klipper/issues

When asking for help, include:
- Your printer model and mainboard
- Your heater board and carriage board
- Your `printer.cfg` (or the converted copy)
- The exact error message
- What step you were on when it failed
- Output of `CONVERSION_REPORT.txt` and `check_conflicts.py`

---

## Honest caveats

None of this has been validated on a physical printer. All documentation is based on source inspection, unit tests, and simulated Klipper only. If you encounter a real-hardware issue not covered here, it may be something we haven't encountered yet — report it with as much detail as possible.

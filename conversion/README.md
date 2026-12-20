# Converting an existing Klipper printer to YUDX

For a printer that **already prints**. The machine's motion, bed, endstops and
leveling stay; the single stock extruder and toolhead come off and the YUDX
8-tool changer goes on.

[The Printer Config Converter](../Printer%20Config%20Converter/README.md) does
most of the copy work automatically and never modifies the original files. Use
[Add Your Printer Config](../docs/bring-your-own-config.md) for the normal flow.
This page lists the same work by hand and the two worked examples.

`Virtual Testing/examples/` holds unmodified stock snapshots — the "before"
pictures. This folder describes the "after", on your own config.

## The two end states

| | Direct wiring (stock YUDX style) | With Mellow Fly Tool-Lite |
|---|---|---|
| Toolhead MCU | None | `[mcu toolhead]` (RP2040) |
| Extruder stepper, fans, Z probe | Wired to printer mainboard | Wired to Tool-Lite |
| Heater board (USB) | One Hydra, four Micro 4, or your own | The same |
| Final MCU count | Mainboard + heater board | Mainboard + heater board + Tool-Lite |

The donor's factory toolhead board is **removed** either way. No `[mcu ...]`
section and no pin reference to it may stay in the final config.

## What the converter removes, and never touches

`convert_config.py` disables, on every config:

- `[extruder]` and any `[tmc... extruder]` — the package supplies both;
- `[fan]`, stock `[heater_fan]` / `[heater_fan hotend_fan]`, `[probe]` and every
  section the package defines (`check_conflicts.py` lists the shared names);
- every `[mcu NAME]` that is not the mainboard, and every section whose pins
  name it, so the stock toolhead board and everything it carried;
- what only existed for those: a `[resonance_tester]` whose `accel_chip` went
  with the toolhead, a TMC block whose stepper is gone.

Before writing it re-reads its output. A live section the package also defines,
or a live pin on a board it just removed, stops the run and names the file and
the section — on any config, not only the test ones.

Never touched: `[printer]`, `[stepper_*]`, `[carriage]`, their TMC blocks,
endstops, `[bed_mesh]`, `[quad_gantry_level]`, `[z_tilt]`, `[input_shaper]`,
`[exclude_object]`, and displays or LEDs that were not on the removed board.
That is the machine, and the changer does not design it.

## Step 0 — Back up

Archive `printer_data/config/` and `klipper/.config` to a folder **outside the
repository**, chosen by you; for example `~/Desktop/yudx-printer-backup` or any
folder you like. Copy it to your PC and check it opens:
[Back up first](../README.md#back-up-first). Do not edit until the copy is
verified. The converter writes a separate converted copy; the original backup
stays untouched.

## Step 1 — Inventory what must change

```bash
python "Printer Config Converter/check_conflicts.py" /path/to/your/printer_data/config
```

It lists every section and macro name that both your config and `toolchanger/`
define. `convert_config.py` comments the clashing blocks in a separate copy, so
the manual work is the exceptions: keep **exactly one** `[save_variables]` (the
package block uses `~/printer_data/config/variables.cfg`; check the path if
yours differed), and re-pin or remove anything of yours that used the removed
board — an `[adxl345]` with `cs_pin:` on the toolhead, for example. Plugin
sections such as `[gcode_shell_command]`, `[probe_pressure]` and
`[z_offset_calibration]` stay with your printer when they do not use a removed
board.

The colliding macros are `START_PRINT`, `END_PRINT`, `T0`–`T7`, `CLEAN_NOZZLE`,
`LOAD_FILAMENT`, `UNLOAD_FILAMENT`, and the `PAUSE` / `RESUME` / `CANCEL_PRINT` /
`CLEAR_PAUSE` group when `07_recovery.cfg` is used. The checker names the ones
you actually have; [the prebuilt example](prebuilt-printer.md) shows the usual
set.

Keep `[mcu]` for the mainboard, all motion sections, the bed heater and its
thermistor, endstops, `[bed_mesh]`, `[quad_gantry_level]`, `[homing_override]`,
`[input_shaper]`, `[virtual_sdcard]`, `[pause_resume]`, `[exclude_object]`, and
every display or LED section that does not belong to the removed toolhead.

## Step 2 — Install the package

The converter adds the include to the converted copy and builds the YUDX side
from `machine.json`. For a manual install:

1. Copy `toolchanger/` next to `printer.cfg` in the converted copy.
2. Add `[include toolchanger/*.cfg]` to the file that holds `[printer]` in the
   converted copy. Do not add it to the original running config.
3. Copy the `[mcu]` blocks from the chosen example in `mcu/` into
   `toolchanger/00_config.cfg`. One `[mcu Hydra]`, and one `[mcu toolhead]` only
   for the Tool-Lite.
4. Replace every `__PLACEHOLDER__` with a real pin, UUID or USB path, and write
   the values down. All eight hotend files (`tool_0.cfg` through `tool_7.cfg`),
   their `_VARS_Tn` / `Tn` variables and any non-clashing plugin sections stay
   part of the design.

If you use `convert_config.py`, review `CONVERSION_REPORT.txt` first. Remove
`# ` from every line only for a needed block. Do not restore the stock toolhead
MCU, extruder, probe or fan blocks: YUDX supplies the new toolhead design.

## Step 3 — Machine-specific values

`configure.py --from-config` keeps what your own config already states:
`nozzle_diameter`, `filament_diameter`, `microsteps`, `min_temp`, `max_temp`,
`max_extrude_cross_section` and `max_extrude_only_distance`. `max_temp` only
moves down: a stricter limit stays stricter, and raising it with
`--set max_temp=300` is a decision about your own toolhead.

Not carried, because they described the extruder that comes off: the old
`rotation_distance`, `gear_ratio`, PID numbers, `pressure_advance`, the
thermistor type and the old driver's `run_current`. The build sheet lists each
one with what to do instead.

Set, then check on the machine:

- Dock X/Y in each `tool_N.cfg`, and nozzle X/Y/Z offsets from T0
- Wipers: `SET_WIPE_POS TOOL=n X=… Y=…`, the wiper Z in `04_nozzle.cfg`, and the
  prime-tower coordinates
- Safe park coordinates for `END_PRINT`, `PAUSE` and `CANCEL_PRINT`
- The Omron probe pin and its negative `[probe] z_offset` from the T0 paper
  method (not `PROBE_CALIBRATE`; see [offset calibration](../docs/offset-calibration.md));
  set `endstop_pin: probe:z_virtual_endstop` and a negative `position_min` at
  least as low as `z_offset` in the printer's own `[stepper_z]`
- Before Z homing, leveling or bed mesh, run `PARK_TOOL` and confirm
  `TOOLCHANGER_STATUS` shows `current=T-1`; never probe with a hotend mounted
- Extruder `rotation_distance`, and PID per hotend

## Step 4 — Power, wiring, flashing

[Wiring and power](../wiring/README.md) has the two schemes, the 24 V
distribution and its fusing, the one-ground-reference rule, the Tool-Lite pin map
(its `+24V` CAN pin order differs from the UTOC-1's), the 60 Ω check for that one
CAN link, and the U2C/UTOC-1 terminals.

Flash the mainboard and every heater board for USB, and the Fly Tool-Lite for CAN
only if it is fitted. Do not reflash a board whose firmware already matches.

## Step 5 — First power-on

1. `FIRMWARE_RESTART`, confirm `Config Check [OK]`, and fix every
   `Toolchanger: Error:` line first.
2. Save the row: `SET_DOCK_ROW X=… Y=… Z=… PITCH=…`. A `'flying_gantry'` mount
   needs no Z; `'frame_front_top'` and `'fixed_gantry'` do — see
   [Where the docks can go](../docs/hardware.md#where-the-docks-can-go). Then
   align each dock and its nozzle offset; all of it works cold.
3. `TEST_DOCK TOOL=0 DRY=1`, then `CHANGE_TOOL TOOL=1` while watching.
4. Run `_TCH_POWER_STATUS` with the used tools at target and check the estimate
   against the budget.
5. Calibrate extrusion hot, then print a short file.

## Worked examples

Two cases cover most machines, whatever the brand:

- [A prebuilt printer](prebuilt-printer.md) — the factory toolhead has its own
  MCU, so that block and its pins come off first
- [A kit or a new build](single-board-printer.md) — one mainboard, no toolhead
  board

The snapshots in `Virtual Testing/examples/` are samples only: work from a copy
of your own config.

Either way, what heats the hotends is your choice after the conversion: the
Hydra, four Micro 4 boards, or your own outputs, each on USB. [Pick your
build](../docs/start.md) lists all six heater and carriage combinations with
their flags.

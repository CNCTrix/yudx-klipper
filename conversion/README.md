# Converting an existing Klipper printer to YUDX

This guide is for someone who **already has a working Klipper printer**. It
keeps the machine's motion system, bed, endstops and leveling, and replaces the
single stock extruder/toolhead with the YUDX 8-tool changer.

It is deliberately separate from `Virtual Testing/`: the test fixtures under
`Virtual Testing/examples/` stay as **unmodified stock snapshots**. Those are the
"before" pictures. This folder describes the "after" — the changes a person
actually makes to their own config.

## The two possible end states

| | Direct wiring (stock YUDX style) | With Mellow Fly Tool-Lite |
|---|---|---|
| Toolhead MCU | None | `[mcu toolhead]` (RP2040) |
| Extruder stepper, fans, Z probe | Wired to printer mainboard | Wired to Tool-Lite |
| Hotend heaters / thermistors | Hydra docks | Hydra docks |
| Final MCU count | Mainboard + Hydra | Mainboard + Hydra + Tool-Lite |

The factory toolhead board of a donor printer is **removed** in both cases. Do
not leave its `[mcu ...]` section or its pin references in the final config.

## What the converter removes, and what it never touches

`convert_config.py` does the removal itself. On every config it disables:

- `[extruder]` and any `[tmc... extruder]` - the YUDX supplies `[extruder]`,
  and its own driver block lives in `tool_0.cfg`;
- `[fan]`, `[heater_fan hotend_fan]`, `[probe]` and every other section the
  package defines (the same list `check_conflicts.py` prints);
- every `[mcu NAME]` that is not the mainboard, and every section whose pins
  name it - the stock toolhead board and everything it carried;
- anything that only existed for one of those: a `[resonance_tester]` whose
  `accel_chip` went with the toolhead, a TMC block whose stepper is gone.

Before writing, it re-reads its own output. A live section the YUDX also
defines, or a live pin on a board it just removed, stops the conversion with
the file and the section named - on any config, not only on the ones in the
tests. What it never touches: `[printer]`, `[stepper_*]`, `[carriage]`, their
TMC blocks, endstops, `[bed_mesh]`, `[quad_gantry_level]`, `[z_tilt]`,
`[input_shaper]`, `[exclude_object]`, and displays or LEDs that are not on the
removed board. Those are the machine, and the changer does not design them.

## Step 0 — Back up

Make a dated archive of the host's `printer_data/config/` and `klipper/.config`
and copy it to your PC. See the backup section in the main README. Do not start
editing until the copy is verified.

## Step 1 — Inventory what must change

Run the conflict checker against your existing config folder:

```bash
python "Printer Config Converter/check_conflicts.py" /path/to/your/printer_data/config
```

It lists sections and macro names that both your config and `toolchanger/`
define. Everything it reports must be removed or merged from your config.

Typical removals:

- `[extruder]` and its TMC section (plus any extra extruders)
- `[fan]`, `[fan_generic hotend_fan]`, dock/fan `multi_pin` blocks
- `[probe]` — YUDX supplies its own Omron `[probe]`
- `[save_variables]` — keep **exactly one**: either the stock block (then
  delete ours in `00_config.cfg`) or ours (then delete the stock one)
- `[verify_heater extruder...]`
- `START_PRINT`, `END_PRINT`, `T0`–`T7`, `CLEAN_NOZZLE`, `LOAD_FILAMENT`,
  `UNLOAD_FILAMENT`, and the `PAUSE` / `RESUME` / `CANCEL_PRINT` / `CLEAR_PAUSE`
  group if you use `07_recovery.cfg`

Keep:

- `[mcu]` for the mainboard and all motion sections
- `[printer]`, steppers, TMC drivers, bed heater, endstops
- `QUAD_GANTRY_LEVEL`, `Z_TILT_ADJUST`, `BED_MESH_CALIBRATE`, `[bed_mesh]`,
  `[homing_override]`, `[input_shaper]`, `[virtual_sdcard]`, `[pause_resume]`
- UI/LED/display sections that do not belong to the removed toolhead

If a kept section uses a pin from the removed toolhead MCU (for example an
ADXL345 `cs_pin:`), either re-pin it to the mainboard/Tool-Lite or remove that
section. It will not survive as-is.

## Step 2 — Install the package

1. Copy the `toolchanger/` folder next to `printer.cfg` on the host.
2. Add `[include toolchanger/*.cfg]` to `printer.cfg`.
3. Copy the `[mcu]` blocks from the chosen example in `mcu/` into
   `toolchanger/00_config.cfg`. Keep exactly one `[mcu Hydra]` and, for the
   Tool-Lite option, one `[mcu toolhead]`.
4. Replace every `__PLACEHOLDER__` with real pins, UUIDs or USB paths. Record
   them in a note.

## Step 3 — Machine-specific values

Some of these are values your own config already states, and the builder keeps
them rather than asking twice: `configure.py --from-config` carries
`nozzle_diameter`, `filament_diameter`, `microsteps`, `min_temp`, `max_temp`,
`max_extrude_cross_section` and `max_extrude_only_distance` from the sections
the converter replaces. `max_temp` only moves down, never up: a limit that starts
stricter stays stricter, and raising it with `--set max_temp=300` is a decision
about your own toolhead.

Not carried, because they described the extruder that comes off: the old
`rotation_distance`, `gear_ratio`, PID numbers, `pressure_advance`, the thermistor
type and the old driver's `run_current`. The build sheet lists each one with what
to do instead, so nothing is dropped without a line saying so.

Set, then verify on the real machine:

- Dock X/Y coordinates in each `tool_N.cfg`
- Nozzle X/Y/Z offsets relative to T0
- Wiper positions: `SET_WIPE_POS TOOL=n X=… Y=…`
- Wiper Z in `04_nozzle.cfg`, prime-tower coordinates
- Safe park coordinates for `END_PRINT`, `PAUSE`, `CANCEL_PRINT`
- Omron probe pin and `PROBE_CALIBRATE` Z offset; set
  `endstop_pin: probe:z_virtual_endstop` in the printer's own `[stepper_z]`
- Extruder `rotation_distance` (see the calibration section in the main README)
- PID values per hotend

## Step 4 — Power, wiring, flashing

Follow `wiring/README.md` for:

- The three schemes: A stock direct wiring, B Tool-Lite with the UTOC-1, C USB
  and power — and which boards each one connects
- 24 V distribution to the Hydra and, if fitted, the Tool-Lite, with the fusing
  and the one-ground-reference rule
- USB wiring, or UTOC-1/U2C CAN bus wiring with the 60 Ω termination check
- The Hydra CAN header pinout (`CH`, `CL`, `+24V`, `GND`)
- Tool-Lite pin map, the fact that its `+24V` CAN pin order differs from UTOC-1, and
  one section per board (mainboard, extruder head, Hydra, Tool-Lite, U2C, UTOC-1)

Flash the mainboard and Hydra with the interface you chose; flash the Tool-Lite
only if it is fitted. Do not reflash a board whose firmware already matches.

## Step 5 — First power-on and commissioning

1. `FIRMWARE_RESTART` → confirm `Config Check [OK]`; fix every
   `Toolchanger: Error:` line first.
2. Save the dock row with `SET_DOCK_ROW X=… Y=… Z=… PITCH=…` (T0's centre,
   the dock height and the measured spacing). Docks on the moving gantry use
   the `variable_dock_mount: 'flying_gantry'` line and need no Z; the
   frame-mounted options (`'frame_front_top'` and `'fixed_gantry'`) do - see
   [Where the docks can go](../docs/hardware.md#where-the-docks-can-go). Then
   align each dock and nozzle offset (all of it works with cold hotends).
3. `TEST_DOCK TOOL=0 DRY=1`, then `CHANGE_TOOL TOOL=1` while supervising.
4. Run `_TCH_POWER_STATUS` with all used tools at target and confirm the
   estimated watts fit the budget.
5. Calibrate extrusion hot, then run a short supervised print.

## Worked examples

Two cases cover most machines. Pick the one that matches yours, whatever its
brand:

- [A prebuilt printer](prebuilt-printer.md) — the factory toolhead has its own
  MCU, so that block and its pins come off first
- [A kit or a new build](single-board-printer.md) — one mainboard, no toolhead
  board

Both use the snapshots in `Virtual Testing/examples/` as samples only. Your
printer, its mainboard and its pins are what count: always work from a copy of
your own config.

# Per-printer verification

The YUDX toolchanger provides `[extruderN]`, `[fan]`, `[fan_generic hotend_fan]`,
`[probe]` and the heater-board and carriage-board `[mcu]` blocks. Your own `printer.cfg`
keeps the mainboard `[mcu]`, motors, endstops, bed heater and leveling.

Before the first tool change, verify these on your machine:

## 1. USB device IDs

Each Fly Micro-4 board appears as its own `/dev/serial/by-id/usb-Klipper_rp2040_...-if00`.
Plug one board in at a time, run:

```bash
ls /dev/serial/by-id/
```

Write down each board's path next to its name (`HOTEND_1_2`, `HOTEND_3_4`,
`HOTEND_5_6`, `HOTEND_7_8`). Then plug all four in — exactly four paths should
appear.

For the Fly Tool-Lite CAN:
```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```
One UUID appears. Write it down.

## 2. Dock positions and Z probe

With **no hotend mounted** (`TOOLCHANGER_STATUS` shows `current=T-1`; run
`PARK_TOOL` if one is mounted), home the printer (`G28`), fit tool T0 into dock
1 by hand, then:

```bash
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

Replace with your measured values: `X`/`Y` = dock 1 center, `Z` = dock height
(skip with `flying_gantry`), `PITCH` = distance between dock centers.

Then `SET_DOCK TOOL=n X=.. Y=..` for any dock that's slightly off.

In your printer's own `[stepper_z]`, confirm `endstop_pin: probe:z_virtual_endstop`
and a negative `position_min` at least as low as the negative `[probe] z_offset`
(for example `-5`). Measure the Omron-to-T0 offset with the paper method in
[offset calibration](offset-calibration.md); do not use `PROBE_CALIBRATE` with a
hotend loaded. Never home Z, run QGL / Z tilt or run bed mesh with a tool mounted.

## 3. Heater budget

Each Micro-4 board runs two 48W heaters (96W total per board, about 4A) on its
own 7.5A or 10A fuse — do not exceed it. The generated Micro 4 copy sets
`variable_max_ramping: 4`, `variable_max_watts: 200` and `variable_hard_watts: 220`,
so two boards (four heaters) ramp together within the 200W heater budget until
all are running. The shipped Hydra copy keeps `variable_max_ramping: 2` on its
shared 5A / 120W fuse. Size the added 24 V PSU at 240 W / 10 A (Hydra) or
360 W / 15 A (Micro 4), not the 445 W nameplate.

Run `_TCH_POWER_STATUS` with all heaters on target and check the estimate against
the budget; measure the real draw with a clamp meter as in
[validation.md](validation.md) (optional but suggested — the clamp meter confirms
the real amps against your fuse rating; otherwise trust the scheduler estimate)
and keep it under your board fuse rating.

---

## Printer.cfg items that YUDX replaces

Back up the original files to a folder outside the repository before you run the
converter. The converter writes a **separate converted copy**; it does not
rewrite your running `printer.cfg`. In the copy it **comments out** these
sections:

- `[extruder]` and its TMC block — replaced by the YUDX shared extruder
- `[fan]`, stock `[heater_fan]` / `[heater_fan hotend_fan]` and `[probe]` — replaced by the YUDX toolhead sections
- `T0`-`T7` and clashing print macros — replaced by the YUDX macros
- the stock toolhead MCU and every section whose live pins name it
- `[save_variables]` — keep only one copy; the package block uses `~/printer_data/config/variables.cfg`

Disabled blocks keep `# ` at the start of every line. Remove `# ` from every
line only for a block you need. Do **not** restore the stock toolhead MCU,
extruder, probe or fans: YUDX supplies the new toolhead design. Plugin sections
such as `[probe_pressure]` and `[gcode_shell_command]` are copied unchanged when
they do not use a removed board.

**Do not touch:** `[stepper_x/y/z]`, endstops, bed heater, bed mesh, `[printer]`
— those stay exactly as they are.

## Optional: probes, heaters, beds

- **Bed heater:** AC mains (0A from 24V PSU) or DC 24V (8.3–12.5A from 24V PSU) — this affects PSU sizing
- **Chamber heater:** 100–600W, adds 0.8–5.0A at 120V
- **LED strips:** 5–15W per meter
- **Air scrubber:** 50–150W

If total AC draw exceeds ~12.5A at 120V (83% of a 15A breaker), you need a 20A
circuit or to split loads across circuits.
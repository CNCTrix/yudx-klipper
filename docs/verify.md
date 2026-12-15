# Per-printer verification

The YUDX toolchanger provides `[extruderN]`, `[fan]`, `[heater_fan]`, `[probe]`
and the heater-board and carriage-board `[mcu]` blocks. Your own `printer.cfg`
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

## 2. Dock positions

Home the printer (`G28`), fit tool T0 into dock 1 by hand, then:

```bash
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

Replace with your measured values: `X`/`Y` = dock 1 center, `Z` = dock height
(skip with `flying_gantry`), `PITCH` = distance between dock centers.

Then `SET_DOCK TOOL=n X=.. Y=..` for any dock that's slightly off.

## 3. Heater budget

Each Micro-4 board runs two 48W heaters (96W total per board). Each board has its
own 7.5A or 10A fuse — do not exceed it. The scheduler runs at most two heaters
at once (`variable_max_ramping: 2`).

Run `_TCH_POWER_STATUS` with all heaters on target and check the estimate against
the budget; measure the real draw with a clamp meter as in [validation.md](validation.md)
and keep it under your board fuse rating.

---

## Printer.cfg items that YUDX replaces

These sections in your current `printer.cfg` will be **commented out** by the
converter:

- `[extruder]` — replaced by YUDX shared extruder
- `[tmc2209 extruder]` — same
- `[fan]` — the toolchanger provides its own
- `[heater_fan hotend_fan]` — provided by `00_config.cfg`
- `[save_variables]` — keep only one copy (yours or ours)

**Do not touch:** `[stepper_x/y/z]`, endstops, bed heater, bed mesh, `[printer]`
— those stay exactly as they are.

## Optional: probes, heaters, beds

- **Bed heater:** AC mains (0A from 24V PSU) or DC 24V (8.3–12.5A from 24V PSU) — this affects PSU sizing
- **Chamber heater:** 100–600W, adds 0.8–5.0A at 120V
- **LED strips:** 5–15W per meter
- **Air scrubber:** 50–150W

If total AC draw exceeds ~12.5A at 120V (83% of a 15A breaker), you need a 20A
circuit or to split loads across circuits.
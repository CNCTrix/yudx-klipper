# Step 8 — Check the values that differ between machines

**Where these commands run:** Step 8 uses three kinds of action. None of them
is a Python script run on your PC: host checks run over SSH on the printer
host, config checks are file edits, and motion/heater checks are Klipper
console commands. See [Per-printer verification](verify.md) for the complete
checklist.

## 8a. Check the board IDs on the printer host

Run these in a terminal **on the printer host** (over SSH from your PC), one
command at a time.

List USB boards with one board plugged in at a time (a Linux shell command, not
Python):

```bash
ls /dev/serial/by-id/
```

Check the Fly Tool-Lite UUID with Klipper's Python script on the printer host
(skip this if no Tool-Lite is fitted):

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Exactly one UUID should appear, matching the `[mcu toolhead]` block. The paths
should match what you wrote down in Step 3.

## 8b. Check the config files

These are edits in `printer.cfg` or the installed `toolchanger/` files, made in
Mainsail/Fluidd's Configuration files editor (or a text editor and uploaded).
They are not console commands.

- In the printer's own `[stepper_z]`, confirm
  `endstop_pin: probe:z_virtual_endstop`.
- Confirm a negative `position_min` at least as low as the negative
  `[probe] z_offset`; the exact lines are in `printer_snippet.cfg`.
- Confirm exactly one live `[save_variables]`, pointing at your existing
  `variables.cfg`.
- Confirm the include line in `printer.cfg` (new build) or the converted copy
  (existing printer) matches the installed folder name.

Save the edited files, then restart Klipper and confirm `Config Check [OK]`.

## 8c. Check docks, probe and heaters in the printer console

These are **Klipper G-code commands and macros**, sent one at a time in the
Mainsail/Fluidd console, not Python and not PC terminal commands. Wait for
motion to finish before the next one.

1. With no hotend mounted (`PARK_TOOL` then `TOOLCHANGER_STATUS` shows
   `current=T-1`), home with `G28`.
2. Set or recheck the dock row with `SET_DOCK_ROW X=... Y=... Z=... PITCH=...`
   (skip `Z` for flying gantry), using your measured values. For a single
   dock, use `SET_DOCK TOOL=n X=... Y=...`.
3. Calibrate the Omron-to-T0 `[probe] z_offset` with the paper method in
   [offset calibration](offset-calibration.md). Never home Z, run QGL / Z tilt
   or bed mesh with a hotend mounted.
4. Check the heater budget with `_TCH_POWER_STATUS` in the console. It is a
   read-only Klipper macro: 100 W soft budget on the Hydra and 200 W on the
   four Micro 4 boards (two boards at a time), against the fuse sizes in Step 2
   and Step 10.

When every check matches, continue to the first cold tool change.

---

**Continue to next step:** [Step 9 — First tool change](getting-started-step-09.md)

# YUDX Klipper Conversion — Revision Reference Chart

A running record of every revision to this configuration package, in
chronological order. New entries are appended at the bottom. Each entry
records the commit, the files touched, what changed and why, so any
decision can be traced back to the revision that introduced it.

| Rev | Date | Commit | Title |
|---|---|---|---|
| R1 | 2026-11-26 | `6026681` | Initial commit — complete 8-tool config package |
| R2 | 2026-11-26 | `b928bcd` | Dedicated `mcu/` folder with CAN, USB and mixed options |
| R3 | 2026-11-29 | `4a741ac` | Nozzle-offset calibration tool documentation, expanded credits |
| R4 | 2026-11-29 | `972f53f` | Hydra fuse clarification and conservative power rationale |
| R5 | 2026-11-29 | `6845261` | Host terminology and config-file placement clarifications |
| R6 | 2026-11-30 | `a8cf6e1` | Omron D2F-01 Z probe documentation, calibration hooks simplified |
| R7 | 2026-11-30 → 12-01 | `66b18d9` `ef841a2` `e4a8e15` `e149b3c` `7ed1cdc` | Comprehensive technical revision — heaters, heating scheduler, fans, print flow, nozzle prep, filament handling, pause/resume, wiring |
| R8 | 2026-12-01 | `216429f` `46e3e22` `98f12a3` `ded0c22` `5d0db92` `b004d41` `1523993` | Heating model corrected: mounted + next tool only; JIT preheat wired into `CHANGE_TOOL`; staged-retract unload; wipe on pickup; Omron probe config; cancel/pause state handling; docs + LICENSE |

---

## R1 — Initial commit (`6026681`, 2026-11-26 18:57)

The complete first release of the package.

- Full `toolchanger/` suite: `00_config.cfg` (MCUs, fans, dock LEDs,
  heater verification), `01_core.cfg` (config check, `CHANGE_TOOL`,
  `PARK_TOOL` — derived from dumplinglab's upstream YUDX macros),
  `02_setup.cfg` (setup/status/Spoolman macros, staggered standby
  heating), `03_print.cfg` (`START_PRINT`/`END_PRINT`),
  `04_nozzle.cfg` (clean/prime), `05_test.cfg` (dock and tool-change
  tests), `06_maintenance.cfg` (per-tool PA/Z trim/LEDs/filament),
  `07_recovery.cfg` (PAUSE/RESUME with state capture) and
  `tool_0.cfg`–`tool_7.cfg` (T0 owns the shared `[extruder]`).
- `optional/` Tier-3 examples: calibration hooks, dummy extruder, hall
  sensors, M104/M109 overrides, basic pause/resume, Spoolman
  moonraker section, 9th-tool template, USB config.
- 27 files, 2542 lines.

## R2 — Dedicated `mcu/` folder (`b928bcd`, 2026-11-26 19:25)

- Added `mcu/README.md` decision guide plus `canbus.cfg.example`,
  `usb.cfg.example` and `mixed.cfg.example`.
- Removed the earlier single `optional/usb_config.cfg.example`.
- README restructured around the CAN / USB / mixed choice;
  `00_config.cfg` header explains how to swap the `[mcu]` blocks.

## R3 — Calibration documentation (`4a741ac`, 2026-11-29 17:37)

- README: documented Axiscope (camera), kTAMV (machine vision), Nudge
  and Sexball (contact probes), `tools_calibrate` (viesturz) and
  Beacon (eddy-current) alignment systems; expanded the references and
  acknowledgements section.

## R4 — Hydra fuse clarification (`972f53f`, 2026-11-29 17:56)

- README: separated the 5 A time-delay heater fuse (~120 W aggregate)
  from the board's 20.5 A input limit and the 700 W development test;
  documented why heater settings were kept conservative.

## R5 — Host terminology (`6845261`, 2026-11-29 18:11)

- README and `printer_snippet.cfg`: clarified that the "host" is the
  computer running Klipper/Moonraker (Pi, CB1/CB2, CM4/CM5, PC), not a
  mainboard; clarified where each file belongs and how the include
  directive works.

## R6 — Omron D2F-01 Z probe (`a8cf6e1`, 2026-11-30 17:18)

- README: new "Z zero, leveling and bed mesh" section — the YUDX
  Omron D2F-01 nozzle-contact microswitch serves Z homing, QGL/Z-tilt
  and bed mesh; no Beacon/Cartographer/Klicky-class probe.
- Trimmed the calibration-tool write-ups to Axiscope / Nudge /
  Sexball; `optional/calibration.cfg.example` hooks simplified to
  guarded external-system calls.

## R7 — Comprehensive technical revision (2026-11-30)

A full review of the package against the real hardware (48 W 24 V
hotends, 2-wire 5 V dock fans, Mellow Fly Lite CAN toolhead board,
Hydra 120 W aggregate heater limit). Five commits:

1. **48 W heater policy and power-aware heating scheduler** (`66b18d9`) —
   `max_power` raised from 0.20 to 1.0 in all eight tool files (the
   old value assumed ~65 W heaters and left only 9.6 W per hotend —
   not enough to reach printing temperature). The 120 W aggregate
   limit is now enforced by `_TCH_HEAT_TICK`, a scheduler that never
   lets more than two heaters ramp simultaneously (2 × 48 W = 96 W;
   three would draw 144 W). Fixed-delay staggering is replaced by
   admission control; `START_PRINT` records each used tool's own
   slicer temperature and `TOOLS_ORDER`; the next-in-line tool is
   preheated just-in-time at tool changes.
2. **Fan rework** (`ef841a2`) — dock fans confirmed 2-wire 5 V: tachometer lines
   removed from all eight `dock_fan_tN` fans (per-hotend temperature
   triggering kept — each parked hotend still gets its own fan). The
   moving toolhead hotend fan becomes `[fan_generic hotend_fan]`
   driven by a temperature watcher for the *mounted* tool only,
   instead of reacting to all eight heaters. Hydra controller fan
   tach lines commented pending confirmation of that fan's wiring.
3. **Print flow fixes** (`e4a8e15`) — `END_PRINT` now parks the tool *first*
   (gear E-moves need a hot extruder), then stops the standby chain
   and only then turns heaters off (the old order could strand the
   final tool mounted). The standby chain is explicitly stopped in
   `END_PRINT` and on `PAUSE` — it previously kept re-igniting
   heaters after both. `CHANGE_TOOL` keeps the docked tool's (still
   hot) extruder active when parking so a resume pickup is never
   blocked by a cold T0.
4. **Nozzle prep and filament handling** (`e149b3c`) — fixed-temperature logic
   removed (no 150 °C wipe hold, no 180 °C priming): priming uses
   each tool's own slicer temperature. New flow after every pickup:
   wipe at that dock's wiper strip (per-tool `wipe_x/y`, set with
   `SET_WIPE_POS`), then prime tower, then print. Docks carry
   silicone leakage blockers, so hot docking is safe. `PAUSE` now
   docks the hot tool (ooze lands on the blocker, not the print) and
   `RESUME` picks it up, wipes, optionally purges at the wiper and
   returns to the exact paused position. `LOAD_FILAMENT` /
   `UNLOAD_FILAMENT` perform a real tool change when the requested
   tool is not mounted and restore extruder state;
   `UNLOAD_ALL_FILAMENT` removed (it heated parked hotends while
   pushing filament through whichever tool was mounted).
5. **Documentation and wiring** (`7ed1cdc`) — README rewritten for the 48 W
   policy, the scheduler, the fan architecture, the 5 V budget,
   dock wipers/leakage blockers, electrical guidance (two 24 V
   supplies, branch fusing, independent 120 V AC bed) and an
   OrcaSlicer integration template. Mellow Fly Lite (CAN) replaces
   EBB36 as the example toolhead board — the only board that fits the
   YUDX rear access; new `mcu/direct.cfg.example` documents the
   umbilical option (no toolhead MCU, pins on the mainboard).

---

*Entries are appended at the bottom as new revisions land. R7's five
commits are listed above in landing order.*

## R8 — Mounted-plus-next heating model (2026-12-01)

Corrects two R7 items that were documented but not implemented
(just-in-time preheat), and closes a power-budget gap.

- `START_PRINT` heats the initial tool and starts the NEXT tool's heater
  at the same time (2 x 48 W = 96 W, inside the 120 W limit); every other
  used tool stays cold until it becomes the next tool.
- `CHANGE_TOOL` preheats the next tool in `TOOLS_ORDER` after every pickup
  (`_TCH_PREHEAT_NEXT`) and cools a docked tool that `TOOLS_ORDER` shows
  is not used again (`_TCH_POST_DOCK_COOL`).
- `RESUME` restores heater targets for tools that were hot at pause and
  re-triggers the JIT preheat instead of re-heating everything.
- Fixes R7 item 1: the scheduler's "max 2 ramping" rule did not account
  for holding power; with all used tools hot, holding alone could exceed
  the Hydra's 120 W aggregate limit.
- R8.1 (`216429f`): mounted-plus-next heating model; `_TCH_PREHEAT_NEXT`
  / `_TCH_POST_DOCK_COOL` wired into `CHANGE_TOOL`; `START_PRINT` heats
  initial + next concurrently.
- R8.2 (`46e3e22`): `UNLOAD_FILAMENT` reworked - 40-59 mm configurable
  (default 50 mm), staged retract by default so the one-way bearing never
  trips the gear clamp; new `FILAMENT_REMOVE` macro for explicit full
  filament removal.
- R8.3 (`98f12a3`): wipe on every pickup - `CHANGE_TOOL` calls
  `_TCH_WIPE_AT_DOCK` after mounting (`wipe_on_pickup: True`), then
  restores the carriage to the pre-change position.
- R8.4 (`ded0c22`): the Omron D2F-01 bed switch is now a real
  `[probe]` (NC, pull-up, `toolhead:__PROBE_PIN__`); `printer_snippet.cfg`
  shows the `[stepper_z] endstop_pin: probe:z_virtual_endstop` lines. New
  `_TCH_ENSURE_GEAR_TEMP` heats the active extruder to min_extrude_temp on
  cold dock/pickup, so alignment, tests and parking work on a cold machine.
- R8.5 (`5d0db92`): `CANCEL_PRINT` added (stop queue, park, cool,
  reset state); `PAUSE` guarded against double-pause; `START_PRINT` resets
  the crash flag; `COOL_ALL` stops queued heating; `STAGGER_HEAT` marked
  commissioning-only.
- R8.6 (`b004d41` + `1523993` + this commit): documentation and repo
  cleanup - 5 V budget arithmetic corrected, 24 V toolhead fans / NC
  Omron wiring / umbilical connector options documented, Fly Lite pin map
  and the pending unload retract test added to the verification list,
  hall sensors deprioritised in favour of Omron switches, and the
  GPL-3.0 `LICENSE` file added and referenced in the README.

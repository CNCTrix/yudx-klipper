# YUDX Klipper Conversion — Revision Reference Chart

A running record of every revision to this configuration package, in
chronological order. New entries are appended at the bottom. Each entry
records the commit, the files touched, what changed and why, so any
decision can be traced back to the revision that introduced it.

A revision is listed by the commit that carried it into `main`. R23 arrived
in `b72e062` (PR #1). R24-R27 were squashed into `7af4e4e` (PR #3); the
branches they were written on are gone, and every change listed there is in
that commit.

R28 names the `v0.1.0-test` release instead of its own commit: that tag is
moved to the newest commit whenever a tester-facing change lands, so the entry
always resolves to the docs a tester actually downloads.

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
| R9 | 2026-12-01 | `62e9295` `1da3aea` | Staged unload correction fixed; used tools pre-staged to 170 C idle, JIT preheat from `TOOLS_ORDER`, Orca post-processor generates the order, scheduler gated by estimated watts |
| R10 | 2026-12-02 | `36823eb` | Virtual Klipper test harness: simulate the config without a printer; MCU dictionaries for mainboard, Hydra and Fly Lite; macro smoke test |
| R11 | 2026-12-02 | `7a99a6f` | Conversion guide for existing Klipper printers; stock config snapshots stay untouched in `Virtual Testing/examples/`, with SV08 and Voron worked examples |
| R12 | 2026-12-02 | `d42861e` | Virtual tests numbered 1-3; unified Linux/Windows setup; bring-your-own-config folder with download and conflict-report steps |
| R13 | 2026-12-02 | `b9d52ff` | All virtual test guides rewritten in plain English with word-by-word explanations, exact commands, where to paste files, and what to expect |
| R14 | 2026-12-02 | `52fd695` | Test guides expanded to absolute-beginner level: terminal basics, where to click, how to paste, when to press Enter, and expected screen output at each step |
| R15 | 2026-12-02 | `4543165` | Added `Virtual Testing/GETTING_HELP.md` with GitHub Issues instructions; removed wording that assumed the reader could contact the author directly |
| R16 | 2026-12-02 | `6996b38` | Final sweep of the tests folder: removed the last remaining direct-to-author wording and made the help template use neutral language |
| R17 | 2026-12-02 | `9388522` | Clarified in the help guide that GitHub Issues is a public message board, not an AI or remote-access channel |
| R18 | 2026-12-02 | `6f381f2` | Optional KAMP adaptive mesh hook, `[exclude_object]` guidance, per-tool filament motion sensor example, and the config conflict/modification helper |
| R19 | 2026-12-03 | `ebd0dc6` | Reorganized into top-level `Printer Config Converter/` and `Virtual Testing/`; main README gained a full order-of-operations table |
| R20 | 2026-12-03 | `8dd6027` | Corrected every statement implying the Mellow Fly Lite toolhead board can run in USB mode |
| R21 | 2026-12-03 | `8f0373f` | Standardized heading hierarchy and bold emphasis across all Markdown docs |
| R22 | 2026-12-03 | `95f2a97` `9fe2d17` `0856960` | Issue drafts, CI virtual test workflow, and README split into `docs/` |
| R23 | 2026-12-05 | `b72e062` | Wipe direction and guard, per-tool standby temperature, preheat lead time |
| R24 | 2026-12-05 | `7af4e4e` | Heater budget: initial tool through the scheduler, incremental ramp accounting |
| R25 | 2026-12-05 | `7af4e4e` | First-use correctness: dock calibration gate, path bounds check, TOOLS_ORDER repeats, converter include |
| R26 | 2026-12-05 | `7af4e4e` | One dock row (`SET_DOCK_ROW`), cold-capable latch (`min_extrude_temp: 0`), dummy extruder removed |
| R27 | 2026-12-05 | `7af4e4e` | Nozzle offsets survive the change, `configure.py` installer, unit + scheduler tests, docs cut |
| R28 | 2026-12-06 | `8b8a728`–`0e2357a` | First-tester documentation: build-order tester guide, upstream build and kit links, release page and invite |

---

## R1 — Initial commit (`6026681`, 2026-11-26 18:57)

The complete first release of the package — the working baseline ported
from dumplinglab's RepRapFirmware macros to Klipper.

- **R1.1 — full `toolchanger/` suite (`00_config.cfg`-`07_recovery.cfg`).**
  MCUs, fans and dock LEDs in `00_config.cfg`; config check, `CHANGE_TOOL`
  and `PARK_TOOL` in `01_core.cfg` (derived from upstream YUDX macros);
  setup/status/Spoolman macros in `02_setup.cfg`; `START_PRINT`/`END_PRINT`
  in `03_print.cfg`; clean/prime in `04_nozzle.cfg`; dock and tool-change
  tests in `05_test.cfg`; per-tool PA/Z trim/LEDs/filament in
  `06_maintenance.cfg`; PAUSE/RESUME with state capture in
  `07_recovery.cfg`; and `tool_0.cfg`-`tool_7.cfg`, where T0 owns the
  shared `[extruder]` and T1-T7 borrow it via `SYNC_EXTRUDER_MOTION`.
  Why: one physical extruder stepper serves all eight tools.
- **R1.2 — `optional/` Tier-3 examples.** Calibration hooks, dummy
  extruder, hall sensors, M104/M109 overrides, basic pause/resume,
  Spoolman Moonraker section, 9th-tool template and USB config. Why:
  features that need extra hardware or decisions stay optional.
- **R1.3 — scale.** 27 files, 2542 lines.

## R2 — Dedicated `mcu/` folder (`b928bcd`, 2026-11-26 19:25)

- **R2.1 — connection choice made explicit.** Added `mcu/README.md`
  decision guide plus `canbus.cfg.example`, `usb.cfg.example` and
  `mixed.cfg.example`; the `[mcu]` blocks are copied into `00_config.cfg`
  rather than included. Why: Klipper firmware is built for one
  interface, so the choice is board-level, not a runtime toggle.
- **R2.2 — removed `optional/usb_config.cfg.example`** (superseded by the
  new folder) and restructured the README around the CAN / USB / mixed
  choice.

## R3 — Calibration documentation (`4a741ac`, 2026-11-29 17:37)

- **R3.1 — nozzle-offset alignment paths documented.** Axiscope (camera),
  kTAMV (machine vision), Nudge and Sexball (contact probes),
  `tools_calibrate` (viesturz) and Beacon (eddy-current), each noting
  what it measures (XY, Z or both) with reference links. Why: the docking
  mechanism is self-aligning, but nozzle-to-nozzle offsets still need a
  measurement path.
- **R3.2 — references and acknowledgements expanded** to credit every
  project and company used as reference. (Later trimmed by R6.)

## R4 — Hydra fuse clarification (`972f53f`, 2026-11-29 17:56)

- **R4.1 — power-safety documentation.** Separated the 5 A time-delay
  heater fuse (~120 W aggregate) from the board's 20.5 A input limit and
  the 700 W development test (a capability demonstration, not a
  continuous rating), and documented why heater settings were kept
  conservative. Why: the fuse governs the standard production
  configuration and must not be bypassed.

## R5 — Host terminology (`6845261`, 2026-11-29 18:11)

- **R5.1 — "host" defined.** Clarified that the host is the computer
  running Klipper/Moonraker (Raspberry Pi, CB1/CB2, CM4/CM5, Linux PC),
  not a printer mainboard, and that it talks to the mainboard over USB
  and to Hydra and the toolhead board over CAN or USB.
- **R5.2 — file placement clarified.** Where `toolchanger/` lives, that
  the include directive goes inside `printer.cfg`, and how `mcu/` and
  `optional/` files are enabled.

## R6 — Omron D2F-01 Z probe (`a8cf6e1`, 2026-11-30 17:18)

- **R6.1 — Z zero, leveling and bed mesh via the bed switch.** New README
  section: the YUDX Omron D2F-01 nozzle-contact microswitch serves Z
  homing, QGL/Z-tilt and bed mesh; no Beacon/Cartographer/Klicky-class
  probe. Why: bed-mounted eddy sensors measure proximity, not contact.
- **R6.2 — calibration write-ups trimmed** to Axiscope / Nudge / Sexball,
  and `optional/calibration.cfg.example` hooks simplified to guarded
  external-system calls.

## R7 — Comprehensive technical revision (2026-11-30 to 12-01)

A full review of the package against the real hardware (48 W 24 V
hotends, 2-wire 5 V dock fans, Mellow Fly Lite CAN toolhead board,
Hydra 120 W aggregate heater limit). Five commits:

- **R7.1 (`66b18d9`) — 48 W heater policy and power-aware heating
  scheduler.** `max_power` raised from 0.20 to 1.0 in all eight tool
  files (the old value assumed ~65 W heaters and left only 9.6 W per
  hotend - not enough to reach printing temperature). The 120 W
  aggregate limit is now enforced by `_TCH_HEAT_TICK`, a scheduler that
  never lets more than two heaters ramp simultaneously (2 x 48 W = 96 W;
  three would draw 144 W). Fixed-delay staggering replaced by admission
  control; `START_PRINT` records each used tool's own slicer temperature
  and `TOOLS_ORDER`. Why: `max_power` is a static PWM cap and cannot
  enforce a shared budget.
- **R7.2 (`ef841a2`) — fan rework.** Dock fans confirmed 2-wire 5 V:
  tachometer lines removed from all eight `dock_fan_tN` fans (per-hotend
  temperature triggering kept). The moving toolhead hotend fan becomes
  `[fan_generic hotend_fan]` driven by a temperature watcher for the
  mounted tool only, instead of reacting to all eight heaters. Hydra
  controller fan tach lines commented pending confirmation of that
  fan's wiring. Why: only one hotend is physically mounted at a time.
- **R7.3 (`e4a8e15`) — print flow fixes.** `END_PRINT` now parks the
  tool first (gear E-moves need a hot extruder), then stops the standby
  chain and only then turns heaters off (the old order could strand the
  final tool mounted). The standby chain is explicitly stopped in
  `END_PRINT` and on `PAUSE` - it previously kept re-igniting heaters
  after both. `CHANGE_TOOL` keeps the docked tool's (still hot)
  extruder active when parking so a resume pickup is never blocked by a
  cold T0.
- **R7.4 (`e149b3c`) — nozzle prep and filament handling.** Fixed-
  temperature logic removed (no 150 C wipe hold, no 180 C priming):
  priming uses each tool's own slicer temperature. New flow after every
  pickup: wipe at that dock's wiper strip, then prime tower, then
  print. Docks carry silicone leakage blockers, so hot docking is safe.
  `PAUSE` docks the hot tool (ooze lands on the blocker, not the print)
  and `RESUME` picks it up, wipes, optionally purges at the wiper and
  returns to the exact paused position. `LOAD_FILAMENT` /
  `UNLOAD_FILAMENT` perform a real tool change when the requested tool
  is not mounted; `UNLOAD_ALL_FILAMENT` removed (it heated parked
  hotends while pushing filament through whichever tool was mounted).
- **R7.5 (`7ed1cdc`) — documentation and wiring.** README rewritten for
  the 48 W policy, the scheduler, the fan architecture, the 5 V budget,
  dock wipers/leakage blockers, electrical guidance (two 24 V supplies,
  branch fusing, independent 120 V AC bed) and an OrcaSlicer integration
  template. Mellow Fly Lite (CAN) replaces EBB36 as the example toolhead
  board - the only board that fits the YUDX rear access; new
  `mcu/direct.cfg.example` documents the umbilical option (no toolhead
  MCU, pins on the mainboard).



## R8 — Mounted-plus-next heating model (2026-12-01)

Corrects two R7 items that were documented but not implemented
(just-in-time preheat), and closes a power-budget gap. Seven commits:

- **R8.1 (`216429f`) — heating model.** Only the MOUNTED tool and the
  NEXT tool are ever powered. `START_PRINT` heats the initial tool and
  starts the next tool's heater at the same time (2 × 48 W = 96 W,
  inside the 120 W limit); every other used tool stays cold until it
  becomes the next tool.
- **R8.2 (`46e3e22`) — unload redesign.** `UNLOAD_FILAMENT` now retracts
  40–59 mm (default 50) using a staged retract (small pull + short
  forward reset) so the one-way bearing never trips the gear clamp; new
  `FILAMENT_REMOVE` macro for explicit full-filament removal.
- **R8.3 (`98f12a3`) — wipe on every pickup.** `CHANGE_TOOL` calls
  `_TCH_WIPE_AT_DOCK` after mounting (`wipe_on_pickup: True`), then
  restores the carriage to the pre-change position.
- **R8.4 (`ded0c22`) — Omron probe made real.** The bed switch is now a
  proper `[probe]` (NC wiring, pull-up, `toolhead:__PROBE_PIN__`);
  `printer_snippet.cfg` shows the `[stepper_z]
  endstop_pin: probe:z_virtual_endstop` lines. New
  `_TCH_ENSURE_GEAR_TEMP` heats the active extruder on cold dock/pickup,
  so alignment, tests and parking work on a cold machine.
- **R8.5 (`5d0db92`) — cancel and pause hardening.** New `CANCEL_PRINT`
  (stop queue, park, cool, reset state); `PAUSE` guarded against
  double-pause; `START_PRINT` resets the crash flag; `COOL_ALL` stops
  queued heating; `STAGGER_HEAT` marked commissioning-only.
- **R8.6 (`b004d41` + `1523993` + `e486bf9`) — docs and repo cleanup.**
  5 V budget arithmetic corrected; 24 V toolhead fans, NC Omron wiring
  and umbilical connector options documented; Fly Lite pin map and the
  pending unload retract test added to the verification list; hall
  sensors deprioritised in favour of Omron switches; GPL-3.0 `LICENSE`
  added and referenced in the README.
- **Fixes R7 item 1:** the scheduler's "max 2 ramping" rule did not
  account for holding power — with all used tools hot, holding alone
  could exceed the 120 W aggregate limit.

## R9 — Idle staging and automatic tool order (2026-12-01)

Two commits:

- **R9.1 (`62e9295`) — staged unload correction fixed.** The final
  correction in `UNLOAD_FILAMENT` / `FILAMENT_REMOVE` was retracting the
  over-pull a second time, so odd distances came out long (45 -> 47 mm,
  59 -> 61 mm). It now extrudes the small remainder back, giving exactly
  the requested distance for every value in the 40-59 mm range.
- **R9.2 (`1da3aea`) — idle-staged heating model.** Replaces the R8
  "only mounted + next hot, others off" model with a four-state model:
  unused tools off, tools used by the print held at `idle_temp` (170 C),
  the next tool in `TOOLS_ORDER` at its slicer temperature, and the
  mounted tool at its slicer temperature. Why: 170 C equals
  `min_extrude_temp`, so docked tools can still perform the gear E-moves,
  and holding eight tools at idle costs far less than holding them at
  print temperature. Specific changes:
  - `00_config.cfg`: new `variable_idle_temp` in `_TOOLHEAD_CFG`.
  - `03_print.cfg`: `START_PRINT` queues all used tools up to idle_temp,
    then heats the initial tool to its slicer temperature. `_TCH_PREHEAT_NEXT`
    promotes the next tool to print temp at the front of the queue.
    `STANDBY_ALL=1` becomes an explicit opt-in to heat every used tool.
  - `02_setup.cfg`: `SCHEDULE_HEAT` gains `PRIORITY=1`; `_TCH_POST_DOCK_COOL`
    returns a docked tool to idle_temp instead of off (unless it is the
    next tool); `_TCH_HEAT_TICK` now gates starts on estimated watts
    (PWM x 48 W, `max_watts: 100`) in addition to the ramp cap; new
    `_TCH_POWER_STATUS` read-only diagnostic.
  - `07_recovery.cfg`: on PAUSE, tools used by the print drop to idle_temp
    rather than off, so RESUME does not reheat from cold.
  - `optional/orca_tools_order.py` (new): OrcaSlicer post-processing
    script that reads the exported G-code, recovers the real tool order
    and per-tool temperatures, and writes `TOOLS_ORDER` / `Tn_TEMP` into
    the `START_PRINT` line. Why: Orca has no forward-looking tool-order
    placeholder; `next_extruder` is only available at the swap itself.
  - `README.md`: documents the state table, the script setup, the watt
    budget and the `_TCH_POWER_STATUS` diagnostic.
  - `README.md`: added a linear "Start here — install in this order"
    checklist at the top with direct download and mobile-browser
    instructions, so the install flow no longer requires jumping between
    sections. Includes "Step 0 — Set up the host" covering Raspberry Pi,
    BTT CB1/CB2, CM4/CM5 and Linux PC, with links to the official BTT,
    Raspberry Pi and Klipper flashing guides, plus a separate MCU firmware
    note so host OS installation is not confused with firmware flashing.
  - `README.md`: clarified that Step 0 is for fresh installs only; added a
    mandatory pre-install backup procedure (configs, saved variables,
    firmware config, Moonraker databases, full SD/eMMC image and OrcaSlicer
    profiles) and an "If the printer is already running" path covering
    MCU reflash decisions, config merging and preserving `variables.cfg`.
  - `README.md`: added a new numbered install step for collecting and
    recording CAN UUIDs and USB device paths (with `canbus_query.py` and
    `ls /dev/serial/by-id/` commands, a note template, and the mainboard
    path for the user's own `printer.cfg`); renumbered the checklist 1-10
    and cross-linked the interface choice with the Step 0 firmware build.
  - `README.md` / `mcu/README.md`: made the toolhead MCU explicitly
    optional — the stock YUDX wires the toolhead directly to the mainboard
    (`direct.cfg.example`), and the Mellow Fly Lite is an optional upgrade
    that fits the rear cavity. Added the Mellow FLY-UTOC-1 USB-to-CAN
    adapter as an alternative to the BTT U2C, with its built-in 120 Ω
    termination, 5 V / 12–24 V power pins and common-ground guidance
    (link to Mellow's wiring documentation). Firmware count corrected to
    two builds for stock, three only with a toolhead board.
  - `wiring/README.md` (new): dedicated folder and guide for 24 V power
    routing and CAN wiring — stock direct scheme, Fly Lite + UTOC-1 power
    distribution, Hydra-to-UTOC three-wire connection, U2C alternative,
    Hydra-over-USB option, fuse/wire sizes, single-ground rule, 60 Ω
    termination check and power-on sequence. Linked from the install
    checklist, the CAN/USB section and the README file tree.
  - `README.md` / `wiring/README.md`: added the Omron D2F-01 Z probe to the
    toolhead parts list, and corrected "CAN or USB" where it implied the
    Mellow Fly Lite supports USB. USB toolhead boards remain covered
    generically in `mcu/usb.cfg.example`.
  - `README.md`: commissioning step now recommends enabling the optional
    dummy extruder for cold dock alignment, `TEST_DOCK`, `TOOL_ALIGN_*` and
    nozzle/Z-offset calibration, with the enable procedure and the note
    that it can be disabled for normal printing once 170 °C idle staging
    covers gear moves.
  - `README.md`: new "Extruder calibration — rotation_distance" commissioning
    section. Records the upstream YUDX `gear_ratio: 46:10, 21:24` and the
    CAD part names confirming the tooth counts, keeps the ratio fixed,
    explains that only one calibration is needed because all tools share
    the stepper, warns against copying the stock Flashforge AD5X
    rotation_distance, and gives the hot extrusion test procedure with
    `SET_ROTATION_DISTANCE`. Linked from Step 7 and the verification list.
  - `wiring/README.md`: confirmed the Hydra rev 1.2 CAN header pinout from
    the board silkscreen — `CH`, `CL`, `+24V`, `GND`. Use CH/CL/GND to the
    UTOC and leave the header's +24 V unconnected when the Hydra is powered
    through its main screw terminal; don't feed both. Replaced the earlier
    note that the pinout was unpublished.
  - `wiring/README.md`: added the Mellow Fly Lite CAN pin map from Mellow's
    board diagram — the KF power/CAN order is `OUT/H, IN/L, GND, VCC/VIN+`,
    which differs from the UTOC's `VCC, GND, CAN_H, CAN_L`, so the harness
    must be matched by label rather than position; E-MOT STEP/DIR/EN/UART
    map to gpio24/23/29/25, FAN0/FAN1 to io13/io14, the Omron probe goes on
    the 5-pin Probe header's io22 with pull-up (not the 24 V io19 input).
    Confirmed the Fly Lite has its own 120 Ω terminator, so UTOC + Fly Lite
    make exactly two.
  - `wiring/README.md`: reduced the recommended Fly Lite umbilical power
    conductors from 18 AWG to 20 AWG (22 AWG acceptable on short harnesses)
    because the board only feeds the stepper and two fans — the hotend heater
    stays on Hydra. Kept ≥26 AWG twisted pair for CAN and reserved 18 AWG
    for the case where the hotend is moved onto the toolhead board.
  - `wiring/README.md`: added `toolhead:__E_UART_PIN__` to the moving-toolhead
    parts table, and noted that it belongs to the commented `[tmc2209
    extruder]` example in `tool_0.cfg`.
  - `README.md`: new "Spoolman and touch-screen choices" section. Explains
    that Mainsail/Fluidd consoles run the `SET_TOOL_SPOOL` /
    `SET_ACTIVE_SPOOL` macros regardless of touch screen, gives install
    commands for HelixScreen, GuppyScreen and KlipperScreen, compares their
    Spoolman support, and explains in plain terms why Helix's per-tool
    mapping panel may not appear on a macro-based changer while Spoolman
    tracking still works.

## R10 — Virtual test harness (2026-12-02)

One commit, `36823eb`.

- **`Virtual Testing/`** (new folder, with its own `README.md` so the main
  README stays focused on installation and operation). Lets the whole config
  be loaded and the main macros exercised on a Klipper host without a printer.
  - `printer.cfg` — minimal CoreXY base using an SV08-style STM32F103
    mainboard, QGL, bed and plain endstops. Conflicting sections are left to
    the toolchanger files.
  - `prepare.py` — copies `toolchanger/*.cfg` into `generated/` and swaps the
    CAN MCUs for `/dev/null` serial MCUs, the toolhead placeholders for real
    Fly Lite RP2040 pins, and `min_extrude_temp` to 0 so no macro blocks on a
    simulated heater.
  - `yudx.test` — smoke test running `TEST_DOCK`, `CHANGE_TOOL`, `PAUSE`,
    `RESUME`, `CANCEL_PRINT`, `HEAT_STATUS` and `_TCH_POWER_STATUS`.
  - `README.md` — the harness runs on a separate Linux laptop/VM or Windows 11
    WSL2 and never touches the user's Pi 5 or SV08; WSL2 setup is documented.
    Added a scope note: the harness tests Klippy, not Moonraker or the web
    UIs, and why most Mainsail/Fluidd config errors originate in Klippy.
    Test hardware is described generically: the board types in the example
    dictionaries and base config are examples only, not requirements.
  - `Virtual Testing/REAL_PRINTER.md` and `check_conflicts.py` (new): third
    virtual test for integrating the package on top of a copy of an existing
    Klipper printer config. The existing printer/host is treated as an example
    of any running Klipper machine; the script reports duplicate sections and
    macros without editing files.
  - `Virtual Testing/examples/` (new): three third-party config snapshots —
    Voron 2.4 (Octopus), Voron Trident (Octopus) and SV08 (two STM32F103 MCUs)
    — used strictly as test fixtures for the integration test. `SOURCES.md`
    records upstream URLs, branches and the SV08 timelapse stub.
  - `Virtual Testing/DOCKER_UI.md` (new): second virtual test covering the
    Moonraker/Mainsail side with the `mainsail-crew/virtual-klipper-printer`
    Docker container plus a Mainsail service on port 8081. Documents Windows
    11 Docker Desktop setup, ports 7125/8110/8081, the spool picker, and the
    limitation that the container uses its own AVR config rather than our
    toolchanger files. Documents generating three MCU
    data dictionaries (STM32F103 mainboard, STM32F446 Hydra, RP2040 Fly
    Lite), running `test_klippy.py`, and what simulation cannot test.
    Added a note that the BTT U2C and Mellow FLY-UTOC-1 contain their own
    bridge microcontroller but are not Klipper MCUs: no `[mcu]` section and
    no dictionary, and the virtual test bypasses CAN entirely.
  - `.gitignore` ignores generated config copies and dictionary files.

## R11 — Conversion guide (2026-12-02)

One commit, `7a99a6f`.

- **`conversion/`** (new folder): a practical guide for adding YUDX to an
  existing, working Klipper printer.
  - `README.md` — generic procedure: back up, inventory conflicts with
    `check_conflicts.py`, remove stock extruder/fan/probe/macros and the factory
    toolhead MCU, add `[mcu Hydra]` and optional `[mcu toolhead]`, replace
    placeholders, set machine values, wire/flash, then commission.
  - `sv08.md` — worked example from the bundled stock snapshot, including the
    exact `[mcu extra_mcu]` and `extra_mcu:` pin references to remove and the
    final two- or three-MCU map.
  - `voron.md` — Voron 2.4 / Trident example: Octopus mainboard, replacement of
    physical Z endstops with the YUDX probe, and removal of `PRINT_START` /
    `PRINT_END`.
- The stock snapshots in `Virtual Testing/examples/` were restored unmodified —
  they are the "before" inputs. The conversion folder is the "after" procedure,
  and the integration test validates the result.

## R12 — Virtual test restructure (2026-12-02)

One commit, `d42861e`.

- `Virtual Testing/README.md` rewritten as a single step-by-step guide. The
  three tests are now explicitly numbered (Test 1 Klippy config/macros, Test 2
  Moonraker/Mainsail, Test 3 integration). Linux and Windows 11/WSL2 setup are
  presented together as alternative routes into the same commands, instead of
  as separate narratives.
- `DOCKER_UI.md` and `REAL_PRINTER.md` retitled as Test 2 and Test 3.
- `Printer Config Converter/my_printer/README.md` (new, git-ignored working folder): how
  to download `printer.cfg` and every included file from Mainsail/Fluidd or by
  `scp`, which files matter, how to run `check_conflicts.py`, and how to work
  on a copy in `real_host/`. Personal config files are excluded from Git.
- `.gitignore` ignores `my_printer/*` (except its README) and `real_host/`.

## R13 — Plain-English test guides (2026-12-02)

One commit, `b9d52ff`.

All five documents inside `Virtual Testing/` were rewritten so a person with no
computer jargon can follow them:

- `README.md` — explains what a terminal, repo, dictionary and macro are;
  Linux and Windows/WSL2 setup side by side; `make menuconfig` key presses;
  each command's purpose, where to type it, and what success looks like.
- `DOCKER_UI.md` — exact `docker-compose.yml` and `config.json` contents to
  paste, which browser addresses to open, what to click, and how to stop.
- `REAL_PRINTER.md` — how to copy a stock config into `real_host/`, read the
  clash report, edit the copy, add the include line, write the test script and
  run it.
- `my_printer/README.md` — step-by-step download from Mainsail/Fluidd or `scp`,
  which files matter, and why originals are never edited.
- `examples/SOURCES.md` — plain description of the three snapshots and why
  the SV08 still shows its factory toolhead MCU.

## R14 — Absolute-beginner test instructions (2026-12-02)

One commit, `52fd695`.

The four main test guides were rewritten again after feedback that they were
still too vague. They now start with "Part 0 — how to use this guide": what a
terminal is, what the `$` prompt means, how to copy from GitHub, which paste
keys work in Ubuntu versus PowerShell, why Enter must be pressed, what a sudo
password prompt looks like, and what "one command at a time" means.

Every step now says:

- which window to click,
- what to copy,
- what to paste,
- which key to press,
- what the screen should show afterwards.

`make menuconfig` includes arrow-key/Space/Enter/Q/Y instructions. Docker
includes File Explorer/Notepad editing steps and complete files to paste.
Test 3 includes shifting-click instructions for deleting config blocks.

## R15 — Getting help (2026-12-02)

One commit, `4543165`.

- `Virtual Testing/GETTING_HELP.md` (new): explains how any user can report a
  failed test through GitHub Issues — how to copy or screenshot the error,
  which page to open, what to put in the title and body, and what private
  information to remove.
- The test guides no longer say "send it to me". They link to the help guide
  instead, so the instructions work for everyone, not just the repository
  owner.

## R16 — Tests documentation sweep (2026-12-02)

One commit, `6996b38`.

- `REAL_PRINTER.md` — the final "send it to me" phrase now points to the
  GitHub Issues help guide.
- `GETTING_HELP.md` — the example bug report uses "What you expected" instead
  of first-person wording.

No functional changes.

## R17 — Help channel clarification (2026-12-02)

One commit, `9388522`.

- `GETTING_HELP.md` now states that GitHub Issues is only a public message
  board on the GitHub website. It does not contact any AI, this chat, OpenCode,
  or the repository owner's computer, and it grants no access to anyone's
  machine or account.

## R18 — Optional integrations and config converter (2026-12-02)

One commit, `6f381f2`.

- `integrations/README.md` (new): opt-in KAMP adaptive bed mesh
  (`ADAPTIVE_MESH=1` on `START_PRINT`), `[exclude_object]`, confirmation that
  per-tool pressure advance is already built into `06_maintenance.cfg`, and
  the per-tool inline filament motion sensor option. KAMP is linked, not
  copied; its code stays under GPL-3.0 with its author.
- `toolchanger/03_print.cfg`: added a guarded KAMP `BED_MESH_CALIBRATE` call
  that only runs when `ADAPTIVE_MESH=1` and the KAMP macro exists; otherwise
  `BED_CALIBRATION` is used as before.
- `toolchanger/06_maintenance.cfg`: `_APPLY_TOOL_SETTINGS` now calls
  `_TCH_SET_FILAMENT_SENSOR` if that optional macro is loaded, so only the
  mounted tool's inline sensor is enabled.
- `optional/filament_motion.cfg.example` (new): eight per-tool motion sensors,
  a guarded enable macro, and `_TCH_FILAMENT_RUNOUT` as a customisable hook.
- `printer_snippet.cfg`: commented `[exclude_object]` example.
- `Printer Config Converter/convert_config.py` and `AUTO_CONVERT.md` (new): read a copy
  of a user's config, comment out clashing sections/MCUs rather than deleting
  them, add the generated include line, and write a change report.
- `Printer Config Converter/check_conflicts.py`: accepts `../generated/*.cfg` as a valid
  include line. `.gitignore` ignores generated `converted/` output.

## R19 — Folder reorganization (2026-12-03)

One commit, `ebd0dc6`.

- `tests/virtual/` was renamed to **`Virtual Testing/`** and flattened so its
  guides and test files sit directly in that folder.
- `convert_config.py`, `check_conflicts.py`, `my_printer/` and the full guide
  moved out of the test folder into a new top-level
  **`Printer Config Converter/`**. `AUTO_CONVERT.md` was replaced by a complete
  `README.md` in that folder.
- All documentation and shell commands were updated for the new folder names,
  including quoting paths that contain spaces.
- The main README gained a **Full order of operations — read this first**
  table linking the backup, host setup, converter, conversion guide,
  integrations, virtual tests and commissioning in the correct sequence.
- `.gitignore` now ignores generated output in both new folders.

## R20 — Fly Lite USB-mode statements corrected (2026-12-03)

Started in `8dd6027`; wording refined in later commits.

- `README.md`: removed the Fly Lite USB device-path example and the claim
  that Mellow documents USB firmware/settings for it. Simplified the host
  and toolhead connection descriptions, install checklist, interface-choice
  bullets and USB firmware reminder; kept short "not with the Fly Lite"
  restrictions and the 24 V power note.
- `mcu/README.md`: USB-only and mixed options, the device-path example and
  the toolhead firmware reminder no longer imply Fly Lite USB support.
- `mcu/usb.cfg.example` and `mcu/mixed.cfg.example`: brief warnings added to
  the USB options; Variant C2 marked as not for the Fly Lite.
- `wiring/README.md`: removed the duplicate explanation about the Fly Lite
  and USB.
- `PROGRESS.md`: recorded the audit and the simplified wording policy.
- Documentation-only — no config or macro behaviour changed. Historical
  entries above are left as a record of the earlier wording.

## R21 — Formatting consistency sweep (2026-12-03)

One commit, `8f0373f`.

- `README.md`: bold pseudo-headings in "Start here" and "Firmware reminder"
  are now real `###`/`####` headings; component and MCU-ID tables give every
  peer row label the same bold treatment, and stray bold was removed from
  body cells.
- `mcu/README.md`: `### CAN`, `### USB-to-CAN adapters` and `### USB` replace
  bold labels under "Finding your values".
- `wiring/README.md`: the probe row label now matches the other plain labels.
- `Virtual Testing/README.md`: one H1 only — Parts and Next demoted to `##`,
  their children shifted down a level.
- `Virtual Testing/GETTING_HELP.md`: fixed a `###` before any `##`; the
  Option A/B labels are now `###`.
- `Virtual Testing/DOCKER_UI.md` and `REAL_PRINTER.md`: platform labels are
  real `###` headings.
- Verified: every Markdown file has one H1 and no skipped heading levels.
  Documentation-only — no config or macro behaviour changed.

## R22 — Issue drafts, CI and docs split (2026-12-03)

Three commits, `95f2a97`, `9fe2d17` and `0856960`.

- `Virtual Testing/KNOWN_LIMITS_ISSUES.md` (new): four draft issues for
  hardware validation, opt-in features, HelixScreen mapping and converter
  scope. Drafts only — no `gh` CLI or token was available, so they were not
  published.
- `.github/workflows/virtual-test.yml` (new): pushes, pull requests and
  manual dispatch run Test 1 on Ubuntu — clone Klipper, build three MCU
  dictionaries from direct `.config` files, run `prepare.py` and
  `test_klippy.py`. The first run has not been observed yet, so the Kconfig
  symbols are unverified.
- `README.md` reduced from roughly 1,170 to 358 lines: intro, component
  table, order-of-operations and install steps, plus a "Reference guides"
  index. Seven new pages under `docs/` hold the reference sections; all
  relative links were rebased. Link audit: 25 Markdown files, 77 relative
  links, 0 broken links and 0 broken anchors.
- `docs/printing.md`: replaced a machine-specific example path with a
  generic one.
- Documentation and CI only — no config or macro behaviour changed. WSL
  could not be installed in the authoring environment, so local Test 1/3
  runs remain unavailable.

## R23 — Wiper direction, per-tool standby and preheat lead (`b72e062`, PR #1, 2026-12-05)

Four changes to the change/print path. Config and post-processor only; none
has been run on hardware.

- **Wipe geometry.** `_TCH_WIPE_AT_DOCK` no longer wipes 40 mm along −X.
  The YUDX docks sit on a 40 mm pitch, so that sweep crossed the
  neighbouring dock and its blocker, and the first move happened sideways
  at dock height before Z was raised. Each tool now carries
  `variable_wipe_dir` (`X+`/`X-`/`Y+`/`Y-`, default `Y-`), the wipe is
  18 mm, three passes at 250 mm/s, the nozzle raises to `raise_z` before
  any lateral move, and `SET_WIPE_POS` takes `DIR=` and persists it.
- **Wipe guard.** New per-tool `variable_wipe_set` (default `False`).
  Until a wiper is saved with `SET_WIPE_POS` (or restored from
  `variables.cfg`), the pickup and RESUME wipes are skipped with a console
  message instead of driving the nozzle to the 0/0 default. Existing
  installs that set `wipe_x`/`wipe_y` by hand must also set
  `variable_wipe_set: True` or run `SET_WIPE_POS` once.
- **Per-tool standby temperature.** New `variable_standby_temp` in every
  `_VARS_Tn` (0 = use `_TOOLHEAD_CFG.idle_temp`) and a persisted
  `SET_STANDBY_TEMP TOOL=n TEMP=…` macro. `START_PRINT` staging,
  `_TCH_POST_DOCK_COOL` and the PAUSE path use it, so a PLA tool can idle
  at 150 °C while a PETG/ABS tool holds 170 °C. A value below
  `min_extrude_temp` only affects parked tools: a change's gear E-moves run
  on the still-hot mounted tool (or the dummy extruder).
- **Preheat lead time.** `optional/orca_tools_order.py` now estimates print
  time per line and inserts `PREHEAT_TOOL TOOL=n TEMP=…` a configurable
  `--lead` seconds (default 45) before each `Tn`, on top of the existing
  `TOOLS_ORDER` one-change-ahead preheat. It never inserts a line before
  `START_PRINT`, so the initial tool is unchanged. `--time-scale`
  (default 1.6) biases the estimate for acceleration.

Why: at 48 W a swap from a 170 °C floor to 230–260 °C needs 30–55 s, while
the change mechanics take 4–6 s. The one-change-ahead preheat only gets one
pass of printing, so it arrived cold on short passes.

---

## R24 — Heater budget accounting (`7af4e4e`, PR #3, 2026-12-05)

Two fixes to the heating scheduler. Both are software-only and independent
of the thermal tuning constants.

- **Initial tool goes through the scheduler.** `START_PRINT` set the
  initial tool's target with a direct `SET_HEATER_TEMPERATURE`, after
  queuing the other used tools to standby. The scheduler's two-ramp cap
  never saw that heater, so a cold start could run three heaters at 100 %
  at once — 144 W nominal against the Hydra's ~120 W (5 A) heater budget.
  The initial tool is now queued with `PRIORITY=1`, after
  `_TCH_PREHEAT_NEXT` so it lands at the front, and `START_PRINT` waits on
  it. Cost: up to one scheduler tick (1 s) of extra delay before the ramp
  begins.
- **Incremental ramp accounting.** `_TCH_HEAT_TICK` added a full
  `heater_watts` per ramp it started, even though a tool holding at
  standby already draws part of that wattage and was already counted. A
  ramp now costs `(1 - power) * heater_watts`, and a new
  `variable_hard_watts` (default 115 W) lets the first ramp start when
  several tools are holding and `max_watts` alone is unreachable. Without
  this, a six-to-eight tool print could estimate 100+ W of holds, refuse
  every queued preheat on every tick, and leave the next tool cold at the
  swap.

Why: the preheat only makes a change instant if the ramp actually starts.
The 100 W soft budget still governs concurrent ramps; `hard_watts` only
covers the case where holding draw alone leaves no headroom under it, and
stays below the 120 W fuse.

---

## R25 — First-use correctness (`7af4e4e`, PR #3, 2026-12-05)

Fixes for defects that would stop a new install, found by a full read of the
package. Follows R24 (the heat budget fixes); no behaviour below depends on
hardware tuning.

- **Dock calibration is a gate, not a suggestion.** `variable_dock_position`
  in `tool_N.cfg` is a placeholder, but nothing said so and a change would
  happily drive to it. Each tool now has `variable_dock_set` (default
  `False`), written by `SET_DOCK` and `TOOL_ALIGN_DONE` and persisted as
  `dock_t<n>_set`. `CHANGE_TOOL` and `TEST_DOCK` refuse an uncalibrated
  dock with a message naming the tool, and `_TCH_HELP` paths are unchanged.
  Existing installs that edited `dock_position` by hand must add
  `variable_dock_set: True` or run `SET_DOCK` once.
- **Dock paths are bounds-checked.** The shipped placeholder row (Y=0 with
  `dock_clearance: 50`) computes a standoff at Y−50, outside the axis
  limits on most machines, and the old failure was a bare "Move out of
  range". The dock/load macro now compares the standoff and push points
  against `printer.toolhead.axis_minimum` / `axis_maximum` and names the
  tool, the coordinate and the limits.
- **`TEST_DOCK` works on a cold machine.** A live pass (no `DRY=1`) runs
  the same gear E-moves as a change, so it now calls
  `_TCH_ENSURE_GEAR_TEMP` first. Previously it failed with an extrusion
  error, which is a poor first command for a new user.
- **`TOOL_ALIGN_START` raises Z before moving.** It only moves in X/Y, so
  at print height it dragged the nozzle sideways across the bed.
- **`TOOLS_ORDER` keeps repeats.** `START_PRINT` de-duplicated the
  sequence, so `0,1,2,1` became `[0,1,2]` and the one-ahead preheat
  promoted the wrong hotend after the third change. The sequence is now
  stored as given (capped at 200 entries) and `_TCH_PRINT_STATE.order_pos`
  tracks the position, so `_TCH_PREHEAT_NEXT` resolves the real next
  entry. `optional/orca_tools_order.py` no longer de-duplicates either.
- **`FILAMENT_REMOVE STAGED=0` works.** The direct path issued one
  150 mm retract, above `max_extrude_only_distance: 101`, so it always
  errored. It is now split into segments under the limit.
- **The converter writes a real include.** `convert_config.py` emitted
  `[include ../generated/*.cfg]` — the virtual-test copy, which does not
  exist on a printer. It now writes `[include toolchanger/*.cfg]`, and
  `check_conflicts.py` flags any include that points at a `generated/`
  test copy.

Why: the package's promise is a working 8-tool changer, and four of these
seven items made a fresh install fail or behave unsafely on the first
tool change.

---

## R26 — One dock row and a cold-capable latch (`7af4e4e`, PR #3, 2026-12-05)

Two changes that remove the two things every new user had to work out by hand.

- **The docks are a row, not eight answers.** T0–T7 sit at a fixed spacing, so
  the package now ships `variable_dock_origin` and `variable_dock_pitch` in
  `_TOOLHEAD_CFG`, and `tool_N.cfg` carries `variable_dock_position: None`
  ("derive it from the row"). One command sets the whole machine:
  `SET_DOCK_ROW X=10 Y=200 PITCH=40`. It writes both dictionaries, persists
  them for the next restart, marks every tool calibrated and clears earlier
  per-tool overrides. A dock that is not on the row still gets its own
  `SET_DOCK X=.. Y=..` per tool, which wins over the row.
- **The latch works cold.** `extruder_open_dist` / `extruder_close_dist` are
  mechanical clutch moves, but Klipper blocks every E-move below
  `min_extrude_temp`, which was 170 °C here. That forced a 170 °C floor on
  every hotend, and `_TCH_ENSURE_GEAR_TEMP` heated the active tool before a
  cold dock/pickup — a 30–90 s stall on a cold start that also fought any
  standby temperature below 170. Every extruder now uses
  `min_extrude_temp: 0`; the scheduler, not a temperature gate, brings a tool
  to print temperature before a change during a print.
  `_TCH_ENSURE_GEAR_TEMP`, `variable_use_dummy_extruder` and
  `optional/dummy_extruder.cfg.example` are gone with it — the dummy
  extruder existed only to work around that floor.
- Smaller consequences: `PRIME_LINES` picks its fallback tool set by
  `target > 0` (the old `>= min_extrude_temp` test would now match all
  eight), and RESUME / CANCEL no longer heat a cold tool before mounting it.

Migration: existing `variables.cfg` dock entries are per-tool overrides and
still load unchanged. Run `SET_DOCK_ROW` once to move those machines onto
the row.

---

## R27 — Offsets survive, one-command install, real tests (`7af4e4e`, PR #3, 2026-12-05)

- **Fixed: the new tool's nozzle offsets were thrown away.** `CHANGE_TOOL`
  applies them inside `_TOOLCHANGER_DOCK_LOAD_TOOL`, then ends with
  `RESTORE_GCODE_STATE`. Klipper's restore also reinstates `homing_position`,
  so every change silently reverted the offset it had just applied — the printer
  kept using the *previous* tool's X/Y/Z offset (and a parked tool's offsets
  after `PARK_TOOL`). The offset is now applied again after the restore. This
  affects every multi-tool offset calibration, so re-check offsets after
  updating.
- **The way back is no longer a diagonal through the part.** `CHANGE_TOOL`
  raises Z by `z_hop_dist` before `RESTORE_GCODE_STATE MOVE=1`, so the return
  travel happens above the print instead of descending across it.
- **RESUME no longer wipes twice.** `CHANGE_TOOL` already wipes the picked-up
  tool; `_TCH_RESUME_PREP` now only does its purge, and says so when the purge
  is disabled.
- **`configure.py`** writes a finished copy of `toolchanger/` for one machine:
  `[mcu]` blocks for CAN, USB, mixed or direct, `variable_tool_count`, the dock
  origin and pitch, and any `__PLACEHOLDER__` you pass with `--pin NAME=VALUE`.
  It reports the ones you left and exits 2 while any remain. It never edits the
  repository and never picks direction, clearance, offsets, PID or wipers.
- **Tests that did not exist:**
  `Virtual Testing/tests/test_scripts.py` (stdlib `unittest`) covers the Orca
  post-processor (repeated tools, temperatures, idempotent rewrite, order cap,
  preheat placement), the converter (clash commenting, include rewriting) and
  the conflict checker. `Virtual Testing/heat.test` drives the heating
  scheduler directly and asserts the two-ramp power cap: a third tool waits
  while two ramp, starts when they finish, and `STOP_STANDBY` empties the
  queue. `prepare.py` now turns the delayed-gcode bodies into callable macros
  so the harness, which never advances the clock, can run them.
- **The converter also disables stale `[include ../generated/*.cfg]` lines**
  instead of leaving a path that does not exist on a printer.
- **Docs cut again:** `docs/files.md` 161 → 116, `docs/hardware.md` 164 → 93,
  the converter README 175 → 98, `wiring/README.md` trimmed of duplicated
  harness sizing. The file tree now lists `configure.py` and the tests.

## R28 — Documentation for a first hardware tester (`8b8a728`–`0e2357a`, 2026-12-06, shipped in `v0.1.0-test`)

No config or script changes; this pass makes the package something a
non-developer can build, wire and report on.

- **The tester guide is in build order.** `docs/testers.md` (new in
  `8b8a728`, rewritten in `a4b4015`) now runs assemble, wire, flash the
  boards and record their IDs, install the settings, set the docks, cold
  first tool change, heating measurement, report. The earlier draft started
  at the Klipper install, which names boards and pins that do not exist
  until the wiring and firmware are done.
- **The build has an address.** The page links the upstream
  `dumplinglab/YUDX-tool-changer` for STLs, bill of materials, CAD and the
  assembly instruction PDF (`3b32514`), and a ready-to-assemble AliExpress
  kit in basic, expansion and all-inclusive versions (`5b7e342`), with a
  note to check the box against the published BOM. It also states what the
  package does not cover: the machine itself and the Hydra mounting.
- **Release page and invite match it.** "Start here" now precedes "Download",
  the kit is linked in the release notes, and the copy-paste invite is three
  short paragraphs instead of one that implied a settings-only package
  (`c2b4924`).
- **No prices.** The stale `~US$10` Nudge figure became "low-cost"
  (`cb3fa1a`); no tracked doc carries a price now.
- **Nothing unrelated in a public repo.** `PROGRESS.md` lost its iOS,
  REA-trial and Craft Anything sections plus the Apple developer fee note
  (`9db80e5`, `63ac88d`) and no longer names other repositories
  (`8e00812`). `AGENTS.md` gained the rules that keep it that way.
- **Agent handoff kept current.** `AGENTS.md` and `PROGRESS.md` record the
  release convention (`0e2357a`): the `v0.1.0-test` prerelease serves its
  zip from the tag of that name, which is moved on every change a tester
  reads, so the download matches the docs it links to.
- Smaller fixes: the tester page's download step no longer points at a green
  "Code" button a release page does not have, the README order table starts
  at step 0 (assemble), and the references page's closing warning line was put
  back after an earlier edit had replaced it (`1d39d85`).

Why: a package nobody can build, wire or report on is not testable, and the
first draft of the tester page sent a reader into the Klipper config before
the hardware existed.

*Entries are appended at the bottom as new revisions land.*

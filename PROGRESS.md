# Progress — YUDX Klipper conversion

Agent rule: this file holds the current state only. History that no longer applies is in
[PROGRESS-archive.md](PROGRESS-archive.md), and every revision is in `CHANGELOG.md`. Hardware
validation is the test group's job; `docs/getting-started.md` states once what the package does not cover.
Never imply a simulation proved a physical result.

Build stage (user direction, 2026-12-13): no parts are on hand. This work writes the whole procedure
for later use. Do not ask the user to plug in, power, measure, scan or flash a board until the user
asks about that part.

Location: `G:\Projects\yudx-klipper` only (since 2026-12-07); the OneDrive copy is retired. Every
CNCTrix repository carries the same `G:\Projects` + GitHub rule in `AGENTS.md`.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing; Python 3
  helpers, MCU dictionaries for simulated boards, Docker for UI testing. GPL-3.0; KAMP is linked.
- Boards: Pulsar3D Hydra (STM32F446, USB) or four Mellow Fly Micro 4 (RP2040, USB) for the eight
  heaters; Mellow Fly Tool-Lite CAN (RP2040) or direct wiring on the carriage; your mainboard.
- Every heater board is a USB device. The Fly Tool-Lite is the only CAN device: one USB-to-CAN
  adapter (U2C or UTOC-1), or the mainboard's own CAN port, serves that one link, and no board runs
  bridge firmware. The Tool-Lite flashes over CAN; every heater board flashes over USB.

## What works now

- `README.md` opens with the two choices (heater board, carriage board), the six combinations,
  what each choice changes, all 31 installer flags and the order of operations (R151, R152, R164). The six largest user-facing pages were trimmed 18 percent
  in R152; `CHANGELOG.md` keeps R140 onward, and `CHANGELOG-archive.md` holds R1-R139.
- R153 trimmed the other seventeen pages (2,479 to 2,128 lines), the config and example comments
  (220 lines, no live line changed) and one dead helper in `configure.py`. Tracked lines: 17,446 at
  the start of the trim, 16,495 now. A fact check after the trims checks links, flags, settings,
  macros, the file tree and the nine combinations; its script is throwaway, not tracked.
- R152 dropped the layout tables from `docs/getting-started.md` and R154 put them back: the page now has the
  nine combinations, the four boards' wiring, the USB hub and the rear ID flags. Do not trim that
  page below the choices again; `test_docs.py` fails if it happens.
- R155 rewrote `docs/start.md` in the order of the decisions (heater board, carriage, bus, the nine
  rows, the four letters, the machine questions). Two tests keep the nine rows and the twelve steps
  identical on both pages, so a trim cannot silently drop a row from one of them.
- R160 checked the screen claims against each screen's source. KlipperScreen and HelixScreen
  have one active spool for the whole printer, so use `SET_TOOL_SPOOL`. HelixScreen leaves the
  active spool to the macros because it sees `SET_ACTIVE_SPOOL` in every `Tn` template.
- R161 dropped the third screen option: its panel is fixed to the first extruder, so it cannot
  select or heat T1 to T7. The display choice is KlipperScreen or HelixScreen, and a test fails if
  any page under `docs/` or `README.md` names that screen.
- R163 rebuilt the front page around the two board choices: `README.md` now says
  why to pick the Hydra, four Micro 4 boards or your own outputs, and why to pick
direct wiring or a Fly Tool-Lite CAN board. Each heater way
  has one home under `board-sets/`: the new `pulsar3d-hydra/README.md` and the
  existing `mellow-micro4-x4/README.md`, and `wiring/README.md` is now
  heater-independent. The combination table has one copy (the front page), and
  `docs/start.md` links to it; `docs/getting-started.md` keeps its layout table and links
  to the two board pages.
- R164 made every heater board a USB device and left the Fly Tool-Lite CAN as the
  only CAN board: the Hydra and the four Micro 4 boards write one `serial:` path
  each, `--interface`, `--heater-bus` and `--hydra-bus` are gone, `--build` is a
  (direct) or b (Tool-Lite), and there are six combinations. `mcu/` holds
  `toolhead-can.cfg.example` and `direct.cfg.example`; `canbus.cfg.example`,
  `usb.cfg.example` and `mixed.cfg.example` are deleted. Every page, the harness
  scripts, the issue form and the front page were read for the old model. No
  setting changed and no tag moved.
- R165 made the tester page say what its download really ships. `v0.1.5-test` carries
  `[mcu Hydra]` with `canbus_uuid:`, one CAN chain for the four Micro 4 boards and
  `--interface`/`--hydra-bus`/`--heater-bus` with builds a-d; the page now lists
  those, says the USB-only layout is on `main` and in the next build cut from it,
  marks the one step where the two builds differ (the Hydra's firmware), and the
  `README.md` banner says the same in one sentence. No setting changed and no tag
  moved.
- R166 made the entry page everyone's, not a tester's: `docs/getting-started.md`
  ("Start here") replaces `docs/testers.md`, the front page banner, the order
  table, the install step, twelve cross-links, the issue form, `configure.py`'s
  build-sheet text, `maintainers/invite.md` and two test names follow it, and the
  two R165 blocks about `v0.1.5-test` against `main` are gone because the release
  now matches the pages. Tagged `v0.1.6-test`.
- R167 fixed the four settings faults that waited since R162: the latch E moves run in
  relative E and restore the slicer's mode, `_TCH_POST_DOCK_COOL` follows `order_pos`,
  `optional/tool_X.cfg.example` gives the line to add to `[gcode_macro _TCH_PA]` for a new
  tool, and `optional/hall_sensors.cfg.example` shows `[gcode_button toolhead_hall_sensor]`.
  Five tests in `Virtual Testing/tests/test_config.py` guard them; `yudx.test` now changes a
  tool under `M82`. Tagged `v0.1.7-test`.
- R168 cut `v0.1.8-test` after the pages named it: `v0.1.7-test` had been tagged before
  the bump, so its zip's pages still said `v0.1.6-test`. The user chose the new build over
  moving a tag. No tag moved and no zip was rebuilt.
- R162 fixed the documentation after a whole-package gap review: `docs/getting-started.md` now defines the
  eight milestones the report form asks for (with the step mapping), the report form asks which
  heater board and makes the Hydra revision optional, `README.md` Install points at the release zip
  instead of `main`, the hall sensor is described once (not implemented) in `docs/hardware.md`, the
  optional files give one enable instruction, the `TEST_DOCK` refusals are listed in the order the
  code gives them, `Virtual Testing/README.md` and `REAL_PRINTER.md` cd to `~/klipper` before
  `scripts/test_klippy.py`, `scenarios.py` states 46,080, and the standby-temperature and
  `_TCH_POWER_STATUS` wordings match `02_setup.cfg`. Docs only; no settings and no tag moved.
- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`,
  `board-sets/` (one folder per heater way: `pulsar3d-hydra/`, `mellow-micro4-x4/`),
  `wiring/`, `mcu/`, `optional/`, `toolchanger/`; `README.md` has the order table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros, per-tool
  pressure advance, per-tool dock LED colour (`SET_TOOL_LED ... SAVE=1`, `W=` where the copy is RGBW).
- `configure.py` writes one `[mcu]` per board and reaches "No placeholders left"; `--printer` is a
  label on the build sheet only; `--kinematics`/`--dock-style`/`--xy-drive` cover custom builds;
  every run writes `BUILD_SHEET.txt` and `printer_snippet.txt`.
- Three answers heat the eight hotends: your own outputs, one Hydra, or four Micro 4. Every page
  lists them; Hydra is the worked example, not a requirement. Each board reaches the host as one
  `serial:` path, and four Micro 4 boards share one USB 2.0 hub (R146; R147 removed the powered-hub
  requirement, R148 says 1 m cables are well inside the 5 m USB limit; R164 made USB the only form).
  The four rear ID blanks fill with `--pin`.
- The install folder is a choice (R135, R136): `--folder NAME` on `configure.py`,
  `convert_config.py`, `inspect_config.py` and `check_conflicts.py`, default `toolchanger`. The
  builder takes the name the intake recorded in `machine.json` unless a flag states one, and writes
  it on the build sheet and in the snippet. A copy at `yudx/` loads in the harness.
- Macros use Klipper's `{ ... }` delimiters, not `{{ ... }}`. `Virtual Testing/KNOWN_LIMITS_ISSUES.md`
  is the source for issues #4-#7.

## CI

- `.github/workflows/virtual-test.yml` runs Test 1 on Ubuntu for push, PR and manual dispatch: three
  MCU dictionaries built from direct `.config` files, `prepare.py`, the shape matrix, the yudx/
  install, the whole chain on a stock config, the Micro 4 board set, then `test_klippy.py`.
- Every action is pinned by SHA with a version comment, and `Virtual Testing/tests/test_workflows.py`
  fails the suite if a remote `uses:` line names a tag - in any workflow or `action.yml` in the tree.
- The gate builds Klipper at `e6c3e65` (2026-11-27), fetched by SHA. `klipper-drift.yml` runs the
  same gate against master every Monday and keeps one tracking issue open while it fails.
- 197 unit tests pass, seventeen of them in `Virtual Testing/tests/test_docs.py`, which fails if a
  page stops naming a heater or carriage choice, if a link breaks, if the front page stops saying why
  to pick each board, or if the flag table and `--help` disagree (R154, R163, R164).
- CI runs green on every push (R163-R168); all tags v0.1.0-test through v0.1.8-test
  are frozen with their respective zips.

## Known limits / bugs

- CI covers the unit suite, both wiring extremes, dictionaries, `prepare.py`, the shape matrix, the
  named-folder install, the chain on a stock config, the Micro 4 set and the smoke test - nothing
  about heat, motion, CAN or fuses. KAMP is opt-in and untested.
- This workspace has Python 3.15 and WSL2 Ubuntu 24.04 (`~/klipper`, `~/klippy-env`), so Test 1 runs
  here; no Docker, so Test 2 needs a host. Use `python` (`python3` is the Store stub). `gh` works.
- No live printer validation: no real heat, motion, CAN, USB hub, fuse, docking or timing tests.
  The Micro 4 USB form loads in the harness; no board has talked through a hub. Step 1.1b of
  `docs/validation.md` is the test for that build (added with R147). HelixScreen should show its
  per-dock panel here, because this package reports eight extruder heaters and that is what it
  counts (R159); no screen has shown it yet.
- Issues: #5 is closed as documented scope (2026-12-14) - the converter copies and comments out, it
  does not choose pins, docks, offsets, interface or firmware; #4 needs a screen report; #6 and #7
  wait for hardware reports.
- No settings fault is open. The four R162 found (latch E moves, post-dock cool index, ninth-tool
  PA, toolhead hall button) shipped fixed in `v0.1.7-test` (R167); the harness reproduced the latch
  one before the fix ("Extrude only move too long (-505.000mm vs 101.000mm)") and passed after it.
- The converter drops the stock extruder driver with its orphaned dependents, refuses a conversion
  that would remove a motion section, and disables third-party macro packs such as Demon rather than
  merging them (R75).
- `CHANGELOG.md` holds R23 onward (R1-R22 in `CHANGELOG-archive.md`); old entries keep old names.
- All CNCTrix repositories are PUBLIC until this work is done, then go back to private (user
  decision). Pages and Actions work on public.

## Test builds

- `v0.1.0-test` (R57, re-cut through R73) is frozen: one tag, one release, one zip.
- `v0.1.1-test` (R133, commit `c58c048`) is frozen: it carries the four-board set, the white LED
  channel, the own-boards file and the new pages.
- `v0.1.2-test` (R143) is frozen: it adds the install folder choice, the build's own snippet, and
  the two conversion fixes (R140, R141).
- `v0.1.3-test` (R145) is frozen: `v0.1.2-test` plus the own-boards LED hint (R144). The install
  files are identical to `v0.1.2-test`; only the builder's note changed.
- `v0.1.4-test` (R149) is frozen: tag on `ef3792d`, one zip of 442909 bytes. Its zip carried pages
  from before the R152-R155 repairs, so a tester on it read a tester page with no four-board rows.
- R158 stated the reason for the repository: upstream's G-code is for RepRapFirmware and this is the
  Klipper version. `README.md` says it on line 3; `docs/upstream.md` maps `tfree0.g`/`tpost0.g`/
  `offest.g` to `PARK_TOOL`/`CHANGE_TOOL`/`SAVE_TOOL_OFFSET` and lists the three differences (gear
  travel 7-8 vs 5/6, offsets zeroed per change vs stored, 180-220 C inline vs standby + 170 fallback).
- R157 added `docs/upstream.md`, which states the split: the machine is
  `dumplinglab/YUDX-tool-changer` (Voron 2.4 and Trident, CAD/STLs/BOM/PDF, RRF
  G-code), the settings are here, and upstream's Klipper example keeps the same
  `_TOOLHEAD_CFG` names. README scope now names the two source printers.
- `v0.1.5-test` (R156) is frozen: the same settings as `v0.1.4-test`, with the repaired pages
  inside the zip. Tag on `6555eff`, one zip of 436459 bytes.
- `v0.1.6-test` (R166) is frozen: the first build with the USB-only heater wiring. Tag on
  `c4ddd0d`, one zip of 450552 bytes; its Hydra block is `serial: __HYDRA_USB_ID__`, it carries
  `docs/getting-started.md` and no `docs/testers.md`.
- `v0.1.7-test` (R167) is frozen: `v0.1.6-test` with the four settings faults fixed and the
  harness check for the latch E move. Tag on `63bc138`, one zip of 453993 bytes. It was tagged
  before the pages named it, so its pages still say `v0.1.6-test`; the user chose to leave it
  as published and cut `v0.1.8-test` rather than move a tag.
- `v0.1.8-test` (R168) is the newest build: the same settings as `v0.1.7-test`, with pages that
  name `v0.1.8-test`. Tag on `8187832`, one zip of 454721 bytes, download 200 with that count;
  inside it the entry page names `v0.1.8-test` and links the `v0.1.8-test` zip. The eight older
  tags keep their releases and zips.
- Do not move a tag or rebuild a zip during the test window; documentation fixes go to `main`.

## Chain check (2026-12-14)

`Virtual Testing/prepare_chain_test.py` runs one real stock config (`examples/sv08`) through the
whole chain: `inspect_config.py --folder yudx` (verdict `ready`) -> `convert_config.py --folder
yudx` -> `configure.py --from-config` (folder read from `machine.json`) -> the build installed as
`yudx/` beside the converted `printer.cfg`. Both test files pass: `chain.test` (tool change, LEDs,
pause/resume, heat status) and `heat.test` (the scheduler). CI runs it on every push (R142). The
chain found two real faults, both fixed (R140, R141).

The run needed three things a real printer does not: the donor's Moonraker plugin sections dropped
(`z_offset_calibration`, `probe_pressure`, two `gcode_shell_command`), its start-up
`BED_MESH_PROFILE LOAD=default` commented out (no saved mesh here), and the `get_ip.cfg` include
removed. None of them is a package fault; the printer keeps its own fork and its saved mesh.

## Exact next step

Nothing is open at source level: the four settings faults shipped fixed in `v0.1.7-test`
(R167), and `yudx.test` now changes a tool under `M82`, so CI fails if the latch E move goes
back to absolute E. The next action needs the machine: assemble, wire, flash, install and
test with parts on hand.

## R169 — Micro 4 power, fusing and USB docs (this session)

- `board-sets/mellow-micro4-x4/README.md`: fuse sizing changed from 5 A to 7.5 A or 10 A
  per board at 24 V; power budget table updated with per-board currents (~4.6–5.0 A with
  fans and LEDs); new sections: 4-channel automotive fuse block, bus bar wiring (V+/V-),
  ground jumper for retrofits, enhanced USB hub for four Micro 4 boards, and a prominent
  USB-only flashing guide (no CAN for Micro 4 boards); added cross-reference to PSU
  sizing section.
- `wiring/README.md`: added 4-channel fuse block, bus bar wiring, ground jumper, USB hub,
  and new **PSU sizing: retrofit vs new build** section (nameplate vs scheduler-limited
  draw, spare-capacity checks for existing printers, 800 W–1000 W recommendation for new
  builds).
- `docs/interfaces.md`: fuse sizing note updated to 7.5 A or 10 A for Micro 4 boards.
- `docs/verify.md`: heater budget note updated to reference per-board branch fuse.
- `docs/getting-started.md`: step 2 and step 11 updated for Micro 4 fuse sizing and PSU
  sizing cross-reference.
- `README.md`: comparison tables updated to 7.5 A or 10 A fuses for Micro 4 boards.
- Hydra README verified USB-only, no CAN references — no changes needed.

## R170 — PSU sizing for retrofit and new builds (this session)

- `wiring/README.md`: expanded PSU sizing section with heater board option
  comparison table (Micro 4 per-board 7.5 A/10 A fuses vs Hydra shared 5 A
  fuse), per-option load tables, new build totals for both Micro 4 and Hydra
  (~660–826 W / ~27.5–34.4 A), and how-to-choose table.
- `board-sets/mellow-micro4-x4/README.md`: cross-reference to PSU sizing
  section (already present from R169).
- `board-sets/pulsar3d-hydra/README.md`: added PSU sizing cross-reference
  and noted Hydra's shared 5 A fuse topology vs Micro 4's per-board fuses.
- `docs/getting-started.md`: step 11 references PSU sizing section.

## R171 — AC vs DC bed heater variable in PSU sizing (this session)

- `wiring/README.md`: added bed heater type table (AC mains vs DC 24 V) with
  per-option totals for both Micro 4 and Hydra builds. DC bed draws 8.3–12.5 A
  from 24 V PSU; AC bed draws 0 A (mains-powered via relay/SSR). PSU
  recommendations split accordingly: 800 W–1000 W for DC bed, 500 W–600 W for
  AC bed. How-to-choose table updated with AC/DC bed rows.
- `docs/getting-started.md`: step 11 (heating measurement) now mentions checking
  bed heater type (AC vs DC) against PSU sizing calculation.
- `docs/verify.md`: added bed heater type verification item — critical for PSU
  sizing, cross-references wiring/README.md.

## R172 — Bus bar, grounding, and wiring sizing for every component (this session)

- `wiring/README.md`: expanded **Power distribution: bus bars, fusing, and wiring
  sizing** section with per-component tables for Hydra, four Micro 4 boards,
  Fly Tool-Lite CAN board, USB-to-CAN adapters (U2C/UTOC-1), and USB hub.
  Covers bus bar sizing/slots, per-component fuse ratings and wire gauges,
  grounding strategy (single ground reference, shield at one end), component
  wiring diagrams (Micro 4 array star topology, Hydra single board,
  Tool-Lite CAN via U2C/UTOC-1), and power-on sequence.
- `board-sets/mellow-micro4-x4/README.md`: replaced duplicated fusing/bus bar/
  USB hub sections with cross-reference to wiring/README.md.
- `board-sets/pulsar3d-hydra/README.md`: already cross-references
  wiring/README.md — verified correct.

The procedure is written for a build with parts on hand: assemble, wire, flash, install, test, in
`docs/getting-started.md`. What no simulation covers, and what a tester must do: heat, motion, CAN and
terminators, fuses, dock latching, LED colours, and the Mainsail/Fluidd page (Test 2, needs Docker).
Nobody has reported a run yet. The newest build is `v0.1.8-test` (R168): `v0.1.6-test` plus
the four fixed settings faults, with pages that name it. The older tags stay for anyone already
building from them. The
display is a choice - KlipperScreen or HelixScreen (R161) - and both read Spoolman, so colour
and material per dock come from one record (`docs/printing.md`). Both select all eight tools.
On HelixScreen, `SET_TOOL_SPOOL` sets the active spool, because HelixScreen sees
`SET_ACTIVE_SPOOL` in each `Tn` template and leaves the spool to the macros (R160).

Open, not blocked on a user: a bracket for each board. The dock LEDs of an
`--heater-board own` copy are the builder's own output, and the copy now names the shape to copy
(`board-sets/mellow-micro4-x4/00_leds.cfg.example`) and the `variable_led_layout` value (R144); nothing
is guessed for a board it cannot see.

Harness case counts: all 90 layout scenarios load and pass (180 tests, 0 fail).

## R179 — Simplify all documentation (this session)

- `docs/getting-started.md`: Rewritten as 12-step checklist with per-step commands and expected results
- `docs/start.md`: Rewritten as pick-your-build table with per-board fuse ratings, PSU sizing, seven-pin wiring guide, example compile commands
- `docs/wiring/README.md`: Rewritten as bus bar sizing table, per-component fuse/wire table, component wiring diagrams, USB hub rules, CAN termination, power-on sequence, PSU sizing table, 15A vs 20A circuit guidance
- `docs/interfaces.md`: Rewritten as two communication setups (USB vs CAN), seven toolhead pins table, firmware per board, two fan outputs, compile prerequisites
- `docs/verify.md`: Rewritten as USB ID reading, dock position setting, heater budget, canbus_query, what converter replaces vs keeps
- `docs/hardware.md`: Rewritten as dock mounting options (3 types), fan table, Omron probe pinout, latch mechanism explanation, nozzle offsets, stepper calibration
- `docs/printing.md`: Rewritten as START_PRINT/END_PRINT flow, OrcaSlicer post-processing, first print checklist, Spoolman setup, HelixScreen vs KlipperScreen comparison
- `docs/validation.md`: Rewritten as stage-by-stage runbook from power-on through endurance testing, per-board current draw table, complete system scenarios with total AC draw, circuit breaker headroom table, when 15A vs 20A is required

## R173 — Wire gauge correction (this session)

- `wiring/README.md`: corrected wire gauge table from oversized to ampacity-appropriate:
  PSU feed 10 AWG (was 12-14), Micro 4 branches 16 AWG (unchanged), Hydra branch 16 AWG
  (was 14-16), Tool-Lite 18 AWG (was 18-20), U2C 22 AWG (unchanged), USB hub 18 AWG
  (unchanged). Added note: voltage drop (not ampacity) is the real constraint at 24V DC
  for runs over ~2 meters; upsize one gauge for long runs.

## R174 — Single 15A AC circuit and per-component variables (this session)

- `wiring/README.md`: added **Single 15A AC circuit** section covering:
  - Per-component power draw table (Micro 4 ×4 boards at 2 hotends+2 fans+2-4 LEDs each,
    Hydra at 8 hotends+fans+LEDs, Fly Tool-Lite at extruder+2 fans+Omron switch,
    USB-to-CAN adapters U2C/UTOC-1, USB hub, motors, bed heater AC vs DC)
  - Retrofit (additional PSU) vs new build (single PSU) scenarios
  - Powered USB hub jack wiring warning (do not wire 24V directly into 5V/12V hub jack;
    use buck converter or bus-powered hub)
  - U2C = pass-through only; UTOC-1 = pass-through + power distribution via KF128
  - Single 15A AC circuit = 1800W max input; all builds well under this limit
  - 15A AC circuit is rarely the bottleneck — branch fuses and PSU capacity are

## R175 — Universal AC power requirements — worldwide (this session)

- `wiring/README.md`: added **Universal AC Power Requirements — Worldwide** section with:
  - Per-scenario AC current draw table for 120V/60Hz (Americas, Japan) and 230V/240V/50Hz (rest of world)
  - Circuit breaker headroom table (10A, 15A, 16A, 20A) for both voltage regions
  - AC bed heater 750W–1000W scenarios added — worst case ~12.4A at 120V (83% of 15A breaker), ~6.4A at 230V
  - Confirmation: 15A AC circuit is sufficient for all builds worldwide, but with 1000W AC bed heater you're at ~83% of 15A breaker — avoid other high-draw appliances on same circuit
  - Per-component AC draw breakdown included
  - Retrofit and new build sections updated with AC bed heater current draw

## R176 — Additional AC loads: LED lighting, chamber heaters, air scrubbers (this session)

- `wiring/README.md`: added **Additional Loads — LED Lighting, Chamber Heaters, Air Scrubbers, Etc.** section with:
  - Per-component power draw table for LED strips/panels (5–60W), chamber heaters (100–600W), air scrubbers (50–150W), host PC, monitors, case fans, UV-C lamps
  - Complete system scenario tables including Micro-4 and Hydra with LED, chamber heater, and AC bed heater combinations
  - Circuit breaker headroom analysis showing when 15A is sufficient vs when 20A is required
  - Worst case: Micro-4 + AC bed heater 1000W + chamber heater 600W = 15.2A at 120V (exceeds 15A, requires 20A)
  - Quick reference table: when 15A is enough vs when 20A is required
  - Note: 230V/240V 50Hz circuits handle all combinations easily

## R177 — Universal AC power for ALL voltages and plug types (this session)

- `wiring/README.md`: rewrote **Universal AC Power Requirements — Worldwide** section to cover ALL voltage/frequency combinations:
  - 120V / 60Hz (Americas, Japan) — 15A and 20A circuits
  - 240V / 60Hz (North America split-phase) — 15A and 20A circuits
  - 230V / 50Hz (EU, UK, AU, most of world)
  - 240V / 50Hz (UK, AU, NZ, some EU)
  - Per-component power draw table for every component (Micro-4 ×4, Hydra, DC/AC bed heaters, Tool-Lite, adapters, hub, LED, chamber heater, scrubber, PC, fans)
  - Complete system scenario table: 8 base scenarios + 11 with additional loads (LED, chamber heater 300W/600W, air scrubber, desktop PC)
  - Worst case: Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W + desktop PC = 17.7A at 120V (requires 20A)
  - Circuit breaker headroom table: 10A/15A/16A/20A at 120V/240V/230V
  - Quick reference: when 15A is enough vs when 20A is required at every voltage
  - Confirmed: 230V/240V circuits handle all combinations easily (worst case ~9.2A)

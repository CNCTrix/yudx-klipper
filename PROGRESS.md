# Progress — YUDX Klipper conversion

Agent rule: this file holds the current state only. History is in
[PROGRESS-archive.md](PROGRESS-archive.md), and every revision is in `CHANGELOG.md`.
Hardware validation is the builder's job; `docs/getting-started.md` states once what
the package does not cover. Never imply a simulation proved a physical result.

Location: `G:\Projects\yudx-klipper` only (since 2026-12-07); the OneDrive copy is retired.
Every CNCTrix repository carries the same `G:\Projects` + GitHub rule in `AGENTS.md`.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing;
  Python 3 helpers, MCU dictionaries for simulated boards, Docker for UI testing.
  GPL-3.0; KAMP is linked.
- Boards: Pulsar3D Hydra (STM32F446, USB) or four Mellow Fly Micro 4 (RP2040, USB) for the
  eight heaters; Mellow Fly Tool-Lite CAN (RP2040) or direct wiring on the carriage; your
  mainboard.
- Every heater board is a USB device. The Fly Tool-Lite is the only CAN device: one
  USB-to-CAN adapter (U2C or UTOC-1), or the mainboard's own CAN port, serves that one
  link, and no board runs bridge firmware. The Tool-Lite flashes over CAN; every heater
  board flashes over USB.

## What works now

- `README.md` opens with the two choices (heater board, carriage board), the six
  combinations, what each choice changes, all 40 installer flags and the order of
  operations (ten steps). The front page no longer offers an existing-printer
  shortcut before Start here; the existing-printer path starts at Step 4.
- `docs/getting-started.md` ("Start here") is the entry page: a 10-step table linking one
  page per step (`docs/getting-started-step-01`..`step-10`), the path choice for new builds
  and existing Klipper printers, the backup block and the host/firmware table. There is no
  report step. `docs/start.md` points at the front-page combination table; tests keep the
  steps identical on both pages.
- Step 4 (R253) is one consolidated flow: channel table (PC terminal, printer
  host, Mainsail/Fluidd Configuration files, Klipper console), Path 1 new build
  (Option A own machine `printer.cfg` or Option B `CNCTrix/yudx-klipper-config-gen`
  browser wizard or CLI), Path 2 `## Path 2 — Have a printer already?` (backup
  and copy into `my_printer/`), then one shared conversion sequence: optional
  macro package step, `inspect_config.py`, `convert_config.py` with
  `CONVERSION_REPORT.txt`, `check_conflicts.py`, and Step 6 `configure.py
  --from-config` + upload. No in-page macro anchor link; no duplicate macro note
  in the conversion step; no nested Step A-F labels. Macro package step covers
  Demon Klipper Essentials, jschuh/klipper-macros, Ellis Print Tuning Guide,
  copying `.cfg` files and live `[include ...]` lines, disabled clashing macros
  (`START_PRINT`, `END_PRINT`, `PRINT_START`, `PRINT_END`, `PARK_TOOL`,
  `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`,
  `PAUSE`/`RESUME` with `07_recovery.cfg`) and the generated
  `essential_macros.cfg`. Every Step 4 script has its own copyable box and an
  explanation before it; no script, option flag, config directive or shell
  syntax remains inline in Step 4 prose (R254-R256).
- Step 5 now has two options in the same step style (R250): add
  `[include toolchanger/*.cfg]` by hand for a new build that installs its own or
  generated `printer.cfg` directly, or use the converted copy where
  `convert_config.py` already added the line (existing printers too).
  `configure.py` writes the exact line to `printer_snippet.txt` and
  `BUILD_SHEET.txt`; it does not edit `printer.cfg`.
- Steps 4-6 were rewritten for clarity (R242): Step 4 prepares/uploads the config or starts
  conversion, Step 5 adds the include and lists pre-start checks, Step 6 uses
  `configure.py` or fills placeholders by hand. The conversion guide explains ZIP/clone
  and opening a terminal in the repository folder (no installation). R243 added a
  clickable "Get the repository folder" section with a direct ZIP link and clone command
  to the top of README and Start here, and linked Steps 4/6 and the converter guides there.
- Steps 1-10 now open by naming the kind of action and where it runs: Steps 1/2/5
  have no scripts, Step 3 is printer-host Linux/SSH, Steps 4/6 are PC Python
  helpers, Steps 7-10 are Mainsail/Fluidd Klipper console commands. Start here has
  a "Where commands run" legend; every command box holds one command, and the
  backup block on Start here and README is split into host `mkdir`, host `tar`
  and PC `scp` boxes. Step 10 shuts heaters off with `COOL_ALL`; `STOP_STANDBY`
  only cancels the queue (R244).
- No zip files, release archives, tester invitations, hardware report form or GitHub Issues
  workflow remain in the repository. `maintainers/` is gone. README and docs point to
  `docs/troubleshooting.md` for help.
- `docs/bring-your-own-config.md` is a six-step guide (back up, copy into `my_printer/`,
  `inspect_config.py`, `convert_config.py` + report/`check_conflicts.py`,
  `configure.py --from-config`, install) with Python 3.8+ notes for Windows
  PowerShell/`cmd`, macOS and Linux, single-line copy-paste commands, one concise macro
  reference and the intake troubleshooting notes (R240). R241 added a `What every
  configuration needs` checklist, an exact six-combination table (flags, IDs, pins,
  hardware) and the exact installed file/section list; `my_printer/README.md` lists
  required and conditional input files.
- `configure.py` writes one `[mcu]` per board and reaches "No placeholders left";
  `--printer` is a label on the build sheet only. Shape comes from
  `--kinematics`/`--xy-drive`/`--size`/`--dock-style`/`--dock-mount`, from `--from-config`,
  or from `--wizard`. Every run writes `BUILD_SHEET.txt`, `printer_snippet.txt` and
  the combined `WIRING_AND_BOM.md` (printer side from a yudx-klipper-config-gen
  bundle via `--from-config` or `--wiring-and-bom`; toolchanger side from the
  selected layout). All 40 flags match the README table.
- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`,
  `board-sets/` (`pulsar3d-hydra/`, `mellow-micro4-x4/`), `wiring/`, `mcu/`, `optional/`,
  `toolchanger/`, `docs/`, `machines/boards.json`; `README.md` has the order table and
  `docs/files.md` the file tree.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros,
  per-tool pressure advance, per-tool dock LED colour (`SET_TOOL_LED ... SAVE=1`, `W=` where
  the copy is RGBW).
- One Hydra and four Micro 4 boards use the same eight heater, thermistor and dock-fan
  connections. Generated Micro 4 copies use `max_ramping 4` / `200 W` soft / `220 W` hard
  (two boards, four heaters, at a time); the shipped Hydra copy keeps `2 / 100 / 115`
  (R264).
- `--folder NAME` works across `configure.py`, `convert_config.py`, `inspect_config.py` and
  `check_conflicts.py`. `--from-config` reads `machine.json`, fills donor mainboard pins
  on direct wiring, fills the Tool-Lite table on a Tool-Lite build, fills the values the
  config already set, and refuses out-of-scope machines.
- Macros use Klipper's `{ ... }` delimiters. Calibration uses the Omron probe and the YUDX
  sexball (`docs/offset-calibration.md`): negative `z_offset`, T0 paper method,
  `position_min: -5`, no hotend while probing. `START_PRINT` refuses while a tool is
  mounted.
- `inspect_config.py` records `missing_sections` and reports missing-section hints
  for donors lacking `[pause_resume]` or `[bed_mesh]`; each hint says to add the
  section to `printer.cfg` and why (`07_recovery.cfg` renames `PAUSE`/`RESUME`;
  bed mesh needs bounds).
- `.github/workflows/virtual-test.yml` is the CI gate; `klipper-drift.yml` runs the same
  gate against Klipper master weekly and opens no issues.

## Latest Klipper test session (2026-12-21)

Tested in WSL2 Ubuntu 24.04 against Klipper/Klippy master `9ef7a5b01`
(`probe_accuracy: Move PROBE_ACCURACY to new module`), with STM32F103,
STM32F446 and RP2040 dictionaries built from that tree.

- Fixed `configure.py --from-config`: donor `suggested_pins` are unprefixed
  mainboard pins, so they are now applied only on direct wiring (`board ==
  "none"`). A Tool-Lite build fills all seven pins from the `tool_lite`
  table instead. Explicit `--pin` still wins. Added
  `test_a_tool_lite_build_uses_its_table_not_the_donor_mainboard_pins`;
  local unit suite: 251 tests pass.
- Baseline `yudx.test` + `heat.test`: 2/2 pass (checked earlier in this
  session, before the pin fix).
- 8 shape variants: 8/8 pass (checked earlier in this session, before the
  pin fix).
- 40 scenarios x 2 tests (run + heat; covering array of heater, wiring,
  tools, fans, board, dock, size, motion, machine), rerun after fixing the
  synthetic fixture pins: 80/80 pass. The fixture used `PD5` for
  `[stepper_z2] dir_pin` in `Virtual Testing/printer.cfg` and `!PD6` for
  `[stepper_x1] enable_pin` in the AWD variant in `Virtual Testing/variants.py`;
  both are Spider v2.2 E pins. Both fixtures now use free STM32F103 pins
  `PF0` and `PF1`, so no temporary edits are needed.
- Heater options are exclusive setups: one Hydra, four Micro 4 boards, or
  own-supplied boards. Each was tested on its own, never combined.
- Hydra and Micro 4, rerun after the fix: four example printers x 2 heater
  layouts x 2 carriage choices (Tool-Lite, none), plus Tool-Lite
  explicit-pin workarounds and the Demon macro pack: 28 configs, 56 Klippy
  runs (chain + heat). 56/56 pass. Raw Tool-Lite builds on Octopus,
  Trident, Spider and Demon now fill `gpio` pins from `tool_lite`;
  explicit-pin workarounds, direct wiring and SV08 still pass.
- Own-supplied heater boards (`--heater-board own --own-boards
  mcu/own-example.json`, boards REAR_A and REAR_B), rerun after the fix:
  14 configs, 28 Klippy runs (chain + heat). 28/28 pass. Raw Tool-Lite
  builds now fill `tool_lite` pins; direct wiring and explicit-pin
  workarounds still pass.
- Config checks: 42/42 matrix configs had no prep failure and no pin-check
  failure (all Tool-Lite builds use `toolhead:gpio*`, with no mainboard pin
  names under `toolhead:`; direct builds name no `toolhead:` pin).
- Four examples were prepared as temp copies with the stock template choices
  filled in (300 mm build options, `Generic 3950` bed thermistor, Spider 2.2
  `sensor_pin: PB0`, `!PA0` Z1 enable, Trident Z `rotation_distance: 8`, and
  `[virtual_sdcard]`/`[pause_resume]`/`[exclude_object]`/`[bed_mesh]`).
  SV08 used the stock snapshot with vendor-only sections stripped as by
  `prepare_chain_test.py`; its direct-wiring copy used free mainboard pins.
- Demon Klipper Essentials (all 14 `.cfg` files) was loaded on
  `voron2_octopus` with `[include demon_*.cfg]` and the donor `[safe_z_home]`
  disabled because Demon defines `[homing_override]`. Converter disabled
  clashing `LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `CLEAN_NOZZLE`, `PRINT_START`
  and `START_PRINT`; 18 `gcode_shell_command` sections are dropped on
  mainline Klipper. A harmless macro test (`PRINTER_STATUS`, `SYSTEM_SENSORS`,
  `BED_FANS_THERMAL_INFO`, `BED_FANS_SET_SPEED_INFO`,
  `FLOATING_FANS_MAX_SPEED_INFO`) passes. Not all Demon macros were run.
- No package config, macro, pin table or board file was changed. `configure.py`,
  its unit test and the two synthetic test fixtures changed.

## Verification state

- Audit 2027-01-01: R265 (Option 3 wiring sheet, `9ae0ce7`) was reverted in `82e0529`;
  the sheet stays in chat only, no stale refs, CI green on `82e0529`. R263 entry added to
  CHANGELOG; stale ignored `board-sets/mellow-micro4-x4/generated/` removed. 292 tests
  pass; CI green on `ea200df`.
- R262 (2026-12-29): added print-time pickup ooze shortfall
  (`variable_print_unretract_short`), BED_MESH_CALIBRATE auto-park option,
  `TEST_TOOL`, and extrusion-cap test; 292 tests pass; CI on `b6a46e1` (run `52467570704`) green.
- R263 (2026-12-30): docs only — Orange Pi 4 Pro host row as one option (README,
  getting-started), host-setup sections 5-8 (Armbian card/first login, checks,
  mainboard CAN, UTOC-3, stock SV08/Max CB1 caution); CI green on `9034016`.
- R264 (2026-12-30): PSU sizing from the fuse/scheduler ceiling: added 24 V
  supply 240 W / 10 A (Hydra) or 360 W / 15 A (Micro 4, two boards at a time),
  main fuse 10 A / 15 A, 14 AWG feed; Micro 4 scheduler 4 / 200 / 220; nameplate
  and 500-600 W wording removed; docs, generator, heat.test and tests follow;
  292 unit tests pass; no hardware run. AC inlet (2026-12-31 Q&A): 16 AWG suits the 10 A fuse in a 10 A C14 module; a 15 A fuse or 14 AWG wire does not raise its rating; 15 A needs a 15 A inlet module.
- R259 (2026-12-29): 19 config-gen mainboard pin tables (plus Tool-Lite), config-gen
  aliases, `awd_reuses_e` (Octopus Pro, Manta M8P v1.0, Kraken, Spider v1.x/v3.0);
  `09_guards.cfg` wraps `PROBE`, `PROBE_CALIBRATE`, `PROBE_ACCURACY` against a mounted
  tool; 285 tests pass, WSL Klippy `yudx.test` passed, CI `f87a525` green.
- GitHub Issues is enabled again on `CNCTrix/yudx-klipper` (2026-12-21, user request); all
  six are closed (#4, #6, #7 not planned; #5, #10, #11 earlier). None open.
- Release tags and GitHub Releases `v0.1.0-test`–`v0.1.14-test` stay untouched.
- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub,
  fuse, docking or timing tests. KAMP is opt-in and untested.
- Historical entries in `CHANGELOG.md`, `CHANGELOG-archive.md` and `PROGRESS-archive.md`
  still mention old releases, testers and zip workflows; current docs and tooling do not.

## Known limits / bugs

- The converter drops the stock extruder driver with its orphaned dependents, refuses a
  conversion that would remove a motion section, and disables third-party macro packs such
  as Demon rather than merging them (R75).
- Verified 2026-12-21: raw Tool-Lite builds from single-mainboard donors used to apply
  donor mainboard pins with `toolhead:` (PA8/PE5/PA3) instead of Tool-Lite gpio pins;
  fixed in `configure.py` (donor suggested pins now apply only to direct wiring) and
  rerun above. A donor without `[pause_resume]` still fails Klipper on
  `07_recovery.cfg` (`rename_existing: BASE_PAUSE`: "Existing command PAUSE not found");
  the stock Voron snapshots also lack `[virtual_sdcard]`, `[exclude_object]` and
  `[bed_mesh]`, and conversion does not add them. `inspect_config.py` now reports
  missing-section hints for `[pause_resume]` and `[bed_mesh]` only.
- `CHANGELOG.md` holds R140 onward (R1-R139 in `CHANGELOG-archive.md`); old entries keep
  old names.
- This PC has Python 3.15 and WSL2 Ubuntu 24.04 (`~/klipper`, `~/klippy-env`), so Test 1
  runs here; no Docker, so Test 2 needs a host. Use `python` (`python3` is the Store stub).
  `gh` works.

## Chain check (2026-12-14)

`Virtual Testing/prepare_chain_test.py` runs one stock config (`examples/sv08`) through
inspect -> convert -> `configure.py --from-config` -> install; CI runs it on every push.

## Example snapshots

`Virtual Testing/examples/` holds 18 tracked folders, mostly Voron/Trident configs;
`SOURCES.md` documents only 3, most of the others have no test reader.

## Sibling repositories (review 2026-12-15)

- **corexy-klipper-config-gen** (public, GPL-3.0): single-toolhead donor generator. Its
  bundle `manifest.json` is accepted by `configure.py --from-config`. Keep it as the donor
  generator.
- **klipper-machine-catalog** (public, GPL-3.0): not ready to consume (records unverified).
- **yudx-config-gen** (separate public repo, archived read-only at R222): its own generator
  with its own code/docs; yudx-klipper has no active code or doc link to it.
- **CNCTrix-profile** README: one Hydra or four Micro 4 USB heater boards, Tool-Lite or direct.
- **next-level** (public, `CNCTrix/next-level`, created 2026-12-28): M0+M1 YUDX platform
  (spec, rules, catalog, generator, wiring/BOM for Hydra, Micro 4 and all six CAN
  adapters; `WIRING_AND_BOM.md`). Micro 4 scheduler matches R264 (4 / 200 W / 220 W); CI
  job `klippy` runs both bundles in the Klippy batch test; green on `d10e598` (AGENTS.md
  added). Not referenced by this package's docs.

## External toolchanger review (2026-12-29, R260)

- DraftShift/StealthChanger hooks need the klipper-toolchanger Python module,
  per-tool `[tool Tn]` / `[tool_probe Tn]` / `[extruderN]` / `[fan_generic]`
  sections, a presence sensor and T0 probing; YUDX has one extruder, one Omron
  probe with no tool mounted, no presence sensor.
- BBox-Launchpad supports YUDX directly (`toolchanger_type: 'yudx'`) and guards
  probe/leveling commands in Python at connect; its full package replaces T0-T7
  and renames M104/M109/M106/M107/TURN_OFF_HEATERS, so it cannot mix here. Its
  probe-guard rule is in `09_guards.cfg`.
- StealthChanger website reviewed: KTC/KTC-Easy, probe/dock/G-code calibration,
  tuning; Usermods are hardware mods. No config changed; notes in references.md.

## Open hardware directions (2026-12-29)

- Hosts (user-relayed AI specs; unchecked): Orange Pi 4 Pro 4 GB (Armbian 6.6.98,
  NVMe/eMMC, U2C/UTOC-1/UTOC-3; host-setup 5-8 cover checks, CAN node/bridge, SV08/SV08
  Max; CB1 1 GB must be sized); Pi 5 8 GB draft 2027-01-01 (GeekPi N04 HAT, 512 GB NVMe,
  Pi OS Lite + KIAUH, UTOC-1, Tool-Lite, SV08). Pi 5 draft fixes: current Pi OS (Trixie)
  first boot is cloud-init `user-data` + `enable_ssh: true`, not `userconf.txt`; set
  `BOOT_ORDER=0xf416` before removing the SD; python-can in `~/klippy-env`; Hydra/Micro 4
  are USB here (only Tool-Lite on can0); names `HOTEND_1_2`..`HOTEND_7_8`/`Hydra`/
  `toolhead`; use `configure.py` or config-gen; add R264 PSU/fuse/USB hub.
- R265-R268 (2027-01-02): optional Cartographer V4 page `docs/cartographer-v4.md`, probe template `optional/cartographer_v4.cfg.example` (`__CARTOGRAPHER_CAN_UUID__`),   own CAN UUID notes in `mcu/` and `docs/parts.md`, glossary/files/references sync; docs only, not tested. Mainboard pick (chat, 2027-01-02, unchecked): Spider V3.0 over Octopus V1.1; its fan ports and spare heater/thermistor inputs cover carbon/HEPA/chamber fans and a later chamber heater, and its Pi header (5 V 5 A) can power a Pi 5. Pi 5 USB plan (chat, unchecked): two bus-powered USB 2.0 hubs for the 4 Micro 4 boards (data only) and mainboard/UTOC-1; a Mellow 5-inch touch screen goes on the Pi 5 and, for the FLY-HDMI 5 (5 V 2 A), on a powered hub.

## Exact next step

1. R264 (2026-12-30): corrected PSU sizing and Micro 4 two-board scheduler
   (240 W / 10 A Hydra, 360 W / 15 A Micro 4, `max_ramping 4`, `max_watts 200`,
   `hard_watts 220`); docs, generator, heat.test and tests updated. Next:
   physical current measurement on the added 24 V supply and Micro 4 branches
   against the 360 W / 15 A figure.
2. R262 (2026-12-29): BBox-Launchpad ideas added: pickup ooze shortfall
   (`variable_print_unretract_short`), opt-in `BED_MESH_CALIBRATE` auto-park
   (`variable_park_before_mesh`), `TEST_TOOL`, extrusion-cap test; docs, option,
   config, tests. CI green through `9faefe8`; next: physical latch check of the 1.0 mm shortfall.
3. The Playwright browser suite in `CNCTrix/yudx-klipper-config-gen` cannot run
  on this machine: Playwright and its browsers are not installed and there is
  no sudo to install the OS dependencies (prior sandbox: `libglib-2.0.so.0`
  missing). Unit suite (39 tests) and the 912-bundle matrix pass locally.
  Retry browser tests in CI or on a host with browser deps; report any limit.
4. No live printer validation exists; Test 2 needs a Docker host. Physical
  validation (heat, motion, CAN, fuses, docking, timing) remains the builder's job.

## Sister repo CNCTrix/yudx-klipper-config-gen

Public companion generator referenced by Step 4 Option B. Runs on
PC/macOS/Linux (Python 3.10+) or in the browser
(`https://cnctrix.github.io/yudx-klipper-config-gen/`), generates machine-only
`printer.cfg`, `essential_macros.cfg`, `FIRMWARE.md`, `WIRING_AND_BOM.md`,
`VERIFY.md` and `manifest.json` (no extruder, hotend fan, part fans or LEDs);
`configure.py --from-config` reads its manifest or bundle folder and joins the
generator's `WIRING_AND_BOM.md` with the toolchanger side into one combined file
(R258); the generator's file points back at this handoff.
- BBox retract check (2026-12-28): tool_0..7 set max_extrude_cross_section 5.0 for its
  15 mm move and 12 mm retract; config-gen has no `[extruder]`, so it relies on them.

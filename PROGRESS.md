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
  combinations, what each choice changes, all 39 installer flags and the order of
  operations (ten steps). The front page no longer offers an existing-printer
  shortcut before Start here; the existing-printer path starts at Step 4.
- `docs/getting-started.md` ("Start here") is the entry page: a 10-step table linking one
  page per step (`docs/getting-started-step-01`..`step-10`), the path choice for new builds
  and existing Klipper printers, the backup block and the host/firmware table. There is no
  report step. `docs/start.md` points at the front-page combination table; tests keep the
  steps identical on both pages.
- Step 4 Path 1 (new build) has two options in the same step style (R249): supply
  your own working machine `printer.cfg` (mechanics from `dumplinglab/YUDX-tool-changer`,
  machine side from your config) or generate one with `CNCTrix/yudx-klipper-config-gen`
  (browser wizard or CLI); both continue with Path 2 from Step B (inspect, convert,
  check, Step 6 build).
- Step 4 now has a `## Macro packages (optional)` section directly below the
  Path 1 Step 3 link, before `## Have a printer already?` (R252 moved it from
  between Step B and Step C, R251 added it): five numbered steps to copy macro
  package `.cfg` files into
  `my_printer/`, keep live `[include ...]` lines in `printer.cfg`, run the
  conversion, read `CONVERSION_REPORT.txt` for the disabled clashing macros
  (`START_PRINT`, `END_PRINT`, `PRINT_START`, `PRINT_END`, `PARK_TOOL`,
  `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `PAUSE`/`RESUME`
  with `07_recovery.cfg`), and keep only non-clashing macros. Step 4 Path 1
  Option B now also copies generated `essential_macros.cfg` into `my_printer/`
  with `printer.cfg`. Start here and Add Your Printer Config point at the new
  section.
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
  or from `--wizard`. Every run writes `BUILD_SHEET.txt` and `printer_snippet.txt`. All 39
  flags match the README table.
- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`,
  `board-sets/` (`pulsar3d-hydra/`, `mellow-micro4-x4/`), `wiring/`, `mcu/`, `optional/`,
  `toolchanger/`, `docs/`, `machines/boards.json`; `README.md` has the order table and
  `docs/files.md` the file tree.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros,
  per-tool pressure advance, per-tool dock LED colour (`SET_TOOL_LED ... SAVE=1`, `W=` where
  the copy is RGBW).
- One Hydra and four Micro 4 boards use the same eight heater, thermistor and dock-fan
  connections. Generated Micro 4 copies use `max_ramping 8` / `400 W` soft / `420 W` hard;
  the shipped Hydra copy keeps `2 / 100 / 115` (R203).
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

## Cleanup (2026-12-21, R239)

User direction: no zip files, tester material or GitHub Issues reporting anywhere in the
repository or local checkout.

- Deleted 18 one-off root scripts (`add_r238.py`, `build_zip_014.py`, `fix_*.py`,
  `remove_dup.py`) and `Printer Config Converter/preflight_check.py`.
- Deleted `maintainers/` (`invite.md`, `next-build-notes.md`, `verify_release_zip.py`),
  `Virtual Testing/tests/test_release.py`, `Virtual Testing/GETTING_HELP.md`,
  `Virtual Testing/KNOWN_LIMITS_ISSUES.md`, `docs/getting-started-step-11.md` and
  `.github/ISSUE_TEMPLATE/hardware-validation.yml`.
- Removed the issue-creation and issue-closing jobs from `klipper-drift.yml`; removed
  issue links from README/docs and the report section from `docs/validation.md`.
- Start here and README now have ten steps. Fixed dock/verify/change/heating step numbers
  in docs, `configure.py` build sheet and `docs/troubleshooting.md`/`offset-calibration.md`.
- Fixed `Virtual Testing/tests/test_docs.py`: range is 1-10, the vacuous `## The twelve
  steps` split is gone, and a guard checks removed files stay gone and no issue links
  return. `test_workflows.py` checks the drift workflow opens no issues.
- Deleted local temp zip archives, tar files and release build/verify folders from
  `/tmp/opencode`; no `.zip` file found in `G:\Projects\yudx-klipper`.
- Docs and tooling only; no config, macro, pin, board, heater or motion setting changed.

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

- Latest completed CI run on `f08f7af` (run `51480264125`, R252 moved the Step 4
  macro packages section directly below its Path 1 link, dispatched) passed
  every step. Earlier: run `51474763340` on `f261f75` (R251 Step 4 macro
  package section, dispatched) passed every step. Earlier: run
  `51469226715` on `cd36c1a` (R250 Step 5
  include line split, dispatched) passed every step. Earlier: run
  `51465231618` on `93bfc7b` (R249 Step 4 Path 1 own config or YUDX Klipper
  Config Gen) passed every step. Earlier: run `50939392601` on `459687b` (R248 Step 4 Path 1
  new-build fix) passed every step. R248 is committed and pushed with green CI.
  Earlier: run `50936134463` on `2ac41ed` (R247 Step 4 config instructions)
  passed every step. Earlier: run `50931670302` on `5d84ceb` (R246 Step 3
  flashing instructions) passed every step. Earlier: run `50928632014` on
  `df8056b` (R245 Step 3 firmware `make menuconfig` selections) passed every
  step. Earlier: run `50923471996` on `e511bbe` (R244 CI record),
  (R243 status) and run `50918844819` on `584dc92` (R243 ZIP-on-demand
  clarification) passed every step; run `50918371471` on `f737d2b`
  (R243 download/clone step) and run `50911189438` on `6b11277` (R242 Steps 4-6
  and README flow) passed every step. Run `50903927494` on `58d7f70` (R241
  status) and run `50903488076` on `3eecd81` (R241 exact requirements) passed
  every step; run `50901886606` on `c072c73` (R240 docs rewrite) and run
  `50764571233` on `a7b5d1a` passed every step. Latest WSL2 Klipper scenario
  rerun (2026-12-21) passes 80/80 tests.
- Local suite: 267 tests pass after R251 (45 docs tests, including guards for
  Step 4 Path 1's and Step 5's two options, Step 4's macro package section and
  healthy code fences; earlier 42 docs tests included guards for
  the "Where commands run" legend, each step's action kind/location, PC/host/
  console roles, one-command boxes and `COOL_ALL`, plus Step 3 menu keys,
  every `make menuconfig` selection per board, vendor flashing links and the
  shared firmware-table settings; the Tool-Lite pin precedence test, two
  missing-section hint tests, guards for the README front page, Step 4 branch
  and repository-folder explanation remain; the 5 release verifier tests were
  removed with `test_release.py`). Command:
  `python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"`.
  All links/anchors resolve; R241 combinations 1, 2, 5 and 6 built with
  `configure.py --from-config` exited 0 with no placeholders.
- CI run `50744914014` on `0b68351` (R239 cleanup) passed every step, including the
  unit suite. Earlier green runs: `50734456588` on `737e258`, `50742762675` on `67fca1a`.
- GitHub Issues is enabled again on `CNCTrix/yudx-klipper` (2026-12-21, user request).
  All six issues are closed: #4, #6 and #7 were closed as not planned (no hardware-report
  workflow); #5, #10 and #11 were already closed. No open issues remain.
- Release tags and GitHub Releases `v0.1.0-test`–`v0.1.14-test` stay untouched (user
  direction: kept in case rollback is needed).
- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking
  or timing tests. KAMP is opt-in and untested.
- Tags and GitHub Releases remain on the remote: `v0.1.0-test` through `v0.1.14-test`,
  each release carrying a zip asset. Existing GitHub issues #4, #5, #6, #7, #10 and #11
  also remain. Deleting or changing those remote items is not done without user approval.
- Historical entries in `CHANGELOG.md`, `CHANGELOG-archive.md` and `PROGRESS-archive.md`
  still mention old releases, testers and zip workflows. Current docs and tooling do not.

## Known limits / bugs

- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking
  or timing tests. CI covers the unit suite, both wiring extremes, dictionaries,
  `prepare.py`, the shape matrix, the named-folder install, the chain on a stock config,
  the Micro 4 set and the smoke test - nothing about heat, motion, CAN or fuses. KAMP is
  opt-in and untested.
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

`Virtual Testing/prepare_chain_test.py` runs one real stock config (`examples/sv08`) through
inspect (`ready`) -> convert -> `configure.py --from-config` -> install; both test files
pass. CI runs it on every push.

## Example snapshots

`Virtual Testing/examples/` holds 18 tracked folders: `sv08/`, `voron2_octopus/`,
`spider_ab_350/manifest.json`, 14 Voron/Trident configs and three macro-pack folders.
`SOURCES.md` documents only 3 of them; most of the others have no test reader.

## Sibling repositories (review 2026-12-15)

- **corexy-klipper-config-gen** (public, GPL-3.0): single-toolhead donor generator. Its
  bundle `manifest.json` is accepted by `configure.py --from-config`. Keep it as the donor
  generator.
- **klipper-machine-catalog** (public, GPL-3.0): not ready to consume (records unverified).
- **yudx-config-gen** (separate public repo, archived read-only at R222): its own generator
  with its own code/docs; yudx-klipper has no active code or doc link to it.
- **CNCTrix-profile** README describes one Hydra or four Micro 4 USB heater boards and a Fly
  Tool-Lite CAN board or direct wiring.

## Exact next step

1. GitHub: no open issues; all six closed. Release tags and releases stay untouched.
2. No live printer validation exists; Test 2 still needs a Docker host.
3. R252 (Step 4 macro packages section moved directly below its Path 1 link,
   docs and tests only) is committed and pushed; CI run `51480264125` on
   `f08f7af` passed every step.
   Earlier: R251 (Step 4 macro package steps, docs and tests only) is committed and
   pushed; CI run `51474763340` on `f261f75` passed every step.
   Earlier: R250 (Step 5 split into add the include line by hand or use the
   converted copy, docs and tests only) is committed and pushed; CI run
   `51469226715` on `cd36c1a` passed every step.
   Earlier: R249 (Step 4 Path 1 split into own config or YUDX Klipper Config Gen,
   docs and tests only) is committed and pushed; CI run `51465231618` on `93bfc7b`
   passed every step.
   Earlier: R248 (Step 4 Path 1 new-build fix: write a working `printer.cfg` first,
   then copy `toolchanger/` next to it, then run Path 2's conversion steps) is
   committed and pushed; CI run `50939392601` green. R247 (commit `2ac41ed`; CI run
   `50936134463` green), R246 (commit `5d84ceb`; CI run `50931670302` green),
   R245 (commit `df8056b`; CI run `50928632014` green), R244 (commit `48b4d24`;
   CI run `50923097526` green), R243 (commits `f737d2b` and `584dc92`; CI run
   `50918844819` green), R242, R240 and R241 remain as recorded above,
   including the missing-section hints
   for `[pause_resume]` and
   `[bed_mesh]` in `inspect_config.py` and the recorded Klipper matrices.
   Remaining work is physical validation and Test 2 on a Docker host; GitHub
   has no open issues.

## Planned: sister repo `CNCTrix/yudx-klipper-config-gen`

Permission granted to reference `dumplinglab/YUDX-tool-changer` (upstream) and
`CNCTrix/yudx-klipper` when designing the sister repo. Nothing committed to any
repo yet.

Plan:
- Start from `CNCTrix/corexy-klipper-config-gen` (your repo, under CNCTrix) as
  the codebase foundation; rescope it to YUDX.
- Add **Monolith** printer family (`kinematics: monolith`) alongside CoreXY
  `flying_gantry` in `data/printers.json` — its own geometry table, defaults,
  bed sizes, no AWD option.
- Add **`--yudx` mode**: machine-only `printer.cfg`, suppress `[extruder]`,
  `[heater_fan hotend_fan]`, toolhead-specific sections — those come from
  `yudx-klipper`'s `toolchanger/` via `configure.py --from-config`.
- Add **`--yudx-carriage none|tool-lite`**: direct wiring vs Fly Tool-Lite CAN.
- Manifest records `yudx: true` and `yudx_carriage`; `yudx-klipper`'s
  `inspect_config.py` reads the generated `printer.cfg` → `machine.json`.
- `yudx-klipper` gets only a docs reference in `docs/getting-started-step-04.md`
  Path 1; no code changes to `yudx-klipper` yet.
- Files to create/modify: `data/printers.json` (monolith), `data/flags.json`
  (yudx, yudx-carriage), `corexycfg/model.py` (Selection + resolve), `render.py`
  (suppress extruder in YUDX mode), `validate.py` (adjust REQUIRED_SECTIONS),
  `generate.py` (wire flags), new tests for YUDX mode + monolith, docs updates.
- Next step when ready: clone `corexy-klipper-config-gen` to
  `G:\Projects\yudx-klipper-config-gen`, create the sister repo, implement the
  above, commit and push only to the new repo.

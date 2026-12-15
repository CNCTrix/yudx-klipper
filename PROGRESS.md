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
  what each choice changes, all 41 installer flags and the order of operations (R151, R152, R164, R201).
  R152-R153 trimmed the pages; `CHANGELOG.md` keeps R140 onward, `CHANGELOG-archive.md` R1-R139.
- R154-R168: the entry page (`docs/getting-started.md`, everyone's "Start here") carries the six
  combinations, the four boards' wiring, the USB hub and the rear ID flags; `docs/start.md` points
  at the front-page table; two tests keep the steps identical on both pages. KlipperScreen and
  HelixScreen are the two display choices (R160, R161). `v0.1.6-test` (R166) made USB the only
  heater-board form; `v0.1.7-test` (R167) fixed the four settings faults (latch E in relative E
  and restores slicer mode, `_TCH_POST_DOCK_COOL` follows `order_pos`, ninth-tool PA line,
  toolhead hall button) and added five guards in `Virtual Testing/tests/test_config.py`;
  `v0.1.8-test` (R168) is the newest tag, tagged after the pages named it.
- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`,
  `board-sets/` (`pulsar3d-hydra/`, `mellow-micro4-x4/`), `wiring/`, `mcu/`, `optional/`,
  `toolchanger/`; `README.md` has the order table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros, per-tool
  pressure advance, per-tool dock LED colour (`SET_TOOL_LED ... SAVE=1`, `W=` where the copy is RGBW).
- `configure.py` writes one `[mcu]` per board and reaches "No placeholders left"; `--printer` is a
  label on the build sheet only when no profile is chosen; `--kinematics`/`--dock-style`/
  `--xy-drive` cover custom builds; every run writes `BUILD_SHEET.txt` and `printer_snippet.txt`.
  All 41 flags match the README table.
- R192-R195 make the package printer-agnostic across open and adapted CoreXY/Monolith families:
  `machines/printers.json` was the one catalogue (now 40 families, 73 shape presets; R195 added
  closed-source/adapted printers; R192 started with 15 families, 32 presets:
  Voron 2.4/Trident/0.2, Sovol SV08, SnakeOil XY, HevORT, Micron, Salad Fork, Rat Rig V-Core 3/4,
  VzBot Vz330/Vz235, RailCore II 300ZL, Monolith Gantry V2/VT, and Mercury One.1 with no fixed
  preset). `configure.py` loads `PROFILES` from it; `--list-profiles` prints family, shape,
  source and licence; the wizard groups keys by family; `BUILD_SHEET.txt` records the profile
  source and licence. GPL-3.0 configs were inspected; non-commercial families are link-only and
  no files are copied. New page `docs/printers.md` explains fit rules and how to add a family;
  README, Start here, bring-your-own-config, upstream, references and files no longer frame
  Voron as the only target. R191's `--dock-direction`, automatic Tool-Lite pin fill and
  Octopus/Manta M8P/Spider board tables remain. No toolchanger macro, setting, tag or zip changed.
- R193 removes the remaining Voron-first framing after the user repeated that
  the package is for all open CoreXY/Monolith printers: the shape list
  is now alphabetical (HevORT first; Voron 0.2/2.4/Trident near the end),
  `--list-profiles` says no single brand is the default, README/Start
  here/upstream/bring-your-own-config/printers.md state that plainly, primary
  profile examples use SnakeOil XY 250, Sovol SV08, HevORT, Rat Rig and
  Monolith, and `docs/references.md` lists Voron later. No toolchanger macro,
  setting, tag or zip changed.
- R194 adds the user's 24-row printer list (2026-12-15) to the catalogue: 27 open
  families and 53 shape presets. New families are Annex Denali, BLV MGN Cube,
  ChaosCompiler, CR-10 CoreXY (Thingiverse), CR-10 NG, Icarus3D Dynasty,
  MaybeCube, MY-CoreXY, SolidCore CoreXY, Sovol SV08 Max, vn-corexy and
  SnakeOilXY-LFR; HevORT gains 315/415/515 and Mercury One.1 gains 235/370.
  Optional `fit_status` records the user's reported status and prints in
  `--list-profiles`; `docs/printers.md` carries the full user report table with
  a "not tests run by this repository" disclaimer and the Hybrid/IDEX intake
  caveat. Non-commercial and unlicensed projects stay link-only; no printer
  configs copied. 221 tests pass. No toolchanger macro, setting, tag or zip
  changed.
- R195 adds closed-source and adapted printers (2026-12-15): 13 new families and 20 profiles
  bring the catalogue to 40 families/73 presets. Ender 3 NG (ender3-ng-235) is a CC-BY-NC-SA 4.0
  conversion for Ender 3/Pro/V2. Thirteen entries carry `openness` and `klipper_route`: twelve
  closed-source or partly open families (Anycubic Kobra S1, Bambu Lab X1/P1, Creality K1 and K2
  Series, Elegoo Centauri Carbon, FlashForge Adventurer 5M, Prusa CORE One and XL, Qidi Q1 Pro/
  X-Plus 3/X-Max 3/Plus 4, Snapmaker U1, Tronxy X5SA, Two Trees Sapphire Pro) plus Ender 3 NG
  (open conversion). Profiles apply only after standard Klipper is reached. `configure.py` prints/writes source type and Klipper route;
  `docs/printers.md` adds the table, adaptation paths, conversion bases and not-direct-fit notes;
  `docs/references.md` credits the projects. Vendor/non-commercial configs stay link-only; no
  files copied. 223 tests pass. No toolchanger macro, setting, tag or zip changed.
- R197 audit (2026-12-15): converter `--out` and builder `--out` refuse paths that are or
  contain the source, repository, home or working folder; builder `--force` only replaces an
  empty folder or an earlier build (`BUILD_SHEET.txt`); `--from-config` refuses a manifest with
  a missing or moved `schema_version`, unknown `xy_drive`, unsupported `kinematics` or
  non-object `build_area_mm`; docs count 13 `openness` entries and drop a personal path.
  233 tests pass at this commit. No toolchanger macro, setting, tag or zip changed.
- R198 pinned the sibling klipper-machine-catalog as a read-only reference; the snapshot and
  `test_catalog.py` were removed in R206 because configure.py never read them and they were
  unverified records from another project.
- R199 records the user's direction (2026-12-15): the 40-family/73-preset catalogue is examples,
  not an allow-list; the user kept the motion scope at CoreXY/Monolith (AB/AWD) and asked for the
  openness to be stated clearly. `--list-profiles` and `--profile` help were removed
  the README/printers/guide pages now say so and point custom builds at the
  corexy-klipper-config-gen bundle manifest. 240 tests pass. No toolchanger macro, setting, tag or
  zip changed.
- R200 names the remaining hard-coded toolchanger settings as variables (hotend_fan thresholds
  and poll, END_PRINT park X/Y/Z, heat scheduler ramp band), validates CLEAR_TOOL_SPOOL and
  SET_TOOL_LED tool numbers, and lists every editable variable in docs/glossary.md. 246 tests
  pass; macro bodies compile with Jinja2. CI run `49537445369` is green on `fa7cc01`. No
  motion, board, pin, heater, tag or zip changed.
- R201 makes configure.py write the R200 toolchanger variables (hotend fan thresholds and poll,
  park position, ramp band) when flags, --set or a profile's optional toolchanger preset supply
  them; unset values keep the shipped defaults. 252 tests pass; CI run `49632272501` is green on
  `a856bb7`. No toolchanger .cfg, board, pin, heater, tag or zip changed.
- `--folder NAME` works across `configure.py`, `convert_config.py`, `inspect_config.py` and
  `check_conflicts.py` (R135, R136). `--from-config` reads `machine.json`, fills donor pins and the
  values the config already set, and refuses out-of-scope machines (R140-R142).
- Macros use Klipper's `{ ... }` delimiters. `Virtual Testing/KNOWN_LIMITS_ISSUES.md` is the source
  for issues #4, #5, #6 and #7 (three open, #5 closed).
- R202 names the open issues directly (#4, #6 and #7; #5 closed) in README and docs instead of
  "issues #4-#7", with a docs guard. 253 tests pass. No settings, config, tag or zip changed.
- R203 states that one Hydra and four Micro 4 boards use the same eight wiring connections,
  removes the "why not" wording, and raises the generated Micro 4 scheduler to max_ramping 8 /
  400 W soft / 420 W hard (the shipped Hydra stays 2 / 100 / 115); generated copies, build
  sheet, docs, heat.test and guards follow. 256 tests pass. No physical validation, tag or zip
  changed.

## CI

- `.github/workflows/virtual-test.yml` runs Test 1 on Ubuntu for push, PR and manual dispatch:
  three MCU dictionaries, `prepare.py`, the shape matrix, the yudx/ install, the whole chain on a
  stock config, the Micro 4 board set, then `test_klippy.py`. Every action is pinned by SHA, and
  `test_workflows.py` fails if a remote `uses:` names a tag.
- **CI is green.** Run `49636442317` on `ac9d46e` (R203, includes R202) passed every step:
  unit tests, wiring extremes, board table, three dictionaries, shape matrix, yudx/ install,
  chain test, Micro 4 build and board set, and Klippy smoke test. Earlier green runs:
  `49632272501` on `a856bb7` (R201), `49632970485` on `ffd8bdc` (R201 record),
  `49537875904` on `480a9d3` (R200 record), `49537445369` on `fa7cc01` (R200),
  `49534842730` on `d51d15f` (R199 record), `49534441418` on `02fd939` (R199),
  `49529694020` on `de17051` (R198, includes R197), `49523665199` on `5027bc3` (R196), `49521800821` on `b9764cc` (R195), `49517543592` on
  `9ebeded` (R194), `49514677861` on `e3611fd` (R193), `49512955648` on `26c3a35` (R192) and
  `49508016047` on `5d7e48d` (R191).
- Local results (command: `python -m unittest discover -s "Virtual Testing/tests" -t
  "Virtual Testing/tests"`): R203 256 pass; R202 253 pass; R201 252 pass; R200 246 pass; R199 240 pass; R198 238 pass; R197 233 pass (audit guards); R196 223 pass; R195
  223 pass; R194 221 pass; R193 220 pass; R192 219 pass; R191 216 pass; R190 207 pass. Earlier
  local results are in the revision entries. REA setup updated `%USERPROFILE%\.agents\mcp.json`;
  the Freebuff session still listed only `context7`.
- All tags v0.1.0-test through v0.1.8-test remain frozen with their own zips; no tag moved and no
  zip rebuilt.

## Known limits / bugs

- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking or
  timing tests. CI covers the unit suite, both wiring extremes, dictionaries, `prepare.py`, the
  shape matrix, the named-folder install, the chain on a stock config, the Micro 4 set and the
  smoke test - nothing about heat, motion, CAN or fuses. KAMP is opt-in and untested.
- No board, pin, heater, motion or bed setting changed between `v0.1.8-test` and `main`.
  Python changes since that tag are the build-sheet power block in `configure.py` (own, Micro 4
  and Hydra variants plus worldwide mains guidance), message changes for the R188 conversion
  flow, R189's stock `[heater_fan]` / `[heater_fan hotend_fan]` handling in `convert_config.py`
  and `inspect_config.py`, and build-sheet step wording and success message in `configure.py`.
  R190 adds the `UNLOAD_ALL` macro in `toolchanger/06_maintenance.cfg`, its help line in
  `toolchanger/02_setup.cfg`, and optional example helpers. R191 added `configure.py` profiles,
  automatic Tool-Lite pin fill, `--dock-direction` and board tables. R192 adds
  `machines/printers.json`, `docs/printers.md`, profile loading and docs/tests only.
  R193 reorders the printer catalogue, rewrites scope/opening guides, changes
  examples and adds one test; R197 adds `--out` safety guards and strict manifest checks;
  R198 adds the read-only catalog snapshot and its test; no config or macro changed. These
  additions are on `main`; the frozen tags and zips stay unchanged.
- Docs repair (2026-12-15, commits `e1bee48` and `51539ff`) fixed the 9 `test_docs.py` failures and
  20 broken links/anchors: `docs/getting-started.md` is the 12-step flow README lists, with Hydra
  and Micro 4 flashing and the Tool-Lite CAN build settings; `docs/start.md` points at the
  front-page combination table and both board pages plus `upstream.md`; the detailed
  `wiring/README.md` (R169-R177 safety detail and headings) is restored without the duplicate
  power-on/grounding sections; `docs/printing.md`, `hardware.md`, `interfaces.md`, `validation.md`
  and `verify.md` carry the corrected spool, offset, firmware, fuse and tool-state wording; both
  missing board images are removed; the duplicate `docs/adding-your-printer-config.md` is deleted
  and the README points at `docs/bring-your-own-config.md`; converter docs and example headers use
  the real example filename and path.
- Conversion branch (R188): `docs/getting-started.md` has `Choose your path` with an
  existing-printer conversion before steps 5-6. Start here, `docs/bring-your-own-config.md`,
  README, `conversion/README.md`, `docs/verify.md`, both converter READMEs and example headers
  share one flow: back up originals to a folder outside the repo (for example
  `~/Desktop/yudx-printer-backup` or any chosen folder), copy all included `.cfg` files to
  `my_printer/`, inspect, convert a separate copy, run `configure.py --from-config`, then install.
  The report says the original is untouched, how to uncomment a needed block (remove `# ` from
  every line), not to restore the stock toolhead MCU/extruder/probe/fans, that plugins stay, and
  that configure writes all eight hotend files `tool_0.cfg`-`tool_7.cfg` with their macro
  variables. `docs/upstream.md` maps every compatible upstream variable. R189 verified the branch
  on both included example configs, fixed the build sheet link to the real Start here step 8
  anchor `#8-find-where-the-docks-are`, aligned its steps with Start here, disabled stock
  `[heater_fan]` / `[heater_fan hotend_fan]` blocks, and filled `HOTEND_FAN_PIN` from them. Tests:
  202 pass; CI runs `49496785312` on `2851f11`, `49497560946` on `e8e32c5` and `49499211881`
  on `f6c0b71` are green.
- Related projects (R190): `docs/references.md` lists the compatible GPL-3.0 Klipper toolchanger
  projects reviewed (viesturz, PrintStructor, jwellman80, Contomo, TypQxQ/KTC, DraftShift) with
  licences and usable ideas, plus the MIT `heartland-eng/toolchainer` comparison. R190 adds
  `UNLOAD_ALL` and `TOGGLE_FILAMENT_SENSORS` (redefined for the YUDX tool count, shared extruder
  and optional sensors) and lets `optional/calibration.cfg.example` call compatible external
  calibration macro names. Projects that need a Python module, tool-presence sensor or Beacon/
  Nudge probe are credited and linked, not copied. 207 tests pass locally.
- Revision record is current: `CHANGELOG.md` records R169-R191 in git order, including the grouped
  duplicate labels (R170, R177, R179, R180), the mislabelled R178 simplification commits as R181,
  the unlabelled guide commit as R182, the review as R183, the docs repair as R184, the build-sheet
  fix as R185, the green-run record as R186, the post-R168 record as R187, the conversion branch
  as R188, the example conversion verification as R189, the related-macro review and additions
  as R190, the Voron profiles, Tool-Lite pin fill, board tables and premade-config guidance
  as R191, the open-printer catalogue, profiles and docs as R192, the alphabetical open-printer
  ordering and non-Voron examples as R193, the 24-row user list as R194, closed-source/adapted
  printers as R195, the sibling review as R196, the audit fixes as R197, the pinned catalog snapshot as R198, the catalogue examples wording as R199, the toolchanger variable naming as R200, the configure.py toolchanger values as R201, the open-issue wording as R202 and the Micro 4 wiring/scheduler correction as R203. Do not move any frozen tag or rebuild any zip.
- Issues: #5 closed as documented scope (2026-12-14); #4 needs a screen report; #6 and #7 wait for
  hardware reports. The four R162 settings faults shipped fixed in `v0.1.7-test`.
- The converter drops the stock extruder driver with its orphaned dependents, refuses a conversion
  that would remove a motion section, and disables third-party macro packs such as Demon rather than
  merging them (R75).
- `CHANGELOG.md` holds R23 onward (R1-R22 in `CHANGELOG-archive.md`); old entries keep old names.
  All CNCTrix repositories are PUBLIC until this work is done, then go back to private.
- This PC has Python 3.15 and WSL2 Ubuntu 24.04 (`~/klipper`, `~/klippy-env`), so Test 1 runs here;
  no Docker, so Test 2 needs a host. Use `python` (`python3` is the Store stub). `gh` works.

## Test builds

- `v0.1.0-test` (R57, re-cut through R73) is frozen.
- `v0.1.1-test` (R133, `c58c048`) is frozen: four-board set, white LED channel, own-boards file.
- `v0.1.2-test` (R143) is frozen: install folder choice, build's own snippet, conversion fixes
  (R140, R141).
- `v0.1.3-test` (R145) is frozen: `v0.1.2-test` plus the own-boards LED hint (R144).
- `v0.1.4-test` (R149) is frozen on `ef3792d`, zip 442909 bytes; its pages predate R152-R155.
- `v0.1.5-test` (R156) is frozen on `6555eff`, zip 436459 bytes: same settings as `v0.1.4-test`
  with repaired pages.
- `v0.1.6-test` (R166) is frozen on `c4ddd0d`, zip 450552 bytes: first USB-only build, carries
  `docs/getting-started.md` and no `docs/testers.md`; Hydra block is `serial: __HYDRA_USB_ID__`.
- `v0.1.7-test` (R167) is frozen on `63bc138`, zip 453993 bytes: four settings faults fixed; pages
  still say `v0.1.6-test` (tagged before the bump; the user chose to cut the next tag, not move it).
- `v0.1.8-test` (R168) is the newest build: tag on `8187832`, zip 454721 bytes, download 200;
  inside, the entry page names `v0.1.8-test` and links its zip, and `01_core.cfg` has the latch
  `M83` fix. Same settings as `v0.1.7-test`.
- Do not move a tag or rebuild a zip during the test window; documentation fixes go to `main`.

## Chain check (2026-12-14)

`Virtual Testing/prepare_chain_test.py` runs one real stock config (`examples/sv08`) through
inspect (`ready`) -> convert -> `configure.py --from-config` -> install; both test files pass.
CI runs it on every push (R142). It found two real faults, both fixed (R140, R141). The run drops
three donor Moonraker plugin sections, comments the start-up mesh load and removes `get_ip.cfg`;
none is a package fault.

## Repair — 2026-12-15 (commits e1bee48, 51539ff)

Fixed the 9 `test_docs.py` failures, 20 broken links/anchors, missing board images, the duplicated
start-page pastes, the removed wiring detail and headings, the duplicate converter guide, the
example filenames/commands, and the build-sheet variant text. Verified with the unit suite (198
pass) and CI run `49490161727` green on `51539ff`. No tag moved and no zip rebuilt.

## Sibling repository review — 2026-12-15

- **corexy-klipper-config-gen** (public, GPL-3.0): already incorporated as a
  single-toolhead donor generator. `docs/references.md` lists it; `inspect_config.py` reads
  its bundle `manifest.json`; `configure.py --from-config` accepts it. A fresh flying-gantry
  300 mm bundle (local code at `8699f0f`; remote `8dcfaca` differs only in `docs/HARDWARE.md`
  and `tools/source_status.json`) reports `Verdict: ready`; convert exits 0 and disables 6
  clashing sections; configure writes 17 files and exits 2 with 7 expected YUDX hardware
  placeholders. It generates generic single-toolhead CoreXY base configs only (2 layouts,
  250/300/350 or custom; 18 boards, 24 toolhead boards, 46 designs), not printer families or
  a toolchanger. At `8699f0f` Python matrix legs pass, one macOS leg was cancelled, and the
  `playwright` job fails at `npm run test:browser`; `8dcfaca` (docs/status only) has green
  drift/build/live-smoke checks.
- **klipper-machine-catalog** (public, GPL-3.0): compatible in licence and intent but not
  ready to consume. 101 records (90 cartesian, 11 corexy), all
  `provenance.verified_by: null`; its spec forbids generating configs from unverified
  records. 3 `open`, 98 `stock-board-capable`, no `needs-board-swap`/`locked`. Six CoreXY
  records match five YUDX families (Voron 2.4 350, Voron Trident 350, Sovol SV08, Tronxy
  X5SA V6/Pro, Two Trees Sapphire Pro SP-3); five other CoreXY records are not in YUDX
  (Sapphire Plus SP-5 x2, Ender 6, CR30 with `position_max` Z 20,000,000, Tronxy X5S). The
  klipper-machine-catalog snapshot was removed in R206.

## Exact next step

CI is green on `main`: run `49636442317` on `ac9d46e` (R203, includes R202). `CHANGELOG.md`
now records R169-R203. No settings fault is open and no tag moved. R190-R203 changes are on
`main` only and not in the frozen `v0.1.8-test` zip. This record commit changes only
`PROGRESS.md` and `CHANGELOG.md`.
1. The live-printer work still needs the machine: do the conversion branch (or fresh install),
   assemble, wire, flash, install and test as in `docs/getting-started.md`. No live printer
   validation exists yet; Test 2 still needs a Docker host. Keep all tags v0.1.0-test through
   v0.1.8-test frozen.
2. Reconnect Freebuff to load the registered REA MCP server.
3. Sibling repos: keep corexy-klipper-config-gen as the single-toolhead donor generator; do
   not use klipper-machine-catalog for generation until it has verified records.

## R204 — Axiscope removed; Omron + sexball calibration workflow (this session)

- `docs/offset-calibration.md`: rewritten as an ordered 4-step sequence: (1) machine
  reference with Omron and no hotend loaded (XYZ zero, QGL/Z_TILT, BED_MESH), (2) probe
  z_offset measured once with T0 loaded (Omron-to-nozzle distance), (3) sexball offsets for
  T1–T7 relative to T0, (4) SAVE_CONFIG. Removed Method 1 (Axiscope) entirely. Corrected
  Method 2 (Omron): the switch button touches the bed directly, not the nozzle; Z homing
  cannot be done with a hotend loaded because the nozzle extends below the Omron button.
- `docs/hardware.md`: Z probe section rewritten — Omron mounted on bottom of toolhead, button
  faces bed, triggers at same height regardless of nozzle; homing/leveling/mesh done with no
  hotend loaded.
- `docs/glossary.md`: Omron D2F-01 entry corrected — button touches bed directly, no hotend
  needed for Z homing.
- `docs/getting-started.md`: step 8 reference updated — removed "Axiscope camera," from the
  list of calibration methods.
- `docs/references.md`: removed Axiscope entry from calibration tools and probes section.
- `CHANGELOG-archive.md`: left untouched (historical record of past releases).
- `docs/offset-calibration.md`, `docs/hardware.md`, `docs/glossary.md`, `docs/getting-started.md`,
  `docs/references.md` updated. No settings changed, no tag moved, no zip rebuilt.

## R205 — Split Start here into per-step pages (this session)

- `docs/getting-started.md`: rebuilt as an index page — twelve-step table with links to
  individual step pages, "Choose your path", "Back up first", "New build, or a printer you
  already have" and "Host and firmware" sections retained. Added "Next:" link to Step 1.
- Created 12 per-step pages:
  - `docs/getting-started-step-01-build-and-fit.md`
  - `docs/getting-started-step-02-wire-the-boards.md`
  - `docs/getting-started-step-03-flash-the-boards.md`
  - `docs/getting-started-step-04-download-the-release-zip.md`
  - `docs/getting-started-step-05-upload-the-toolchanger-folder.md`
  - `docs/getting-started-step-06-add-the-include-line.md`
  - `docs/getting-started-step-07-fill-the-blanks.md`
  - `docs/getting-started-step-08-find-where-the-docks-are.md`
  - `docs/getting-started-step-09-check-the-values.md`
  - `docs/getting-started-step-10-first-tool-change.md`
  - `docs/getting-started-step-11-heating-measurement.md`
  - `docs/getting-started-step-12-report-what-happened.md`
- Each step page ends with "Continue to next step:" linking to the following step; Step 12
  links to optional next steps (Integrations, Virtual Testing).
- Updated all cross-links from `docs/upstream.md`, `docs/start.md`, `README.md`,
  `Printer Config Converter/README.md`, and `configure.py` that pointed to section anchors
  in the old single-page `getting-started.md` (e.g. `#1-build-and-fit-the-changer`,
  `#choose-your-path`, `#8-find-where-the-docks-are`) to point to the new per-step pages
  or the index page.
- No settings changed, no tag moved, no zip rebuilt.

## R206 — Remove klipper-machine-catalog snapshot (this session)

- Deleted `machines/catalog-snapshot/` (17 files: 11 unverified CoreXY records, schema,
  LICENSE, PIN.json, README.md) — a copy from the sibling klipper-machine-catalog project
  that configure.py never read and that was never used to generate configs or fill pins.
- Deleted `Virtual Testing/tests/test_catalog.py` — only tested the removed snapshot.
- Updated `docs/printers.md` — removed "Reference catalogue (read-only snapshot)" section.
- Updated `docs/files.md` — removed catalog-snapshot reference.
- Updated `docs/references.md` — removed klipper-machine-catalog entry.
- Updated `PROGRESS.md` — removed catalog-snapshot references from R198 and R205 entries.
- No settings changed, no tag moved, no zip rebuilt.

## R207 — Remove machines/printers.json profile catalogue (this session)

- Deleted `machines/printers.json` (~52 KB, 40 families / 73 shape presets) — the
  bundled open-printer shape preset catalogue. `configure.py` no longer loads
  profiles; `--profile`, `--list-profiles`, `print_profiles()`, `apply_profile()`
  and `profile_label()` are removed from `configure.py`. Users set shape with
  `--kinematics`, `--xy-drive`, `--size`, `--dock-style`, `--dock-mount` or
  `--from-config` instead.
- Removed all profile test methods from `Virtual Testing/tests/test_docs.py`
  (`TheOpenPrinterCatalogue` class) and `Virtual Testing/tests/test_scripts.py`
  (`test_there_is_no_prebuilt_printer_menu`, `test_profiles_fill_open_printer_shapes`,
  `test_a_profile_is_a_default_and_explicit_flags_win`,
  `test_closed_source_profile_records_the_klipper_route`,
  `test_an_unknown_profile_is_refused`).
- Rewrote `docs/printers.md` ending — replaced "Use a preset" and "Add another
  printer family" sections with "Pick your build" using generic flags.
- Updated `README.md`, `docs/start.md`, `docs/bring-your-own-config.md`,
  `docs/getting-started-step-07-fill-the-blanks.md`, `docs/files.md`,
  `docs/references.md`, `docs/upstream.md` — removed `--profile` and
  `--list-profiles` flag references and `machines/printers.json` citations.
- No settings changed, no tag moved, no zip rebuilt.

## R210 — Issue explanations and KAMP/HelixScreen docs (this session)

- `integrations/README.md`: KAMP section now explains why the Omron D2F-01 works
  as the probe (touches bed directly at fixed height regardless of nozzle) and
  how KAMP gets a consistent bed reference.
- `docs/printing.md`: HelixScreen per-tool filament section expanded with exact
  SET_TOOL_SPOOL/SET_ACTIVE_SPOOL workflow, Moonraker [spoolman] config
  example, and why klipper-toolchanger must NOT be installed.
- `Virtual Testing/KNOWN_LIMITS_ISSUES.md`: issues #4 (HelixScreen), #6 (KAMP +
  filament sensors), #7 (hardware validation) rewritten with "why it's an
  issue", "the solution", and specific "what to report" sections; Omron probe
  homing constraint (no hotend loaded) added to issue #7.
- No settings changed, no tag moved, no zip rebuilt.

## Exact next step

CI is green on `main`: run `49636442317` on `ac9d46e` (R203, includes R202). `CHANGELOG.md`
now records R169-R203. No settings fault is open and no tag moved. R190-R203 changes are on
`main` only and not in the frozen `v0.1.8-test` zip. This record commit changes only
`PROGRESS.md` and `CHANGELOG.md`.
1. The live-printer work still needs the machine: do the conversion branch (or fresh install),
   assemble, wire, flash, install and test as in `docs/getting-started.md`. No live printer
   validation exists yet; Test 2 still needs a Docker host. Keep all tags v0.1.0-test through
   v0.1.8-test frozen.
2. Reconnect Freebuff to load the registered REA MCP server.
3. Sibling repos: keep corexy-klipper-config-gen as the single-toolhead donor generator; do
   not use klipper-machine-catalog for generation until it has verified records.

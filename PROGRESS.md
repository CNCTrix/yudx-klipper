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
  what each choice changes, all 34 installer flags and the order of operations (R151, R152, R164).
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
  All 34 flags match the README table.
- R192-R195 make the package printer-agnostic across open and adapted CoreXY/Monolith families:
  `machines/printers.json` is the one catalogue (now 40 families, 73 shape presets; R195 added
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
  the package is for all open CoreXY/Monolith printers: `machines/printers.json`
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
  conversion for Ender 3/Pro/V2. Twelve closed-source or partly open families have `openness`
  and `klipper_route`: Anycubic Kobra S1, Bambu Lab X1/P1, Creality K1 and K2 Series, Elegoo
  Centauri Carbon, FlashForge Adventurer 5M, Prusa CORE One and XL, Qidi Q1 Pro/X-Plus 3/
  X-Max 3/Plus 4, Snapmaker U1, Tronxy X5SA and Two Trees Sapphire Pro. Profiles apply only after
  standard Klipper is reached. `configure.py` prints/writes source type and Klipper route;
  `docs/printers.md` adds the table, adaptation paths, conversion bases and not-direct-fit notes;
  `docs/references.md` credits the projects. Vendor/non-commercial configs stay link-only; no
  files copied. 223 tests pass. No toolchanger macro, setting, tag or zip changed.
- `--folder NAME` works across `configure.py`, `convert_config.py`, `inspect_config.py` and
  `check_conflicts.py` (R135, R136). `--from-config` reads `machine.json`, fills donor pins and the
  values the config already set, and refuses out-of-scope machines (R140-R142).
- Macros use Klipper's `{ ... }` delimiters. `Virtual Testing/KNOWN_LIMITS_ISSUES.md` is the source
  for issues #4-#7.

## CI

- `.github/workflows/virtual-test.yml` runs Test 1 on Ubuntu for push, PR and manual dispatch:
  three MCU dictionaries, `prepare.py`, the shape matrix, the yudx/ install, the whole chain on a
  stock config, the Micro 4 board set, then `test_klippy.py`. Every action is pinned by SHA, and
  `test_workflows.py` fails if a remote `uses:` names a tag.
- **CI is green again.** Run `49490161727` on `51539ff` (2026-12-15) passed every step: unit
  tests, both wiring extremes, board table, three dictionaries, shape matrix, yudx/ install, chain
  test, Micro 4 build and board set, and the Klippy smoke test. Run `49490565724` on `f129129`,
  run `49492012295` on `601c9c6`, run `49496785312` on `2851f11`, run `49497560946` on
  `e8e32c5`, run `49499211881` on `f6c0b71`, run `49499602426` on `20add12`, run `49503146864`
  on `4fbef2c` and run `49508016047` on `5d7e48d` are also green. The previous green before the
  repair was `49449040488` (R169); R170-R183 had failed 20 pushes at the Unit tests step.
- Local result on R193: 220 tests pass (`python -m unittest discover -s "Virtual Testing/tests"
  -t "Virtual Testing/tests"`), including a new guard that Voron does not lead
  the catalogue, profile list, README scope or main example commands.
  `python configure.py --list-profiles` starts with HevORT and then Mercury
  One.1, Micron, Monolith V2/VT, RailCore II, Rat Rig, Salad Fork, SnakeOil XY,
  Sovol SV08, Voron 0.2/2.4/Trident and VzBot. CI run `49514677861` is green on
  `e3611fd`.
- Local result on R194: 221 tests pass (`python -m unittest discover -s "Virtual Testing/tests"
  -t "Virtual Testing/tests"`), including the 27-family/53-preset schema, new
  profiles, 24-row user fit table and Hybrid/IDEX caveat guards.
  `python configure.py --list-profiles` starts with Annex Denali and prints the
  reported fit status. CI run `49517543592` is green on `9ebeded`; frozen tags
  and zips are untouched.
- Local result on R195: 223 tests pass (`python -m unittest discover -s "Virtual Testing/tests"
  -t "Virtual Testing/tests"`), including 40-family/73-preset counts, optional
  `openness`/`klipper_route` schema guards, closed-source profile fills, list-profiles route
  output, adaptation/not-direct-fit docs and credit guards. CI run `49521800821` is green on
  `b9764cc`; frozen tags and zips are untouched.
- Local result on R196: review only; no code, profile or other doc changed. A fresh
  corexy-klipper-config-gen bundle (flying gantry, 300 mm) passed YUDX inspect (`ready`) and
  convert (exit 0); configure --from-config wrote 17 files with 7 expected YUDX hardware
  placeholders (exit 2). 223 tests pass. CI run `49523665199` is green on `5027bc3`; frozen
  tags and zips are untouched.
- Local result on R192: 219 tests pass (`python -m unittest discover -s "Virtual Testing/tests"
  -t "Virtual Testing/tests"`), including the open-printer catalogue schema, non-Voron shape
  presets, `--list-profiles`, wizard list and docs/link guards. `configure.py --list-profiles`
  prints 15 families and 32 profiles. REA Freebuff setup ran: `rea setup --client freebuff
  --yes --json` updated `C:\Users\rob15\.agents\mcp.json` with backup `.rea.backup`, and
  `rea doctor --client freebuff --json` reports the registration healthy. The running Freebuff
  session still lists only `context7`; reconnect/restart Freebuff to load the REA MCP server.
  The REA CLI (`npx -y rea-agents@6.10.1 inspect-artifact`) inspected a temporary SnakeOil XY
  archive (1.2 GB, removed). CI run `49512955648` is green on `26c3a35`.
- Local result on R191: 216 tests pass (`python -m unittest discover -s "Virtual Testing/tests"
  -t "Virtual Testing/tests"`), including the new profile, automatic Tool-Lite pin fill,
  dock-direction and Manta/Spider board-table guards. A premade official Voron 2.4 Manta M8P
  v2.0 config ran inspect (`ready`) -> convert -> `configure.py --from-config --profile
  voron24-350 --mainboard btt_manta_m8p_v2_0` and exited 0 with no placeholders. The REA CLI
  (`npx -y rea-agents@6.10.1`, read-only; temp copy since removed) inventoried the PrintStructor
  premade toolchanger archive while researching setup shortcuts. CI run `49508016047` is green
  on `5d7e48d`.
- Local result on R190: 207 tests pass (`python -m unittest discover -s "Virtual Testing/tests"
  -t "Virtual Testing/tests"`), including the R189 conversion and report guards and the R190
  shared-macro guards. Changed macro bodies parse with Jinja's Klipper delimiters. Both included
  example configs were run through the documented branch: inspect `ready`, converter removes
  `[heater_fan]` (8 sections prebuilt, 7 new), converted copy has no live stock sections,
  `configure.py --from-config` fills every pin (including `HOTEND_FAN_PIN`) and exits 0 with 8
  tool files, and `BUILD_SHEET.txt` matches Start here steps 8, 10, 11 and 12. All Markdown
  relative links and anchors resolve; no file under `docs/`, `wiring/`, `board-sets/` or
  `README.md` names the deleted duplicate guide or the wrong example filename.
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
  examples and adds one test; no config or macro changed. These additions are on
  `main`; the frozen tags and zips stay unchanged.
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
  as R191, the open-printer catalogue, profiles and docs as R192, and the
  alphabetical open-printer ordering and non-Voron examples as R193. Do not move
  any frozen tag or rebuild any zip.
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
  (Sapphire Plus SP-5 x2, Ender 6, CR30 with `position_max` Z 20,000,000, Tronxy X5S). Its
  PROGRESS next step is to pin a snapshot into `yudx-klipper` with CI validation. No records
  copied; no profiles added.

## Exact next step

CI is green on `main` (`49523665199` on `5027bc3`; R196 records the sibling review).
R195 is green (`49521800821` on `b9764cc`). `CHANGELOG.md` now records R169-R196. No
settings fault is open and no tag moved. R190-R196 changes are on `main` only and not in the
frozen `v0.1.8-test` zip. The record commit adds the R196 CI run and hash; it changes only
`PROGRESS.md` and `CHANGELOG.md`.
1. The live-printer work still needs the machine: do the conversion branch (or fresh install),
   assemble, wire, flash, install and test as in `docs/getting-started.md`. No live printer
   validation exists yet; Test 2 still needs a Docker host. Keep all tags v0.1.0-test through
   v0.1.8-test frozen.
2. Reconnect Freebuff to load the registered REA MCP server.
3. Sibling repos: keep corexy-klipper-config-gen as the single-toolhead donor generator; do
   not use klipper-machine-catalog for generation until it has verified records. If wanted,
   pin a read-only snapshot for a CI cross-check.

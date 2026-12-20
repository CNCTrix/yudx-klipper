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
  what each choice changes, all 39 installer flags and the order of operations.
- `docs/getting-started.md` ("Start here") is the entry page: a 12-step table linking one page per
  step (`docs/getting-started-step-01`..`step-12`), the path choice for new builds and existing
  Klipper printers, the backup block and the host/firmware table. `docs/start.md` points at the
  front-page combination table; tests keep the steps identical on both pages.
- `configure.py` writes one `[mcu]` per board and reaches "No placeholders left"; `--printer` is a
  label on the build sheet only. Shape comes from `--kinematics`/`--xy-drive`/`--size`/
  `--dock-style`/`--dock-mount`, from `--from-config`, or from `--wizard`. Every run writes
  `BUILD_SHEET.txt` and `printer_snippet.txt`. All 39 flags match the README table.
- The profile catalogue (`machines/printers.json`, `--profile`, `--list-profiles`) and
  `docs/printers.md` were removed in R207-R208; the package targets any CoreXY/Monolith printer
  through shape flags or a donor config. The klipper-machine-catalog snapshot was removed in R206.
- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`,
  `board-sets/` (`pulsar3d-hydra/`, `mellow-micro4-x4/`), `wiring/`, `mcu/`, `optional/`,
  `toolchanger/`; `README.md` has the order table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros, per-tool
  pressure advance, per-tool dock LED colour (`SET_TOOL_LED ... SAVE=1`, `W=` where the copy is RGBW).
- One Hydra and four Micro 4 boards use the same eight heater, thermistor and dock-fan connections.
  Generated Micro 4 copies use `max_ramping 8` / `400 W` soft / `420 W` hard; the shipped Hydra copy
  keeps `2 / 100 / 115` (R203).
- `--folder NAME` works across `configure.py`, `convert_config.py`, `inspect_config.py` and
  `check_conflicts.py`. `--from-config` reads `machine.json`, fills donor pins and the values the
  config already set, and refuses out-of-scope machines.
- Macros use Klipper's `{ ... }` delimiters. `Virtual Testing/KNOWN_LIMITS_ISSUES.md` is the source
  for issues #4, #5, #6 and #7 (three open, #5 closed). README and docs name #4, #6 and #7 directly.
- Calibration uses the Omron probe and the YUDX sexball (`docs/offset-calibration.md`, R204,
  clarified in R228: negative `z_offset`, T0 paper method, `position_min: -5`, no hotend while
  probing; Axiscope removed). `START_PRINT` refuses while a tool is mounted.

## Calibration review and safety fixes (2026-12-20, R228)

- `docs/offset-calibration.md` now separates the Omron machine reference (`[probe] z_offset`,
  negative, T0 paper method, `[stepper_z] position_min: -5`) from sexball per-hotend
  T1–T7 offsets relative to T0 (`SAVE_TOOL_OFFSET` into `variables.cfg`).
- Warnings that Z homing, `QUAD_GANTRY_LEVEL` / `Z_TILT_ADJUST` and `BED_MESH_CALIBRATE`
  need no hotend mounted are on the entry, step, conversion, validation and hardware pages,
  in `printer_snippet.cfg` and `toolchanger/00_config.cfg`. Old `PROBE_CALIBRATE` guidance,
  `SET_GCODE_OFFSET TOOL=...` and `G0 X10 Y=200 Z=200` are removed.
- `START_PRINT` (`toolchanger/03_print.cfg`) raises an error before heating or motion when
  `current_tool_id >= 0`, naming `PARK_TOOL` and `RESET_TOOL_STATE`. New unit guards in
  `test_config.py` and `test_docs.py`; latest local suite 255 tests pass; all 97 macro bodies
  parse with Jinja2 single-brace delimiters; WSL virtual Klipper `heat.test` and `yudx.test`
  pass. R232 adds the release zip verifier, broader prose guards and moves `SAVE_CONFIG` after
  the probe offset measurement on `main`.
- No board, pin, heater or motion setting changed. No physical printer exists, so none of
  this proves real probe, heat or motion behavior.
- `v0.1.10-test` remains frozen and predates these fixes; its release page says so.
  `v0.1.11-test` (id `489858434`) and `v0.1.12-test` (id `489878062`) are published and
  frozen; `v0.1.12-test` carries the R232 fixes. No old tag/zip was replaced.
- `maintainers/verify_release_zip.py` matches the uploaded `v0.1.12-test` asset to tag
  `v0.1.12-test` (123 files, 24 folders); it also matched `v0.1.11-test` (121 files, 24
  folders). CI green: `50605272092`, `50605276161`, `50606992596`, `50608128840`, `50608128999`.

## Ownership rule (2026-12-18)

`AGENTS.md` now has section 8: every CNCTrix repository is the user's own work and
no other person may change it without the user's approval, including the owner of
`dumplinglab/YUDX-tool-changer`. Outside repositories are read-only reference only.
The same rule is in `AGENTS-TEMPLATE.md`, `AGENTS-WORKSPACE.md` and the sibling
repositories' `AGENTS.md`.

## Repository visibility (2026-12-18)

`CNCTrix/yudx-klipper` and `CNCTrix/yudx-config-gen` were changed to private at the
user's request, then back to public the same day. Both are public now. Neither had
forks at any point. Tags and zips are unchanged. Other CNCTrix repositories remain
public for now.

## Audit repairs (2026-12-20)

A whole-repository audit found eight record and text faults. All were fixed in the source, and
no config, macro, pin or board setting changed:

- `CHANGELOG.md`: the revision table was in three different orders; it is now R1 to R222
  ascending. R220 (private switch, `8d96e86`) and R221 (public again, `19551f5`) had no row and
  no entry; both are added. R219 now says its zip was replaced on 20 December.
- The size, sha256 and asset id left the tracked files: a zip cannot carry its own checksum, so
  each record update made the copy inside the zip stale. Those facts live on the release page.
- `maintainers/next-build-notes.md` said the asset was still the 18 December zip (505,078 bytes,
  145 entries). It now describes the current build, 146 entries, and the line-ending setting a
  rebuild needs.
- `AGENTS.md` named `v0.1.10-test` as the next tag; it now names `v0.1.11-test`.
- The release page said the tag moves with the zip. It now says the tag stays on one commit.
- `README.md` gave the `--printer` default as "custom, or profile label"; profiles were removed
  in R207. It is now `custom`.
- `docs/start.md` had "Each heater way has one page:" above a paragraph instead of the links.
- The invite's "three ways to wire it" is correct and was left alone: own outputs, one Hydra, or
  four Micro 4 boards.

After the repairs the `v0.1.10-test` zip was rebuilt from the repair commit and replaced on the
release again (same filename, files at the top level, 146 entries), so the download now matches
`main`. The tag did not move.

A second audit compared every macro name, argument and default in the pages with `toolchanger/`,
`optional/` and `configure.py --help`. Nine mismatches were fixed: `CHANGE_TOOL` and
`SET_CURRENT_TOOL` described an `{ID}` argument they do not read, the `--dock-direction` row
claimed its default came from the donor config, `docs/files.md` named a removed `printers` page,
missed the eight `variant_*.test` files and skipped `CANCEL_PRINT`, `Virtual Testing/README.md`
called the shipped macro script `run.test` (that name is written by `prepare_layouts.py`),
`docs/macros.md` had no `QUERY_DOCK_SENSORS`, and `PROGRESS.md` said 41 flags instead of 39.
Three documented defaults were also wrong in both the page and the cfg usage text: `TEST_DOCK`
`DRY`, `SCHEDULE_HEAT` `PRIORITY` and `SET_TOOL_LED` `SAVE` shipped as `0`, not `1`. The new
`Virtual Testing/tests/test_contract.py` guards description arguments, documented defaults and the
front-page flag defaults; 237 tests pass. No heater, pin, scheduler or motion setting changed.
`docs/files.md` drew its file tree with double-encoded box characters, so the branch marks showed
as garbled letters. All
79 affected lines were decoded back to `├──`, `│`, `←`, `→`, `…` and the em dashes, so the tree
and the prose read correctly again.

`--dock-direction` was described in four places as "the direction the dock row runs". The macros use
it for the stand-off and push points of one dock, so the front page, the glossary, `--help` and the
`00_config.cfg` comment now say "the direction the toolhead moves to enter a dock" and point at
`--dock-x`/`--dock-y`/`--pitch`/`--pitch-y` for the row. Three tests guard the phrase. The shipped
value is still `Y+` and no macro logic changed.

A scan of all 123 tracked files for the same fault found no other double-encoded text: every file
is valid UTF-8. The non-ASCII characters are the intended ones — em and en dashes, ellipses,
arrows, `×`, `÷`, `Ω`, `°`, `±`, `≥`, `≈`, minus, the box drawing in `docs/files.md`, and the
warning/check marks in `wiring/README.md` and two step pages. Every non-ASCII character in the
`.cfg` files sits in a comment, after `#`. The four fullwidth colons (U+FF1A) in the comments of
`Virtual Testing/examples/sv08/printer.cfg` became plain colons in R227; that file now holds no
non-ASCII character.

## CI

- `.github/workflows/virtual-test.yml` runs Test 1 on Ubuntu for push, PR and manual dispatch:
  three MCU dictionaries, `prepare.py`, the shape matrix, the yudx/ install, the whole chain on a
  stock config, the Micro 4 board set, then `test_klippy.py`. Every action is pinned by SHA, and
  `test_workflows.py` fails if a remote `uses:` names a tag.
- **CI is green again.** Run `50216804423` on `3db2dc7` (R214) passed every step. CI had been
  red since R204: the last failing run was `49684758359` on `72a47ec` (R213), failing at "Unit
  tests". R214 fixes the causes (wizard early exit, stale wizard answers, docs tests for the split
  Start here, README step 8 link, spool wording, build-sheet link test).
- Local suite after R214 (command: `python -m unittest discover -s "Virtual Testing/tests" -t
  "Virtual Testing/tests"`): 234 tests pass. One dead profile wizard test was removed. Earlier
  local results: R203 256 pass (visible in history); R204-R213 were not re-run locally before
  R214, which is why the red CI was not caught.
- All tags v0.1.0-test through v0.1.10-test remain frozen with their own zips; no tag moved and no
  zip rebuilt.
- Build review and release (2026-12-18): local suite 234 pass; CI run `50244060694` on
  `744faa7` (R217) green and run `50249315329` on `a479aed` (R218, the `v0.1.10-test` commit)
  green; the only functional code change since `v0.1.9-test` is the
  `configure.py` wizard indentation fix (R214); no config or macro changed. Fixed during
  release prep: 88 `\r\r\n` line endings in `CHANGELOG.md` and the README banner wording
  "`v0.1.7-test` and older" (now `v0.1.9-test` and older).

## Known limits / bugs

- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking or
  timing tests. CI covers the unit suite, both wiring extremes, dictionaries, `prepare.py`, the
  shape matrix, the named-folder install, the chain on a stock config, the Micro 4 set and the
  smoke test - nothing about heat, motion, CAN or fuses. KAMP is opt-in and untested.
- No board, pin, heater, motion or bed setting changed since `v0.1.9-test` (R210), including
  the `v0.1.10-test` build. R211-R218 are docs, tests, PROGRESS, `AGENTS.md`, `.gitignore`
  and the wizard control-flow fix in `configure.py`; no config or macro changed.
- Issues: #5 closed as documented scope (2026-12-14); #4 needs a screen report; #6 and #7 wait for
  hardware reports. The four R162 settings faults shipped fixed in `v0.1.7-test`.
- The converter drops the stock extruder driver with its orphaned dependents, refuses a conversion
  that would remove a motion section, and disables third-party macro packs such as Demon rather than
  merging them (R75).
- `CHANGELOG.md` holds R140 onward (R1-R139 in `CHANGELOG-archive.md`); old entries keep old names.
  `CNCTrix/yudx-klipper` and `CNCTrix/yudx-config-gen` are public again since 2026-12-18.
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
- `v0.1.8-test` (R168) is frozen on `8187832`, zip 454721 bytes; same settings as `v0.1.7-test`.
- `v0.1.9-test` (R210) is frozen on `ea494c0`, zip `yudx-klipper-0.1.9-test.zip`: docs updates
  (Omron + sexball calibration, split Start here pages, KAMP/HelixScreen docs, issue
  explanations), removed catalogue files and cross-repo links. Same settings as `v0.1.8-test`.
- `v0.1.10-test` (R218) is frozen on its R218 commit, zip `yudx-klipper-0.1.10-test.zip`: reboot
  build with the same settings as `v0.1.9-test`; the R214 wizard early-exit fix, corrected docs
  and tests, sibling records and ownership rule.
- `v0.1.11-test` (R230) is frozen on `5abeb7b`, release id `489858434`, zip
  `yudx-klipper-0.1.11-test.zip`: R228 fixes; predates R232.
- `v0.1.12-test` (R233/R234) release `489878062`, tag `d878a3a`, zip `yudx-klipper-0.1.12-test.zip`: newest build.
- Do not move a tag or rebuild a zip during the test window; documentation fixes go to `main`.

## Chain check (2026-12-14)

`Virtual Testing/prepare_chain_test.py` runs one real stock config (`examples/sv08`) through
inspect (`ready`) -> convert -> `configure.py --from-config` -> install; both test files pass.
CI runs it on every push. It found two real faults, both fixed (R140, R141). The run drops
three donor Moonraker plugin sections, comments the start-up mesh load and removes `get_ip.cfg`;
none is a package fault.

## Example snapshots (2026-12-20)

`Virtual Testing/examples/` keeps only the snapshots something reads: `sv08/` (chain check,
board-set check, two tests), `voron2_octopus/` (one converter test) and the
`spider_ab_350/manifest.json` bundle (three tests). `trident_octopus/` had no reader and was
removed in R226.

## Sibling repositories (review 2026-12-15)

- **corexy-klipper-config-gen** (public, GPL-3.0): single-toolhead donor generator. Its bundle
  `manifest.json` is accepted by `configure.py --from-config`. It generates generic single-toolhead
  CoreXY base configs only, not printer families or a toolchanger. Keep it as the donor generator.
- **klipper-machine-catalog** (public, GPL-3.0): compatible in licence and intent but not ready to
  consume (records unverified). Do not use it for generation until it has verified records.
- **yudx-config-gen** (separate public repo, archived read-only at R222; last push 2026-12-18):
  it is its own generator with its own code/docs; yudx-klipper has no active code or doc link to
  it (only historical CHANGELOG/PROGRESS mentions and `HOST_SETUP` notes). It writes
  `[pause_resume]`, `[virtual_sdcard]`, `[display_status]` and `[respond]` with the changer, and
  says not to add `mainsail.cfg`; the 2026-12-18 re-creation removed the retired `tool-lite-x9`, `bridge` and `docs/testers.md`.
- **CNCTrix-profile** README: fixed on 2026-12-18 to name one Pulsar3D Hydra or four Mellow Fly
  Micro 4 heater boards on USB, and a Mellow Fly Tool-Lite CAN board or direct wiring on the
  carriage. Both sibling fixes are pushed to `origin`.

## Exact next step

`v0.1.12-test` (id `489878062`, tag `d878a3a`) is published with R232 docs/verifier/guards;
`v0.1.11-test` and older stay frozen. 255 tests and WSL `heat.test`/`yudx.test` pass; CI
`50605272092`, `50605276161`, `50606992596`, `50608128840`, `50608128999`, `50668203283` (R235) are green; R140-R235.
R235 (docs only) adds Mellow's Micro 4 vendor ratings (10 A heater, 1 A fan at 24 V) and the factory Katapult reset double-press check to the Micro 4 page.

1. The live-printer work still needs the machine: assemble, wire, flash, install and test as in
   `docs/getting-started.md`. No live printer validation exists yet; Test 2 still needs a Docker host.
2. Reconnect Freebuff for the REA MCP server; sibling repos are in step as of 2026-12-18.
3. Docs flow review (2026-12-20): structure is coherent; main avoidable repetition is the
   conversion/backup text in README and two path sections in getting-started (also "below" -> "above").

## Revision record (R154–R234)

All revisions R154–R222 are recorded in `CHANGELOG.md` with commit hashes, files changed and test
counts. Key changes since R168 (`v0.1.8-test`):

- R204: Omron + sexball calibration workflow (removed Axiscope)
- R205: Split Start here into 12 per-step pages
- R206: Removed klipper-machine-catalog snapshot
- R207: Removed `machines/printers.json` profile catalogue (`--profile`, `--list-profiles`)
- R208: Removed `docs/printers.md` and cross-repository links
- R209: Removed premade printer config references from Start here
- R210: Issue explanations, KAMP/HelixScreen docs; cut tag `v0.1.9-test`
- R211: Fixed stale `v0.1.8-test` → `v0.1.9-test` references
- R212, R213: PROGRESS trim attempt and CHANGELOG table row
- R214: Fixed red CI and stale records (wizard early exit, wizard tests, docs tests, README link,
  spool wording, build-sheet link, CHANGELOG entries R204-R214, PROGRESS under 300 lines,
  `.gitignore`); CI run `50216804423` green on `3db2dc7`
- R215: Recorded the R214 green CI run in CHANGELOG and PROGRESS
- R216: Recorded the sibling repository fixes (yudx-config-gen and CNCTrix-profile)
- R217: Added the ownership and outside-repositories rule to `AGENTS.md`
- R218: Cut the honest `v0.1.10-test` reboot build; settings unchanged from `v0.1.9-test`
- R219: Recorded the green CI run for the `v0.1.10-test` commit
- R220, R221: Recorded the private switch and the switch back to public, same day
- R222: The start page names where a starting printer config comes from; the zip is rebuilt
- R223-R225: Audit fixes, the `--dock-direction` wording, and the `docs/files.md` tree repair
- R226: Removed the unused `trident_octopus` example snapshot; `sv08` is the example printer
  config the checks load
- R227: Replaced the four fullwidth colons in the SV08 example comments with plain colons
- R228: Fixed Omron/sexball calibration docs, no-hotend warnings and the `START_PRINT` guard
- R229: Recorded the green CI run `50604323684` on `2fd2759` (R228)
- R230-R234: Cut/published `v0.1.11-test`; R232 fixed probe save order and added zip verifier
  and guards; R233-R234 cut/published `v0.1.12-test` with them

`v0.1.12-test` is the newest build (R232/R233) and only one with verifier and final save
order; board, pin, heater and motion settings are unchanged from `v0.1.9-test`. No frozen tag
was moved. Older zips are unchanged; the `v0.1.10-test` zip was replaced on 20 December 2026
at the user's request (R222).

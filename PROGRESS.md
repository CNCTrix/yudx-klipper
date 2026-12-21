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
  step (`docs/getting-started-step-01`..`step-11`), the path choice for new builds and existing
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
  pass. R232 adds broader prose guards and moves `SAVE_CONFIG` after the probe offset measurement on `main`.
- No board, pin, heater or motion setting changed. No physical printer exists, so none of
  this proves real probe, heat or motion behavior.
- `v0.1.10-test` remains frozen and predates these fixes. Tags stay on one commit; do not move
  them.

## Ownership rule (2026-12-18)

`AGENTS.md` now has section 8: every CNCTrix repository is the user's own work and
no other person may change it without the user's approval, including the owner of
`dumplinglab/YUDX-tool-changer`. Outside repositories are read-only reference only.
The same rule is in `AGENTS-TEMPLATE.md`, `AGENTS-WORKSPACE.md` and the sibling
repositories' `AGENTS.md`.

## Repository visibility (2026-12-18)

`CNCTrix/yudx-klipper` and `CNCTrix/yudx-config-gen` were changed to private at the
user's request, then back to public the same day. Both are public now. Neither had
forks at any point. Tags are unchanged. Other CNCTrix repositories remain
public for now.

## Audit repairs (2026-12-20)

A whole-repository audit found record and text faults. All fixed in source; no config, macro,
pin or board setting changed:

- `CHANGELOG.md` revision table was in three orders; now R1–R222 ascending. R220/R221 rows added.
- `maintainers/next-build-notes.md` described a stale release; now describes the current build.
- `AGENTS.md` named `v0.1.10-test` as next tag; now names `v0.1.11-test`.
- `README.md` `--printer` default said "custom, or profile label"; profiles removed in R207; now `custom`.
- `docs/start.md` had "Each heater way has one page:" above a paragraph instead of links.
- A second audit fixed nine macro/argument/default mismatches across docs and `toolchanger/`.
  `docs/files.md` box characters were double-encoded and decoded back. `--dock-direction` wording
  corrected in four places. `Virtual Testing/tests/test_contract.py` guards defaults and descriptions.

After the repairs the `v0.1.10-test` release was rebuilt from the repair commit and replaced on the
release again; the tag did not move.

A scan of all tracked files for the same fault found no other double-encoded text: every file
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
- All tags v0.1.0-test through v0.1.14-test exist and remain frozen; no tag moved.
- Build review and release (2026-12-18): local suite 234 pass; CI run `50244060694` on
  `744faa7` (R217) green and run `50249315329` on `a479aed` (R218, the `v0.1.10-test` commit)
  green; the only functional code change since `v0.1.9-test` is the
  `configure.py` wizard indentation fix (R214); no config or macro changed. Fixed during
  release prep: 88 `\r\r\n` line endings in `CHANGELOG.md` and the README banner wording
  "`v0.1.7-test` and older" (now `v0.1.9-test` and older).
- Latest verified state (2026-12-21): HEAD `737e258`, local suite 255 tests pass, CI run
  `50734456588` green, 15 tags (`v0.1.0-test`–`v0.1.14-test`) and 15 GitHub Releases exist.
  The latest release body is stale: it names `v0.1.13-test` and 12 steps.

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

The current docs point testers at the repository, not a release zip (tags and releases up to
`v0.1.14-test` still exist). Clone the repository:

```bash
git clone https://github.com/CNCTrix/yudx-klipper.git
```

The folder you need is **`toolchanger/`** — that folder *is* the package.

## Chain check (2026-12-14)

`Virtual Testing/prepare_chain_test.py` runs one real stock config (`examples/sv08`) through
inspect (`ready`) -> convert -> `configure.py --from-config` -> install; both test files pass.
CI runs it on every push. It found two real faults, both fixed (R140, R141). The run drops
three donor Moonraker plugin sections, comments the start-up mesh load and removes `get_ip.cfg`;
none is a package fault.

## Example snapshots (2026-12-20)

`Virtual Testing/examples/` holds 18 tracked folders: `sv08/` (chain check, board-set check,
two tests), `voron2_octopus/` (one converter test), `spider_ab_350/manifest.json` (three tests),
14 Voron/Trident configs and three macro-pack folders (restored in `dd2a88b`).
`SOURCES.md` documents only 3 of them; most of the others have no test reader.
Two empty local-only folders (`voron2_skr_1.3/`, `voron2_skr_1.4/`) exist on disk, untracked.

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
  says not to add `mainsail.cfg`; the 2026-12-18 re-creation removed the retired `tool-lite-x9` and `bridge`.
- **CNCTrix-profile** README: fixed on 2026-12-18 to name one Pulsar3D Hydra or four Mellow Fly
  Micro 4 heater boards on USB, and a Mellow Fly Tool-Lite CAN board or direct wiring on the
  carriage. Both sibling fixes are pushed to `origin`.

## Whole-repository audit (2026-12-21, HEAD `737e258`)

Audit-only pass; no source, config, doc or script file was changed. Verified findings:

- 19 tracked one-off agent scripts at repository root (`add_r238.py`, `build_zip_014.py`,
  `fix_*.py`, `remove_dup.py`), all added in `ed15d48`. `build_zip_014.py:9` holds a
  personal Windows profile path (`C:\Users\...`); `remove_dup.py` / `fix_dup.py` delete
  hard-coded line ranges from `docs/getting-started.md`. Violates `AGENTS.md` §6 and §7.
- R238 is incomplete or false: `maintainers/verify_release_zip.py` and
  `Virtual Testing/tests/test_release.py` still exist and run; `CHANGELOG.md` R238 says
  they were removed. The issue form still asks for a release zip and defaults to
  `v0.1.5-test`. Release `v0.1.14-test` body says `v0.1.13-test`, 12 steps, and names
  removed AI pages. 15 tags/releases exist (`v0.1.0-test`–`v0.1.14-test`), so
  "No release tags" in `PROGRESS.md` and `maintainers/next-build-notes.md` was false.
  `v0.1.12-test` and `v0.1.14-test` are settings-identical to their parents; tags
  `v0.1.10-test` and later were cut for docs-only changes, against the tag rule.
- Step numbering drift after the 11-step split: stale "twelve"/"steps 8-12"/"step 8"
  references in `README.md:285`, `docs/getting-started.md:25,57-58`,
  `docs/bring-your-own-config.md:339-340,383`, `Printer Config Converter/README.md:186`,
  `docs/offset-calibration.md:107-108,278`, `docs/troubleshooting.md:76`.
  `docs/getting-started.md:57-58` also says the converter runs before step 5 while
  `getting-started-step-04.md` puts it in step 5. Milestone wording remains in the issue
  form, `KNOWN_LIMITS_ISSUES.md` and `maintainers/invite.md`.
- `test_docs.py` guards allow steps 1–12, keep the name `all_twelve_steps`, and split
  on the removed `## The twelve steps` heading (vacuous pass).
- `maintainers/invite.md` contradicts itself (three wirings vs two; duplicated clone
  line; Hydra-only description; pinned tag with none named).
- `Printer Config Converter/preflight_check.py` is orphaned after the AI-help removal;
  `docs/files.md` omits it and the converter `examples/`; `SOURCES.md` lists 3 of 18
  tracked example folders; `.github/workflows/virtual-test.yml:32` still names the
  removed profile catalogue.
- Clean: tree clean and equal to `origin/main`; commit identity correct; 255 unit tests
  pass; CI `50734456588` green; all relative links/anchors resolve; 39 flags match README;
  issues match docs (#4, #6, #7 open; #5 closed).

### Exact next step

1. Decide whether to remove the 19 root one-off scripts and scrub the private path from
   history (`ed15d48`); do not push history rewrites without the user's approval.
2. Finish R238 (delete `verify_release_zip.py` + `test_release.py` and stale zip/issue
   form fields, or correct the R238 text in CHANGELOG/PROGRESS) and repair the
   `v0.1.14-test` release body.
3. Fix all step references to the 11-step model and replace milestone wording; tighten
   `test_docs.py` to reject steps above 11 and remove the vacuous split.
4. Clean up `maintainers/invite.md`, `SOURCES.md`, `docs/files.md`, and decide the fate
   of `preflight_check.py`.

## Revision record (R154–R238)

All revisions R154–R222 are recorded in `CHANGELOG.md` with commit hashes, files changed and test
counts. Key changes since R168 (`v0.1.8-test`):

- R204: Omron + sexball calibration workflow (removed Axiscope)
- R205: Split Start here into 11 per-step pages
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
- R222: The start page names where a starting printer config comes from.
- R223-R225: Audit fixes, the `--dock-direction` wording, and the `docs/files.md` tree repair
- R226: Removed the unused `trident_octopus` example snapshot; `sv08` is the example printer
  config the checks load
- R227: Replaced the four fullwidth colons in the SV08 example comments with plain colons
- R228: Fixed Omron/sexball calibration docs, no-hotend warnings and the `START_PRINT` guard
- R229: Recorded the green CI run `50604323684` on `2fd2759` (R228)
- R230-R237: Calibration safety fixes and `START_PRINT` guard on `main`; R232 fixed probe save order;
  R237 added troubleshooting page, AI implementation guide, pre-flight check script and macro
  compatibility docs; R238 attempted to remove the release-based workflow.
- R238: Remove release workflow. Clone the repo instead of getting a release.
  Claims release verifier tests and tool were removed, but both are still tracked
  (see audit above). Docs and tooling only; no config, macro, pin, board, heater or motion
  setting changed.

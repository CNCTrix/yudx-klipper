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
  what each choice changes, all 31 installer flags and the order of operations (R151, R152, R164).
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
  label on the build sheet only; `--kinematics`/`--dock-style`/`--xy-drive` cover custom builds;
  every run writes `BUILD_SHEET.txt` and `printer_snippet.txt`. All 31 flags match the README table.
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
- **CI is red on `main`.** The last green run is `49449040488` (R169, "Micro 4 fuse block, bus bar
  wiring, USB hub, and USB-only flashing guide"). All 19 pushes since R170 failed at the **Unit
  tests** step, starting with run `49450001295` (one broken anchor from R170:
  `docs/getting-started.md -> wiring/README.md#psu-sizing-retrofit-vs-new-build`). Latest run
  `49475237313` (75dfe3b) fails with 9 failures in `test_docs.py`; the virtual Klipper test never
  ran in these pushes, so no config has been verified in CI since R169.
- Local result on 75dfe3b (2026-12-15): 197 tests, 188 pass, 9 fail, all in `test_docs.py`:
  every-choice page names (getting-started missing "Micro 4"), start-page combinations (no
  `--build a`/`--build b`/`--heater-board ... --toolhead-board ...`), relative links/anchors (20
  broken: 1 missing page, 2 missing images, 17 bad anchors), upstream link missing from
  `docs/start.md`, both `docs/printing.md` screen/spool tests, both heater pages not linked from
  `docs/start.md`, and the two-pages-number-their-steps test.
- All tags v0.1.0-test through v0.1.8-test remain frozen with their own zips; no tag moved and no
  zip rebuilt.

## Known limits / bugs

- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking or
  timing tests. CI covers the unit suite, both wiring extremes, dictionaries, `prepare.py`, the
  shape matrix, the named-folder install, the chain on a stock config, the Micro 4 set and the
  smoke test - nothing about heat, motion, CAN or fuses. KAMP is opt-in and untested.
- No settings file changed between `v0.1.8-test` and `main`. The only Python change since that tag
  is R178's power/fusing block in `configure.py`'s build sheet (`cafe8c9`). One fault found there
  (verified with `--heater-board own`): the non-Hydra branch prints "Boards: 2 Fly Micro-4 (RP2040)"
  and the Micro-4 fuse text for **own** boards too, because it only distinguishes Hydra from
  everything else. For Micro 4 it also says "Max all-at-once ... exceeds 5A per board fuse" -
  wrong now that the fuse is 7.5 A or 10 A per board and 16 A is spread across four boards.
- Docs state is broken by R170-R180 pushes (2026-12-14/15), verified on 75dfe3b:
  - `README.md`: the new "Adding Your Printer Config" link points to `../docs/adding-your-printer-config.md`
    (outside the repo); the banner text is duplicated (lines 17-19 and 24-27); it still says "six
    combinations" and "twelve steps" while `docs/getting-started.md` now has 9.
  - `docs/getting-started.md`: heading says "twelve steps" but the table has 9; "About two hours
    for steps 4-12" and "Steps 2-3 (wiring and flashing)" no longer match the numbering; Hydra
    (the default board) has no flashing steps at all; the Micro-4 menuconfig line says
    "GPIO pins -> gpio8" (board-set page says startup GPIO unset); the Tool-Lite section reuses
    the Micro-4 USB menuconfig and runs `make flash FLASH_DEVICE=can0` without selecting CAN bus,
    RX gpio1 / TX gpio0 or 1,000,000 baud; "SET_DOCK_ROW first (step 8)" but dock setup is
    step 5; no combination flags or board-choice links (fails tests).
  - `docs/start.md`: second half is pasted from the old getting-started page - no Step 1/2, two
    "Step 4" headings, "The seven pins" section contains flash/pyserial commands and no pin table,
    `--own-boards my-boards.json` example with no file, `--help` link is `(#)`, duplicate
    combination table, no `upstream.md` or board-set links, old `#psu-sizing-retrofit-vs-new-build`
    anchor.
  - `docs/adding-your-printer-config.md` (commit `75dfe3b`, which only adds this file) resurrects
    the page deleted as duplicate in `dfded6f`; `docs/bring-your-own-config.md` remains the linked
    guide. The new page has two "Step 7" headings; names `example_printer.cfg` (file is
    `example_prebuilt_printer.cfg`); runs `inspect_config.py my_printer` from the repo root (needs
    `"Printer Config Converter/my_printer"`); says the converter adds `[mcu Hydra]`/`[mcu toolhead]`
    blocks (actually `configure.py`); says "Ender" prebuilts are supported (bed-slingers are
    refused); has `[include toolchanger*.cfg]` missing the slash; broken FAQ bold (`A:**`); backup
    recovery extracts in `~/printer_data` a tarball taken from `~`; its "Files in This Folder"
    table describes the repo docs folder as the converter folder.
  - `Printer Config Converter/my_printer/README.md` and both example config headers also name
    `example_printer.cfg` (not `example_prebuilt_printer.cfg`), and their inspect command uses
    `my_printer` instead of `Printer Config Converter/my_printer`. Both examples convert and
    inspect cleanly (`inspect` says ready; converter disables 7/6 sections and adds the include),
    but they are not loaded by any test or CI step. The guide describes `example_new_build.cfg` as
    having a "USB toolhead"; the package has no USB toolhead (direct pins or Tool-Lite CAN only).
  - R178's `docs/printing.md` lost `variable_spool_id` and the HelixScreen "does not switch the
    active spool" statement required by `test_docs.py`; its OrcaSlicer heading changed, breaking
    the anchor in README.
  - R178's `docs/hardware.md` says nozzle offsets live in `[mcu TOOL-LITE]` (they are per-tool
    `variable_nozzle_offset_x/y/z` in `tool_N.cfg` / `_VARS_Tn`); `docs/interfaces.md` says the
    Hydra flashes via a Katapult serial path while `mcu/README.md` and the Hydra page say DFU
    `make flash FLASH_DEVICE=0483:df11`, and it says "bare pin name (no `toolhead:` prefix)" then
    shows `--pin PROBE_PIN=toolhead:gpio22`; `docs/validation.md` has "WUDX heater estimate" (actual
    macro says "YUDX"), expects `TOOLCHANGER_STATUS` to print `canbus_uuid=` (it prints tools, docks,
    offsets and current tool), and its 5 A / 5 V checks apply only to the Hydra, not the four
    Micro-4 boards (7.5 A/10 A, 24 V dock fans).
  - R178 rewrote `wiring/README.md` from 814 to 118 lines and dropped the R169-R177 detail and
    safety notes (worldwide AC table, breaker headroom, voltage-drop note, powered-hub 5V/12V
    warning, per-component variables), added "Power-on sequence" twice, and left headings that 17
    links across README, mcu, conversion, docs and board-sets still point to. The Hydra page's
    comparison table still says Micro 4 uses "one 5 A fuse per pair" while README and the Micro 4
    page say 7.5 A or 10 A. The two board-set pages link `examples/fly-micro4.jpg` and
    `examples/hydra.jpg`; neither image exists in the repo.
  - `docs/offset-calibration.md` (new in R178) is linked from getting-started; its prerequisites
    point to "Step 8 of Start here" for `SET_DOCK_ROW` (now Step 5), and its offset sign and
    methods have had no review or test.
- Revision record is out of sync: `CHANGELOG.md` has no entries after R168; the R169-R180 commits
  use R178/R179/R180 inconsistently (two different "R178 simplify" commits, R179/R180 swapped
  against PROGRESS's session notes, `75dfe3b` unlabelled). `PROGRESS.md` was 346 lines and claimed
  197 passing tests and green CI; this update corrects that and brings it under 300 lines.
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

## Review — 2026-12-15 (commit 75dfe3b)

Checked: pulled `origin/main` (up to date, clean tree), read README, PROGRESS, CHANGELOG head,
docs, board-set pages, converter scripts and examples, ran the 197-test unit suite, checked links
and anchors across all Markdown, ran `configure.py` for build A/B and own boards, and ran
`inspect_config.py`/`convert_config.py` on both example configs. Did not touch settings, docs or
tags: this turn only records the findings.

- The source package (`toolchanger/`) is unchanged from `v0.1.8-test`, which CI last verified
  green. Everything broken since is in docs, tests and the new build-sheet text.
- CI first went red at R170 on an anchor added by the same push; it has stayed red for 19 pushes
  because each later push added more doc-test failures without fixing the first. No later push
  reached the Klipper harness.
- The R178 "simplify" rewrite went too far: it deleted safety detail and anchors, introduced wrong
  factual statements, and broke six docs tests. It was pushed without reading the test result.
- The R180 sequence deleted `docs/adding-your-printer-config.md` as a duplicate, then `75dfe3b`
  re-added it and linked it with a broken path; README still links the surviving guide nowhere.
- `configure.py`'s new build-sheet block mislabels `--heater-board own` as Micro 4 and carries a
  stale "exceeds 5A per board fuse" line.
- CHANGELOG and PROGRESS disagree with git history for R169-R180.

## Exact next step

Fix the red gate before any new work:
1. Restore the doc tests on `main`: repair or revert the R178 rewrites of `docs/getting-started.md`,
   `docs/start.md`, `docs/printing.md`, `docs/hardware.md`, `docs/interfaces.md`, `docs/validation.md`
   and `wiring/README.md`, and fix the 20 broken links/anchors and the missing board-set images.
2. Remove the duplicate `docs/adding-your-printer-config.md` (or keep one guide, not two), fix the
   example filename/paths in `Printer Config Converter/README.md`, `my_printer/README.md` and the
   example headers, and fix the README banner link and duplicate lines.
3. Fix `configure.py`'s build-sheet block for `own` and Micro 4 wording, then rerun the unit suite
   and confirm CI is green on `main`. Do not move any tag or rebuild any zip.
4. Add the missing CHANGELOG entries for the post-R168 revisions (or state the numbering decision)
   and keep PROGRESS under 300 lines.
5. Only after CI is green: back to the machine path (assemble, wire, flash, install, test) when
   parts are on hand. No live printer validation exists yet.

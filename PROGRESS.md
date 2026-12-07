# Progress — YUDX Klipper conversion

Agent rule: keep `PROGRESS.md` under 100 lines.

State when these agent files were added: `main` at commit `f9c497d`.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing.
- Python 3 helpers; MCU data dictionaries for simulated boards; Docker for UI testing.
- Hardware examples: Hydra STM32F446, optional Fly Lite RP2040, mainboard STM32F103; CAN/USB/direct wiring.
- Licence: GPL-3.0. KAMP is linked, not copied.

## What works now

- Repo layout: top-level `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`, `wiring/`, `mcu/`, `optional/`, `toolchanger/`.
- Main `README.md` has a full order-of-operations table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER` script, Spoolman macros, per-tool pressure advance.
- Virtual helpers exist: `prepare.py`, `yudx.test`, `check_conflicts.py`, `convert_config.py`, Docker UI guide.
- Verified locally: `prepare.py`, converter and conflict checker exit 0; all three example configs convert and re-check clean, as does a kit-style `[mcu EBBCan]` probe (R74, R75). `configure.py` writes one `[mcu]` block per board and reaches "No placeholders left" with the seven pins; `--printer` reads `machines/printers.json`: CoreXY and Monolith x docks on the flying gantry or on the frame of a moving-Z-bed machine, validated on load; custom builds and conversions describe themselves with `--kinematics` and `--dock-style` (R76-R82), and every run writes `BUILD_SHEET.txt` for the builder.
- `AGENTS.md` now includes multi-agent rules: pull first, one topic per commit, never force-push, and use `PROGRESS.md` as the shared handoff.
- Documentation audit (R20): Fly-Lite-in-USB statements removed everywhere; no config change.
- Macro templates corrected for Klipper's Jinja delimiters: Klipper uses `{ ... }` (confirmed in v0.13.0 and master `gcode_macro.py`), but the package used `{{ ... }}` in 249 expressions across 8 config files. All converted; a local compile check of 94 macro bodies passes.
- README component table: the toolhead connection cell lists only the CAN-via-UTOC/U2C connection and the 24 V source.
- Formatting sweep (R21): one H1 per file, no skipped heading levels, 0 skips in 17 files.
- Link audit: 0 broken relative links or heading anchors after fixing four stale paths in `Virtual Testing/` left by the R19 folder move. Latest full pass (R61): 30 Markdown files, every relative path and heading anchor, and the four dead links that sweep found are fixed - the step 4 zip URL (missing `.zip`), the archive folder name, and the Mellow and Sexbolt credits links; `real_host/` and `converted/` are generated on purpose.
- README split (R22): landing page reduced from ~1,170 to 358 lines; seven reference pages added under `docs/` (interfaces, files, macros, printing, hardware, verify, references). All links rebased and audited. `docs/start.md` picks one of four builds and gives its single command (R76).
- `Virtual Testing/KNOWN_LIMITS_ISSUES.md`: four draft issues for hardware validation, opt-in features, HelixScreen mapping and converter scope — published as issues #4-#7; this file stays the source text.
- `.github/workflows/virtual-test.yml` (new): Test 1 on Ubuntu, on push, PR and manual dispatch — clones Klipper, builds three dictionaries from direct `.config` files, runs `prepare.py` and `test_klippy.py`. Run history, in order:
  - Early failures in order: `arm-none-eabi-gcc` missing (#2, installed `gcc-arm-none-eabi`), `{{ ... }}` delimiters in macro bodies (#5, `d0beaa9`), `SET_KINEMATIC_POSITION` needing `[force_move] enable_force_move` (`2766eb1`), and an off-bed dock standoff needing `position_min: -100` (`a5b3b68`). The annotation grep also ate its limit on `/proc/device-tree` noise until `c0f503e`.
  - At `d0beaa9` the run failed with `Unknown command:"SET_KINEMATIC_POSITION"`; Klipper gates it behind `[force_move] enable_force_move: True`, added to `Virtual Testing/printer.cfg` in `2766eb1`.
  - `Move out of range: 10.000 -50.000 0.000` — `variable_dock_clearance` of 50 mm with a Y-direction dock needs negative Y — so `position_min: -100` went into X and Y in `Virtual Testing/printer.cfg` (`a5b3b68`). The next run reached MCU configuration but failed silently: the annotation grep was eating its limit on harmless `/proc/device-tree` messages, so it now filters those and reports the last 25 real errors (`c0f503e`).
## 2026-12-05 review fixes (branch fix/toolchange-wipe-standby-preheat, PR #1)

- Four changes: per-tool wipe direction (`_VARS_Tn.wipe_dir`, 18 mm / 3 passes,
  raise-Z-first), `wipe_set` guard, per-tool `standby_temp` with
  `SET_STANDBY_TEMP`, `--lead` preheat in `optional/orca_tools_order.py`.
- Verified locally: Jinja compile, Klippy smoke test (three dictionaries) and the
  post-processor on a synthetic export. Not verified: hardware.

## 2026-12-06 docs pass

- `docs/testers.md` rewritten in build order: assemble (upstream repo for STLs,
  BOM, CAD, assembly PDF, or a kit), wire the Hydra, flash and record IDs, then
  install, then test. It states what the package doesn't cover.
- Release notes and the copy-paste invite rewritten to match; "Start here" now comes before "Download" on the release page (R28).
- Prices removed from all tracked docs, and the unrelated iOS, REA and Craft
  Anything sections removed from `PROGRESS.md`.
- The test download is `v0.1.0-test` (R57), re-cut for R58, R59, R61 and R62 before
  anything was sent: the invite is an invite, the page is the instructions, and
  that tag is frozen for the window (R52). One release; none marked superseded.
- Before the invites (R63-R73), tag unmoved: a heading and link per tester step,
  five expected failures, a README banner, the zip attached then frozen (R68), a
  heater-current table, one question per dropdown, milestones split from steps, a
  sample report filed and closed again (R73), and docs fixes going to the page.
- Rendered on GitHub at the tag (R62), not just read as source: milestones,
  steps, links, credits and header all correct; step 3's CAN/USB labels fell past
  the code block's edge and now sit above each command.
- Wiring page rebuilt (`wiring/README.md`): schemes A/B/C then one section per
  board (R30); pointers, the invite and the release page stop saying power-and-CAN
  only (R31, R32); the dock row needs a measured Z, 40 mm is an example (R33).
- Dock mounting is `variable_dock_mount` (`flying_gantry` needs no height,
  `fixed_gantry`, `frame_front_top`); guides no longer assume a frame Z (R34, R35).
- Settings are quoted by their exact line (R36-R38) and the macro table,
  reference pages, file map and runbooks match real arguments and defaults
  (R39-R42).
- README, interfaces and the status page match the dock and hall commands, with
  the latch threshold stated once (R43, R44).
- Handoffs, agent rules and the status page point at the current docs (R45);
  `__pycache__/` and `*.pyc` are ignored so test runs leave the tree clean (R46).
- One invite only, in `maintainers/invite.md` - outside the tester package - and
  the tester page carries the plain eight-milestone list, the steps and the
  credits (R47, R56-R58).
- The agent line cap for this file is 100 lines, not 80 (R48), so the long
  run-on bullets above can be split instead of squeezed.
- Issue #7, the release notes and the tester page all use the same eight
  milestones, the page gained the verification step it was missing, and #7's
  "For testers" link now points at `blob/main` (R49, R50).
- Testers report through `.github/ISSUE_TEMPLATE/hardware-validation.yml` only:
  `README.md`, the page, issue #7, the release body and the one invite all send
  them there, with the build named, and none offers a comment alternative (R51,
  R54, R55). Tag stopped moving (R52); audited 6 Dec, all five routes reach `docs/testers.md`
  on `main`, as do the release References link and the #7 draft text (R53, R57).

## Known limits / bugs

- CI is green on every push since R43: dictionaries, `prepare.py`, Jinja compile, virtual MCUs and the smoke test pass, and the 16 unit tests in `Virtual Testing/tests/` pass locally on Python 3.15.2. `v0.1.0-test` is frozen for the test window (R52, R57) and no longer follows `main`. It still says nothing about heat, motion, CAN or fuses.
- A second, docs-only tag was folded back into `v0.1.0-test` before anything was
  sent: one tag, one release, one name, and the settings never differed (R60).
- This workspace has Python 3.15 but no WSL, Docker or gcc/make (GitHub access arrived later - see the next bullet). `wsl --install -d Ubuntu-24.04` failed because the Windows Subsystem for Linux feature is not installed, so local Test 1/3 runs need CI or a Linux host. Run Python as `python`: `python3` is the Microsoft Store alias stub here (exit 49, "Python was not found"), and a pipe hides it.
- `gh` 2.106.1 is installed (`C:\Program Files\GitHub CLI\`, on the machine PATH for new shells) and was already authenticated as CNCTrix from the keyring, so full logs are reachable with `gh run view <id> --log-failed`; the git credential helper is still `manager`, untouched. Only the dictionary build and the smoke test annotate their last 25 error lines as public check-run annotations, which answer the common failure with no tool at all. The browser is signed in to GitHub through Freebuff (6 Dec), so the issue form and web pages can be opened and filled without submitting; do not post comments, issues or settings changes with it. Repository writes still go through `git` and `gh`; the GitHub integration is a second API path that reads files, issues and releases, which is how issue #7 was re-read on 6 Dec. Neither is a browser session, and a sign-in redirect on a web page says nothing about either.
- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests; KAMP and filament sensors are opt-in and untested.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts but cannot choose pins, docks, offsets, interface or firmware; third-party macro packs such as Demon must be disabled, not merged. It now removes every MCU but the mainboard with the sections whose pins name it, and prints the whole report (R75).
- `CHANGELOG.md` holds R23 onward; R1-R22 are in `CHANGELOG-archive.md` (R29), and old entries keep old folder names (R19).

## Exact next step

Validate on a real machine: work through `docs/first-change.md`, then `docs/validation.md`, and report with the hardware validation form (issue #7 no longer takes reports). No tester has reported yet; its only comment is still the runbook cross-post. If a Linux/Docker host is available, also run Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Decide whether to enable GitHub Pages for `docs/`. Queued: three outside printer config sets through the converter (clash report, converted copy, clash re-check) to test it beyond the three fixtures. Change this repo only from verified logs.

# Progress — YUDX Klipper conversion

Agent rule: keep `PROGRESS.md` under 100 lines.

Hardware validation is the test group's job and `docs/testers.md` states once
what the package does not cover. Do not repeat that caveat per change or per
message; never imply a simulation run proved hardware behaviour, and never add a
sentence claiming one did.

State when these agent files were added: `main` at commit `f9c497d`.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing.
- Python 3 helpers; MCU data dictionaries for simulated boards; Docker for UI testing.
- Hardware examples: Hydra STM32F446, optional Fly Lite RP2040, mainboard STM32F103; CAN/USB/direct wiring.
- **Fit constraint:** the Fly Lite is the only toolhead board that fits the YUDX rear cavity under
  the rear cap. Any other board (Fly SB2040, EBB36, NiteHawk) means mounting it outside the housing.
- Licence: GPL-3.0. KAMP is linked, not copied.

## What works now

- Repo layout: top-level `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`, `wiring/`, `mcu/`, `optional/`, `toolchanger/`.
- Main `README.md` has a full order-of-operations table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER` script, Spoolman macros, per-tool pressure advance.
- Virtual helpers exist: `prepare.py`, `yudx.test`, `check_conflicts.py`, `convert_config.py`, Docker UI guide.
- Verified locally: `prepare.py`, converter and conflict checker exit 0; all three example configs convert and re-check clean, as does a kit-style `[mcu EBBCan]` probe (R74, R75). `configure.py` writes one `[mcu]` block per board and reaches "No placeholders left" with the seven pins; `--printer` reads `machines/printers.json`: CoreXY and Monolith x docks on the flying gantry or on the frame of a moving-Z-bed machine, validated on load; custom builds describe themselves with `--kinematics` and `--dock-style` (R76-R83), every run writes `BUILD_SHEET.txt`, and mixed wiring writes the variant the package sanctions (Hydra USB, toolhead CAN).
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

## 2026-12-06 docs pass (detail in CHANGELOG)

- `docs/testers.md` is in build order and states what the package does not cover.
  Prices removed; the iOS/REA/Craft-Anything material is gone from this file.
- `v0.1.0-test` (R57, re-cut through R73) is frozen for the test window: one tag,
  one release, one zip, invites sent before nothing was sent (R52, R63-R73).
- Wiring page rebuilt, dock mounting named as `variable_dock_mount`, settings
  quoted by their real line, macro tables and runbooks matched to real arguments
  and defaults, one invite only in `maintainers/` (R30-R50, R56-R58).

## Known limits / bugs

- CI gates the 85 unit tests in `Virtual Testing/tests/` first (R92), then both wiring extremes (direct must not name `toolhead:`, board must name it once, a two-fan copy needs its `[multi_pin]`), then dictionaries, `prepare.py`, Jinja compile, virtual MCUs and the smoke test. Latest run green (`5552ebb`, 1m26s). It says nothing about heat, motion, CAN or fuses; `v0.1.0-test` is frozen for the test window (R52, R57) and no longer follows `main`.
- A second, docs-only tag was folded back into `v0.1.0-test` before anything was
  sent: one tag, one release, one name, and the settings never differed (R60).
- This workspace has Python 3.15 but no WSL, Docker or gcc/make (GitHub access arrived later - see the next bullet). `wsl --install -d Ubuntu-24.04` failed because the Windows Subsystem for Linux feature is not installed, so local Test 1/3 runs need CI or a Linux host. Run Python as `python`: `python3` is the Microsoft Store alias stub here (exit 49, "Python was not found"), and a pipe hides it.
- `gh` 2.106.1 is installed (`C:\Program Files\GitHub CLI\`, on the machine PATH for new shells) and was already authenticated as CNCTrix from the keyring, so full logs are reachable with `gh run view <id> --log-failed`; the git credential helper is still `manager`, untouched. Only the dictionary build and the smoke test annotate their last 25 error lines as public check-run annotations, which answer the common failure with no tool at all. The browser is signed in to GitHub through Freebuff (6 Dec), so the issue form and web pages can be opened and filled without submitting; do not post comments, issues or settings changes with it. Repository writes still go through `git` and `gh`; the GitHub integration is a second API path that reads files, issues and releases, which is how issue #7 was re-read on 6 Dec. Neither is a browser session, and a sign-in redirect on a web page says nothing about either.
- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests; KAMP and filament sensors are opt-in and untested.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts but cannot choose pins, docks, offsets, interface or firmware; third-party macro packs such as Demon must be disabled, not merged. It now removes every MCU but the mainboard with the sections whose pins name it, and prints the whole report (R75).
- `CHANGELOG.md` holds R23 onward; R1-R22 are in `CHANGELOG-archive.md` (R29), and old entries keep old folder names (R19).

## R83-R87 — full revision, choices, intake (detail in CHANGELOG)

- R83: one revision across generator, converter and docs; mixed wiring was inverted
  plus 15 defects. CI runs the unit suite first.
- R84: `--build a|d`, `--toolhead-board`, `--hydra-bus`, `--list-builds` and
  `--wizard` expose every page choice; a wrong-bus ID is refused.
- R85-R86: sibling generator vetted (392 tests pass); exposed the `PRINT_START` gap, now aliased.
- R87: `inspect_config.py` reads any prebuilt, kit or custom `printer.cfg` into
  `machine.json` (AB/AWD, Z motors, dock style, stock toolhead); `--from-config`
  builds from it; the converter refuses a conversion that disables a stepper.
- R88: fewer than eight tools drops `tool_N.cfg` above `--tools` (a 4-tool copy
  shipped `[extruder4..7]` on live Hydra heaters); the sheet checks the dock row
  against X travel. 66 tests.
- R89: the include goes into the file holding `[printer]`; the inventory's
  "replaces" list is the converter's own and follows `[include]` chains; `--out`
  inside the source is refused; the fit check covers Y; `--from-config` accepts
  the sibling generator's `manifest.json`.
- R90: three real configs broke the intake: the motion guard missed `stepper_x`,
  so a 2.4 whose X endstop sits on the EBB was "ready" and lost `[stepper_x]`.
  Fixed, with `key = value` parsing, eddy probes, missing includes by name. 77 tests.
- R91: direct wiring (build A) shipped `toolhead:` pins with no toolhead MCU, and a
  typed prefix doubled; the prefix now follows the wiring, and the intake offers
  the donor's freed mainboard pins as `--pin` lines. 81 tests, CI checks both ends.
- R92: two part-cooling blowers in parallel on one output, or on two sockets
  driven from one `M106` by `[multi_pin]` (`--part-fans 2`); the sheet warns when
  the board has too few fan outputs (Fly Lite: two, gpio13/gpio14, one taken by
  the heatsink; Fly SB2040 has three but does not fit). 85 tests.

## Exact next step

Validate on a real machine: work through `docs/first-change.md`, then `docs/validation.md`, and report with the hardware validation form (issue #7 no longer takes reports). No tester has reported yet; its only comment is still the runbook cross-post. If a Linux/Docker host is available, also run Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Decide whether to enable GitHub Pages for `docs/`. Queued: three outside printer config sets through the converter (clash report, converted copy, clash re-check) to test it beyond the three fixtures. Change this repo only from verified logs.

# Progress — YUDX Klipper conversion

Agent rule: keep `PROGRESS.md` under 80 lines.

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
- Verified locally: `prepare.py`, converter and conflict checker exit 0 on the SV08 example; converted copy reports zero clashes.
- `AGENTS.md` now includes multi-agent rules: pull first, one topic per commit, never force-push, and use `PROGRESS.md` as the shared handoff.
- Documentation audit: statements implying Fly Lite USB mode were removed from `README.md`, `mcu/README.md`, `mcu/usb.cfg.example`, `mcu/mixed.cfg.example` and `wiring/README.md`; short "not with the Fly Lite" restrictions kept where needed. No config behaviour changed. Recorded in `CHANGELOG.md` as R20.
- Macro templates corrected for Klipper's Jinja delimiters: Klipper uses `{ ... }` (confirmed in v0.13.0 and master `gcode_macro.py`), but the package used `{{ ... }}` in 249 expressions across 8 config files. All converted; a local compile check of 94 macro bodies passes.
- README component table: the toolhead connection cell lists only the CAN-via-UTOC/U2C connection and the 24 V source.
- Formatting sweep: one H1 per Markdown file, no skipped heading levels, standalone label pseudo-headings converted to real headings, and peer table labels given consistent bold emphasis across `README.md`, `mcu/`, `wiring/` and all `Virtual Testing/` guides. Script check: 0 heading-level skips across 17 Markdown files. Recorded in `CHANGELOG.md` as R21.
- Link audit: 0 broken relative links or heading anchors after fixing four stale paths in `Virtual Testing/` left by the R19 folder move. Latest full pass: 25 Markdown files, 138 links (97 local), every heading anchor, file path and cited `variable_…` name resolved; `real_host/` and `converted/` are generated on purpose.
- README split: landing page reduced from ~1,170 to 358 lines; seven reference pages added under `docs/` (interfaces, files, macros, printing, hardware, verify, references). All links rebased and audited. Recorded in `CHANGELOG.md` as R22.
- `Virtual Testing/KNOWN_LIMITS_ISSUES.md`: four draft issues for hardware validation, opt-in features, HelixScreen mapping and converter scope — published as issues #4-#7; this file stays the source text.
- `.github/workflows/virtual-test.yml` (new): runs Test 1 on Ubuntu on push, PR and manual dispatch — clones Klipper, builds three dictionaries from direct `.config` files, runs `prepare.py` and `test_klippy.py`. Verified through CI runs: #1 failed at `make` (exit 2), #2 annotations showed `arm-none-eabi-gcc: No such file or directory`, fixed by adding `gcc-arm-none-eabi` to the workflow and both install commands in `Virtual Testing/README.md`. Run #4 (`8ec0855`) passed dictionary builds and `prepare.py`; the smoke test failed with exit 255. Run #5 annotations showed a Jinja2 compile failure while loading a gcode macro; the cause was `{{ ... }}` template delimiters (Klipper uses single braces), fixed in `d0beaa9`. Run at `d0beaa9` then failed with `Unknown command:"SET_KINEMATIC_POSITION"`; Klipper gates it behind `[force_move] enable_force_move: True`, added to `Virtual Testing/printer.cfg` in `2766eb1`. The next run failed with `Move out of range: 10.000 -50.000 0.000` — the `variable_dock_clearance` of 50 mm with a Y-direction dock needs negative Y — so `position_min: -100` was added to both X and Y in `Virtual Testing/printer.cfg` (`a5b3b68`). The following run reached MCU configuration but failed with no explicit error visible: the annotation grep was consuming its match limit on harmless `/proc/device-tree` messages, so it now filters those and reports the last 25 real error lines (`c0f503e`).

- End-of-session status: the earlier `c0f503e` failure (exit 255 in `test_klippy.py`) is resolved. CI status is stated once, under Known limits below.

## 2026-12-05 review fixes (branch fix/toolchange-wipe-standby-preheat, PR #1)

- Four changes applied: per-tool wipe direction (`_VARS_Tn.wipe_dir`, 18 mm /
  3 passes, raise-Z-first), `wipe_set` guard, per-tool `standby_temp` with
  `SET_STANDBY_TEMP`, and `--lead` preheat insertion in
  `optional/orca_tools_order.py`.
- Verified locally: Jinja compile of every macro body, Klippy smoke test
  (`Virtual Testing`, three bundled dictionaries) and the post-processor on
  a synthetic export. Not verified: hardware — no heat, motion, CAN, fuse or
  wiper-clearance check.

## 2026-12-06 docs pass

- `docs/testers.md` rewritten in build order: assemble the machine (upstream
  `dumplinglab/YUDX-tool-changer` for STLs, BOM, CAD and the assembly PDF, or a
  ready-to-assemble AliExpress kit), wire the Hydra, flash the boards and
  record their IDs, then install the settings, then test. It also states what
  the package does not cover.
- Release notes and the copy-paste invite rewritten to match; "Start here" now
  comes before "Download" on the release page.
- Prices removed from all tracked docs, and the unrelated iOS, REA and Craft
  Anything sections removed from `PROGRESS.md`.
- The `v0.1.0-test` prerelease (id `470736257`) serves its zip from the tag of
  the same name; the tag is moved on every change a tester reads, so the
  download always matches the docs it links to.
- Recorded in `CHANGELOG.md` as R28; the tester-page invite now carries the release and issue links inline.
- Wiring page rebuilt (`wiring/README.md`): title covers USB and direct wiring,
  order is schemes A/B/C then one section per board. Recorded as R30.
- Pointer pages, the tester invite and the release page no longer describe the wiring as power-and-CAN only (R31, R32); the dock row now needs a measured Z, the tester jogs dock 1 into place instead of typing a guess, and 40 mm is labelled an example (R33).
- Dock mounting is `variable_dock_mount`: `flying_gantry`, `fixed_gantry` or `frame_front_top`; a gantry-mounted row needs no dock height (R34), the remaining guides no longer assume a frame-mounted Z (R35), the docs name the exact `variable_dock_mount` line (R36), and the same for the other settings they name (R37), and a full name scan found the last seven bare names (R38); the macro table's arguments and defaults match their macros (R39); the verify, printing and tester pages were checked the same way (R40); the file map and runbooks were checked too (R41); the macro reference now lists every macro, public and internal (R42); the README and interfaces page match the dock and hall commands (R43); the status page now matches CI and the latch threshold is stated once (R44); the tester handoffs were audited against the pages, and `AGENTS.md` gained doc-consistency and handoff rules (R45).

## Known limits / bugs

- CI is green on every push since R43: dictionaries, `prepare.py`, Jinja compile, virtual MCUs and the smoke test pass, and the 16 unit tests in `Virtual Testing/tests/` pass locally on Python 3.15.2. `v0.1.0-test` points at `c203991`; later commits touch only housekeeping files (`.gitignore`, `PROGRESS.md`, `CHANGELOG.md`), so the tag and `main` differ in nothing a tester reads. It still says nothing about heat, motion, CAN or fuses.
- This workspace has Python 3.15 but no WSL, Docker, gcc/make or GitHub token. `wsl --install -d Ubuntu-24.04` failed because the Windows Subsystem for Linux feature is not installed, so local Test 1/3 runs need CI or a Linux host. Run Python as `python`: `python3` is the Microsoft Store alias stub here (exit 49, "Python was not found"), and a pipe hides it. Test runs no longer dirty the tree: `__pycache__/` and `*.pyc` are ignored.
- `gh` 2.106.1 is installed (`C:\Program Files\GitHub CLI\`, on the machine PATH for new shells) and was already authenticated as CNCTrix from the keyring, so full logs are reachable with `gh run view <id> --log-failed`; the git credential helper is still `manager`, untouched. Only the dictionary build and the smoke test annotate their last 25 error lines as public check-run annotations, which answer the common failure with no tool at all.
- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests.
- KAMP adaptive mesh and inline filament motion sensors are opt-in and untested on hardware.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts; it cannot choose pins, docks, offsets, interface or firmware.
- Third-party macro packs such as Demon must be disabled, not merged.
- Historical CHANGELOG entries still mention old folder names; R19 documents the rename.
- `CHANGELOG.md` split on 2026-12-06: full entries R1-R22 moved to `CHANGELOG-archive.md`; the table and R23 onward stay in `CHANGELOG.md`. Recorded as R29.

## Exact next step

Validate on a real machine: work through `docs/first-change.md`, then `docs/validation.md`, and report with the issue forms - no tester has posted in #7 yet, so its only comment is the runbook cross-post. If a Linux/Docker host is available, also run Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Decide whether to enable GitHub Pages for `docs/`. Change this repo only from verified logs.

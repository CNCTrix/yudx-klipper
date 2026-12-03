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
- All five owned repositories now have `AGENTS.md` and `PROGRESS.md`; `corexy-klipper-config-gen` was verified and its `PROGRESS.md` now under 80 lines.
- Documentation audit: statements implying Fly Lite USB mode were removed from `README.md`, `mcu/README.md`, `mcu/usb.cfg.example`, `mcu/mixed.cfg.example` and `wiring/README.md`; short "not with the Fly Lite" restrictions kept where needed. No config behaviour changed. Recorded in `CHANGELOG.md` as R20.
- README component table: the toolhead connection cell lists only the CAN-via-UTOC/U2C connection and the 24 V source.
- Formatting sweep: one H1 per Markdown file, no skipped heading levels, standalone label pseudo-headings converted to real headings, and peer table labels given consistent bold emphasis across `README.md`, `mcu/`, `wiring/` and all `Virtual Testing/` guides. Script check: 0 heading-level skips across 17 Markdown files. Recorded in `CHANGELOG.md` as R21.
- Link audit: 70 relative links across 17 Markdown files checked; 0 broken after fixing four stale paths in `Virtual Testing/` left by the R19 folder move. 0 broken heading anchors.

## Known limits / bugs

- This workspace has Python 3.15 but no WSL, Docker, gcc/make, `gh` CLI or GitHub token, so the virtual tests and issue creation cannot run locally — a Linux host, WSL install, or CI workflow is needed.
- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests.
- KAMP adaptive mesh and inline filament motion sensors are opt-in and untested on hardware.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts; it cannot choose pins, docks, offsets, interface or firmware.
- Third-party macro packs such as Demon must be disabled, not merged.
- Historical CHANGELOG entries still mention old folder names; R19 documents the rename.

## Exact next step

Run Test 1 end-to-end from `Virtual Testing/README.md` in a Linux/WSL2 shell, then Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Report failures through GitHub Issues using `Virtual Testing/GETTING_HELP.md`; change this repo only from verified logs.

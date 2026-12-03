# Progress — YUDX Klipper conversion

Published state before this file: commit `f9c497d`, clean tree, local tree matched GitHub 58/58.

Agent rule: keep `PROGRESS.md` under 80 lines.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing.
- Python 3 helpers; MCU data dictionaries for simulated boards; Docker for UI testing.
- Hardware examples: Hydra STM32F446, optional Fly Lite RP2040, mainboard STM32F103; CAN/USB/direct wiring.
- Licence: GPL-3.0. KAMP is linked, not copied.

Agent rule: keep `PROGRESS.md` under 80 lines.

## What works now

- Repo layout: top-level `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`, `wiring/`, `mcu/`, `optional/`, `toolchanger/`.
- Main `README.md` has a full order-of-operations table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER` script, Spoolman macros, per-tool pressure advance.
- Virtual helpers exist: `prepare.py`, `yudx.test`, `check_conflicts.py`, `convert_config.py`, Docker UI guide.
- Verified locally: `prepare.py`, converter and conflict checker exit 0 on the SV08 example; converted copy reports zero clashes.
- `AGENTS.md` now includes multi-agent rules: pull first, one topic per commit, never force-push, and use `PROGRESS.md` as the shared handoff.
- All five owned repositories now have `AGENTS.md` and `PROGRESS.md`; `corexy-klipper-config-gen` was verified and its `PROGRESS.md` trimmed under 60 lines.

Agent rule: keep `PROGRESS.md` under 80 lines.

## Known limits / bugs

- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests.
- KAMP adaptive mesh and inline filament motion sensors are opt-in and untested on hardware.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts; it cannot choose pins, docks, offsets, interface or firmware.
- Third-party macro packs such as Demon must be disabled, not merged.
- Historical CHANGELOG entries still mention old folder names; R19 documents the rename.

Agent rule: keep `PROGRESS.md` under 80 lines.

## Exact next step

Run Test 1 end-to-end from `Virtual Testing/README.md` in a Linux/WSL2 shell, then Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Report failures through GitHub Issues using `Virtual Testing/GETTING_HELP.md`; change this repo only from verified logs.

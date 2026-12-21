# Progress — YUDX Klipper conversion

Agent rule: this file holds the current state only. History is in
[PROGRESS-archive.md](PROGRESS-archive.md), and every revision is in `CHANGELOG.md`.
Hardware validation is the builder's job; `docs/getting-started.md` states once what
the package does not cover. Never imply a simulation proved a physical result.

Location: `G:\Projects\yudx-klipper` only (since 2026-12-07); the OneDrive copy is retired.
Every CNCTrix repository carries the same `G:\Projects` + GitHub rule in `AGENTS.md`.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing;
  Python 3 helpers, MCU dictionaries for simulated boards, Docker for UI testing.
  GPL-3.0; KAMP is linked.
- Boards: Pulsar3D Hydra (STM32F446, USB) or four Mellow Fly Micro 4 (RP2040, USB) for the
  eight heaters; Mellow Fly Tool-Lite CAN (RP2040) or direct wiring on the carriage; your
  mainboard.
- Every heater board is a USB device. The Fly Tool-Lite is the only CAN device: one
  USB-to-CAN adapter (U2C or UTOC-1), or the mainboard's own CAN port, serves that one
  link, and no board runs bridge firmware. The Tool-Lite flashes over CAN; every heater
  board flashes over USB.

## What works now

- `README.md` opens with the two choices (heater board, carriage board), the six
  combinations, what each choice changes, all 39 installer flags and the order of
  operations (ten steps).
- `docs/getting-started.md` ("Start here") is the entry page: a 10-step table linking one
  page per step (`docs/getting-started-step-01`..`step-10`), the path choice for new builds
  and existing Klipper printers, the backup block and the host/firmware table. There is no
  report step. `docs/start.md` points at the front-page combination table; tests keep the
  steps identical on both pages.
- No zip files, release archives, tester invitations, hardware report form or GitHub Issues
  workflow remain in the repository. `maintainers/` is gone. README and docs point to
  `docs/troubleshooting.md` for help.
- `configure.py` writes one `[mcu]` per board and reaches "No placeholders left";
  `--printer` is a label on the build sheet only. Shape comes from
  `--kinematics`/`--xy-drive`/`--size`/`--dock-style`/`--dock-mount`, from `--from-config`,
  or from `--wizard`. Every run writes `BUILD_SHEET.txt` and `printer_snippet.txt`. All 39
  flags match the README table.
- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`,
  `board-sets/` (`pulsar3d-hydra/`, `mellow-micro4-x4/`), `wiring/`, `mcu/`, `optional/`,
  `toolchanger/`, `docs/`, `machines/boards.json`; `README.md` has the order table and
  `docs/files.md` the file tree.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros,
  per-tool pressure advance, per-tool dock LED colour (`SET_TOOL_LED ... SAVE=1`, `W=` where
  the copy is RGBW).
- One Hydra and four Micro 4 boards use the same eight heater, thermistor and dock-fan
  connections. Generated Micro 4 copies use `max_ramping 8` / `400 W` soft / `420 W` hard;
  the shipped Hydra copy keeps `2 / 100 / 115` (R203).
- `--folder NAME` works across `configure.py`, `convert_config.py`, `inspect_config.py` and
  `check_conflicts.py`. `--from-config` reads `machine.json`, fills donor pins and the
  values the config already set, and refuses out-of-scope machines.
- Macros use Klipper's `{ ... }` delimiters. Calibration uses the Omron probe and the YUDX
  sexball (`docs/offset-calibration.md`): negative `z_offset`, T0 paper method,
  `position_min: -5`, no hotend while probing. `START_PRINT` refuses while a tool is
  mounted.
- `.github/workflows/virtual-test.yml` is the CI gate; `klipper-drift.yml` runs the same
  gate against Klipper master weekly and opens no issues.

## Cleanup (2026-12-21, R239)

User direction: no zip files, tester material or GitHub Issues reporting anywhere in the
repository or local checkout.

- Deleted 18 one-off root scripts (`add_r238.py`, `build_zip_014.py`, `fix_*.py`,
  `remove_dup.py`) and `Printer Config Converter/preflight_check.py`.
- Deleted `maintainers/` (`invite.md`, `next-build-notes.md`, `verify_release_zip.py`),
  `Virtual Testing/tests/test_release.py`, `Virtual Testing/GETTING_HELP.md`,
  `Virtual Testing/KNOWN_LIMITS_ISSUES.md`, `docs/getting-started-step-11.md` and
  `.github/ISSUE_TEMPLATE/hardware-validation.yml`.
- Removed the issue-creation and issue-closing jobs from `klipper-drift.yml`; removed
  issue links from README/docs and the report section from `docs/validation.md`.
- Start here and README now have ten steps. Fixed dock/verify/change/heating step numbers
  in docs, `configure.py` build sheet and `docs/troubleshooting.md`/`offset-calibration.md`.
- Fixed `Virtual Testing/tests/test_docs.py`: range is 1-10, the vacuous `## The twelve
  steps` split is gone, and a guard checks removed files stay gone and no issue links
  return. `test_workflows.py` checks the drift workflow opens no issues.
- Deleted local temp zip archives, tar files and release build/verify folders from
  `/tmp/opencode`; no `.zip` file found in `G:\Projects\yudx-klipper`.
- Docs and tooling only; no config, macro, pin, board, heater or motion setting changed.

## Verification state

- Local suite: 250 tests pass (the 5 release verifier tests were removed with
  `test_release.py`). Command:
  `python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"`.
- CI run `50744914014` on `0b68351` (R239 cleanup) passed every step, including the
  unit suite. Earlier green runs: `50734456588` on `737e258`, `50742762675` on `67fca1a`.
- GitHub Issues is disabled on `CNCTrix/yudx-klipper` (2026-12-21); the Issues tab and
  issue creation are off. Existing issues remain in the API and cannot be deleted without
  user approval.
- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking
  or timing tests. KAMP is opt-in and untested.
- Tags and GitHub Releases remain on the remote: `v0.1.0-test` through `v0.1.14-test`,
  each release carrying a zip asset. Existing GitHub issues #4, #5, #6, #7, #10 and #11
  also remain. Deleting or changing those remote items is not done without user approval.
- Historical entries in `CHANGELOG.md`, `CHANGELOG-archive.md` and `PROGRESS-archive.md`
  still mention old releases, testers and zip workflows. Current docs and tooling do not.

## Known limits / bugs

- Nothing has run on a physical printer: no live heat, motion, CAN, USB hub, fuse, docking
  or timing tests. CI covers the unit suite, both wiring extremes, dictionaries,
  `prepare.py`, the shape matrix, the named-folder install, the chain on a stock config,
  the Micro 4 set and the smoke test - nothing about heat, motion, CAN or fuses. KAMP is
  opt-in and untested.
- The converter drops the stock extruder driver with its orphaned dependents, refuses a
  conversion that would remove a motion section, and disables third-party macro packs such
  as Demon rather than merging them (R75).
- `CHANGELOG.md` holds R140 onward (R1-R139 in `CHANGELOG-archive.md`); old entries keep
  old names.
- This PC has Python 3.15 and WSL2 Ubuntu 24.04 (`~/klipper`, `~/klippy-env`), so Test 1
  runs here; no Docker, so Test 2 needs a host. Use `python` (`python3` is the Store stub).
  `gh` works.

## Chain check (2026-12-14)

`Virtual Testing/prepare_chain_test.py` runs one real stock config (`examples/sv08`) through
inspect (`ready`) -> convert -> `configure.py --from-config` -> install; both test files
pass. CI runs it on every push.

## Example snapshots

`Virtual Testing/examples/` holds 18 tracked folders: `sv08/`, `voron2_octopus/`,
`spider_ab_350/manifest.json`, 14 Voron/Trident configs and three macro-pack folders.
`SOURCES.md` documents only 3 of them; most of the others have no test reader.

## Sibling repositories (review 2026-12-15)

- **corexy-klipper-config-gen** (public, GPL-3.0): single-toolhead donor generator. Its
  bundle `manifest.json` is accepted by `configure.py --from-config`. Keep it as the donor
  generator.
- **klipper-machine-catalog** (public, GPL-3.0): not ready to consume (records unverified).
- **yudx-config-gen** (separate public repo, archived read-only at R222): its own generator
  with its own code/docs; yudx-klipper has no active code or doc link to it.
- **CNCTrix-profile** README describes one Hydra or four Micro 4 USB heater boards and a Fly
  Tool-Lite CAN board or direct wiring.

## Exact next step

1. Ask the user whether to delete the GitHub Releases and tags (`v0.1.0-test`–`v0.1.14-test`)
   that carry zip assets, and the existing GitHub issues #4, #5, #6, #7, #10 and #11.
   These remote actions are irreversible, so they were not performed.
3. If required, scrub old release/test/tester wording from `CHANGELOG*.md` and
   `PROGRESS-archive.md` history records.
4. No live printer validation exists; Test 2 still needs a Docker host.

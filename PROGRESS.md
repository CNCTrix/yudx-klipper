# Progress — YUDX Klipper conversion

Agent rule: keep `PROGRESS.md` under 120 lines.

Hardware validation is the test group's job and `docs/testers.md` states once
what the package does not cover. Do not repeat that caveat per change or per
message; never imply a simulation run proved hardware behaviour, and never add a
sentence claiming one did.

State when these agent files were added: `main` at commit `f9c497d`. Working location since 2026-12-07: `G:\Projects\yudx-klipper` only; the OneDrive
copy `%USERPROFILE%\OneDrive\Documents\Default Project` is retired (236 commits behind, nothing unpushed). Other repos: `G:\Projects\CNC-Pendant` (`CNCTrix/CNC-Pendant`,
public, 2 uncommitted files) and `voron-config-gen` (shares corexy's remote); all five CNCTrix repos now carry the same `G:\Projects` + GitHub rule in `AGENTS.md`.

## 2026-12-07 privacy pass

- History rewritten with `git-filter-repo`: no commit carries the personal
  profile path or the gmail/yahoo addresses, and commits use the GitHub noreply
  identity. `.env` and key material are ignored.
- `AGENTS.md` 7 states these rules for every session.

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
- Verified locally: `prepare.py`, converter and conflict checker exit 0; all three example configs convert and re-check clean, as does a kit-style `[mcu EBBCan]` probe (R74, R75). `configure.py` writes one `[mcu]` block per board and reaches "No placeholders left" with the seven pins; `--printer` reads `machines/printers.json`: CoreXY and Monolith x docks on the flying gantry or on the frame of a moving-Z-bed machine, validated on load; custom builds describe themselves with `--kinematics` and `--dock-style` (R76-R83), every run writes `BUILD_SHEET.txt`, and mixed wiring writes the variant the package sanctions (Hydra USB, toolhead CAN).
- Macro templates corrected for Klipper's Jinja delimiters: Klipper uses `{ ... }` (confirmed in v0.13.0 and master `gcode_macro.py`), but the package used `{{ ... }}` in 249 expressions across 8 config files. All converted; a local compile check of 94 macro bodies passes.
- Link audit: 0 broken relative links or heading anchors after fixing four stale paths in `Virtual Testing/` left by the R19 folder move. Latest full pass (R61): 30 Markdown files, every relative path and heading anchor, and the four dead links that sweep found are fixed - the step 4 zip URL (missing `.zip`), the archive folder name, and the Mellow and Sexbolt credits links; `real_host/` and `converted/` are generated on purpose.
- `Virtual Testing/KNOWN_LIMITS_ISSUES.md`: four draft issues for hardware validation, opt-in features, HelixScreen mapping and converter scope — published as issues #4-#7; this file stays the source text.
- `.github/workflows/virtual-test.yml` (new): Test 1 on Ubuntu, on push, PR and manual dispatch — clones Klipper, builds three dictionaries from direct `.config` files, runs `prepare.py` and `test_klippy.py`. Run history, in order:
- `.github/workflows/virtual-test.yml` pins `actions/checkout` by commit SHA (`v4.4.0`), not the movable `v4` tag, so a tag move cannot change what the gate runs. The run for `07a18ba` is green.
- `Virtual Testing/tests/test_workflows.py` enforces that rule for workflows and
  any `action.yml`/`action.yaml` in the tree (dependency and cache directories
  skipped): a `uses:` line naming a remote action by tag or branch fails the unit
  suite (130 tests; verified failing on a reverted `@v4` and on stray `tools/`
  probes). Local `./` references are exempt - they have no tag to move.
- The gate builds Klipper at `e6c3e65` (2026-11-27): the `README.md` harness
  commit, 7 commits past v0.14.0 and 1 behind master when chosen, fetched by SHA
  instead of cloned from master. `klipper-drift.yml` runs the same gate weekly
  against master (green on `61b19ef`), and tests fail if the pin, the README name
  or the drift watch go away (130 tests). Bump the pin deliberately, with its own
  green run.
  - Early failures in order: `arm-none-eabi-gcc` missing (#2, installed `gcc-arm-none-eabi`), `{{ ... }}` delimiters in macro bodies (#5, `d0beaa9`), `SET_KINEMATIC_POSITION` needing `[force_move] enable_force_move` (`2766eb1`), and an off-bed dock standoff needing `position_min: -100` (`a5b3b68`). The annotation grep also ate its limit on `/proc/device-tree` noise until `c0f503e`.
## 2026-12-05 review fixes (branch fix/toolchange-wipe-standby-preheat, PR #1)

- Per-tool wipe direction (`_VARS_Tn.wipe_dir`, 18 mm / 3 passes, raise Z first),
  `wipe_set` guard, per-tool `standby_temp` with `SET_STANDBY_TEMP`, and `--lead`
  preheat in `optional/orca_tools_order.py`. Verified locally by Jinja compile,
  Klippy smoke test (three dictionaries) and the post-processor; not hardware.

## 2026-12-06 docs pass (detail in CHANGELOG)

- `docs/testers.md` in build order with the limits stated; prices and the
  iOS/REA/Craft-Anything material removed. Wiring page rebuilt with
  `variable_dock_mount`, settings quoted by real line, macro tables matched to
  real arguments, one invite only in `maintainers/` (R30-R50, R56-R58).
- `v0.1.0-test` (R57, re-cut through R73) is frozen for the test window: one tag,
  one release, one zip, invites sent before nothing was sent (R52, R63-R73).

## Known limits / bugs

- CI gates the 130 unit tests in `Virtual Testing/tests/` first (R101, R107, R109), then both wiring
  extremes (direct must not name `toolhead:`, board must name it once), then dictionaries, `prepare.py`, Jinja compile, virtual MCUs and the smoke test. All pass locally on Python 3.15.2; they still say nothing about heat, motion, CAN or fuses. `v0.1.0-test` is frozen for the test window (R52, R57) and no longer follows `main`.
- This workspace has Python 3.15 but no WSL, Docker or gcc/make (GitHub access arrived later - see the next bullet). `wsl --install -d Ubuntu-24.04` failed because the Windows Subsystem for Linux feature is not installed, so local Test 1/3 runs need CI or a Linux host. Run Python as `python`: `python3` is the Microsoft Store alias stub here (exit 49, "Python was not found"), and a pipe hides it.
- `gh` 2.106.1 is installed (`C:\Program Files\GitHub CLI\`, on the machine PATH for new shells) and was already authenticated as CNCTrix from the keyring, so full logs are reachable with `gh run view <id> --log-failed`; the git credential helper is still `manager`, untouched. Only the dictionary build and the smoke test annotate their last 25 error lines as public check-run annotations, which answer the common failure with no tool at all. The browser is signed in to GitHub through Freebuff (6 Dec), so the issue form and web pages can be opened and filled without submitting; do not post comments, issues or settings changes with it. Repository writes still go through `git` and `gh`; the GitHub integration is a second API path that reads files, issues and releases, which is how issue #7 was re-read on 6 Dec. Neither is a browser session, and a sign-in redirect on a web page says nothing about either.
- No live printer validation yet: no real heat, motion, CAN, fuse, docking or timing tests; KAMP and filament sensors are opt-in and untested.
- HelixScreen may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Converter comments out conflicts but cannot choose pins, docks, offsets, interface or firmware; third-party macro packs such as Demon must be disabled, not merged. It now removes every MCU but the mainboard with the sections whose pins name it, and prints the whole report (R75).
- `CHANGELOG.md` holds R23 onward; R1-R22 are in `CHANGELOG-archive.md` (R29), and old entries keep old folder names (R19).

## R83-R87 — full revision, choices, intake (detail in CHANGELOG)

- R83: one revision across generator, converter and docs; mixed wiring was inverted
  plus 15 defects. CI runs the unit suite first.
- R84: `--build a|d`, `--toolhead-board`, `--hydra-bus`, `--list-builds`,
  `--wizard` expose every page choice; a wrong-bus ID is refused.
- R85-R86: sibling generator vetted (392 tests pass); `PRINT_START` gap now aliased.
- R87: `inspect_config.py` reads any prebuilt, kit or custom `printer.cfg` into
  `machine.json` (AB/AWD, Z motors, dock style, stock toolhead); `--from-config`
  builds from it; the converter refuses a conversion that disables a stepper.
- R88: fewer than eight tools drops `tool_N.cfg` above `--tools` (a 4-tool copy
  shipped `[extruder4..7]` on live Hydra heaters); the sheet checks the dock row. 66 tests.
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
  the board has too few fan outputs (Fly Lite: two, one taken by the heatsink).
  85 tests, CI builds a two-fan copy. R99: a bundle manifest decides its own
  build (wiring, bus, dock mount) unless a flag says otherwise, and a pin marker
  the file already writes stays single. R100: the donor's own wiring picks the
  build, and every blank or guessed fact says what, why and how to find it. R101:
  `machines/boards.json` + `--mainboard` fill every changer pin (Octopus, Fly
  Lite, Spider), a donor's freed pins apply themselves, and a Voron reaches no
  placeholders with only the UUIDs typed. R102: any board name is accepted;
  AB/AWD are one copy. R103: the start page asks four questions off your own
  hardware. R104: the converter drops the stock extruder driver and orphaned
  dependents, and refuses one that names a removed board. R105: manual; R107: values;
  R109: scope; R110: 8 shapes; R111: any name; R112: one menu; R113: flush; R114: board question. R114 grid (5 prebuilt printers x 4 boards): blanks are printer-independent - Octopus 1 (Hydra UUID), Fly Lite 2 (both UUIDs), Spider v2.2 5 (only its two fans are verified), SV08 7 (empty table = no board), all exit 2 by design. R115: a USB board's ID blank is named for its bus. 126 tests. Research 2026-12-07, no code: Sovol's own SV08 Max printer.cfg puts [mcu] and the stock toolhead on CAN, gives X/Y max 502/505 and quad_gantry_level, and puts the X endstop on the toolhead board, so it must move (PD6 is the spare 3-pin endstop header on the mainboard); Hydra rev 1.2's eight heaters share one 5 A fuse (~120 W), which idle staging across eight hotends exceeds; --from-config on that published config reaches exit 0 with the Fly Lite table alone, but the sheet still says 'kept as it is: every stepper, carriage and endstop'. Hydra rev 1.2 silkscreen (photos, 7 Dec) confirms every channel the package uses: FAN0..FAN7 = PC9/PC8/PC7/PC6/PA15/PB3/PB15/PB14 with TACH0..7 on PD0..PD7, FAN8 = PB10 as the board fan (TACH8 PB8), LEDs PE0..PE7, thermistors PA0..PA7, heaters PE9/PE11/PE13/PE14/PD12..PD15; it also shows a shared HEATER ENABLE on PB12 that neither the package nor Pulsar3D's own example configures. That pin is runbook step 2.6 on issue #7 now, and the check is software only: PB12 has no pad or header (the rear silk caption is all there is), so a tester heats one tool with the shipped config, then toggles a local `[output_pin heater_enable]` on Hydra:PB12 both ways and records which level heats. If heaters need it driven, every Hydra build here is incomplete as shipped - that is a config change for the next test tag, not made yet (v0.1.0-test frozen). docs/validation.md carries the same step 2.6 in full.

## Exact next step

Validate on a real machine: work through `docs/first-change.md`, then `docs/validation.md`, and report with the hardware validation form (issue #7 no longer takes reports). No tester has reported yet; its only comment is still the runbook cross-post. If a Linux/Docker host is available, also run Test 2 (`DOCKER_UI.md`) and Test 3 (`REAL_PRINTER.md`). Decide whether to enable GitHub Pages for `docs/`. Done 2026-12-07 (R95-R99): Formbot 2.4 R2, Formbot Trident R2 (CAN/EBB), a stock SV08, the three tracked fixtures and a Spider v2.2 manifest transcribed from photos - all reached a build sheet; `--travel-x/--travel-y` covers the commented-out Voron sizes. Change this repo only from verified logs.

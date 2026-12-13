# Progress — YUDX Klipper conversion

Agent rule: keep this file under 300 lines. Hardware validation is the test group's job and
`docs/testers.md` states once what the package does not cover; never imply a simulation proved it.

Location since 2026-12-07: `G:\Projects\yudx-klipper` only; the OneDrive copy is retired (236 commits
behind, nothing unpushed). `voron-config-gen` shares corexy's remote, `CNC-Pendant` is public, and all
five CNCTrix repos carry the same `G:\Projects` + GitHub rule (`AGENTS.md`); agent files at `f9c497d`.

## Privacy pass (2026-12-07)

- History rewritten with `git-filter-repo`: no commit carries the personal profile path or the
  gmail/yahoo addresses, and commits use the noreply identity. `.env` and key material are ignored.

## Tech stack

- Klipper host with Moonraker and Mainsail/Fluidd; OrcaSlicer 2.5.3 with post-processing; Python 3
  helpers, MCU dictionaries for simulated boards, Docker for UI testing. GPL-3.0; KAMP is linked.
- Hardware: Hydra STM32F446, optional Fly Lite RP2040, mainboard STM32F103; CAN, USB or direct.

## What works now

- Layout: `Printer Config Converter/`, `Virtual Testing/`, `conversion/`, `integrations/`, `wiring/`,
  `mcu/`, `optional/`, `toolchanger/`; `README.md` has the order-of-operations table.
- Eight-tool configs, 170 C idle staging, JIT preheat, Orca `TOOLS_ORDER`, Spoolman macros, per-tool
  pressure advance; `prepare.py`, `yudx.test`, `check_conflicts.py`, `convert_config.py`, Docker UI.
- `configure.py` writes one `[mcu]` per board and reaches "No placeholders left" with the seven pins;
  `--printer` reads `machines/printers.json` (CoreXY and Monolith x docks on the flying gantry or a
  moving-Z frame, validated on load); `--kinematics`/`--dock-style` cover custom builds (R76-R83);
  every run writes `BUILD_SHEET.txt`; mixed wiring writes Hydra USB + toolhead CAN. Verified locally:
  `prepare.py`, converter and conflict checker exit 0, all three example configs convert and re-check
  clean, as does a kit-style `[mcu EBBCan]` probe (R74, R75).
- Macros must use Klipper's `{ ... }` delimiters, not `{{ ... }}` (249 converted, 94 compile); the
  link audit (R61) is clean across 30 files; `KNOWN_LIMITS_ISSUES.md` is the source for issues #4-#7.

## CI

- `.github/workflows/virtual-test.yml` runs Test 1 on Ubuntu for push, PR and manual dispatch: three
  MCU dictionaries from direct `.config` files, `prepare.py`, then `test_klippy.py`.
- Every action is pinned by SHA with a version comment, and `Virtual Testing/tests/test_workflows.py`
  fails the suite if a remote `uses:` line names a tag - in any workflow or `action.yml` in the tree,
  local `./` refs exempt. 130 tests.
- The gate builds Klipper at `e6c3e65` (2026-11-27): the `README.md` harness commit, 7 past v0.14.0 and
  1 behind master when chosen, fetched by SHA rather than cloned. `klipper-drift.yml` runs the same
  gate against master every Monday, opens or comments on one tracking issue when it fails and closes
  it on the next green run; the suite fails if the pin, the README name or that alert go away. Both paths were exercised end to end on 2026-12-08 with throwaway probe issues (a forced failure opened one, the next green run commented on it and closed it).

## Known limits / bugs

- CI covers the unit suite, both wiring extremes (direct names no `toolhead:`, board names it once),
  dictionaries, `prepare.py`, Jinja compile, virtual MCUs and the smoke test - nothing about heat,
  motion, CAN or fuses. KAMP and filament sensors are opt-in and untested.
- This workspace has Python 3.15 but no WSL, Docker or gcc/make, so local Test 1/3 runs need CI or a
  Linux host (`wsl --install` failed, feature absent). Run Python as `python`; `python3` is the Store
  stub (exit 49). `gh` 2.106.1 is authenticated, so `gh run view <id> --log-failed` works.
- No live printer validation: no real heat, motion, CAN, fuse, docking or timing tests, and HelixScreen
  may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- The converter comments out conflicts but cannot choose pins, docks, offsets, interface or firmware;
  disable third-party macro packs such as Demon, not merge them. It drops the stock extruder driver
  with its orphaned dependents, refuses one naming a removed board, removes every other MCU with the
  sections whose pins name it, and prints the whole report (R75).
- `CHANGELOG.md` holds R23 onward (R1-R22 in `CHANGELOG-archive.md`, R29); old entries keep old names.

## v0.1.0-test freeze

- `v0.1.0-test` (R57, re-cut through R73) is frozen: one tag, one release, one zip, and it no longer
  follows `main`. Do not move the tag or rebuild the zip; documentation fixes go to `main`.

## Revision history (detail in CHANGELOG)

- 2026-12-05 review (PR #1): per-tool wipe direction (`wipe_dir`, 18 mm / 3 passes, raise Z first), a
  `wipe_set` guard, per-tool `standby_temp` and `--lead` preheat in `optional/orca_tools_order.py`.
- 2026-12-06 docs pass: `docs/testers.md` in build order with the limits; prices and the
  iOS/REA/Craft-Anything material removed; wiring page rebuilt; one invite only (R30-R58).
- R83-R92: `--build a|d`, `--toolhead-board`, `--hydra-bus`, `--list-builds`, `--wizard`;
  `inspect_config.py` reads any prebuilt, kit or custom `printer.cfg` into `machine.json` and
  `--from-config` builds from it; fewer than eight tools drops `tool_N.cfg`; the include goes into the
  file holding `[printer]`; `--out` inside the source is refused; the motion guard catches `stepper_x`
  on an EBB endstop; `--part-fans 2` drives two blowers from `[multi_pin]`.
- R95-R115: Formbot 2.4 R2, Trident R2 (CAN/EBB), a stock SV08, three tracked fixtures and a Spider
  v2.2 manifest reached a build sheet; `--travel-x/--travel-y` covers commented-out Voron sizes;
  `machines/boards.json` + `--mainboard` fill every changer pin; 8 shapes, any board name. The R114
  grid (5 printers x 4 boards) exits 2 by design where blanks remain: Octopus 1, Fly Lite 2, Spider
  5, SV08 7.
- Research 2026-12-07: Sovol's SV08 Max puts `[mcu]` and the stock toolhead on CAN, X/Y max 502/505, X
  endstop on the toolhead board so it must move (PD6 is the spare 3-pin header); Hydra rev 1.2's eight
  heaters share one 5 A fuse (~120 W), which idle staging exceeds.
- Hydra rev 1.2 silkscreen (7 Dec) maps every channel used here (table in `docs/validation.md`) and
  shows a shared HEATER ENABLE on PB12 that neither this package nor Pulsar3D's example drives: runbook
  step 2.6 on issue #7, software-checked only (PB12 has no pad). Heat one tool, toggle a local
  `[output_pin heater_enable]` on Hydra:PB12 both ways, record which level heats. If heaters need it
  driven, every Hydra build is incomplete as shipped - a change for the next test tag.

## 2026-12-13 alternative board set: 4 x Fly Micro 4

- Added `board-sets/mellow-micro4-x4/` as an OPTION beside the Hydra build: four
  Mellow Fly Micro 4 V1.0 rear boards, two hotends each, plus the Fly Tool-Lite
  CAN on the toolhead. No shipped file changed except this entry.
- The folder holds `README.md`, `00_boards.cfg.example` and
  `00_leds.cfg.example`. It replaces `[mcu Hydra]`, deletes
  `[controller_fan hydra_fan]`, turns the eight `[neopixel]` blocks into four
  chained pairs, and moves 24 pins in `tool_0.cfg`..`tool_7.cfg`. Section names
  stay `extruderN` / `dock_fan_tN`, so every macro and the startup check work
  unchanged.
- Pins checked against Mellow's own tables (Micro 4: heater 20/21, thermistor
  28/29, fan 16/17, RGB 11, endstop 12/13; Tool-Lite: 24/23/29/25, fan 13/14,
  probe 22).
- Known gap: `SET_TOOL_LED` looks for `dock_led_tN`, so it lights nothing on this
  layout; the README gives the `SET_LED ... INDEX=` form instead. Not changed
  here, and no macro was touched.
- NOT verified: no Micro 4 dictionary exists, so Test 1 cannot load this layout,
  and nothing has run on hardware. `docs/files.md` does not list the new folder
  yet, by request (no other file changed).
- Read back from Mellow's docs the same day: the CAN rate is 1 Mbps, not 500 k
  (FlyOS default and Klipper's own `can0` example), the Micro 4 ships with
  Katapult so Klipper is flashed over USB, and a UUID already in `printer.cfg`
  does not appear in a search. The folder states all three.
- Read back from Mellow's Tool-Lite CAN pages the same day: its CAN build is
  RX `1` / TX `0` at 16 KiB offset, so it cannot share the Micro 4 binary unless
  that board uses the same pair. That reading was later overruled: the Broad Pin
  diagram below puts the probe on `io22` and `gpio19` on a separate 24 V header,
  so the folder uses `io22`, as `wiring/README.md` already did.
- The Micro 4 wiring diagram (13 Dec) confirmed every other pin in the folder:
  heater 20/21, thermistor 28/29, fan 16/17, `FAN2` always on, RGB 11, laser 10,
  `120Ω` jumper by `BOOT`, CAN L/H on the edge, endstop ports on 12/13/14/15. It
  also showed that Mellow's own two tables disagree on the probe pair. The
  Tool-Lite Broad Pin diagram settled it the same day: `io22` is the BLTouch
  probe signal, and `io19` sits on a separate 24 V `Probe` header.
- Mellow's Micro 4 flash page (screenshots, 13 Dec) gives the CAN bridge build:
  RP2040, 16 KiB offset, interface "USB to CAN bus bridge", CAN RX `4`, CAN TX
  `5`, 1 Mbps, step-on-both-edges, GPIO startup `Not set`. The Tool-Lite is RX
  `1` / TX `0`, so two firmware files are needed, not one. With no UTOC or
  mainboard CAN, one Micro 4 on bridge firmware can be the host's adapter and
  still heat its two hotends.
- Mellow's flashing pages (screenshots, 13 Dec) add the steps the folder now
  carries: Type-C data cable, double-click reset for Katapult mode (blinking
  LED), `sudo systemctl stop klipper` first, `make -j4` to `out/klipper.bin`, and
  the four failure messages worth knowing. None of it has been run here.
- Tool-Lite Broad Pin and flash pages (13 Dec) also give: probe `io22` (3.3 V,
  BLTouch header), servo `io7`, 24 V probe header `io19`, endstops io16/17/20,
  fans io13/io14, LIS2DW 9/10/11/8; the `120Ω` cap sits by the CAN terminal;
  Katapult and Klipper share one CAN ID, so a UUID is not re-scanned after
  flashing. The folder now uses `io22` again, which matches `wiring/README.md`.
- Read back over the whole folder the same day: the Micro 4 side of the CAN link
  is the two-pin `L`/`H` terminal, not an XT30 (an XT30 lead runs to it), a
  Micro 4 used as the bridge keeps its 120 ohm jumper ON as the first node, and
  the install list now builds before it flashes. No shipped file changed.
- The board set was reachable from nowhere, so `README.md` now lists it under
  reference guides and `docs/testers.md` has a short section on the three things
  that differ (no `configure.py`, 24 V dock fans, probe on `toolhead:gpio22`).
  Link check on 13 Dec: the 8 Mellow and Klipper URLs in the folder all answer
  200, the folder has no relative links, and its 15 headings are distinct.
- The board set now loads in virtual Klipper (WSL2 Ubuntu, Klipper `e6c3e65`):
  `board-sets/mellow-micro4-x4/prepare_virtual.py` writes test copies plus
  `micro4.test`, and the run passes with six MCUs. Each rear board reports
  `CANBUS_FREQUENCY=1000000` and `RESERVE_PINS_CAN=gpio4,gpio5`, which matches
  the build settings in the page. The three board dictionaries were built here
  with `make olddefconfig`, not by hand.
- That check found a real fault: Klipper names RP2040 pins in lower case
  (`gpio20`), so the `GPIO20` form used in this folder would have stopped with
  `Unable to find pin name`. The pin table, the 24 edits and
  `00_leds.cfg.example` now use `gpioNN`, and the page says why. This is the
  first fault the virtual check has caught in the board set; 130 unit tests
  still pass. Nothing has been built, flashed or run on hardware.
- Docs now carry both layout choices on every page that lists them (user
  request, 13 Dec): heaters (one Hydra or four Micro 4 boards) and carriage
  (Mellow Fly Lite, Mellow Fly Tool-Lite with the same seven pins, or direct
  wiring). Pages changed: `README.md`, `docs/testers.md` (the choices table),
  `docs/start.md`, `docs/files.md`, `docs/interfaces.md`, `docs/verify.md`,
  `mcu/README.md` and `wiring/README.md` (new section and its anchor). A link
  and anchor check over those nine pages reports 0 problems.
- `AGENTS.md`: the PROGRESS.md limit is now 300 lines, not 200 (user direction).
- Fly Lite and Fly Tool-Lite CAN share the **whole** pin map, not only the seven
  changer pins: Mellow's Tool-Lite pin table gives io13/io14 fans, io22 probe,
  io19 24 V probe input, io7 servo, io16/17/20 endstops, LIS2DW 9/10/11/8, io6
  heater, io28 thermistor. Only the board differs (15 A XT30(2+2) feed, 10 A
  heater port, PT1000, bundled 1 m twisted harness). No current Mellow page for
  a board called "Fly Lite" was found; the wiring row was corrected to say the
  map is the same instead of claiming the Tool-Lite adds parts.
- Confirmed by the user later the same day: Fly Lite and Fly Tool-Lite are **one
  board**, and "Fly Tool-Lite KF CAN" is that board with screw terminals. So the
  carriage has two options, not three: the board, or direct wiring. The three
  pages that listed two boards now list one, `wiring/README.md` gained a "One
  board, three names" note (which also explains the `flylite` flag and `fly_lite`
  key kept in the files), and a link and anchor check over 9 pages is clean.
- Mellow's TOOL-LITE-CAN section lists one board only (no "Fly Lite" page), and
  gives the pinout, CAN firmware, reference config, wiring, accelerometer and
  bootloader-recovery pages. `wiring/README.md` and the board-set page now cite
  all of them, and say Katapult is pre-flashed so the recovery page is for a
  corrupted bootloader only. All 7 URLs answer 200.
- Two changes asked for on 13 Dec. CI now runs the board set: a new step in
  `virtual-test.yml` runs `prepare_virtual.py` and `sv08_check.py`, then both
  `.test` files, so a broken pin or section in `board-sets/` fails the push.
  `configure.py` also accepts `tool-lite` (and `can`) wherever the carriage
  board is named, on `--toolhead-board` and on `--mainboard`, while `flylite`
  and `fly_lite` keep working; two tests cover it. 132 unit tests pass.
- Name sweep over the whole repo (13 Dec): every live page, comment and message
  now uses one name per component. The carriage board is **Mellow Fly Tool-Lite
  CAN** / **Tool-Lite** / `tool-lite`; the earlier "Fly Lite" wording is gone
  except in one note that lists Mellow's own spellings. The adapter is
  **Mellow FLY-UTOC-1**, then `UTOC-1`; the probe is **Omron D2F-01**; the rear
  boards are **Mellow Fly Micro 4**; the heater board is **Pulsar3D Hydra**.
  22 files changed, all prose and comments: no config key, pin, macro or script
  behaviour changed. Link and anchor check: 0 problems. 132 tests pass.
  `CHANGELOG*.md` and `PROGRESS.md` keep their old wording, because they record
  what was true on their date.
- Then narrowed to **one offered name**, as asked: the command line says
  `tool-lite`, Mellow's own name, in `--help`, `--list-builds`, the pin-help
  text, the BUILD_SHEET echo and the board table key (`tool_lite` in
  `machines/boards.json`). `flylite`, `fly_lite` and `can` still run and write
  the same copy, but no page or message offers them any more; only one line says
  the old spelling still works. `--list-builds` now prints `tool-lite` for B and
  C. 132 tests pass.
- Test 3 on a known printer passes too: `sv08_check.py` loads this set into the
  stock SV08 snapshot (Test 1 machine replaced by the real SV08 config). It
  found the stock file does not load on mainline Klipper: main_led
  `cycle_time: 5` (cap 3.0), `max_accel_to_decel` (removed 2022),
  `[z_offset_calibration]` and `[gcode_shell_command get_ip]` (Sovol and
  Moonraker plugins). The script drops those plus `extra_mcu` and its sections.

## 2026-12-13 names of printers and boards taken out of the guidance

- User direction: many printers and mainboards exist, so the guidance must not
  assume one. The pages now speak of a **prebuilt printer** or a **new build**,
  and of **your mainboard**; no page tells a user to own a named machine.
- `conversion/sv08.md` became `conversion/prebuilt-printer.md` (a factory
  toolhead board comes off first) and `conversion/voron.md` became
  `conversion/single-board-printer.md` (one mainboard, no toolhead board). Both
  keep the steps, drop the brand, and say the bundled snapshots are samples and
  the dictionary must match the chip on the user's own board.
- `board-sets/mellow-micro4-x4/sv08_check.py` became `prebuilt_check.py`, and
  writes `generated/prebuilt/prebuilt_micro4.test`. The CI step, the workflow
  comment, `docs/files.md` and the board-set page follow the new names.
- `--mainboard btt_octopus` examples became `--mainboard <your board>` with
  `--list-mainboards`; the `--printer` menu keeps its named shortcuts, and the
  page now says they are optional shortcuts, not the supported list, because
  scripts and tests use those keys.
- The test fixtures under `Virtual Testing/examples/` keep their folder names:
  they are provenance for real stock files, listed in `examples/SOURCES.md`.
  The issue form placeholder no longer names a printer.
- Link and anchor check: 0 problems. 132 unit tests pass. CI runs the renamed
  board-set script, so a wrong path fails the push.

## 2026-12-13 no machine in the repo; a glossary of every name

- User direction: no page may assume a printer or a mainboard, the `--printer`
  menu must leave the repository, and every given name needs an explanation.
- The menu is gone: `machines/printers.json`, `--list-printers`, the numbers,
  the presets and `validate_machines` are removed. `--printer NAME` now labels
  `BUILD_SHEET.txt` and selects nothing; the shape comes from `--kinematics`,
  `--xy-drive`, `--size`, `--dock-style` and `--from-config`. Five menu tests
  became tests for the label, `--dock-style` and the wizard defaults; 127 pass.
- `machines/boards.json`: `sovol_sv08` removed, because it held no pins. The two
  mainboard tables stay, because the user names the board they own;
  `btt_octopus` stays as the CI key for the pin-table check.
- Pages: `docs/start.md`, `docs/files.md`, `README.md` rewritten around the four
  questions; `docs/testers.md` and `docs/files.md` gained the glossary link.
- New `docs/glossary.md` (197 lines, 9 groups): every board, section, file,
  command, setting, placeholder, wiring and dock word, with the real item and
  what it does. It is terminology only; deeper pages are linked.
- Kept on purpose: the fixture folders in `Virtual Testing/examples/` with their
  `SOURCES.md` provenance, and the `docs/references.md` product link.
- `CHANGELOG.md` R116 records the menu removal, what replaced it and the two
  commands that change, so a user on an older command is not surprised.
- 127 tests pass. Link and anchor check: 0 problems. A sample build
  (`--printer "my frame"`, Tool-Lite) wrote 17 files and put the name on the
  sheet.

## 2026-12-13 interop check with the generator (no file changed)

- A bundle from `corexy-klipper-config-gen` converts here: `inspect_config.py` reads its
  `printer.cfg` + `essential_macros.cfg`, verdict ready, and finds corexy, AB, 3 Z motors, travel and
  `z_tilt` to a dock style. `--from-config <bundle>/manifest.json` also loads, but with four gaps: its
  `wiring_from_manifest` reads `electronics`, a key the manifest no longer carries (wiring is under
  `selection.wiring`/`connection`), so a direct-wiring bundle silently becomes build B; the manifest's
  `build_area_mm` is not applied to travel; the generated probe pin `~!PB7` fails the pin-marker rule;
  and `schema_version` is not checked. Open with the user: two repos with a changer profile here, or
  one. Nothing implemented.

## Exact next step

Virtual Test 1 and the SV08 Test 3 both pass for the Micro 4 board set. Open: the
third layout still has to be described on every page that lists the choices
(user request, 13 Dec), then a real machine. Validate with
`docs/first-change.md`, then `docs/validation.md`, reporting with the hardware
validation form (#7 no longer takes reports). No tester has reported yet. With a
Linux/Docker host, also run Test 2 (`DOCKER_UI.md`); decide whether to enable
GitHub Pages for `docs/`. Change this repo only from verified logs.

## 2026-12-08 rule scope

- `AGENTS.md` covers every CNCTrix repo, present and future; the canonical copy
  is `AGENTS-TEMPLATE.md` in `CNCTrix/CNCTrix`. A repo adds rules, never weakens.

## 2026-12-08 checkout verified against GitHub

- `HEAD` = `origin/main` = `284df39`, identical tree hash, 87 tracked files, no
  diff, no stash, one branch. The GitHub API reports the same commit and 87
  blobs, and spot-checked file hashes match.
- The checkout holds 274 untracked files that `.gitignore` excludes (converted/
  `my_printer/`, `inspection/`, generated `Virtual Testing/` output, `.cloud-attachments`).
  They are local-only by design, so GitHub does not back them up.

- Workspace output was archived to
  `G:\Projects\_backups\yudx-klipper\workspace-output`; the tracked
  `my_printer/README.md` stays.

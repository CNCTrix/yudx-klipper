# Progress — YUDX Klipper conversion

Agent rule: keep this file under 300 lines. Hardware validation is the test group's job and `docs/testers.md` states once what the package does not cover; never imply a simulation proved it.

Build stage (user direction, 2026-12-13): no parts are on hand, and this work writes the whole procedure for later use. Do not ask the user to plug in, power, measure, scan or flash a board until the user asks about that part.

Location since 2026-12-07: `G:\Projects\yudx-klipper` only; the OneDrive copy is retired (236 commits behind, nothing unpushed). `voron-config-gen` shares corexy's remote, `CNC-Pendant` is public, and all five CNCTrix repos carry the same `G:\Projects` + GitHub rule (`AGENTS.md`); agent files at `f9c497d`.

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
  `--printer` is a label on the build sheet only; `--kinematics`/`--dock-style`/`--xy-drive` cover
  custom builds (R76-R116);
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
  local `./` refs exempt. 152 tests.
- The gate builds Klipper at `e6c3e65` (2026-11-27), fetched by SHA rather than cloned.
  `klipper-drift.yml` runs the same gate against master every Monday and keeps one tracking issue
  open while it fails; both paths were exercised end to end on 2026-12-08.

## Known limits / bugs

- CI covers the unit suite, both wiring extremes, dictionaries, `prepare.py`, Jinja compile, virtual
  MCUs and the smoke test - nothing about heat, motion, CAN or fuses. KAMP is opt-in and untested.
- This workspace has Python 3.15 and WSL2 Ubuntu 24.04 (`~/klipper`, `~/klippy-env`), so Test 1 runs
  here; no Docker, so Test 2 needs a host. Use `python` (`python3` is the Store stub). `gh` works.
- No live printer validation: no real heat, motion, CAN, fuse, docking or timing tests, and HelixScreen
  may not show per-tool mapping for a macro-based changer; Spoolman tracking still works.
- Issue #5 is closed as documented scope (2026-12-14): the converter cannot choose pins, docks,
  offsets, interface or firmware, and that stays as written. #4 stays open until a HelixScreen user
  reports. The install folder is a choice since R135 (`--folder`, default `toolchanger`), and the
  build writes `printer_snippet.txt` with its own line (R136). A copy at `yudx/` passes `yudx.test`
  and `heat.test` in WSL2 `e6c3e65`, so the include resolves from `printer.cfg`'s folder.
  The converter comments out conflicts;
  disable third-party macro packs such as Demon, not merge them. It drops the stock extruder driver
  with its orphaned dependents, refuses one naming a removed board, removes every other MCU with the
  sections whose pins name it, and prints the whole report (R75).
- `CHANGELOG.md` holds R23 onward (R1-R22 in `CHANGELOG-archive.md`, R29); old entries keep old names.
- All eight CNCTrix repos are PUBLIC until this work is done, then go back to private (user
  decision). Pages and Actions work on public.

## Test builds

- `v0.1.0-test` (R57, re-cut through R73) is frozen: one tag, one release, one zip, and it no longer
  follows `main`. Do not move the tag or rebuild the zip; documentation fixes go to `main`.
- `v0.1.1-test` (R133, commit `c58c048`) is the current test build: same rule, one tag, one zip. It
  carries the four-board set, the white LED channel, the own-boards file and the new pages.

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
- Hydra rev 1.2 silkscreen (7 Dec) maps every channel used here (table in `docs/validation.md`).
  Read back 13 Dec: the public Hardware Reference lists no heater-enable input and the vendor config
  drives the eight heaters directly, so PB12 is a production point with no pad - nothing to wire, and
  step 2.6 closes on a heat that rises. Upstream also ships `Gcode/Klipper` now (2 tools, work in
  progress): open 5, close 6, push 1, which the shipped defaults already match.

## 2026-12-13 parts: one all-inclusive kit (R118)

- `docs/testers.md` and the `README.md` step table link one ready-to-assemble,
  all-inclusive kit (item 3256813129964405, `a.aliexpress.com/_mOCdVkR`); it
  opens on Basic kit, so the page says to pick All-inclusive. The self-build
  stays on the BOM. Docs only, no price, no config change.

## 2026-12-13 alternative board set: 4 x Fly Micro 4

- Added `board-sets/mellow-micro4-x4/` as an OPTION beside the Hydra build: four
  Mellow Fly Micro 4 V1.0 rear boards, two hotends each, plus the Fly Tool-Lite
  CAN on the toolhead. No shipped file changed except this entry.
- The folder holds `README.md`, `00_boards.cfg.example` and
  `00_leds.cfg.example`. It replaces `[mcu Hydra]`, deletes
  `[controller_fan hydra_fan]`, turns the eight `[neopixel]` blocks into four
  two LEDs in series on each output, and moves 24 pins in `tool_0.cfg`..`tool_7.cfg`. Section names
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
- Read back from Mellow's Tool-Lite CAN pages (13 Dec): CAN build RX `1` / TX `0`
  at 16 KiB offset, and the probe settled on `io22`, as `wiring/README.md` had it.
- The Micro 4 wiring diagram (13 Dec) confirmed every pin in the folder and showed
  Mellow's two tables disagree on the probe pair; the Tool-Lite Broad Pin diagram
  settled it: `io22` is the BLTouch signal, `io19` a 24 V `Probe` header.
- Mellow's Micro 4 flash page (13 Dec) gives the bridge build (RX `4`, TX `5`), so
  two firmware files are needed. One Micro 4 on bridge firmware can be the host's
  adapter and still heat its pair.
- Tool-Lite Broad Pin and flash pages (13 Dec) also give: servo `io7`, 24 V probe header,
  endstops io16/17/20, fans io13/io14, LIS2DW 9/10/11/8; Katapult and Klipper share one
  CAN ID. The folder uses `io22`.
- Read back over the folder: CAN is a two-pin `L`/`H` terminal, not an XT30; a bridge
  board keeps its 120 ohm jumper ON.
- The board set was reachable from nowhere, so `README.md` lists it under reference
  guides and `docs/testers.md` gives the three differences. Link check: the 8 Mellow and
  Klipper URLs answer 200, no relative links.
- The board set now loads in virtual Klipper (WSL2 Ubuntu, Klipper `e6c3e65`):
  `board-sets/mellow-micro4-x4/prepare_virtual.py` writes test copies plus
  `micro4.test`, and the run passes with six MCUs. Each rear board reports
  `CANBUS_FREQUENCY=1000000` and `RESERVE_PINS_CAN=gpio4,gpio5`, which matches
  the build settings in the page. The three board dictionaries were built here
  with `make olddefconfig`, not by hand.
- That check found a fault: Klipper names RP2040 pins in lower case (`gpio20`),
  so `GPIO20` would stop with `Unable to find pin name`. The pin table, the
  edits and `00_leds.cfg.example` use `gpioNN`. Nothing built or flashed.
- Docs carry the layout choices on every page that lists them (13 Dec): `README.md`,
  `docs/testers.md`, `docs/start.md`, `docs/files.md`, `docs/interfaces.md`,
  `docs/verify.md`, `mcu/README.md`, `wiring/README.md`. Link and anchor check: 0 problems.
- Confirmed by the user: Fly Lite and Fly Tool-Lite are **one** board, and "KF CAN" is
  that board with screw terminals, so the carriage has two options, not three. The three
  pages that listed two boards list one, and `wiring/README.md` has a "One board, three
  names" note (it also explains the `flylite` flag and `fly_lite` key kept in the files).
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
- Then narrowed to **one offered name**: the command line says `tool-lite` everywhere, and
  `flylite`, `fly_lite` and `can` still run; one line says the old spelling works.
- Test 3 passes too: `sv08_check.py` loads this set into the SV08 snapshot and
  drops the stock keys mainline Klipper rejects (`cycle_time: 5`,
  `max_accel_to_decel`, `[z_offset_calibration]`, `[gcode_shell_command get_ip]`)
  plus `extra_mcu` and its sections.
- Three ways to heat the eight hotends are now stated on every page that lists the
  choices (user direction, 13 Dec): your own heater outputs, one Hydra (one board to
  flash, CAN or USB), or four Micro 4. Hydra is the worked example, not a need; the
  set page gives what it buys (a 5 A fuse per pair) and what it costs (four boards,
  24 V dock fans). Pages: `README.md`, `docs/testers.md`, `docs/start.md`,
  `mcu/README.md`, `wiring/README.md`, the board-set page.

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
- Link and anchor check: 0 problems; CI runs the renamed board-set script.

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

## 2026-12-13 a generated machine, and five faults fixed (R117)

- Bundles from `corexy-klipper-config-gen` now convert cleanly. Fixed in `configure.py` and
  `inspect_config.py`: the wiring is read from `selection.wiring`/`connection` (a direct bundle is
  build A, not build B), its `build_area_mm` becomes the travel (sheet and fit line), a
  `schema_version` this copy does not read is named on the sheet, a contradicted pin marker leaves the
  pin open with a warning instead of stopping the run, and a missing include is
  `stop: an include file is missing` instead of `ready`. Checked with real generated bundles (direct and
  EBB36 CAN) and 5 new tests; 131 pass. No hardware, no real Klipper run.
- Built a separate machine generator on 13 Dec (deleted 14 Dec, R129): the
  machine side and questionnaire stayed, the single-toolhead choices became the
  eight-tool changer, and it included this repo, which owns all changer hardware.

## 2026-12-13 the generator hands off to the builder (R119, R120)

- Cross-repo check: three changer bundles and one single-toolhead bundle share
  no section or macro, one include line; a copy that already had the include
  keeps it once.
- `inspect_config.py` reads a bundle's `manifest.json`: the inventory gains
  **From the machine generator** (machine or custom build, shape, area, board,
  changer row), what the bundle covers, what the package adds, `remove: nothing`
  against the section list, the dock mounting, and **Still to get**.
- That generator recorded `selection.machine_id`, so the prebuilt record
  survives a manifest round trip (462 tests there; 135 here). On 13 Dec later it
  became the changer generator: no toolhead or probe question, "My own build" or
  a prebuilt record, a single-toolhead flag refused, and `docs/CUSTOM_BUILD.md`
  for the custom route (467 tests, 43 form tests, CI green, no hardware). Deleted 14 Dec (R129): every page and comment stopped naming it, and the owner removed the repository from GitHub the same day (checked: the API returns 404). The CLI route could not finish from a background shell because the token had no `delete_repo` scope. Its
  bundle loads beside this package in virtual Klipper (WSL2, three MCUs).

## 2026-12-13 fourth way: a Tool-Lite at each dock (R121, removed 2026-12-14, R128)

- User direction, 14 Dec: four Micro 4 boards and one Tool-Lite on the carriage do the same job cheaper, so the nine-board set is gone: the folder, `--heater-board tool-lite-x9`, its tests (matrix 60 to 40 cases) and every page that offered it. Choice tables say three ways. The Tool-Lite CAN flash list lived only on that page, so it moved to the Micro 4 page. 153 unit tests pass; no hardware existed for it, so nothing physical is lost.

## 2026-12-13 every answer loads (R122-R127)

- `prepare_layouts.py --scenarios` writes the 48 cases of `Virtual Testing/scenarios.py`: the
  nine answers that change a copy, pairwise, each with its own machine shape. 48 of 48 load in WSL2
  `e6c3e65`, exit 0, no warnings; `--matrix` (60), baseline and 8 variants pass; 153 tests.
- User direction: keep the USB-to-CAN adapter (U2C or UTOC-1) as the only source, so no board runs bridge firmware; both board pages and `README.md` now say that, and the bridge route is gone from the pages. The Tool-Lite is flashed over the CAN bus through the adapter (`flashtool.py -i can0 -u <uuid>`), which is Mellow's method, so no USB cable is needed at a dock. The Micro 4 flashes over USB only: Mellow publishes one Katapult file for it, `Mico_Katapult_USB.uf2`, so it never answers as Katapult on the bus; its updates reset it into Katapult with `flashtool.py -i can0 -u <uuid> -r`, then use the same USB list. Each flashing section now links Mellow's category page for that board (both URLs load). Link and anchor check: 0 problems over 35 files. Micro 4 page: adapter 120 Ω ends the bus, power is a star, two fuse layers, USB gives no UUID, the one-at-a-time UUID order. Flashing is one short physical list per board, one file, no options inside a step. Mellow's GitHub markdown is the readable copy of the site's script-loaded tabs (`Mellow-3D/klipper-docs`, `docs/board/fly_micro/flash.md`): the Micro 4 ships with Katapult over USB, so a first flash needs no button; `BOOT` is the RP2040 `RPI-RP2` mode; a board already on Klipper reboots into Katapult with `flashtool.py -i can0 -u <id> -r`; `cfg.md` confirms heater `gpio20`/`gpio21`, thermistors `gpio28`/`gpio29`, `FAN0` `gpio16`, `FAN1` `gpio17`. Its `canbridge.md` matches our bridge bullet and adds that the bridge board's own UUID is the one read with nothing else on the bus, so it needs its own `[mcu]` line first.
- Faults fixed: a USB carriage board on a CAN Hydra was written as `canbus_uuid: /dev/serial/...`;
  a mainboard table filled carriage pins (`PA8` on an RP2040); `[multi_pin]` came after `[fan]`;
  the Tool-Lite table used `io13`/`io14`/`io22`; the test mainboard shared PE2/PE3/PE5/PD4.
- R126 repaired the copies that still named a board they do not have: the micro4 and x9 files
  said "Hydra" in 01/02/03/06/07, the sheet said "Hydra bus: USB", and `_TCH_POWER_STATUS` and
  the scheduler comments quoted the Hydra's 120 W. `SET_TOOL_LED` reads `led_layout`
  (`per_dock`, `two_in_series`, `none`), so the Micro 4 LEDs light and the x9 says it has none.
- Neither board-set page nor `docs/testers.md` says "do not run configure.py" now; both give
  the `--heater-board` command. Link and anchor check: 0 problems over 35 files.
- R127 gives each dock a saved LED colour (`SET_TOOL_LED ... SAVE=1`, restored by
  `_TCH_RESTORE_STATE`) and writes a `heat.test` beside `run.test` for every case, so each
  case runs the macros and the heat queue: 108 cases, 216 loads, exit 0, no warnings.
- NOT verified: no heat, motion, CAN, fuses, docking or hardware; a load does not prove a pin fits.
- The user confirmed the Micro 4 wiring in chat (two hotends, `FAN0`/`FAN1` per dock, one RGBW
  output with two LEDs in series). Open: `SET_TOOL_LED` has no `W=`, so the white die stays off.
- User's dock: 48 W hotend + 3950 + 24 V fan + RGBW LED + a D2F switch (not hall). One board is
  2 docks: 96 W and 4 A, inside 120 W / 5 A. Switch pins `gpio12`/`gpio13` are mapped, unused by macros.

## Exact next step

Every layout, answer and board-set page agree. The harness case counts moved with the nine-board removal (50 scenario cases, 40 matrix cases) and have not been re-run in WSL2 since; the last full run was 108 cases, 216 loads, before that removal. What no simulation covers, and what a tester must do: heat, motion, CAN and terminators,
fuses, dock latching, LED colours, and the Mainsail/Fluidd page (Test 2, needs Docker).
`--heater-board own` now writes a copy from `--own-boards FILE` (R132); without the file it still stops and points at `mcu/own-example.json`. No tester has reported. The order was walked on 13 Dec from unboxing to a first print for all four builds: eleven missing steps or pages, listed in `Virtual Testing/KNOWN_LIMITS_ISSUES.md` section 5; each is a step with no page, not a wrong instruction. Same day it was fixed: `docs/parts.md` (what arrives, what to inspect, the UUID table), `docs/host-setup.md` (Katapult, the `can0` file, the adapter, the node count), `docs/recovery.md` (a board that stops answering or is replaced), a two-tool first print in `docs/printing.md`, the per-board fuse in tester step 11, and mounting and labelling on the board page (the nine-board LED chain went with that option on 14 Dec). The walk wrongly said the Micro 4 page had no before-power list; it has one. Left open: a bracket for each board, and the LED `[neopixel]` block in `configure.py`.
Issues: #5 is closed as documented scope (2026-12-14); #4 stays open until a HelixScreen user
reports. Nothing else in the repo work list waits on a user. The install folder name is a choice
since R135 (`--folder`, default `toolchanger`, same NAME on the three scripts); no tester has used it.

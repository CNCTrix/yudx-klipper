# Progress archive — YUDX Klipper conversion

What left `PROGRESS.md` on 2026-12-14. It is kept for the record only: none of it is a live
instruction, and none of it waits on a user. Revisions are in `CHANGELOG.md`; this file keeps the
working notes from the days they were written, in their own words.

Removed from the live file because the work is finished, because the option no longer exists, or
because the repository it named is gone.

## Privacy pass (2026-12-07)

- History rewritten with `git-filter-repo`: no commit carries the personal profile path or the
  gmail/yahoo addresses, and commits use the noreply identity. `.env` and key material are ignored.
- `voron-config-gen` shares corexy's remote, `CNC-Pendant` is public; agent files at `f9c497d`.

## Revision history detail (2026-12-05 to 2026-12-07)

- 2026-12-05 review (PR #1): per-tool wipe direction (`wipe_dir`, 18 mm / 3 passes, raise Z first), a
  `wipe_set` guard, per-tool `standby_temp` and `--lead` preheat in `optional/orca_tools_order.py`.
- 2026-12-06 docs pass: `docs/testers.md` in build order with the limits; prices and the
  iOS/REA/Craft-Anything material removed; wiring page rebuilt; one invite only (R30-R58).
- R83-R92: `--build a|d`, `--toolhead-board`, `--hydra-bus`, `--list-builds`, `--wizard`;
  `inspect_config.py` reads any prebuilt, kit or custom `printer.cfg` into `machine.json` and
  `--from-config` builds from it; fewer than eight tools drops `tool_N.cfg`; the include goes into the
  file holding `[printer]`; `--out` inside the source is refused; the motion guard catches
  `stepper_x` on an EBB endstop; `--part-fans 2` drives two blowers from `[multi_pin]`.
- R95-R115: Formbot 2.4 R2, Trident R2 (CAN/EBB), a stock SV08, three tracked fixtures and a Spider
  v2.2 manifest reached a build sheet; `--travel-x/--travel-y` covers commented-out Voron sizes;
  `machines/boards.json` + `--mainboard` fill every changer pin; 8 shapes, any board name. The R114
  grid (5 printers x 4 boards) exits 2 by design where blanks remain: Octopus 1, Fly Lite 2, Spider
  5, SV08 7.
- Research 2026-12-07: Sovol's SV08 Max puts `[mcu]` and the stock toolhead on CAN, X/Y max 502/505,
  X endstop on the toolhead board so it must move (PD6 is the spare 3-pin header); Hydra rev 1.2's
  eight heaters share one 5 A fuse (~120 W), which idle staging exceeds.
- Hydra rev 1.2 silkscreen (7 Dec) maps every channel used here (table in `docs/validation.md`).
  Read back 13 Dec: the public Hardware Reference lists no heater-enable input and the vendor config
  drives the eight heaters directly, so PB12 is a production point with no pad - nothing to wire, and
  step 2.6 closes on a heat that rises. Upstream also ships `Gcode/Klipper` now (2 tools, work in
  progress): open 5, close 6, push 1, which the shipped defaults already match.

## 2026-12-13 parts: one all-inclusive kit (R118)

- `docs/testers.md` and the `README.md` step table link one ready-to-assemble, all-inclusive kit
  (item 3256813129964405, `a.aliexpress.com/_mOCdVkR`); it opens on Basic kit, so the page says to
  pick All-inclusive. The self-build stays on the BOM. Docs only, no price, no config change.

## 2026-12-13 board set: how it was built and checked

- Added `board-sets/mellow-micro4-x4/` as an OPTION beside the Hydra build: four Mellow Fly Micro 4
  V1.0 rear boards, two hotends each, plus the Fly Tool-Lite CAN on the toolhead.
- The folder holds `README.md`, `00_boards.cfg.example` and `00_leds.cfg.example`. It replaces
  `[mcu Hydra]`, deletes `[controller_fan hydra_fan]`, turns the eight `[neopixel]` blocks into four
  two LEDs in series on each output, and moves 24 pins in `tool_0.cfg`..`tool_7.cfg`. Section names
  stay `extruderN` / `dock_fan_tN`, so every macro and the startup check work unchanged.
- Pins checked against Mellow's own tables (Micro 4: heater 20/21, thermistor 28/29, fan 16/17,
  RGB 11, endstop 12/13; Tool-Lite: 24/23/29/25, fan 13/14, probe 22).
- Read back from Mellow's Tool-Lite CAN pages: CAN build RX `1` / TX `0` at 16 KiB offset, and the
  probe settled on `io22`. The Tool-Lite Broad Pin diagram settled the probe pair: `io22` is the
  BLTouch signal, `io19` a 24 V `Probe` header.
- Mellow's Micro 4 flash page gives the bridge build (RX `4`, TX `5`); the user direction of 13 Dec
  removed the bridge route, so the Micro 4 flashes over USB only.
- Tool-Lite pages also give: servo `io7`, 24 V probe header, endstops io16/17/20, fans io13/io14,
  LIS2DW 9/10/11/8; Katapult and Klipper share one CAN ID. CAN is a two-pin `L`/`H` terminal, not an
  XT30.
- The set loads in virtual Klipper (WSL2, `e6c3e65`): `prepare_virtual.py` writes test copies plus
  `micro4.test`, six MCUs, each rear board reports `CANBUS_FREQUENCY=1000000` and
  `RESERVE_PINS_CAN=gpio4,gpio5`.
- That check found a fault: Klipper names RP2040 pins in lower case (`gpio20`), so `GPIO20` stopped
  with `Unable to find pin name`. The pin table, the edits and `00_leds.cfg.example` use `gpioNN`.
- Name sweep and one offered name: the carriage board is **Mellow Fly Tool-Lite CAN** / **Tool-Lite**
  / `tool-lite`; `flylite`, `fly_lite` and `can` still run. The adapter is **Mellow FLY-UTOC-1**, the
  probe is **Omron D2F-01**, the rear boards are **Mellow Fly Micro 4**, the heater board is
  **Pulsar3D Hydra**. 22 files changed, all prose and comments.
- Test 3 passes: `prebuilt_check.py` loads the set into the SV08 snapshot and drops the stock keys
  mainline Klipper rejects.

## 2026-12-13 names of printers and boards left the guidance

- User direction: many printers and mainboards exist, so the guidance must not assume one. The pages
  speak of a **prebuilt printer** or a **new build**, and of **your mainboard**.
- `conversion/sv08.md` became `conversion/prebuilt-printer.md` and `conversion/voron.md` became
  `conversion/single-board-printer.md`. Both keep the steps and drop the brand.
- `board-sets/mellow-micro4-x4/sv08_check.py` became `prebuilt_check.py`, writing
  `generated/prebuilt/prebuilt_micro4.test`.
- The test fixtures under `Virtual Testing/examples/` keep their folder names: they are provenance
  for real stock files, listed in `examples/SOURCES.md`.

## 2026-12-13 no machine in the repo; a glossary of every name

- The `--printer` menu is gone: `machines/printers.json`, `--list-printers`, the numbers, the presets
  and `validate_machines` are removed. `--printer NAME` now labels `BUILD_SHEET.txt` and selects
  nothing; the shape comes from `--kinematics`, `--xy-drive`, `--size`, `--dock-style` and
  `--from-config` (R116).
- `machines/boards.json`: `sovol_sv08` removed, because it held no pins. The two mainboard tables
  stay; `btt_octopus` stays as the CI key for the pin-table check.
- New `docs/glossary.md` (197 lines, 9 groups): every board, section, file, command, setting,
  placeholder, wiring and dock word. Terminology only; deeper pages are linked.

## 2026-12-13 a generated machine, and five faults fixed (R117)

- Bundles from `corexy-klipper-config-gen` convert cleanly: the wiring is read from
  `selection.wiring`/`connection` (a direct bundle is build A, not build B), its `build_area_mm`
  becomes the travel, a `schema_version` this copy does not read is named on the sheet, a
  contradicted pin marker leaves the pin open with a warning instead of stopping the run, and a
  missing include is `stop: an include file is missing` instead of `ready`.

## 2026-12-13 the generator hands off to the builder (R119, R120) - deleted 2026-12-14 (R129)

- `inspect_config.py` read a bundle's `manifest.json`: the inventory gained **From the machine
  generator**, what the bundle covers, what the package adds, `remove: nothing`, the dock mounting,
  and **Still to get**.
- The generator repository was deleted by the owner on 14 Dec; every page and comment stopped naming
  it, and the API returns 404. The manifest handoff stays, because that code reads a file, not a
  service.

## 2026-12-13 fourth way: a Tool-Lite at each dock (R121, removed 2026-12-14, R128)

- User direction, 14 Dec: four Micro 4 boards and one Tool-Lite on the carriage do the same job
  cheaper, so the nine-board set is gone: the folder, `--heater-board tool-lite-x9`, its tests
  (matrix 60 to 40 cases) and every page that offered it. Choice tables say three ways. The Tool-Lite
  CAN flash list lived only on that page, so it moved to the Micro 4 page.

## 2026-12-13 every answer loads (R122-R127)

- `prepare_layouts.py --scenarios` writes the 48 cases of `Virtual Testing/scenarios.py`: the nine
  answers that change a copy, pairwise, each with its own machine shape. 48 of 48 load in WSL2
  `e6c3e65`, exit 0, no warnings; `--matrix` (60), baseline and 8 variants pass.
- Faults fixed on the way: a USB carriage board on a CAN Hydra was written as
  `canbus_uuid: /dev/serial/...`; a mainboard table filled carriage pins (`PA8` on an RP2040);
  `[multi_pin]` came after `[fan]`; the Tool-Lite table used `io13`/`io14`/`io22`; the test mainboard
  shared PE2/PE3/PE5/PD4.
- R126 repaired copies that still named a board they do not have, and `SET_TOOL_LED` reads
  `led_layout` (`per_dock`, `two_in_series`, `none`). R127 gives each dock a saved LED colour and
  writes a `heat.test` beside `run.test` for every case.
- User's dock: 48 W hotend + 3950 + 24 V fan + RGBW LED + a D2F switch (not hall). One board is two
  docks: 96 W and 4 A, inside 120 W / 5 A. Switch pins `gpio12`/`gpio13` are mapped, unused by macros.
- The nine-on-one-board LED chain went with that option on 14 Dec.

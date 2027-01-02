# YUDX Klipper Conversion — Revision Reference Chart

A running record of every revision to this configuration package, in
chronological order. Each entry records the commit, the files touched, what
changed and why, so any decision can be traced back to the revision that
introduced it.

The summary table below lists every revision. The full entries for R1-R139 are
in [CHANGELOG-archive.md](CHANGELOG-archive.md); R140 onward sit below the table,
newest last.

A revision is listed by the commit that carried it into `main`. R23 arrived
in `b72e062` (PR #1). R24-R27 were squashed into `7af4e4e` (PR #3); the
branches they were written on are gone, and every change listed there is in
that commit.

R28-R51 name the `v0.1.0-test` release instead of their own commit: that tag
carried the tester-facing changes, so the entry resolves to the docs a tester
actually downloads. Since R52 the tag is frozen for the test window.

Post-R168 revisions follow the commit order on `main`. Where two or more commits
carry the same provisional number they are grouped under that revision, and the
commits labelled R178 that landed after R180 are recorded as R181 by git order
(the entry names their commit hashes). The unlabelled commits after them are
R182 onward; every entry names its commit(s).

## Every revision

| Rev | Date | Commit | Title |
|---|---|---|---|
| R1 | 2026-11-26 | `6026681` | Initial commit — complete 8-tool config package |
| R2 | 2026-11-26 | `b928bcd` | Dedicated `mcu/` folder with CAN, USB and mixed options |
| R3 | 2026-11-29 | `4a741ac` | Nozzle-offset calibration tool documentation, expanded credits |
| R4 | 2026-11-29 | `972f53f` | Hydra fuse clarification and conservative power rationale |
| R5 | 2026-11-29 | `6845261` | Host terminology and config-file placement clarifications |
| R6 | 2026-11-30 | `a8cf6e1` | Omron D2F-01 Z probe documentation, calibration hooks simplified |
| R7 | 2026-11-30 → 12-01 | `66b18d9` `ef841a2` `e4a8e15` `e149b3c` `7ed1cdc` | Comprehensive technical revision — heaters, heating scheduler, fans, print flow, nozzle prep, filament handling, pause/resume, wiring |
| R8 | 2026-12-01 | `216429f` `46e3e22` `98f12a3` `ded0c22` `5d0db92` `b004d41` `1523993` | Heating model corrected: mounted + next tool only; JIT preheat wired into `CHANGE_TOOL`; staged-retract unload; wipe on pickup; Omron probe config; cancel/pause state handling; docs + LICENSE |
| R9 | 2026-12-01 | `62e9295` `1da3aea` | Staged unload correction fixed; used tools pre-staged to 170 C idle, JIT preheat from `TOOLS_ORDER`, Orca post-processor generates the order, scheduler gated by estimated watts |
| R10 | 2026-12-02 | `36823eb` | Virtual Klipper test harness: simulate the config without a printer; MCU dictionaries for mainboard, Hydra and Fly Lite; macro smoke test |
| R11 | 2026-12-02 | `7a99a6f` | Conversion guide for existing Klipper printers; stock config snapshots stay untouched in `Virtual Testing/examples/`, with SV08 and Voron worked examples |
| R12 | 2026-12-02 | `d42861e` | Virtual tests numbered 1-3; unified Linux/Windows setup; bring-your-own-config folder with download and conflict-report steps |
| R13 | 2026-12-02 | `b9d52ff` | All virtual test guides rewritten in plain English with word-by-word explanations, exact commands, where to paste files, and what to expect |
| R14 | 2026-12-02 | `52fd695` | Test guides expanded to absolute-beginner level: terminal basics, where to click, how to paste, when to press Enter, and expected screen output at each step |
| R15 | 2026-12-02 | `4543165` | Added `Virtual Testing/GETTING_HELP.md` with GitHub Issues instructions; removed wording that assumed the reader could contact the author directly |
| R16 | 2026-12-02 | `6996b38` | Final sweep of the tests folder: removed the last remaining direct-to-author wording and made the help template use neutral language |
| R17 | 2026-12-02 | `9388522` | Clarified in the help guide that GitHub Issues is a public message board, not an AI or remote-access channel |
| R18 | 2026-12-02 | `6f381f2` | Optional KAMP adaptive mesh hook, `[exclude_object]` guidance, per-tool filament motion sensor example, and the config conflict/modification helper |
| R19 | 2026-12-03 | `ebd0dc6` | Reorganized into top-level `Printer Config Converter/` and `Virtual Testing/`; main README gained a full order-of-operations table |
| R20 | 2026-12-03 | `8dd6027` | Corrected every statement implying the Mellow Fly Lite toolhead board can run in USB mode |
| R21 | 2026-12-03 | `8f0373f` | Standardized heading hierarchy and bold emphasis across all Markdown docs |
| R22 | 2026-12-03 | `95f2a97` `9fe2d17` `0856960` | Issue drafts, CI virtual test workflow, and README split into `docs/` |
| R23 | 2026-12-05 | `b72e062` | Wipe direction and guard, per-tool standby temperature, preheat lead time |
| R24 | 2026-12-05 | `7af4e4e` | Heater budget: initial tool through the scheduler, incremental ramp accounting |
| R25 | 2026-12-05 | `7af4e4e` | First-use correctness: dock calibration gate, path bounds check, TOOLS_ORDER repeats, converter include |
| R26 | 2026-12-05 | `7af4e4e` | One dock row (`SET_DOCK_ROW`), cold-capable latch (`min_extrude_temp: 0`), dummy extruder removed |
| R27 | 2026-12-05 | `7af4e4e` | Nozzle offsets survive the change, `configure.py` installer, unit + scheduler tests, docs cut |
| R28 | 2026-12-06 | `8b8a728`–`0e2357a` | First-tester documentation: build-order tester guide, upstream build and kit links, release page and invite |
| R29 | 2026-12-06 | `57b885e`, this entry | Invite links inline; changelog split into `CHANGELOG.md` + `CHANGELOG-archive.md` |
| R30 | 2026-12-06 | `v0.1.0-test` | Wiring page rebuilt: new title, three schemes in order, then one section per board |
| R31 | 2026-12-06 | `v0.1.0-test` | Pointer pages and conversion step 4 no longer describe the wiring guide as CAN-only |
| R32 | 2026-12-06 | `v0.1.0-test` | Invite and release page describe the wiring the same way as the guide |
| R33 | 2026-12-06 | `v0.1.0-test` | Dock row carries a measured height; dock 1 is found by jogging; 40 mm labelled an example |
| R34 | 2026-12-06 | `v0.1.0-test` | Docks can be mounted three ways; gantry-mounted rows need no dock height |
| R35 | 2026-12-06 | `v0.1.0-test` | Remaining guides stop assuming frame-mounted docks |
| R36 | 2026-12-06 | `v0.1.0-test` | Docs name the exact `variable_dock_mount` line |
| R37 | 2026-12-06 | `v0.1.0-test` | Other settings named by their exact line too |
| R38 | 2026-12-06 | `v0.1.0-test` | Last bare setting names given their exact line |
| R39 | 2026-12-06 | `v0.1.0-test` | Macro table matches each macro's real arguments and defaults |
| R40 | 2026-12-06 | `v0.1.0-test` | Reference pages use real macro arguments and defaults |
| R41 | 2026-12-06 | `v0.1.0-test` | File map and runbooks use the macros' real calls and arguments |
| R42 | 2026-12-06 | `v0.1.0-test` | Macro reference lists every macro, including the print lifecycle |
| R43 | 2026-12-06 | `v0.1.0-test` | README and interfaces page match the dock and hall commands |
| R44 | 2026-12-06 | `v0.1.0-test` | Status page matches CI; one latch threshold in the docs |
| R45 | 2026-12-06 | `v0.1.0-test` | Handoffs, agent rules and status point at the current docs |
| R46 | 2026-12-06 | `09a6c4d` | Python bytecode ignored so test runs leave the tree clean |
| R47 | 2026-12-06 | `v0.1.0-test` | Tester invites share one structure; the bug list admits its count |
| R48 | 2026-12-06 | `903067e` | Agent line cap raised to 100 lines; the handoff splits its bullets |
| R49 | 2026-12-06 | `v0.1.0-test` | Issue #7 and the release notes report by the eight milestones |
| R50 | 2026-12-06 | `v0.1.0-test` | Tester page counts the same eight milestones; no first-person framing |
| R51 | 2026-12-06 | `v0.1.0-test` | Hardware validation reports arrive through an issue form |
| R52 | 2026-12-06 | this entry | `v0.1.0-test` is frozen for the whole test window |
| R53 | 2026-12-06 | this entry | The tester page is linked at the frozen tag, not `main` |
| R54 | 2026-12-06 | this entry | Reports go through the form only, not into issue #7 |
| R55 | 2026-12-06 | this entry | README reports through the form as well |
| R56 | 2026-12-06 | this entry | The invite is an invite again; the milestones live on the tester page |
| R57 | 2026-12-06 | `0bbcf1c` | Instructions and report step leave the invite |
| R58 | 2026-12-06 | `312814b` | One invite in `maintainers/`; plain milestone list; credits on the tester page |
| R59 | 2026-12-06 | `d531eed` | The last three-invite and report-in-#7 references are gone |
| R60 | 2026-12-06 | `v0.1.0-test` | `v0.1.1-test` folded back: one tag, one release, one name |
| R61 | 2026-12-06 | `v0.1.0-test` | Link audit: zip URL, archive folder name and two dead credits links fixed |
| R62 | 2026-12-06 | `v0.1.0-test` | Rendered-page check: the CAN and USB ID commands are labelled above, not past the edge |
| R63 | 2026-12-06 | `v0.1.0-test` | Tester page: each step is a heading with an anchor; five expected failures, not three |
| R64 | 2026-12-06 | `v0.1.0-test` | README says up front that testers are on the tag, not `main` |
| R65 | 2026-12-06 | `v0.1.0-test` | The zip is attached to the release, so the download link cannot change |
| R66 | 2026-12-06 | `v0.1.0-test` | The runbook says what to change if the heater peak is above 5 A |
| R67 | 2026-12-06 | `v0.1.0-test` | The invite asks which wiring scheme, and how reports arrive without a deadline |
| R68 | 2026-12-06 | `v0.1.0-test` | The download is frozen and the page says only what is true |
| R69 | 2026-12-06 | `v0.1.0-test` | Report form: links follow the page to `main`; milestone and heater wording clarified |
| R70 | 2026-12-06 | `v0.1.0-test` | Report form: one question per dropdown, and a build field a zip user can answer |
| R71 | 2026-12-06 | `v0.1.0-test` | Milestones are checkpoints and steps are the work; no more bracket cross-references |
| R72 | 2026-12-06 | `v0.1.0-test` | Form opened signed in and filled with dummy values: nothing submitted, one truncated option fixed |
| R73 | 2026-12-07 | `v0.1.0-test` | A sample report was filed through the form with dummy values, then closed |
| R74 | 2026-12-07 | `v0.1.0-test` | Converter run on all three example configs; two bugs found, neither fixed yet |
| R75 | 2026-12-07 | `v0.1.0-test` | Converter removes any stock toolhead MCU, not only `extra_mcu`, and the tester page says why |
| R76 | 2026-12-07 | `v0.1.0-test` | One page picks the build and prints its command; the installer no longer writes two toolhead MCUs |
| R77 | 2026-12-07 | `v0.1.0-test` | `--printer` takes a named machine or `custom` and presets the dock mount |
| R78 | 2026-12-07 | `v0.1.0-test` | Machine profiles move to `machines/printers.json`; `--list-printers`, and the run prints the build it inferred |
| R79 | 2026-12-07 | `v0.1.0-test` | Profiles become a 3 motion x 3 dock-style grid, validated as the file loads |
| R80 | 2026-12-07 | `v0.1.0-test` | Catalogue narrowed to CoreXY and Monolith, each with a flying gantry or a fixed gantry and moving Z bed |
| R81 | 2026-12-07 | `v0.1.0-test` | Custom builds and conversions describe themselves: `--kinematics` and `--dock-style`, no catalogue entry needed |
| R82 | 2026-12-07 | `v0.1.0-test` | Custom CoreXY is the main route: every run writes a generated `BUILD_SHEET.txt` and the catalogue is only shortcuts |
| R83 | 2026-12-07 | `v0.1.0-test` | Whole-repo revision: mixed wiring corrected, 15 defects fixed, docs and links audited together, unit tests added to CI |
| R84 | 2026-12-07 | `v0.1.0-test` | Every pick-your-build variable is a flag: `--build a-d`, `--toolhead-board`, `--hydra-bus`, a wizard and bus-checked IDs |
| R85 | 2026-12-07 | `v0.1.0-test` | Vetted the sibling CoreXY generator and proved the generate -> convert -> changer path on its golden configs |
| R86 | 2026-12-07 | `v0.1.0-test` | Ship `PRINT_START` / `PRINT_END` aliases so generated and Voron configs keep working after conversion |
| R87 | 2026-12-07 | `v0.1.0-test` | Intake step: read any printer.cfg into `machine.json`, build from it, and refuse a conversion that would remove a motor |
| R88 | 2026-12-07 | `v0.1.0-test` | Fewer than eight tools now really drops the unused tool files, and the sheet says whether the dock row fits the machine's travel |
| R89 | 2026-12-07 | `v0.1.0-test` | Intake fixes: include goes to the `[printer]` file, inventory matches the converter, includes are followed, Y fit and manifest intake |
| R90 | 2026-12-07 | `v0.1.0-test` | Three real configs ran the intake: the motion guard missed `stepper_x`, `=` values and eddy probes went unread, and missing includes were silent |
| R91 | 2026-12-07 | `v0.1.0-test` | Direct wiring works: no `toolhead:` prefix without a toolhead board, prefixes normalised, and freed mainboard pins offered for `--pin` |
| R92 | 2026-12-07 | `v0.1.0-test` | Dual part cooling as a choice: `--part-fans 2` adds `[multi_pin]` so two sockets follow one `M106`, and the sheet warns when the board has too few fan outputs |
| R95 | 2026-12-07 | `v0.1.0-test` | Formbot 2.4, Formbot Trident and Sovol SV08: both kits were refused because the X *endstop* sat on the EBB; a kept section with one pin to move is now told apart from a lost driver |
| R96 | 2026-12-07 | `v0.1.0-test` | The three tracked fixtures re-ran clean; every stock Voron comments out all three `position_max` sizes, so `--travel-x/--travel-y` and a "fit: not checked" line replace silence |
| R97 | 2026-12-07 | `v0.1.0-test` | A fourth machine arrived as screenshots of the generator page: Spider v2.2, flying gantry AB, 4 Z, cable bundle. Transcribed to a `manifest.json` fixture; builds direct wiring, but its "sensorless probe" cannot serve a changer |
| R99 | 2026-12-07 | `39e2f99` | The manifest's own wiring and printer choice now decide the build, so the Spider fixture builds direct wiring on a flying gantry with no flags; a marker the file already writes is kept once instead of `!!pin`, and the build sheet links the tester page by URL |
| R100 | 2026-12-07 | `9e8647c` | Any config, known or not: the donor's own wiring now picks the build, and every blank and every guessed fact prints what it is, why the copy needs it, how to find it and where to read more — on screen, in the build sheet and in the inventory |
| R101 | 2026-12-07 | this entry | Plug and play: `machines/boards.json` fills the changer's own pins from `--mainboard` (Octopus, Fly Lite, Spider), a converted printer's freed pins are applied automatically, and a Voron now reaches "No placeholders left" with only the two UUIDs typed |
| R102 | 2026-12-07 | this entry | The board no longer has to be one the repo knows: any `--mainboard` name is accepted, an unknown one fills nothing and says so in the sheet, and AB and AWD are stated to be the same copy |
| R103 | 2026-12-07 | this entry | The start page asks four questions answerable off the user's own hardware instead of listing products, and `--toolhead-board can` names any CAN board on the carriage, so no build needs a Fly Lite |
| R104 | 2026-12-07 | this entry | The converter now removes the stock extruder's driver block and anything that only existed for it, and re-reads its own output before writing: a copy that still names a removed board is refused |
| R105 | 2026-12-07 | this entry | One twelve-step manual in plain language: the tester page opens with what you need and the checklist, and the README uses the same numbering instead of a second list |
| R106 | 2026-12-07 | this entry | The frozen test build and `main` run on the same three printers: `main` removes the two sections the tag leaves live, needs 1 or 6 typed pins instead of 7, and writes a build sheet |
| R107 | 2026-12-07 | this entry | The intake reports every value your own sections state and the build keeps the ones that are yours - nozzle, filament, microsteps, temperature and extrude limits - instead of the reference defaults |
| R108 | 2026-12-07 | this entry | A 31-combination sweep of generated printers (wiring, docks, AWD, split configs, probes, drivers, boards, tool counts) plus every `--printer` preset: all reach a finished copy |
| R109 | 2026-12-07 | this entry | The scope is stated and enforced as CoreXY only, AB (2 XY motors) or AWD (4); a config with no kinematics line is reported as missing instead of being called Cartesian |
| R110 | 2026-12-07 | this entry | `Virtual Testing/variants.py` and a CI matrix: the package loads in virtual Klipper on AB and AWD XY, on a gantry or a fixed gantry, with quad gantry leveling, z tilt, bed mesh, screws tilt adjust or no leveling at all |
| R111 | 2026-12-07 | this entry | Any CoreXY printer name is accepted - a preset fills the dock mount, an unknown model is a custom build - and a custom frame states its motion, XY motors and build area with `--kinematics`, `--xy-drive` and `--size` |
| R112 | 2026-12-07 | this entry | One menu: five prebuilt printers or a new build from the parts you have - `--printer 1` to `5`, or `0` and four flags - and the wizard asks a prebuilt only the wiring and the IDs |
| R113 | 2026-12-07 | this entry | The wizard's prompts appear when they are printed instead of waiting for an answer, so a first-time run does not look like a blank terminal |
| R114 | 2026-12-07 | this entry | The wizard asks which mainboard you have and fills the seven changer pins from `machines/boards.json`, so a prebuilt Voron with an Octopus finishes with no placeholders left to type |
| R115 | 2026-12-07 | this entry | A USB board's ID blank is named for the bus it is on: build C asks for `__HYDRA_USB_ID__` and the `ls /dev/serial/by-id/` steps instead of a CAN UUID and `canbus_query.py can0` |
| R116 | 2026-12-13 | `10414f2`, this entry | The `--printer` menu is removed: the machine shape comes from `--kinematics` and `--dock-style`, `--list-printers` stops working, and preset names are labels only |
| R117 | 2026-12-13 | this entry | A generated machine feeds `--from-config` cleanly: the manifest's `selection.wiring` and build area are read, an unknown `schema_version` is named, a contradicted pin marker leaves the pin open instead of stopping the run, and a missing include is a stop rather than `ready` |
| R118 | 2026-12-13 | this entry | One all-inclusive kit: `docs/testers.md` and `README.md` link the single ready-to-assemble kit instead of three versions, and the self-build stays on the upstream bill of materials |
| R119 | 2026-12-13 | this entry | Checked against the machine generator (deleted 14 Dec, R129): no shared section or macro, one include line, the manifest is read, and a converter fault that dropped that include is fixed |
| R120 | 2026-12-13 | this entry | A generator bundle hands off to the builder: step 1 prints the machine, what the bundle covers, what to remove, where the docks go and what is still to get |
| R122 | 2026-12-13 | this entry | `configure.py --heater-board` writes the rear boards of the chosen layout and moves each tool's heater, thermistor and dock fan there; `own` stops at `mcu/` |
| R123 | 2026-12-13 | this entry | Every layout loads in virtual Klipper: a repeatable `prepare_layouts.py`, a 4-tool `hydra_fan` that no longer names missing heaters, and a test bed thermistor stated as a beta so klippy starts without a warning |
| R124 | 2026-12-13 | this entry | The whole case matrix loads in virtual Klipper: 3 layouts x CAN/USB/mixed/direct x 4-8 tools = 60 copies, and the direct copy puts the carriage pins on the test mainboard |
| R125 | 2026-12-13 | this entry | Every answer `configure.py` reads is loaded in virtual Klipper: nine axes as a 48-case covering array, five faults fixed on the way |
| R126 | 2026-12-13 | this entry | A copy stops naming a board the builder does not have: the Micro 4 and Tool-Lite copies drop every Hydra sentence, `_TCH_POWER_STATUS` names their own heater budget, and `SET_TOOL_LED` follows `led_layout` |
| R127 | 2026-12-13 | this entry | Each dock keeps its own LED colour (`SET_TOOL_LED ... SAVE=1`, restored after a restart), and every virtual case now runs the heating scheduler beside the macros |
| R128 | 2026-12-14 | this entry | The nine-board Tool-Lite option is removed: `--heater-board tool-lite-x9`, its board set, its tests and every page that offered it; the Tool-Lite CAN flash list moves to the Micro 4 page |
| R129 | 2026-12-14 | this entry | The machine generator repository is deleted, and this package no longer names it anywhere: the generator workflow leaves `docs/start.md`, the references entry goes, and the manifest handoff stays for any bundle |
| R130 | 2026-12-14 | this entry | `SET_TOOL_LED` gets the white chip: `W=` and a per-tool `led_w` are saved and restored, and sent only when the copy's LEDs are RGBW (`led_white`, which the Micro 4 set turns on) |
| R131 | 2026-12-14 | this entry | The dock-sensor stub leaves the eight tool files: they named a pin no macro reads, so a builder had to decide whether it was a blank; the block and its pin stay in `optional/hall_sensors.cfg.example` |
| R132 | 2026-12-14 | this entry | `--heater-board own` writes a copy: `--own-boards FILE` names the builder's boards and each tool's heater, thermistor and dock fan pin, so the third answer no longer stops |
| R133 | 2026-12-14 | this entry | Second test build `v0.1.1-test`: one tag, one zip and short notes, carrying the four-board set, the white LED channel, the own-boards file and the new pages; `v0.1.0-test` stays frozen |
| R134 | 2026-12-14 | this entry | Issue #5 closes as documented scope: the converter stays a copy, not a chooser, and #4 stays open until a HelixScreen user reports |
| R135 | 2026-12-14 | this entry | The install folder is a choice: `--folder NAME` (for example `yudx`) names the folder and the one include line in `configure.py`, `convert_config.py`, `inspect_config.py` and `check_conflicts.py`, so the package can sit in `~/printer_data/config/yudx/`; `toolchanger` stays the default |
| R136 | 2026-12-14 | this entry | The build carries its own snippet: `configure.py` writes `printer_snippet.txt` with the include line for the folder it built, and the shipped `printer_snippet.cfg` says the name must match `--folder` |
| R137 | 2026-12-14 | this entry | The builder takes the install folder from `machine.json`: `configure.py --from-config` uses the folder `inspect_config.py` recorded, unless `--folder` states one |
| R138 | 2026-12-14 | this entry | CI loads a copy installed as `yudx/`: `Virtual Testing/prepare_folder_test.py` writes it and both test files run against it, so the named include is checked on every push |
| R139 | 2026-12-14 | this entry | `PROGRESS.md` holds the current state only; the finished and removed work moves to `PROGRESS-archive.md` |
| R140 | 2026-12-14 | this entry | A section that names a removed board in `sensor_mcu` goes with it: `[temperature_sensor Toolhead_Temp]` no longer stays live and stops Klipper with "Unknown pin chip name" |
| R141 | 2026-12-14 | this entry | A higher `min_temp` is not carried over the copy's cold floor: `min_extrude_temp: 0` stays, so Klipper no longer stops with "must have minimum of 5.0" |
| R142 | 2026-12-14 | this entry | The whole chain runs on every push: `Virtual Testing/prepare_chain_test.py` takes the SV08 snapshot through intake, conversion and build, installs it as `yudx/`, and CI loads both test files |
| R143 | 2026-12-14 | this entry | Third test build `v0.1.2-test` from `afd2fce`: it carries the folder choice, the build's own snippet and the two conversion fixes; the two older tags and their zips stay |
| R144 | 2026-12-14 | this entry | An `--heater-board own` copy names the shape of the dock LED block it cannot fill in, and the `variable_led_layout` value to set, instead of only saying it has none |
| R145 | 2026-12-14 | this entry | Fourth test build `v0.1.3-test`: `v0.1.2-test` plus the own-boards LED hint (R144). The install files are identical and every older tag and zip stays in place |
| R146 | 2026-12-14 | this entry | Four Micro 4 boards can run on USB through one hub: `--heater-bus usb` writes four `serial:` blocks, `--pin` fills the rear IDs, and CI loads that build |
| R147 | 2026-12-14 | this entry | A USB hub for the four Micro 4 boards needs no supply of its own: the 24 V input makes the board's 5 V and 3.3 V, so R146's "powered hub" requirement was wrong and every page now says any USB 2.0 hub |
| R148 | 2026-12-14 | this entry | The USB cable note on the Micro 4 page now says 1 m cables sit well inside the 5 m limit, because the real runs are short |
| R149 | 2026-12-14 | this entry | Fifth test build `v0.1.4-test`: `v0.1.3-test` plus the four Micro 4 boards on USB (R146), the hub correction (R147, R148) and validation step 1.1b. Older tags and zips stay |
| R150 | 2026-12-14 | this entry | `docs/start.md` shows all nine heater-board × carriage-board combinations in one table, each row with its flags and a link to the page that covers it |
| R151 | 2026-12-14 | this entry | The main `README.md` now opens with all three choices (heater board, carriage board, bus), lists the nine combinations, the bus table, what each choice changes and every installer flag |
| R152 | 2026-12-14 | this entry | The fat comes out: six user-facing pages are 18 percent shorter with no step or fact lost, the front page gains a "Start here" table by experience level, and the changelog keeps only R140 onward with the rest in the archive |
| R153 | 2026-12-14 | this entry | The rest of the pages are trimmed (351 lines), the config and example comments lose 220, `configure.py` loses one dead helper, and the fact check finds two stale statements, both fixed |
| R154 | 2026-12-14 | this entry | The tester page gets all nine heater and carriage combinations back, with the four boards' wiring, the USB hub step and the rear ID flags; a new doc test fails the suite if a page stops naming a choice |
| R155 | 2026-12-14 | this entry | `docs/start.md` is rewritten in one order: heater board, carriage board, bus, the nine rows, the four letters, then the machine questions; two tests keep the nine rows and the twelve steps the same on both pages |
| R156 | 2026-12-14 | this entry | Sixth test build `v0.1.5-test`: the same settings as `v0.1.4-test`, with the repaired pages inside the zip (the nine combinations, the four boards on USB, the hub). The five older tags and zips stay |
| R157 | 2026-12-14 | this entry | `docs/upstream.md`: the machine is [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer), the settings are here; a table of what each side holds, the two ways to get the hardware, the five latch numbers, and the name map from upstream's Klipper example to these settings. README scope names Voron 2.4 and Trident |
| R158 | 2026-12-14 | this entry | The reason for this repository is now on the front page: upstream's G-code is for RepRapFirmware, and this is the Klipper version. `docs/upstream.md` maps `tfree0.g`, `tpost0.g` and `offest.g` to the Klipper macros, and names the three differences (gear travel, per-tool offsets, standby temperatures) |
| R159 | 2026-12-14 | this entry | The display is a choice (KlipperScreen, GuppyScreen, HelixScreen) with Spoolman as the one record, and HelixScreen does show the eight docks: its own source counts extruder heaters |
| R160 | 2026-12-14 | this entry | Screen claims corrected from each screen's source: GuppyScreen has no tool selector (T0 only), KlipperScreen and GuppyScreen have no per-dock spool picker, and HelixScreen leaves the active spool to the macros because it sees SET_ACTIVE_SPOOL in every Tn template |
| R161 | 2026-12-14 | this entry | GuppyScreen is no longer offered: the display choice is KlipperScreen or HelixScreen, and no current page, test or link names GuppyScreen |
| R162 | 2026-12-14 | `57ba3a0` | Documentation gaps from a whole-package review: the eight milestones, the report form's heater-board question, the release zip in the install steps, one hall-sensor statement and one enable instruction for the optional files |
| R163 | 2026-12-14 | this entry | Front page rebuilt around the two board choices: why the Hydra, four Micro 4 boards or your own heater outputs, and why direct wiring, a Fly Tool-Lite CAN board or a USB carriage board. Each heater way has one page under `board-sets/`, wiring is heater-independent, and the nine-combination table has one copy |
| R164 | 2026-12-15 | `8a3c9ab` | Heater boards are USB only: the Hydra and the four Micro 4 boards lose every CAN form, and the Fly Tool-Lite CAN is the only CAN device left, reached through a U2C or UTOC-1 adapter or the mainboard's CAN port. `--interface`, `--heater-bus` and `--hydra-bus` go, the builds are A (direct) and B (Tool-Lite), and the six combinations replace the nine |
| R165 | 2026-12-15 | `81fcc38` | The tester page said the `v0.1.5-test` download had every heater board on USB. It does not: that zip ships `[mcu Hydra]` with `canbus_uuid:`, one CAN chain for the four Micro 4 boards and the old interface flags. The page now lists what the zip contains, says the USB-only layout is on `main` and in the next test build, and marks the step-3 firmware difference |
| R166 | 2026-12-15 | `c4ddd0d` | The entry page is everyone's "Start here", not a tester page: `docs/testers.md` becomes `docs/getting-started.md`, the front page links it as Start here, the tester wording leaves the page and every link to it, and the same commit is tagged `v0.1.6-test` so the download is the USB-only build |
| R167 | 2026-12-15 | `63bc138` | The four settings faults fixed: the latch moves in relative E and restores the slicer's mode, `_TCH_POST_DOCK_COOL` follows the order cursor, the ninth-tool template adds its pressure-advance variable, the hall-sensor example shows the toolhead button; five tests guard them; tagged `v0.1.7-test` |
| R168 | 2026-12-15 | `8187832`, `7bc15e7` | The `v0.1.8-test` build: `v0.1.7-test` was tagged before its pages named it, so its zip carried pages that sent the reader to `v0.1.6-test`; the pages name `v0.1.8-test` and its zip matches them |
| R169 | 2026-12-14 | `37b3379` | Micro 4 fuses raised to 7.5 A or 10 A per board; add fuse block, bus bar, USB hub and USB-only flashing guide |
| R170 | 2026-12-14 | `d1f8f13` `5a02f8e` | Add PSU sizing for retrofit and new builds and Hydra/Micro 4 option tables |
| R171 | 2026-12-14 | `9e35230` | Add AC vs DC bed heater variable to PSU sizing and cross-references |
| R172 | 2026-12-14 | `bed2ed9` | Add bus bar, grounding, per-component fuse/wire and wiring diagrams to `wiring/README.md`; replace duplicated Micro 4 sections with cross-references |
| R173 | 2026-12-14 | `984992a` | Correct wire gauge table (PSU feed 10 AWG, Hydra branch 16 AWG, Tool-Lite 18 AWG) and add voltage-drop rule |
| R174 | 2026-12-14 | `2e27b39` | Add single 15 A AC circuit section with per-component loads, USB hub jack warning and U2C/UTOC-1 notes |
| R175 | 2026-12-14 | `052f3e8` | Add worldwide AC current and breaker-headroom tables (120 V/60 Hz and 230-240 V/50 Hz) |
| R176 | 2026-12-14 | `64fabc2` | Add 750 W-1000 W AC bed heater scenarios to the universal AC power table |
| R177 | 2026-12-14 | `fd6133e` `1c8f722` `c371fab` | Add LED/chamber/scrubber loads and rewrite universal AC requirements for all voltage/plug types; remove impossible DC+AC bed scenario |
| R178 | 2026-12-14 | `9c4acb1` `cafe8c9` | Add power/fusing prerequisite to Pick your build and a power/fusing block to `BUILD_SHEET.txt`; own-board wording fixed in R185 |
| R179 | 2026-12-15 | `b7ba41d` `6b6aa2e` | Add converter example configs and `my_printer/README.md`; add the user config conversion guide (duplicate of `bring-your-own-config.md`, fixed and removed later) |
| R180 | 2026-12-15 | `de16b05` `dfded6f` | Link the user config guide from README and Start here; delete the duplicate guide and move the backup warning into `docs/bring-your-own-config.md` |
| R181 | 2026-12-15 | `298ce13` `1d44642` `53f4912` | Documentation simplification rewrite (commit messages label it R178, but it landed after R180): trimmed `wiring/README.md`, rewrote the docs pages and added `docs/offset-calibration.md`; broke 9 doc tests and 20 links, repaired in R184 |
| R182 | 2026-12-15 | `75dfe3b` | Re-add `docs/adding-your-printer-config.md` (the duplicate deleted in R180; removed again in R184); message also names start pages and examples, but the diff only adds that file |
| R183 | 2026-12-15 | `ab0ac91` | Record the review of `75dfe3b`: CI red since R170, 9 doc-test failures, 20 broken links, build-sheet own mislabel; `PROGRESS.md` trimmed to 213 lines |
| R184 | 2026-12-15 | `e1bee48` | Restore docs and links: rebuild the 12-step Start here and Pick your build, restore `wiring/README.md`, fix 20 broken links/anchors and 9 doc tests, delete the duplicate guide, fix example paths; CI run 49490161727 green with R185 |
| R185 | 2026-12-15 | `51539ff` | Fix the build-sheet power block for Hydra, four Micro 4, own boards and the optional Tool-Lite; add a layout guard test; 198 tests pass |
| R186 | 2026-12-15 | `f129129` | Record the docs repair, build-sheet fix and green CI run in `PROGRESS.md` (143 lines) |
| R187 | 2026-12-15 | `this entry` | Record the post-R168 revisions in git order: R169-R187 rows and entries, grouped duplicate labels and the mislabelled R178 simplification as R181; close the PROGRESS revision note |
| R188 | 2026-12-15 | `2851f11` | Add the existing-printer conversion branch to Start here; align backup folder, copy-only conversion, uncomment rules, eight-hotend defaults, macro variables and plugin handling across converter guides and tools |
| R189 | 2026-12-15 | `f6c0b71` | Verify the conversion branch on both example configs; fix the build-sheet Start here anchor and step order; disable stock `[heater_fan]` / `[heater_fan hotend_fan]` and carry `HOTEND_FAN_PIN`; align docs and messages |
| R190 | 2026-12-15 | `4fbef2c` | Review GPL-3.0 toolchanger macro projects; add `UNLOAD_ALL` and `TOGGLE_FILAMENT_SENSORS`, expand external calibration hooks, and credit related repositories |
| R191 | 2026-12-15 | `5d7e48d` | Add Voron 2.4/Trident shape profiles, automatic Tool-Lite pin fill, expanded Octopus/Manta/Spider board tables, dock-direction flag, and premade Voron donor guidance |
| R192 | 2026-12-15 | `26c3a35` | Generalize beyond Voron: open-printer catalogue (`machines/printers.json`, 15 families, 32 presets), `docs/printers.md` fit rules, profile source/licence on the build sheet, broadened scope and guides; 219 tests |
| R193 | 2026-12-15 | `e3611fd` | Remove Voron-first framing: alphabetical open-printer catalogue (HevORT first), non-Voron primary examples and scope wording, reordered references; 220 tests |
| R194 | 2026-12-15 | `9ebeded` | Add the user's 24-row open-printer list: 27 families and 53 presets, new families plus HevORT/Mercury profiles, user-reported `fit_status`, fit report table and Hybrid/IDEX caveat; 221 tests |
| R195 | 2026-12-15 | `b9764cc` | Cover closed-source and adapted CoreXY printers plus conversion bases: 40 families and 73 presets, optional `openness`/`klipper_route`, Ender 3 NG, adaptation paths, credits and guards; 223 tests |
| R196 | 2026-12-15 | `5027bc3` | Review sibling repositories: corexy-klipper-config-gen is already a working donor generator; klipper-machine-catalog is GPL-3.0 but unverified and early; no data copied |
| R197 | 2026-12-15 | `5883628` | Audit fixes: safe `--out` in converter and builder, strict manifest checks, accurate counts, scrubbed path; 233 tests |
| R198 | 2026-12-15 | `de17051` | Pin read-only klipper-machine-catalog snapshot: 11 unverified CoreXY records, schema, licence and SHA-256 hashes in `machines/catalog-snapshot/`, CI test and credits; 238 tests |
| R199 | 2026-12-15 | `02fd939` | Clarify that the printer catalogue is examples, not an allow-list, in docs and tool output; point custom builds to corexy-klipper-config-gen through its bundle manifest; 240 tests |
| R200 | 2026-12-15 | `fa7cc01`, this entry | Name the hard-coded hotend-fan thresholds/poll, park position and heat ramp band as toolchanger variables; validate CLEAR_TOOL_SPOOL and SET_TOOL_LED tool numbers; document every toolchanger setting in the glossary; 246 tests |
| R201 | 2026-12-15 | `a856bb7`, this entry | Write toolchanger variables (fan thresholds/poll, park X/Y/Z, ramp band) from configure.py flags, --set or optional profile presets; unset values keep shipped defaults; 252 tests |
| R202 | 2026-12-15 | `7db18c2` | Name the three open issues directly in README and docs (#4, #6 and #7) and note #5 is closed; add a docs guard; 253 tests |
| R203 | 2026-12-15 | `ac9d46e`, this entry | State that one Hydra and four Micro 4 boards use the same eight wiring connections; remove "why not" wording; raise the generated Micro 4 scheduler to max_ramping 8 / 400 W soft / 420 W hard (Hydra stays 2 / 100 / 115); generated copies, build sheet, docs, heat.test and guards follow; 256 tests |
| R204 | 2026-12-15 | `ec43f42` | Remove Axiscope; Omron + sexball calibration workflow — rewrite `docs/offset-calibration.md` as ordered 4-step sequence (machine reference with Omron, no hotend loaded; probe z_offset with T0; sexball offsets T1–T7 vs T0; SAVE_CONFIG); correct Omron description (button touches bed directly, not nozzle; Z homing cannot be done with hotend loaded); remove Axiscope method; update `docs/hardware.md`, `docs/glossary.md`, `docs/getting-started.md`, `docs/references.md`; remove Axiscope entries |
| R205 | 2026-12-15 | `94520d7` | Split Start here into per-step pages — rebuild `docs/getting-started.md` as index page with 12-step table; create 12 per-step pages each ending with "Continue to next step"; update all cross-links from `docs/upstream.md`, `docs/start.md`, `README.md`, `Printer Config Converter/README.md`, `configure.py` |
| R206 | 2026-12-15 | `9caf8d7` | Remove klipper-machine-catalog snapshot — delete `machines/catalog-snapshot/` (17 unverified CoreXY records, never read by configure.py) and `Virtual Testing/tests/test_catalog.py`; update `docs/printers.md`, `docs/files.md`, `docs/references.md`, `PROGRESS.md` |
| R207 | 2026-12-15 | `1b89bea` | Remove `machines/printers.json` profile catalogue (~52 KB, 40 families / 73 presets) — remove `--profile` and `--list-profiles` flags from `configure.py`, remove `load_printers()`, `PRINTER_FAMILIES`, `PROFILES`, `apply_profile()`, `profile_label()`, `print_profiles()`, `read_toolchanger_preset()`; remove profile test methods from `test_docs.py` and `test_scripts.py`; rewrite `docs/printers.md` ending; update 7 docs |
| R208 | 2026-12-15 | `def0a53` | Remove `docs/printers.md` and all cross-repository links — delete `docs/printers.md`; remove `docs/printers.md` references from README.md, `docs/start.md`, `docs/getting-started.md`, `docs/getting-started-step-07-fill-the-blanks.md`, `docs/bring-your-own-config.md`, `docs/upstream.md`, `docs/references.md`; remove `corexy-klipper-config-gen` references; remove profile test methods from `test_scripts.py`; fix `test_workflows.py` comment |
| R209 | 2026-12-15 | `8844599` | Remove premade/prebuilt printer config references from Start here — update `docs/getting-started.md` ("your own Klipper config" instead of premade catalogue); update `docs/bring-your-own-config.md` ("two ways in" instead of three; "your working printer" instead of "prebuilt printer"); update build sheet table language |
| R210 | 2026-12-15 | `ea494c0` | Issue explanations and KAMP/HelixScreen docs — expand `integrations/README.md` KAMP section (Omron probe works as fixed bed reference); expand `docs/printing.md` HelixScreen per-tool filament section (exact `SET_TOOL_SPOOL`/`SET_ACTIVE_SPOOL` workflow, Moonraker `[spoolman]` config); rewrite `KNOWN_LIMITS_ISSUES.md` issues #4, #6, #7 with "why it's an issue", "the solution", "what to report"; cut tag `v0.1.9-test` with zip `yudx-klipper-0.1.9-test.zip` |
| R211 | 2026-12-15 | `ef08cc5` | Fix stale references — update all `v0.1.8-test` to `v0.1.9-test` in AGENTS.md, `maintainers/invite.md`, `PROGRESS.md`, `README.md`, `docs/getting-started-step-04-download-the-release-zip.md`; add R204-R210 entries to CHANGELOG table; fix `docs/start.md` wording ("profile flag" → "shape flags"); no settings changed, no tag moved, no zip rebuilt |
| R212 | 2026-12-16 | `22cb4c3` | Trim PROGRESS.md — remove old revision history; the file stayed at 317 lines (fixed in R214) |
| R213 | 2026-12-16 | `72a47ec` | Add the R211 row to the CHANGELOG table |
| R214 | 2026-12-16 | `3db2dc7` | Fix red CI after the Start here split and profile removal — repair the wizard early return when the mainboard answer is blank, point the docs tests at the per-step pages, fix the README step 8 link, plain spool wording in `docs/printing.md`, add R204-R214 entries, trim PROGRESS.md under 300 lines, ignore `.cloud-attachments/` and `.freebuff/`; CI run `50216804423` green |
| R215 | 2026-12-16 | `this entry` | Record the R214 green CI run and current state in CHANGELOG and PROGRESS; 234 tests |
| R216 | 2026-12-18 | `this entry` | Record sibling repository fixes in PROGRESS: yudx-config-gen notes present, retired layout/bridge/testers links fixed and GitHub repo re-created; CNCTrix-profile README wording fixed; 234 tests |
| R217 | 2026-12-18 | `this entry` | Add the ownership and outside-repositories rule to AGENTS.md; 234 tests |
| R218 | 2026-12-18 | `this entry` | Cut the honest `v0.1.10-test` reboot build: update build references in README, Start here step 4, invite, AGENTS and PROGRESS; normalize CHANGELOG line endings; settings unchanged from `v0.1.9-test`; 234 tests |
| R219 | 2026-12-18 | `this entry` | Record the green CI run `50249315329` for the `v0.1.10-test` commit `a479aed`; 234 tests |
| R220 | 2026-12-18 | `8d96e86` | Record the switch of `CNCTrix/yudx-klipper` and `CNCTrix/yudx-config-gen` to private; tags and zips unchanged |
| R221 | 2026-12-18 | `19551f5` | Record the switch of both repositories back to public the same day; neither had forks; tags and zips unchanged |
| R222 | 2026-12-20 | `this entry` | The start page names where a starting printer config comes from (mainboard maker sample or a Klipper example config, changed only for size and pins); `CNCTrix/yudx-config-gen` is archived; the `v0.1.10-test` zip is rebuilt from `main`; docs only |
| R223 | 2026-12-20 | `this entry` | Fix the nine audit mismatches (two `{ID}` macro descriptions, `--dock-direction` default, three `docs/files.md` lines, `run.test` wording, the 41-flag count) and add a test that guards macro descriptions, documented argument defaults and front-page flag defaults; 237 tests |
| R224 | 2026-12-20 | `this entry` | Describe `--dock-direction` as the direction the toolhead moves to enter a dock, not as the row direction, in the front page, the glossary, `--help` and the cfg comment; three guard tests; 241 tests |
| R225 | 2026-12-20 | `this entry` | Repair the double-encoded box-drawing characters in the `docs/files.md` file tree and prose (79 lines), so the branch marks, arrows and em dashes read correctly |
| R226 | 2026-12-20 | `this entry` | Remove the unused `trident_octopus` example snapshot and its `SOURCES.md` row; `sv08` stays as the one example printer config the chain and board-set checks load, and `voron2_octopus` and `spider_ab_350` stay for their tests |
| R227 | 2026-12-20 | `this entry` | The four fullwidth colons (U+FF1A) in the comments of `Virtual Testing/examples/sv08/printer.cfg` become plain colons; that example file is now plain ASCII |
| R228 | 2026-12-20 | `this entry` | Fix the calibration instructions (negative Omron `z_offset`, T0 paper method, `position_min`, separate sexball per-hotend offsets, no `PROBE_CALIBRATE` with a hotend, valid commands), add no-hotend warnings across docs and examples, and make `START_PRINT` refuse while a tool is mounted; 246 tests |
| R229 | 2026-12-20 | `this entry` | Record the green CI run `50604323684` on `2fd2759` (R228); 246 tests |
| R230 | 2026-12-20 | `this entry` | Cut `v0.1.11-test` with the R228 calibration safety fixes and `START_PRINT` guard; update build references in README, step 4, invite, AGENTS and PROGRESS; `v0.1.10-test` and older stay frozen |
| R231 | 2026-12-20 | `this entry` | Publish release `v0.1.11-test` (id `489858434`) with `yudx-klipper-0.1.11-test.zip` from tag on `5abeb7b`; record green CI runs `50605272092` and `50605276161` |
| R232 | 2026-12-20 | `this entry` | Move `SAVE_CONFIG` after the probe offset measurement; add release zip verifier and `test_release.py`; broaden prose guards; green CI run `50606992596`; 255 tests |
| R233 | 2026-12-20 | `this entry` | Cut `v0.1.12-test` with the R232 calibration doc fix, release zip verifier and guards; point README, step 4, invite and AGENTS at the new build; `v0.1.11-test` and older stay frozen |
| R234 | 2026-12-20 | `this entry` | Publish release `v0.1.12-test` (id `489878062`) with `yudx-klipper-0.1.12-test.zip` from tag on `d878a3a`; verify uploaded asset matches tag (123 files, 24 folders); record green CI runs `50608128840` and `50608128999` |
| R235 | 2026-12-20 | `this entry` | Micro 4 page records the Mellow vendor ratings (10 A heater, 1 A fan at 24 V) and the factory Katapult with the reset double-press LED check; docs only |
| R236 | 2026-12-20 | `this entry` | Power and heater scheduling explanations: Hydra shared 5 A fuse limits two heaters at a time, four Micro 4 boards fuse each pair separately for simultaneous heating, your own outputs put power sizing on the user; added to README, docs/start.md, board-sets/mellow-micro4-x4/README.md and mcu/README.md; docs only |
| R237 | 2026-12-20 | `this entry` | Add AI implementation guide (docs/ai-implementation.md), pre-flight check script (Printer Config Converter/preflight_check.py), macro compatibility docs (docs/bring-your-own-config.md), macro warning in docs/getting-started.md, and README pointer; cut v0.1.13-test with all docs and tooling; docs and tooling only |
| R238 | 2026-12-20 | `this entry` | Remove release zip workflow: remove maintainers/verify_release_zip.py, Virtual Testing/tests/test_release.py, and all zip references from docs. Testers clone the repo or use GitHub's "Code → Download ZIP"; no release tags with zips. Docs and tooling only |
| R239 | 2026-12-21 | `this entry` | Remove tracked root one-off scripts, maintainers/, preflight script, release tests, tester help/limits docs, report step and issue template/workflow reporting; ten-step Start here; step references and tests fixed; no config, macro, pin, board, heater or motion setting changed |
| R240 | 2026-12-21 | `this entry` | Rewrite `docs/bring-your-own-config.md` as six numbered steps with cross-platform Python 3 commands (PowerShell, macOS, Linux), platform notes and concise macro/intake reference; update two anchor links; docs only, no config, macro, pin, board, heater or motion setting changed |
| R241 | 2026-12-21 | `this entry` | List exact requirements for every configuration in `docs/bring-your-own-config.md` (checklist, six-combination flags/IDs/pins/hardware table, exact install contents) and add `variables.cfg`/`manifest.json` rows to `my_printer/README.md`; docs only |
| R242 | 2026-12-21 | `this entry` | Remove the README "Have a printer already?" shortcut; move the existing-printer path into Step 4 and clarify Steps 4-6 for new builds and conversions; explain ZIP/clone and running from the repository folder; add docs guards; docs and tests only |
| R243 | 2026-12-21 | `this entry` | Add a clickable ZIP download and clone step to the top of README and Start here, link Steps 4 and 6 and the converter guides to it, and explain what the repository folder is; add a docs guard; docs and tests only |
| R244 | 2026-12-21 | `this entry` | Explain every command in Steps 1-10 (Python vs Klipper, PC vs printer host vs Mainsail/Fluidd console), add a "Where commands run" legend and one-command boxes, fix Step 10 shutdown to COOL_ALL, and add docs guards; docs and tests only |
| R245 | 2026-12-21 | `this entry` | Make Step 3 spell out every `make menuconfig` selection for the Hydra, four Micro 4 boards and the Fly Tool-Lite CAN (processor, bootloader, clock, communication interface, CAN pins and baud, stepper edges, startup GPIO), link each board to its vendor flashing page (Pulsar3D Hydra, Mellow Fly Micro4, Mellow Tool-Lite CAN), and carry the same firmware table into `docs/interfaces.md`, `mcu/README.md` and the Hydra/Micro 4 board pages; docs and tests only |
| R246 | 2026-12-21 | `this entry` | Rewrite Step 3 as numbered step-by-step instructions for the Hydra, four Micro 4 boards and the Fly Tool-Lite CAN (open folder, clean build, configure, build, flash, record ID), with each command in its own box and explicit do-this language; docs and tests only |
| R247 | 2026-12-21 | `this entry` | Rewrite Step 4 as numbered step-by-step instructions for both paths (new build: copy toolchanger folder via cp or scp; existing printer: back up, copy to my_printer/, inspect_config.py, convert_config.py, check_conflicts.py), with each command in its own box and explicit do-this language; docs and tests only |
| R248 | 2026-12-21 | `this entry` | Fix Step 4 Path 1 (new build): clarify that a working `printer.cfg` must be written first (mechanics from dumplinglab/YUDX-tool-changer, machine side from your config), then `toolchanger/` is copied next to it, then Path 2's conversion steps (inspect_config.py → convert_config.py → check_conflicts.py → configure.py) are run; docs and tests only |
| R249 | 2026-12-23 | `this entry` | Split Step 4 Path 1 (new build) into two options: supply your own machine `printer.cfg` (mechanics from dumplinglab/YUDX-tool-changer, machine side from your config) or generate one with CNCTrix/yudx-klipper-config-gen (browser wizard or command line); both continue with Path 2 from Step B; fix broken code fences and step numbering, add docs guard; docs and tests only |
| R250 | 2026-12-23 | `this entry` | Split Step 5 (include line) into two options for a new build: add `[include toolchanger/*.cfg]` by hand, or use the converted copy where `convert_config.py` already added it; state where `configure.py` repeats the exact line (`printer_snippet.txt`, `BUILD_SHEET.txt`), keep existing printers on the converted copy, add docs guard; docs and tests only |
| R251 | 2026-12-24 | `this entry` | Add `### Macro packages (optional)` to Step 4 with five numbered steps: copy package `.cfg` files into `my_printer/`, keep live `[include ...]` lines in `printer.cfg`, run the conversion, read `CONVERSION_REPORT.txt` for the disabled clashing macros, keep only non-clashing macros; copy generated `essential_macros.cfg` into `my_printer/` too; point Start here and the conversion guide at the new section; add docs guard; docs and tests only |
| R252 | 2026-12-24 | `e90c40e` | Move `## Macro packages (optional)` on Step 4 directly below the Path 1 link, before the existing-printer steps, so the link opens the option right below it and the reader continues forward to Step C; keep the step order and all anchor links; add docs guard order check; docs and tests only |
| R253 | 2026-12-24 | `this entry` | Consolidate Step 4 into one linear config-preparation flow with a four-channel legend (PC terminal, printer host, Mainsail/Fluidd Configuration files, Klipper console), explicit channel/location per operation, Path 1 own-or-generated machine config, Path 2 backup/copy, then one shared sequence (optional macro packages, inspect, convert + report, check conflicts, Step 6 build/upload); remove the in-page macro anchor jump and duplicate macro note; update docs guide wording, tests and PROGRESS |
| R254 | 2026-12-24 | `this entry` | Give every script in Step 4 its own copyable box and a full explanation before it (SSH connection, scp copy up/down, git clone/cd, generate and --list, cp generated files and host cp alternatives, mkdir/tar backup, inspect, convert, check), with an ini box for the macro include line and no inline executable commands in prose; add a docs guard requiring an explanatory paragraph before every Step 4 command box and no script inside prose; docs and tests only |
| R255 | 2026-12-24 | `this entry` | Remove command options and config snippets from Step 4 sentences: move generator choices into a Step 6-style table, move convert options into a table, put include-line examples in their own ini boxes, describe Windows/home-folder replacements in words, and keep every script in a standalone box with its explanation; add docs guards rejecting flags/commands in Step 4 prose and requiring generator options in separate table rows; docs and tests only |
| R256 | 2026-12-24 | `this entry` | Restore Step 4 to the other steps' layout: consistent heading hierarchy, a complete plain-language explanation before each standalone script or config box, and no command, option, config directive, placeholder or shell shortcut mixed into paragraphs; list disabled macro names in a table, show the disabled-block header and comment-marker rule in a box, update tests for the heading levels and comment-marker wording, and strengthen the prose guard to reject config and shell syntax; docs and tests only |
| R257 | 2026-12-24 | `this entry` | Implement handoff items 4-7: dock-fit now prints a terminal `warning:` and writes a `fit:` row in `BUILD_SHEET.txt` when the dock row does not fit travel, with a new 250 mm / 8-dock / 40 mm pitch test and docs wording; AWD direct wiring on boards whose table marks `awd_reuses_e` (Octopus V1.1/Pro, Manta M8P v1.1/v2.0, Spider v2.2) leaves the four E pins blank, prints a stderr `warning:` and a `BUILD_SHEET.txt` note recommending a Fly Tool-Lite carriage board or verified `--pin`, with explicit `--pin` still winning, plus unit tests for Octopus/Spider/manifest AWD builds and pin override; document that the Kraken has no changer direct-wiring pin table (TMC5160 SPI) and that Mellow Super 8 boards use `[tmc2208 extruder]` with the same `uart_pin`/settings instead of `[tmc2209 extruder]`; docs, machines/boards.json, configure.py, tool_0.cfg and tests | docs, machines/boards.json, configure.py, tool_0.cfg and tests |
| R258 | 2026-12-25 | `this entry` | Combined `WIRING_AND_BOM.md` in every build folder: printer side from a `yudx-klipper-config-gen` bundle (`--from-config` finds it beside `manifest.json`, or pass it with `--wiring-and-bom`), toolchanger side from the selected heater board, tools and carriage, with mains and 24 V integration rules; `BUILD_SHEET.txt` names the file, `--from-config` accepts a bundle folder, docs and tests updated |
| R259 | 2026-12-29 | `this entry` | Import the remaining 15 direct-wiring mainboard tables from `yudx-klipper-config-gen` (19 mainboards plus Tool-Lite), map config-gen board IDs onto the existing tables, extend `awd_reuses_e`, and add `toolchanger/09_guards.cfg` wrapping `PROBE`, `PROBE_CALIBRATE` and `PROBE_ACCURACY` to refuse while a tool is mounted; fix the KIAUH link and credit BBox-Launchpad, DraftShift/klipper-toolchanger, KIAUH and config-gen; docs, config, machines/boards.json and tests |
| R260 | 2026-12-29 | `this entry` | Record the StealthChanger website and DraftShift/BBox-Launchpad review: explain why DraftShift/StealthChanger hooks cannot load on YUDX (Python toolchanger module, per-tool tool/tool_probe/extruder/fan sections, presence sensor, T0 probing) and how BBox-Launchpad supports YUDX and guards probe/leveling commands in Python; add calibration-tool credits; docs and tests only |
| R261 | 2026-12-29 | `this entry` | Review BBox-Launchpad's Moonraker/Mainsail/Fluidd hooks (`[update_manager]`, iframe `[webcam]`, Mainsail `navi.json`, Nginx `/bbox/`) and record why they do not fit a config-copy package; take its wider guard set as opt-in `optional/level_guards.cfg.example` for `QUAD_GANTRY_LEVEL`, `Z_TILT_ADJUST`, `SCREWS_TILT_CALCULATE` and `BED_MESH_CALIBRATE`; docs, optional example and tests only |
| R262 | 2026-12-29 | `this entry` | Take BBox-Launchpad's macro-viable YUDX ideas: add print-time pickup ooze shortfall (`variable_print_unretract_short`, default 1.0 mm), opt-in `BED_MESH_CALIBRATE` auto-park (`variable_park_before_mesh`), single-dock repeat test `TEST_TOOL`, and a unit test for the existing per-tool `max_extrude_cross_section: 5.0`; docs, option example, config and tests |
| R263 | 2026-12-30 | `this entry` | Document the Orange Pi 4 Pro as one host option: `docs/host-setup.md` sections 5-8 (Armbian microSD write and first login, storage and CAN module checks, mainboard CAN node or bridge, stock SV08 and SV08 Max host notes), keep SV08/SV08 Max out of the intro and host tables, size the host for the YUDX load, mark AI-sourced host details unverified; docs only |
| R264 | 2026-12-30 | `this entry` | Correct PSU sizing to the fuse and scheduler ceiling: added 24 V supply 240 W / 10 A (Hydra) or 360 W / 15 A (four Micro 4 boards, two boards at a time), main fuse 10 A / 15 A, 14 AWG feed; Micro 4 generated scheduler set to `max_ramping 4`, `max_watts 200`, `hard_watts 220`; remove the 445 W nameplate and 500-600 W PSU wording from `wiring/README.md`, `docs/start.md`, the Micro 4 README, `configure.py` and the pages that repeated the old values; update `heat.test` Micro 4 case and tests |
| R265 | 2027-01-02 | `this entry` | Add `docs/cartographer-v4.md`, the optional Cartographer V4 eddy probe in place of the Omron on the Tool-Lite CAN bus: wiring (5 V/GND from the Tool-Lite BLTouch header, CAN_H/CAN_L in parallel, V4 terminator off), V4 USB-to-CAN firmware switch, Cartographer Klipper plugin, UUID lookup, config edits (`[probe]` and `PROBE_CALIBRATE` guard removed, `[mcu cartographer]`, `[cartographer]`, accelerometer, temperature sensor), and calibration; link it from `README.md`, `docs/hardware.md` and `wiring/README.md`; docs only, no config or macro change |
| R266 | 2027-01-02 | `this entry` | Expand `docs/cartographer-v4.md` into full steps: V4 mounts on the shared extruder toolhead (not a hotend tool), where the option fits in the ten steps, required `[bed_mesh] zero_reference_position`, and step-by-step scan calibration (`CARTOGRAPHER_SCAN_CALIBRATE`, `TESTZ`, `ACCEPT`, `SAVE_CONFIG`), optional touch calibration (`CARTOGRAPHER_TOUCH_CALIBRATE`) and Z offset (`SET_GCODE_OFFSET Z_ADJUST`, `Z_OFFSET_APPLY_PROBE`); replace the earlier incorrect `CARTOGRAPHER_CALIBRATE METHOD=manual` command; docs only |
| R267 | 2027-01-02 | `this entry` | Record that the Cartographer V4 has its own CAN UUID, different from the Tool-Lite UUID: add the commented `[mcu cartographer]` block with `<probe UUID>` to `mcu/toolhead-can.cfg.example`, the two-UUID note to `mcu/README.md`, a `cartographer` row to the `docs/parts.md` ID table, and the own-UUID warning to `docs/cartographer-v4.md`; no personal UUID stored; docs and example only |
| R268 | 2027-01-02 | `this entry` | Add `optional/cartographer_v4.cfg.example` (optional Cartographer V4 probe template: `[mcu cartographer]` with `__CARTOGRAPHER_CAN_UUID__`, `[cartographer]`, ADXL345 and commented LIS2DW blocks, temperature sensor, and the required edits); sync docs: `docs/files.md`, `docs/cartographer-v4.md`, `docs/glossary.md` (Cartographer V4, `[mcu cartographer]`, `[cartographer]`, template, placeholder), `docs/references.md` credit, `mcu/README.md` and `mcu/toolhead-can.cfg.example` use the same placeholder; template and docs only |
| R269 | 2027-01-02 | `this entry` | Host power and USB hub plan in `wiring/README.md`: Pi 5 power from the mainboard Raspberry Pi header (Spider V3.0 5 V 5 A, Octopus V1.1 5 V from the 8 A rail), Pi 5 USB current note, USB 2.0 hub for the Micro 4 boards (bus-powered is enough; data only) and a powered 5 V 2 A hub for a Mellow FLY-HDMI 5 screen, optional host and enclosure-fan loads in the 24 V sizing and a 600 W / 25 A shared supply rule (25 A main fuse, 10 AWG feed); `docs/parts.md` hub note follows; docs only, no personal build config stored |

---

## R140 — A section that names the removed board by `sensor_mcu` goes too (`Printer Config Converter/`, 2026-12-14)

Found by the full chain on a real stock config: the converted copy would not
start. `[temperature_sensor Toolhead_Temp]` carries `sensor_mcu: extra_mcu`, and
`extra_mcu` is the stock toolhead board the conversion removes. The section
names the board, not a pin on it, so the pin search never saw it, the section
stayed live, and Klipper stopped with `Unknown pin chip name 'extra_mcu'`.

- `convert_config.py` now reads `sensor_mcu:` (and `mcu:`) as another way to name
a removed board. Such a section is disabled with the board, in its report line
  and in the copy.
- `verify_copy` checks the same key before anything is written, so a section that
  would break the start is a named problem and not a silent leftover.
- One test covers the section from the SV08 snapshot.

Verified: on the SV08 snapshot, the section is now disabled and the conversion
report names it. The install loads in virtual Klipper with this fix (see R141).

Not verified: no hardware.

## R141 — A higher `min_temp` is not carried over the copy's cold floor (`configure.py`, 2026-12-14)

The same chain found the second fault. The SV08's extruder states `min_temp: 5`,
and the intake offered it as a stricter guard. The builder carried it, and the
copy then held `min_temp: 5` with `min_extrude_temp: 0`. Klipper keeps
`min_extrude_temp` at or above `min_temp`, so the copy stopped at start with
`Option 'min_extrude_temp' in section 'extruder' must have minimum of 5.0`.

- `configure.py` reads the copy's own `min_extrude_temp` and does not carry a
  `min_temp` above it. Raising both would silently change the cold latch
  decision the package makes on purpose.
- The build sheet and the console say why, in place of the looser-limit sentence:
  `min_temp 5 stayed 0 - Klipper refuses a min_extrude_temp below min_temp, and
  this copy keeps it at 0 so the latch E-moves work cold`.
- One test covers a donor with `min_temp: 5`.

Verified: 170 unit tests pass. The full chain on the SV08 snapshot loads: the
converted `printer.cfg` with the package installed as `yudx/` passes the changer
macro test and the heat-queue test in WSL2 `e6c3e65`.

Not verified: no hardware.

## R142 — The whole chain runs on every push (`Virtual Testing/`, `.github/workflows/`, 2026-12-14)

R140 and R141 were found by a run done by hand. The generated copies in CI never
see a converted file, so those two faults could come back and every push would
stay green until a tester found them again.

- `Virtual Testing/prepare_chain_test.py` runs the four steps a tester follows on
  one real stock config: `inspect_config.py` with `--folder`, `convert_config.py`
  with `--folder`, `configure.py --from-config` (which takes the folder from
  `machine.json`), then the install as `NAME/` beside the converted
  `printer.cfg`. It writes two test files and prints the command that loads them.
- It strips what mainline Klipper cannot load from this vendor snapshot, and says
  so: `[z_offset_calibration]`, `[probe_pressure]`, the `[gcode_shell_command]`
  sections, the `get_ip.cfg` include, and the start-up `BED_MESH_PROFILE
  LOAD=default` for a mesh the run does not have. A printer keeps its own fork and
  its saved mesh, so none of this is a package fault.
- A new CI step runs it and loads `chain.test` and `heat.test`, so a conversion
  fault fails the push.
- Two unit tests cover the script: the install layout and the faults above, and a
  refused folder name. `docs/files.md` and `Printer Config Converter/README.md`
  now say why a fork's plugin sections stay in your files and out of the test.

Verified: 172 unit tests pass. The script's install loads both test files in WSL2
`e6c3e65`, and the new CI step is green.

Not verified: no hardware.

## R143 — A third test build (`v0.1.2-test`, 2026-12-14)

The testers' download was cut before the folder choice, the snippet and the two
conversion fixes. A tester on it can convert a stock config and get a copy that
stops at start (R140, R141), so the download had to move to a build that carries
the fixes. The tag it names is frozen, as the rule says, and the two older tags
keep their zips for anyone already testing them.

- Tag `v0.1.2-test` on `afd2fce`, after the pages named it. Every page that a
tester reads now says `v0.1.2-test`: `README.md`, `docs/testers.md` (the zip
  link and the folder inside it), `maintainers/invite.md`, the hardware
  validation form, and the tag rule in `AGENTS.md`.
- The zip is `git archive` of the tag, so it is the whole tree at that commit:
  127 entries, 18 of them in `toolchanger/`, folder `yudx-klipper-0.1.2-test`.
  432773 bytes, attached to the release, and the download answers 200 with the
  same size.
- Release notes are short and say what changed since `v0.1.1-test`, what the
  build is not, and which issues are open. #5 is named as closed, not open.
- `docs/testers.md` now says the install folder may have another name, and that
  one name used everywhere is the only rule.

Verified: `gh release view` shows a pre-release with one asset of 432773 bytes;
`git rev-parse v0.1.2-test` is `afd2fce`; the zip's `docs/testers.md` names
`v0.1.2-test` and explains `--folder`. `v0.1.0-test` and `v0.1.1-test` still
exist with their own releases.

Not verified: nobody has downloaded and installed this build, and no hardware
exists here.

## R144 — An own-boards copy says how to add its dock LEDs (`layout_boards.py`, 2026-12-14)

A copy built with `--heater-board own` has `variable_led_layout: 'none'` and no
`[neopixel]` section, because the builder cannot see the LEDs on a board it was
not given. The note in the copy said only that there were none. A builder who
has RGBW dock LEDs had no next step.

- The note now names the shape to copy (`board-sets/mellow-micro4-x4/00_leds.cfg.example`,
  one `[neopixel dock_led_tN]` per dock on a free output) and the
  `variable_led_layout` value to set, `per_dock` or `two_in_series`.
- Nothing is guessed for a board the builder names: no pin, no address, no
  block is written for it.

Verified: a run with `--interface direct --heater-board own --own-boards
mcu/own-example.json` writes that note, `variable_led_layout: 'none'` and no
`[neopixel]` section; 172 unit tests pass.

Not verified: no hardware, and no own-board copy with LEDs was loaded.

## R145 — A fourth test build, because a zip is never replaced (`v0.1.3-test`, 2026-12-14)

`v0.1.2-test` was tagged before R144, so its zip tells an own-boards builder
only that there are no dock LEDs. The user asked to repair that zip. The zip
cannot be rebuilt under its own tag: two different files behind one download
link are two builds that no report can tell apart, and moving a tag would
rewrite history the test group already has.

- Tag `v0.1.3-test` on the R144 commit, after the pages named it. Nothing else
  changed since `v0.1.2-test`; `git diff` names `CHANGELOG.md`, `PROGRESS.md` and
  `layout_boards.py`, and `toolchanger/` is identical, so the install files in
  the two zips are the same.
- The zip is `git archive` of the tag: folder `yudx-klipper-0.1.3-test`, one
  pre-release asset, and the download answers 200 with the same byte count that
  was built.
- `v0.1.2-test`, `v0.1.1-test` and `v0.1.0-test` keep their tags, releases and
  zips for anyone already testing them, and every page now says which build the
  group is on.
- `mcu/README.md` gains the same hint as a page, so a builder already on
  `v0.1.2-test` finds it without downloading again. That is a page fix, which the
  rule sends to `main` rather than to a zip.
- `AGENTS.md` now says plainly what this entry records: never replace the zip.
  Two files behind one link are two builds nobody can tell apart.

Verified: the release shows one asset, the tag resolves to the commit that
carries R144, `toolchanger/` differs from no older zip, and 172 unit tests pass.

Not verified: nobody has downloaded this build, and no hardware exists here.

## R146 — The four Micro 4 boards can run on USB (`--heater-bus`, 2026-12-14)

Mellow's own flashing page makes the USB firmware the normal choice for a
Micro 4 with no CAN board hanging off it: "stable communication, simple
configuration". This package only offered the CAN daisy chain, so a builder who
wanted four USB paths through one hub had to write the four `[mcu]` blocks by
hand and hope the form was right.

- **`--heater-bus can|usb`** on `configure.py`. `can` is the default and writes
  `canbus_uuid: __HOTEND_x_y_CAN_UUID__` as before. `usb` writes
  `serial: __HOTEND_x_y_USB_ID__` for each of the four boards, a comment in the
  copy that names `/dev/serial/by-id/` and warns off `/dev/ttyACM0`, and the
  same for the copy's header, which used to say the blocks are CAN.
- **It is refused where it means nothing:** with `--heater-board hydra` or
  `own` the flag stops the run with what to do instead. The carriage board keeps
  its own choice; `--heater-bus usb` with a Tool-Lite still needs the adapter.
- **The rear IDs are now fillable with `--pin`.** This was a real fault, for
  the CAN form too: the four blocks are written by the builder rather than
  shipped, so `available_placeholders()` did not know the four names, and the
  build sheet told the builder to run `--pin HOTEND_1_2_CAN_UUID=...`, which the
  tool then refused as unknown.
- **A value is checked against its bus:** a 12-character UUID in a USB slot and
  a path in a CAN slot are both refused with the example the builder needs.
- **The build sheet** gains the bus, the hub line and the four ID blanks; the
  CAN adapter line now reads "none" for a USB rear build with no carriage
  board, because the rear boards no longer use it.
- **Pages:** the board set has a section "USB instead of CAN: one hub" (powered
  hub, one path per board, one firmware file for all four, cable length, no
  terminators, no bridge firmware); `docs/start.md` and `wiring/README.md` name
  the third choice beside the build letter; `docs/parts.md` adds the hub to what
  no box holds; `00_boards.cfg.example` shows the USB form.
- **CI:** a new step builds the Micro 4 set with `--heater-bus usb` and loads it.
  `Virtual Testing/prepare.py` now also turns a placeholder `serial:` line into
  `/dev/null`, or the harness would keep the blank.

Verified: 176 unit tests pass (four new). Locally in WSL2 `e6c3e65` the
`micro4-usb` copy loads: `run.test` and `heat.test` each report "All 1 test cases
passed", and its `00_config.cfg` holds four `[mcu HOTEND_x_y]` blocks with
`serial:` and one `[mcu toolhead]`. A quick run refused a UUID in a USB slot and
accepted one by `--pin`.

Not verified: no hardware. Nobody has plugged four boards into a hub, and
nothing here proves a hub powers them, that the paths stay put after a reflash,
or that USB timing holds at print speed. `test_klippy.py` exits 0 on an internal
error, so the new CI step checks the log line as well as the exit code.

## R147 — A USB hub for the four Micro 4 boards needs no supply of its own (2026-12-14)

R146 made a powered hub a requirement, and said a bus-powered hub shares the
host's port budget and drops out. Both sentences were wrong for this board. On
a Micro 4 the 12-24 V input feeds onboard 5 V and 3.3 V step-down regulators,
and those make the supply for the RP2040 and for its USB transceiver. Mellow
documents the 12-24 V input as the board's power and offers the USB firmware
for a board with no CAN toolhead. So the USB-C port carries data only, the hub
has almost no load, and a plain bus-powered hub is enough. A powered hub such
as the BTT K-Hub V1.0 works the same way and only adds headroom.

- **`board-sets/mellow-micro4-x4/README.md`:** the "USB instead of CAN" section
  now says the onboard regulators serve the MCU and the USB transceiver, and
  the hub item reads "Any USB 2.0 hub will do". The cable item keeps the rule
  that a charge-only cable has no data pairs.
- **`docs/parts.md`, `docs/start.md`, `wiring/README.md`:** the hub is a part you
  supply, not a powered part. No page asks for a 5 V supply on it any more.
- **The build sheet** and the `--heater-bus` help text say "one hub", and the
  copy's header comment adds that the link is data only because each board runs
  from its 24 V input.
- **The unit test** that reads the sheet follows the new wording.

`docs/validation.md` had no test for this build, so it gains step **1.1b**: four
`/dev/serial/by-id/` entries that match the copy, one that disappears and comes
back on the same path, and 2.1/2.2 run on one tool from each board. Stage 0 asks
for the four data cables, and the report form asks for the hub model.

Verified: the unit suite passes. Nothing here proves a bus-powered hub carries
four boards: no hardware exists in this workspace, and no board has talked
through any hub. Step 1.1b is the test that settles it.

## R148 — The USB cable note matches a 1 m run (2026-12-14)

The board set page stated the 5 m limit as if the build were near it. The real
run is about 1 m per board. The item now says four 1 m cables plus one short
host cable stay far inside the limit, and that only a board several metres from
the host makes CAN the better choice.

Documentation only: no code, no settings, no tag. `v0.1.3-test` and every older
tag stay as they are.

## R149 — A fifth test build, for the four Micro 4 boards on USB (`v0.1.4-test`, 2026-12-14)

`v0.1.3-test` was tagged before R146, so its zip has no `--heater-bus` flag: a
tester who wants the four rear boards on USB has to write the four `serial:`
blocks by hand. The user asked for a build the group can test that choice on.
That is a change to the settings, so it earns a new tag and a new file.

- Tag `v0.1.4-test` on the R149 commit, after the pages named it. Against
  `v0.1.3-test` the diff touches 19 files: `configure.py` (the new flag and the
  ID checks), `layout_boards.py` (the USB blocks), the board set pages,
  `docs/start.md`, `docs/parts.md`, `docs/validation.md`, the tests and CI.
  `toolchanger/` is unchanged, so the eight tool files are the same in both
  zips; the builder is what can write the USB form now.
- The zip is `git archive` of the tag: folder `yudx-klipper-0.1.4-test`, one
  pre-release asset, and the download answers 200 with the byte count that was
  built.
- The notes name the USB option and the hub correction in two bullets. They do
  not repeat the whole guide: that is `docs/testers.md`, which travels with the
  build.
- `v0.1.3-test`, `v0.1.2-test`, `v0.1.1-test` and `v0.1.0-test` keep their
  tags, releases and zips. Nothing under those tags was rebuilt or replaced.
- `README.md`, `docs/testers.md`, `maintainers/invite.md`, `AGENTS.md` and the
  hardware validation form now name `v0.1.4-test` as the build under test.

Verified: tag `v0.1.4-test` is on `ef3792d`; the release is a pre-release with
one asset of 442909 bytes; the download answers 200 with that byte count and
holds `yudx-klipper-0.1.4-test/` with `toolchanger/`, `configure.py` and a
`docs/testers.md` that names `v0.1.4-test`. The four older releases still show
their own single asset (229911, 418620, 432773 and 434784 bytes).
`toolchanger/` has no diff against `v0.1.3-test`.

Not verified: nobody has downloaded this build, and no hardware exists here.
The USB option has never carried four boards through a hub.

## R150 — All nine heater and carriage combinations in one table (`docs/start.md`, 2026-12-14)

The start page named the three heater boards and the three carriage answers, but
a builder had to join them in their head: which flags go with which pair, and
which page covers that pair.

- **A nine-row table**, after the four builds: heater board, carriage board,
  the flags to type, and the page that covers it. Rows 1-3 use
  `--heater-board own`, 4-6 the four build letters, 7-9 `--heater-board micro4`.
- One line under it says the Micro 4 rows may also add `--heater-bus usb`, and
  that this changes no row.
- No new page and no new flag: the table only joins what the pages already say.

Verified: all nine runs build a copy. The three `--toolhead-board usb` rows were
run with a `/dev/serial/by-id/` path and each writes one `[mcu toolhead]`; the
other six write none on direct wiring and one on a CAN board. Every row exits 2,
which is the normal end while pins or IDs are still blank.

Not verified: no hardware. `--heater-board own` was run with
`mcu/own-example.json`, not with a builder's own file.

## R151 — The main page names every option (`README.md`, 2026-12-14)

The first paragraph still described one Hydra and an optional toolhead board, as
if the four Micro 4 boards and the USB paths did not exist. A reader had to open
three pages to learn what the package can build.

- **The opening** now states the three choices: what heats the hotends (your own
  outputs, one Hydra, four Micro 4), what sits on the carriage (nothing, a CAN
  board, a USB board), and how each board reaches the host (CAN or USB).
- **"The nine combinations"** lists all nine with the flags to type.
- **"How each board reaches the host"** covers the Hydra, the four Micro 4
  boards, your own boards, the carriage board and the direct umbilical, and says
  when an adapter is needed.
- **"What changes with each choice"** puts fusing, dock fan, dock LEDs, firmware
  builds and pin source side by side.
- **"Components"** adds the heater board row and the adapter row.
- **"Every choice on the command line"** lists all 34 installer flags with their
  defaults, so the page no longer sends a reader to `--help` for the choice ones.
- The component table, the install step 4 example (a Micro 4 run) and the power
  budget line now match the four-board set. The old text said the set does not use
  `configure.py`; that was true before R132 and is wrong now.

Verified: every flag in the table is in `python configure.py --help`; the paths
and anchors the page links were read from the tree; 176 unit tests pass.

Not verified: I did not render the page on GitHub, so table layout is unseen. No
hardware exists here.

## R152 — The fat comes out of the pages (`README.md`, five pages, the changelog, 2026-12-14)

The package grew page by page for six weeks. Each page was right on its own, but
a reader met the same rule on three pages, and the changelog was 3,348 lines.

- **Six pages are shorter, with no step, command, pin, fuse, gauge or warning
  lost:** `docs/testers.md` 437 to 326, `board-sets/mellow-micro4-x4/README.md`
  650 to 489, `wiring/README.md` 426 to 341, `docs/bring-your-own-config.md` 307
  to 245, `docs/start.md` 339 to 301, `README.md` 387 to 400.
- **What came out** is repetition between pages, history asides ("before R146"),
  vendor text copied from Mellow, and the same promise made three times. A fact
  that belongs on another page is now one line and a link.
- **`docs/start.md` loses its own copy of the nine-combination table and the flag
  table.** Both now live on the front page; the pick-your-build page points
  there. One home per table, so the two cannot drift apart.
- **`README.md` gains "Start here":** a five-row table that sends a first-time
  user, a printer owner, a new-build owner, a reader who only wants the settings
  and a tester to their own first page.
- **`CHANGELOG.md` 3,348 to 489 lines.** R140 onward stay in the file with the
  full table; R23-R139 moved to `CHANGELOG-archive.md` as they stood, and its
  header says what it now holds. No entry was deleted or rewritten, and every
  revision number is still present across the two files (145 entries).

Verified: 195 relative links and their anchors resolve across every Markdown
file (script, 0 problems); the unit suite passes, 176 tests. Tracked lines fell
17,446 to 17,001: the changelog move keeps the same text, so the real cut is the
444 lines of user-facing pages.

Not verified: no page was rendered on GitHub, so table layout is unseen. No
hardware exists here. `docs/validation.md` was left alone on purpose: every line
of it is a step or an expected reading.

## R153 — The rest of the pages, the comment fat, and a fact check (2026-12-14)

R152 took the six largest pages. This pass took the other seventeen, the comments
in the shipped config and in the examples, and one dead helper.

- **Seventeen pages, 2,479 to 2,128 lines (14 percent):** `docs/validation.md`
  381 to 329, `docs/printing.md` 178 to 155, `conversion/README.md` 166 to 139,
  `docs/files.md` 164 to 158, `docs/interfaces.md` 147 to 111, `docs/host-setup.md`
  135 to 121, `mcu/README.md` 134 to 120, `docs/hardware.md` 128 to 124,
  `docs/macros.md` 125 to 107, `docs/first-change.md` 121 to 115,
  `docs/recovery.md` 120 to 74, `conversion/prebuilt-printer.md` 118 to 102,
  `docs/verify.md` 110 to 102, `integrations/README.md` 93 to 67, `docs/parts.md`
  89 to 76, `docs/references.md` 70 to 36, `docs/glossary.md` 200 to 192.
- **Config comments, 1,913 to 1,718 lines** across `toolchanger/01`-`07` and 500
  to 475 across the twelve `*.cfg.example` files. Comment text only: a script
  compared every config against `HEAD` with comments stripped and found no live
  line changed, apart from one reworded inline note in `optional/tool_X.cfg.example`
  whose settings are identical.
- **`configure.py` 2,013 to 2,006:** `row_extent()` was defined and never called
  anywhere in the repository, tests included. Nothing else in the five Python
  files was provably unused, so nothing else was touched.
- **Two stale statements found by the check and fixed:** `docs/files.md` said
  `CHANGELOG-archive.md` holds R1-R22 (it holds R1-R139 since R152) and its tree
  left out 12 tracked entries, now named; `docs/glossary.md` had a placeholder
  table row with three cells in a two-column table.

Verified after the trims: 199 relative links and anchors resolve (0 broken); the
34 flags on the front page are exactly the 34 `configure.py --help` prints; ten
settings the pages quote match the shipped values (`heater_watts` 48,
`max_ramping` 2, `max_watts` 100, `hard_watts` 115, idle 170, clearance 50, push
1, open 5, close 6, pitch 40); 96 macros are defined and every package macro the
pages name still exists; every file `docs/files.md` names exists; all nine
heater and carriage combinations build; the unit suite passes, 176 tests.

Not verified: no page was rendered on GitHub. No hardware exists here. The only
name the check could not place is `_TCH_ENSURE_GEAR_TEMP`, and it appears only in
an archived entry about the revision that added it.

## R154 — Every choice back on the tester page, and a test that keeps it there (2026-12-14)

R152 replaced the two layout tables on `docs/testers.md` with one pointer, to save
lines. That was a bad trade: a tester with the four Micro 4 boards opened the page
they were told to start from and found no row for their build, no step for the USB
hub, and no mention of the rear ID flags. The page is repaired, and the suite now
fails if it happens again.

- **`docs/testers.md`:** a 3 × 3 grid — three heater boards across three carriage
  answers — with the flags to type and the page for each. Step 2 gains the four
  boards' four 24 V branches, one 5 A fuse per board, 24 V dock fans and the hub.
  Step 3 splits the ID reading: one board at a time on CAN, in chain order, or all
  four on the hub on USB, with four `usb-Klipper_rp2040_...-if00` paths and the
  `HOTEND_1_2` … `HOTEND_7_8` names. Step 7 names `--heater-board micro4` and the
  `--pin HOTEND_1_2_CAN_UUID=` / `--pin HOTEND_1_2_USB_ID=` forms.
- **`docs/interfaces.md`:** a "Heater boards" part under the firmware reminder:
  four Micro 4 boards are four builds (`micro4-can.bin`, RX `gpio4`/TX `gpio5`;
  `micro4-usb.bin`), one file per board.
- **`conversion/README.md`:** one line that the heater board is still the
  builder's choice after a conversion, with a link to the nine combinations.
- **`docs/hardware.md`:** the dock-fan table now says the 24 V fans on the
  four-board set do not use the Hydra's 5 V rail or its voltage selector.
- **New `Virtual Testing/tests/test_docs.py`, seven tests:** every page that picks
  a build names the three heater boards; the tester page lists all nine
  combinations and the hub phrases; the front page lists exactly the flags
  `--help` prints; every relative link and anchor in the tree resolves; every
  revision in the table has an entry; the archive header matches.

That last test found a real gap: R130 and R131 sat in the revision table with no
entry anywhere. Both are now in `CHANGELOG-archive.md`, written from the code they
describe — the white channel on `SET_TOOL_LED` (`W=`, `led_w`, `led_white`) and the
removal of the unused `dock_sensor` stub from the eight tool files.

Verified: 183 unit tests pass (176 before, 7 new); every link and anchor resolves;
the flag table matches `--help`; all nine combinations build.

Not verified: no page was rendered on GitHub, and no hardware exists here. The
four-board USB path has still never carried a board.

## R155 — Pick your build runs in one order (`docs/start.md`, 2026-12-14)

The page had grown in layers. It opened with the machine questions, then asked for
the wiring, and only then named the three ways to heat the hotends — the largest
choice came third. Two headings promised tables that R152 had moved to the front
page, and three sentences contradicted each other.

- **The order is now the order of the decisions:** (1) what heats the hotends,
  (2) what sits on the carriage, (3) how each board reaches the host. Each has a
  short table with the flags and the page that owns it.
- **Then the nine rows**, all nine with their flags, then the four build letters
  as the shortcut they are, then the machine questions, one command per row, the
  seven pins, and the two ways in.
- **Three statements that did not make sense are gone:** "three more choices sit
  beside the build letter" listed the carriage, which the letter already
  decides; "the answers are also four letters" mixed the machine answers with
  the `--build` letters; and the build table's `Hydra` column read as a fixed
  part of every build.
- **The two headings that promised a moved table** are now "The nine
  combinations" and "Every flag", and each says where the table is.
- **Two new tests** in `Virtual Testing/tests/test_docs.py`: the nine rows are
  identical on `README.md` and `docs/start.md`, and the order table and the
  tester page are both numbered 1 to 12.

Verified: 185 unit tests pass (183 before, 2 new); every link and anchor
resolves; the nine combinations build.

Not verified: no page was rendered on GitHub. No hardware exists here.

## R156 — A sixth test build, so the zip carries the repaired pages (`v0.1.5-test`, 2026-12-14)

`v0.1.4-test` was tagged before R152-R155. Its `docs/testers.md` still tells a
tester to look for rows that had been removed from the page, so a tester who
unzipped it had no four-board steps. The pages on `main` were repaired; the zip
was not.

- **Tag `v0.1.5-test` on the R156 commit**, after the pages named it.
- **The settings are unchanged.** Against `v0.1.4-test` the diff touches pages,
  `CHANGELOG.md`, `PROGRESS.md`, `AGENTS.md` and the issue form only;
  `toolchanger/`, `mcu/`, `optional/`, `board-sets/`, `configure.py` and
  `layout_boards.py` are identical, so a tester on either zip runs the same
  config.
- **The zip is `git archive` of the tag:** folder `yudx-klipper-0.1.5-test`, one
  pre-release asset, and the download answers 200 with the byte count that was
  built.
- **The five older tags keep their releases and zips.** Nothing was rebuilt or
  replaced under any of them. The notes on `v0.1.4-test` gained one line saying
  its pages are older than `main` and where to read instead.

Verified: tag `v0.1.5-test` is on `6555eff`; the release is a pre-release with one
asset of 436459 bytes; the download answers 200 with that byte count; the zip's
`docs/testers.md` names `v0.1.5-test` and holds rows 7-9 for the four boards; the
five older releases still show their own single asset (229911, 418620, 432773,
434784 and 442909 bytes).

Not verified: nobody has downloaded this build, and no hardware exists here.

## R157 — Say which repository holds the machine (`docs/upstream.md`, 2026-12-14)

The pages described the settings and assumed the reader already knew where the
machine came from. A builder could not tell whether this repository ships STLs,
what the AliExpress kit contains, or why upstream's Klipper example has other
variable names. That is what made the guides read as if the work had no starting
point.

Read upstream before writing: `README.md`, `Gcode/Klipper/Readme.md`,
`macros.cfg`, `toolhead.cfg`, `tool_0.cfg`, `UPDATE.md` and the tree.

- **New page `docs/upstream.md`:** the machine
  ([dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer))
  against the settings (here); a table of the two ways to get the hardware — a kit,
  or print/CNC/SLS from upstream's files — and where each lives; the mechanism in
  five numbers; the name map (`_TOOLHEAD_CFG` is the same macro and most variable
  names are the same; `dock_fixed_to_gantry` becomes `dock_mount`; a dock row
  becomes `dock_origin` + `dock_pitch`); what is new here; the hall sensor status;
  and what this package will not do.
- **Two facts the pages had wrong or missing.** Upstream names **Voron 2.4** and
  **Voron Trident** as the machines it converts; `README.md` scope now says so.
  Upstream quotes **about 1 s** per change, while `docs/validation.md` 3.4 expects
  4-6 s at the shipped 60/120 mm/s — both are now on the same page, with the
  speeds that explain the difference.
- **`docs/start.md`, `docs/parts.md`, `docs/testers.md` (step 1) and `README.md`**
  (Start here, Scope, Reference guides) point at the new page, so the first
  question a builder asks — what do I build, and what do I download — has an
  answer before step 1.
- **New test** (`test_docs.py`): the page must name the repository, both source
  printers and three upstream variable names, and all four entry pages must link
  it.

Verified: 186 unit tests pass (185 before); every link and anchor resolves. The
name map was checked against upstream `Gcode/Klipper/toolhead.cfg` and this
package's `toolchanger/00_config.cfg`.

Not verified: upstream's kit contents and its 1 s figure were read, not measured.
No hardware exists here.

## R158 — Say what this repository is for: Klipper instead of RepRapFirmware (`v0.1.5-test` pages, 2026-12-14)

Upstream writes its G-code for RepRapFirmware. This repository exists because a
YUDX owner wants Klipper instead. The pages said "the Klipper side" but never
said that, so the reason for the whole package was missing.

Read upstream's RRF folder before writing: `tfree0.g`, `tpost0.g`, `offest.g`,
`disoffest.g`.

- **`README.md` line 3** now says it: the Klipper version of the YUDX changer, for
the same eight tools, latch and docks, and upstream ships G-code for another
firmware.
- **`docs/upstream.md` gains a map** from the four RRF files to the Klipper
macros: `tfree0.g` and `tpost0.g` become `PARK_TOOL` and `CHANGE_TOOL` in
`01_core.cfg`; `offest.g` and `disoffest.g` have no Klipper equivalent because
`SAVE_TOOL_OFFSET` stores one offset per tool in `save_variables`.
- **Three differences stated**, so a reader does not copy the wrong number: gear
  travel is 7-8 mm in the RRF files and 5/6 mm here (`variable_extruder_open_dist`,
  `variable_extruder_close_dist`); the RRF files zero all eight offsets after each
  change and Klipper does not; the RRF files write 180-220 °C into the change and
  this package uses per-tool standby with a 170 °C fallback.
- **The 1 s figure** is now attributed to upstream's RepRapFirmware build, where
it came from.
- **Test** extended: the page must name RepRapFirmware and the three RRF files.

Verified: 186 unit tests pass; every link and anchor resolves. The mapping was
read from upstream's files, not inferred.

Not verified: no RRF build was run, and no hardware exists here. The RRF files are
the T0 example only, so the per-tool numbers for T1-T7 were not compared.

## R159 — The display is a choice, and HelixScreen shows the eight docks (`docs/printing.md`, 2026-12-14)

Issue #4 said HelixScreen's per-dock filament panel might not appear on a
macro-based changer. Its own source says it does: it counts the extruder heaters
Klipper reports and names them `T0`, `T1`, ... This package reports eight
(`[extruder]` and `[extruder1]` to `[extruder7]`, each with a heater and a
thermistor), so the panel has eight docks to show. The old paragraph said the
panel could not appear, so it was wrong, not just uncertain.

- **`docs/printing.md`** gains `## The display: one of three screens`:
KlipperScreen, GuppyScreen and HelixScreen side by side, what each does per dock
  and which command sets the active spool. Spoolman is named as the one store all
  three read, so colour, material and weight left per dock come from one place.
- **`### HelixScreen`** states the count, the tool selector, the colour and
material of each dock's spool, and automatic spool switching at a tool change.
  It warns against installing `klipper-toolchanger`, which would take the `T<n>`
  names away from the macros here, and says to pick one owner of the mapping:
  HelixScreen, or `SET_TOOL_SPOOL`.
- **Two tests** keep it true: `[extruder]` and `[extruder1]` to `[extruder7]`
must each keep `heater_pin` and `sensor_pin` (the count the panel is built from),
  and the page must name the three screens and the spool commands.

Verified: 188 unit tests pass (186 before); every link and anchor resolves. The
detection rule was read in HelixScreen's source (`printer_discovery_parse.cpp`,
`klipper_extruder_naming.h`) and its filament pages, not guessed.

Not verified: no HelixScreen build was run, and no screen exists here. That the
panel draws and names the eight docks is what a tester must report on issue #4.

## R160 — Corrected what the three screens do (`docs/printing.md`, 2026-12-14)

R159 described three screens from a mix of sources. Each claim was then checked
against the screen's own source and docs: KlipperScreen v0.4.8, GuppyScreen
0.0.26-beta, HelixScreen v1.1.3.

- **GuppyScreen** has no tool selector, and its extruder panel is fixed to
  `[extruder]` (T0); the table said "one per extruder". It also needs 64-bit
  Raspberry Pi OS.
- **KlipperScreen and GuppyScreen** have one spool for the whole printer, not a
  spool per dock. The table said "set by hand" for each dock. It now says there
  is no per-dock picker, the spool comes from `SET_TOOL_SPOOL`, and the panel of
  either screen shows it as the active spool.
- **HelixScreen** does not switch the active spool on this machine. Its source
  scans each `Tn` template for the word `SET_ACTIVE_SPOOL` without running it,
  so the `SET_ACTIVE_SPOOL` line inside this package's `Tn` macros makes the
  macros the owner, even with `variable_spool_id` at `None`. The advice to leave
  `variable_spool_id` at `None` and let HelixScreen switch the spool was wrong
  and is gone: `SET_TOOL_SPOOL` sets the active spool for each `Tn`, and linking
  the spools in HelixScreen shows their colour and material.
- **KlipperScreen** keeps its tool selector for all eight extruders, and updates
  its spool display from Moonraker when `Tn` sets the spool.
- **`KNOWN_LIMITS_ISSUES.md`** issue 3 no longer says the panel appears only for
  changers it recognises. It asks the tester for the panel, the colour per dock
  and the active spool.

Verified: unit tests pass; one new doc test fails if the page again promises
that HelixScreen switches the spool, or that GuppyScreen has a tool selector.
Sources: `panels/spoolman.py`, `panels/extrude.py` and `ks_includes/printer.py`
in KlipperScreen; `src/extruder_panel.cpp` and `src/spoolman_panel.cpp` in
GuppyScreen; `src/printer/macro_param_cache.cpp` and
`src/printer/filament_accounting.cpp` in HelixScreen.

Not verified: no screen was run. The source says what each one does; a tester
must report from a real display on issue #4.

## R161 — The display choice is KlipperScreen or HelixScreen (`docs/printing.md`, 2026-12-14)

GuppyScreen's extruder panel is fixed to the first extruder, so on this
eight-tool changer it can neither select nor heat T1 to T7. R160 corrected the
claim; this revision removes the option.

- **`docs/printing.md`** is `## The display: one of two screens`: a two-column
  table, no GuppyScreen paragraph, no GuppyScreen link. KlipperScreen keeps the
  eight-tool selector and HelixScreen keeps the per-dock colour view.
  `SET_TOOL_SPOOL` sets the active spool for both.
- **Two doc tests** hold it: the page must name KlipperScreen and HelixScreen,
  and no page under `docs/` or `README.md` may name GuppyScreen.
- **`PROGRESS.md`** records the two-screen choice and the test count.

Verified: 190 unit tests pass (189 before). `CHANGELOG.md` and
`CHANGELOG-archive.md` keep GuppyScreen in the older entries, because this file
records what was true at the time.

Not verified: no screen was run. What each screen shows is read from its source.

## R162 — Documentation gaps from a whole-package review (`docs/`, `README.md`, the issue form, 2026-12-14)

A read of every page against every other page and against the code found places
where a tester could be sent the wrong way.

- **`docs/testers.md`** defines the eight milestones that the report form asks
  for, with the step mapping; step 3 no longer says the host setup installs
  Katapult, and step 11 gives the per-board fuse figure.
- **The report form** asks which heater board was used, and makes the Hydra
  revision optional.
- **`README.md`** Install points at the release zip, with the `main` ZIP as the
  second route.
- **`docs/hardware.md`** says once that the hall sensor is not implemented, in
  the same words as the other pages, and names
  `optional/calibration.cfg.example`.
- **The optional files** give one enable instruction: copy into the install
  folder, or one `[include]` line, not both.
- **`scenarios.py`** states 46,080 cross-product cases, and the `TEST_DOCK`
  refusals are listed in the order the code gives them.

Verified: 190 unit tests passed, every link and anchor resolved, and CI ran green
on the push. Docs only: no setting changed and no tag moved.

## R163 — The front page chooses a board, and each heater way has one home (`README.md`, `docs/start.md`, `docs/testers.md`, `wiring/`, `board-sets/`, 2026-12-14)

The repository had grown to the point where the same choice was explained on
four pages, and a reader could not tell which page owned it.

- **`README.md`** is rebuilt in the order a builder decides: what heats the
  hotends, what sits on the carriage, how each board reaches the host. Each board
  choice now has a "Choose it if" row with what it costs, so the Hydra, the four
  Micro 4 boards, your own outputs, direct wiring, the Fly Tool-Lite and USB are
  explained rather than listed.
- **Each heater way has one page.** `board-sets/pulsar3d-hydra/README.md` is new:
  pins, CAN header, 5 A heater fuse, USB and firmware. The Micro 4 page keeps its
  own detail. `wiring/README.md` is now heater-independent: the three schemes,
  the carriage board, the adapters, fusing, grounding and termination.
- **One nine-combination table.** It lives on the front page; `docs/start.md`
  links to it and keeps only the machine questions, the four build letters and
  the command. `docs/testers.md` keeps its layout table and links to both board
  pages instead of repeating their wiring.
- **The reference list** is grouped by task: start, boards and wiring, install
  and convert, test and calibrate.
- **Tests:** the front page must still list nine rows, the pick page must point
  at that table and not copy it, both heater pages must be linked, and the front
  page must say why to choose each board.
- **`docs/interfaces.md` and `docs/testers.md`** point at the two board pages for
  the fuse, firmware and wiring detail instead of repeating it.

Verified: 193 unit tests pass (190 before), every link and anchor resolves.

Not verified: no page was read in a browser, and nothing here ran on a printer.

## R164 — Every heater board is USB, and the Fly Tool-Lite is the only CAN device (`configure.py`, `mcu/`, every page, 2026-12-15)

The package offered four `[mcu]` arrangements and nine heater-and-carriage
combinations, and most of them put a heater board on CAN. That is not what a
builder needs: the heater boards do not move, so a USB cable reaches each one, and
CAN earns its place only on the carriage, where four wires replace seven.

- **The Hydra is a USB board.** `[mcu Hydra]` holds `serial:
  /dev/serial/by-id/__HYDRA_USB_ID__`; its CAN form, the `PB8/PB9` firmware build
  and `--hydra-bus` are gone. CI builds the STM32F446 dictionary with
  `CONFIG_STM32_USB_PA11_PA12=y` for it.
- **The four Micro 4 boards are USB boards.** `[mcu HOTEND_1_2]` …
  `[mcu HOTEND_7_8]` hold `serial: __HOTEND_x_y_USB_ID__`, four paths through one
  USB 2.0 hub. `--heater-bus` is gone; the USB form is the only form. Their
  firmware is the USB build, and `prepare_virtual.py` reduces each block to
  `serial: /dev/null`.
- **The Fly Tool-Lite CAN is the only CAN device.** It stays exactly as it was:
  1,000,000 baud, `canbus_query.py can0`, 120 Ω at the two ends of that one link,
  reached through a BTT U2C, a Mellow FLY-UTOC-1, or the mainboard's own CAN port.
  `--toolhead-board none|tool-lite` is the whole choice; `can`, `flylite` and
  `fly-lite` remain as old names for `tool-lite`.
- **Two builds, not four.** `--build a` is direct wiring, `--build b` is the Fly
  Tool-Lite. `--interface`, `--heater-bus` and `--hydra-bus` are removed, so the
  command line has one answer per board. The six heater-by-carriage combinations
  replace the nine.
- **Your own boards follow the same rule.** `mcu/own-example.json` and the JSON
  default name `<NAME>_USB_ID`, and a rear ID that is not a `/dev/serial/by-id/`
  path is refused before anything is written.
- **`mcu/` is two examples, not four.** `toolhead-can.cfg.example` (Hydra on USB,
  Tool-Lite on CAN, the shipped copy) and `direct.cfg.example` (no carriage board)
  replace `canbus.cfg.example`, `usb.cfg.example` and `mixed.cfg.example`, which
  are deleted; `00_config.cfg` ships with the two shipped blocks active.
- **Every page says the same thing.** The front page has two choices and six
  combinations; `docs/start.md` has the two builds; `docs/testers.md` has the 3 × 2
  layout table and the USB ID steps; `wiring/README.md` has two schemes instead of
  three; both board pages, `docs/interfaces.md`, `docs/host-setup.md`,
  `docs/parts.md`, `docs/verify.md`, `docs/recovery.md`, `docs/files.md`,
  `docs/glossary.md`, `docs/hardware.md`, `docs/validation.md`, the conversion
  pages, the converter page, `Virtual Testing/README.md` and the issue form were
  read line by line for the old model.
- **The harness follows.** `prepare_layouts.py` takes `--toolhead-board
  {tool-lite,none}` and writes 20 matrix cases, `scenarios.py` writes 40 and states
  15,360 for the full cross product, and `prepare.py` reduces a USB ID to
  `/dev/null` like a CAN UUID before it.

Verified: 192 unit tests pass in this checkout, including the link and anchor
check on every page and the flag table against `--help`. The copies this run
wrote were read: the Hydra copy has one `serial:` block and a `canbus_uuid:` only
for the Tool-Lite, the Micro 4 copy has four `serial:` blocks, and the direct copy
has no `[mcu toolhead]` and no `toolhead:` pin.

Not verified: no hardware and no tester report, so nothing here was seen on a
printer, and no tag moved. `v0.1.5-test` stays the build testers download; the new
pages reach them on `main`, not in that zip.

## R165 — The tester page states what the download really ships (`docs/testers.md`, `README.md`, 2026-12-15)

`docs/testers.md` said the `v0.1.5-test` download had every heater board on USB,
with CAN only for the Fly Tool-Lite. The zip does not: its `00_config.cfg` ships
`[mcu Hydra]` with `canbus_uuid: __HYDRA_CAN_UUID__`, the four Micro 4 boards
reach the host on one CAN chain unless `--heater-bus usb` is passed, and its
`configure.py` still takes `--interface`, `--hydra-bus` and `--heater-bus` and the
build letters `a` to `d`. A tester who read the page and then opened the zip found
a different machine.

- **Two new blocks at the top of the page.** "What the download really contains"
  gives the zip's five settings in a table, starting with the Hydra's
  `canbus_uuid:` line. "What the USB-only layout is, and where it lives" says that
  layout is on `main`, lists its two flags, and says plainly that no test build
  carries it yet: it reaches testers in the next build cut from `main`.
- **The layout table is marked as the `main` layout**, and a paragraph under it
  gives the zip's extra flags: `--hydra-bus usb`, `--build c`/`d` and
  `--heater-bus usb` are what move that build's Hydra and Micro 4 boards to
  `serial:`.
- **Step 3 splits the two builds.** The zip's Hydra takes CAN firmware and needs
  a UUID; on `main` every heater board takes USB firmware. That is the only place
  in the step where they differ.
- **`README.md`'s tester banner** adds one sentence: the zip still ships the Hydra
  as a CAN board, and the USB-only layout reaches testers in the next build.

Verified: 192 unit tests pass in this checkout, including the link and anchor
check and the phrases the tester page must keep. The two new tables were read in
the source file.

Not verified: no page was read in a browser, nothing here ran on a printer, and no
tag moved. `v0.1.5-test` still ships the CAN Hydra, so the next build cut from
`main` is the first with the USB-only layout.

## R166 — "Start here" instead of "For testers", and a build that matches (`docs/getting-started.md`, every link, `v0.1.6-test`, 2026-12-15)

The repository is for everyone who builds this changer, but its only way in was
called "For testers", and the newest download did not match the pages. A reader
with no test group, or with a Hydra already wired for CAN, first had to work out
which page and which zip they were holding.

- **The page is `docs/getting-started.md`, titled "Start here".** The twelve steps
  are unchanged and still in build order; the frame around them is new. It names
  the newest release, says every heater board is on USB, keeps CAN for the Fly
  Tool-Lite alone, and keeps one honest line: nothing here has run on a physical
  printer yet.
- **The two test-window blocks are gone.** R165 added a table of what
  `v0.1.5-test` carried and a second block about `main`, because the two differed.
  R164's wiring is a released build now, so both blocks are stale. The page speaks
  about one build again, and step 3 has one firmware rule again.
- **Every link, message and test follows.** The `README.md` banner says "New here?
  Start here"; the order table, the install step and twelve cross-links point at
  the new page; the issue form's link and wording changed; `configure.py` writes
  the new page in its build sheet; `maintainers/invite.md` and
  `Virtual Testing/KNOWN_LIMITS_ISSUES.md` name it too; two test names lost the
  word "tester".
- **The build is `v0.1.6-test`, tagged on this commit.** R164 made every heater
  board a USB device, but no release carried it, so the newest download still
  shipped a CAN Hydra. This build is the first whose zip matches the pages.
- **The zip is `git archive` of the tag:** folder `yudx-klipper-0.1.6-test`, one
  pre-release asset of 450552 bytes, and the download answers 200 with that byte
  count. Inside the zip the Hydra block is `serial: __HYDRA_USB_ID__`,
  `docs/getting-started.md` is present and `docs/testers.md` is gone.
- **The six older tags keep their releases and zips.** Nothing was rebuilt or
  replaced under any of them.

Verified: 192 unit tests pass in this checkout, including the link and anchor check
on every page and the phrases the entry page must keep. CI ran green on `c4ddd0d`
(run 49438335038), one job `test-klippy`.

Not verified: no page was read in a browser, and nothing here ran on a printer.

## R167 — The four settings faults fixed, and the `v0.1.7-test` build (`toolchanger/`, `optional/`, `Virtual Testing/`, 2026-12-15)

R162 found four faults in the settings and could not close them with a docs fix.
R166 shipped the USB-only wiring without them. They are fixed now, and this
commit is tagged `v0.1.7-test`.

- **(a) The latch moves in relative E.** `_TOOLCHANGER_DOCK_LOAD_TOOL` now sends
  `M83` before its E moves and puts back the slicer's mode: `M82` only when
  `printer.gcode_move.absolute_extrude` was set. Klipper starts with absolute E
  and `G90` does not change it, so on an `M82` slicer the old `G0 E-1.5` went to
  E = -1.5, a jump by the whole E position. The harness reproduces it: `G92 E500`,
  `M82`, `CHANGE_TOOL TOOL=1` failed with "Extrude only move too long (-505.000mm
  vs 101.000mm)" before the fix and passes after. `Virtual Testing/yudx.test` now
  carries those three lines.
- **(b) The docked tool cools unless it is next.** `_TCH_POST_DOCK_COOL` read
  `order.index(current)`, which returns the first visit of a repeated tool, so a
  revisit kept the wrong docked tool hot. It now reads the `order_pos` cursor that
  `_TCH_PREHEAT_NEXT` advances, and the comment on `variable_order_pos` says what
  the cursor is. Rendered for the revisit order 0,1,2,1 with T2 docked: the old
  template answered "kept at print temp", the new one "idle at 170.0C".
- **(c) A ninth tool gets its pressure-advance slot.** `SET_TOOL_PA` saves
  `variable_pa_t<n>` in `[gcode_macro _TCH_PA]`, which lists `pa_t0` to `pa_t7`,
  so tool 8 failed on an unknown variable. `optional/tool_X.cfg.example` now says
  to add `variable_pa_t8: 0.0` there before the first `SET_TOOL_PA`.
- **(d) The toolhead hall sensor is shown.** `optional/hall_sensors.cfg.example`
  gains a commented `[gcode_button toolhead_hall_sensor]` section and the note
  that `_TOOLHEAD_CFG.has_hall_sensor: True` demands it.
- **Five tests** in the new `Virtual Testing/tests/test_config.py` guard the four
  fixes. The entry page's list of example blanks names the new
  `__TOOLHEAD_SENSOR_PIN__`.

- **The build is `v0.1.7-test`, tagged on this commit:** folder
  `yudx-klipper-0.1.7-test`, one pre-release asset of 453993 bytes, and the
  download answers 200 with that byte count. The seven older tags keep their
  releases and zips. It was cut before the pages named it: the pages inside this
  zip still say `v0.1.6-test` (fixed on `main` right after), so the zip's own step
  4 points at the previous download.

Verified: 197 unit tests pass (192 before). In the virtual harness with the
fixes, `yudx.test` and `heat.test` pass, and the fault (a) scenario failed before
the fix and passed after; fault (b) was checked by rendering the macro template
in both versions. CI ran green on `63bc138` (run 49441211424), one job
`test-klippy`.

Not verified: no printer and no hardware. A green harness still cannot show a
heater heating or a dock latching.

## R168 — The `v0.1.8-test` build, with pages that name it (`README.md`, `docs/getting-started.md`, `maintainers/invite.md`, `v0.1.8-test`, 2026-12-15)

`v0.1.7-test` was tagged on `63bc138` before the pages named that build, the way
earlier builds were tagged after the bump. Its zip is the four settings fixes,
but the pages inside it still say `v0.1.6-test`, and its step 4 links the
previous zip. A reader who unzipped it would be sent back a build.

The user chose to leave `v0.1.7-test` as published and cut the next build rather
than move a tag. So:

- **The pages name `v0.1.8-test`:** the front page banner, order table and install
  step, the entry page's first paragraph and step 4, and the invite.
- **`v0.1.8-test` is tagged on this commit**, after the bump, and its zip matches
  its own pages: folder `yudx-klipper-0.1.8-test`, one pre-release asset of 454721
  bytes, download 200 with that count. Inside the zip the entry page names
  `v0.1.8-test` and links the `v0.1.8-test` zip, and `01_core.cfg` carries the
  latch `M83` fix.
- **`v0.1.7-test` and the seven older tags stay** as published, each with its own
  zip. No tag moved and no zip was rebuilt.

Verified: 197 unit tests pass, including the link and anchor check. CI ran green
on `8187832` (run 49442237059), one job `test-klippy`. `v0.1.6-test` (450552
bytes) and `v0.1.7-test` (453993 bytes) still show their own single asset.
`7bc15e7` records this tag and run in `CHANGELOG.md` and `PROGRESS.md`.

Not verified: no printer and no hardware.

## R169 — Micro 4 fuses, bus bar, USB hub and USB-only flashing (`board-sets/mellow-micro4-x4/README.md`, `wiring/README.md`, `docs/`, `README.md`, `PROGRESS.md`, `37b3379`, 2026-12-14)

Raises the Micro 4 branch fuse from 5 A to **7.5 A or 10 A per board** at 24 V and
adds the 4-channel automotive fuse block, V+/V- bus bar wiring, the retrofit
ground jumper, USB hub guidance and a USB-only flashing guide (a Micro 4 never
flashes over CAN). Updates the Micro 4 power budget, `docs/interfaces.md`,
`docs/verify.md`, `docs/getting-started.md` and the README comparison tables;
Hydra was already USB-only. No settings changed and no tag moved.

Verified: CI run `49449040488` is green on this commit; it is the last green run
before the red gate in R170-R183.

## R170 — PSU sizing for retrofit and new builds (`wiring/README.md`, `board-sets/`, `docs/`, `PROGRESS.md`, `d1f8f13` `5a02f8e`, 2026-12-14)

Adds PSU sizing for adding YUDX to an existing printer (nameplate vs
scheduler-limited draw, spare-capacity check, add a dedicated supply if needed)
and for a new build (800 W-1000 W at 24 V), with Hydra vs four Micro 4 option
tables and cross-references from both board-set pages and the start page. Both
commits carry the R170 label and are one revision.

No settings changed and no tag moved. CI failed at the Unit tests step on this
push and stayed red through R183 (see R184 for the repair and green run).

## R171 — AC vs DC bed heater in PSU sizing (`wiring/README.md`, `docs/getting-started.md`, `docs/verify.md`, `PROGRESS.md`, `9e35230`, 2026-12-14)

Adds the bed heater type as a PSU variable: AC mains bed draws 0 A from the 24 V
PSU; DC 24 V bed draws 8.3-12.5 A for 200-300 W. Splits recommendations to
800 W-1000 W for a DC bed and 500 W-600 W for an AC bed, and updates the
how-to-choose table and verification notes. No settings changed; CI red.

## R172 — Bus bar, grounding and per-component wiring (`wiring/README.md`, `board-sets/mellow-micro4-x4/README.md`, `PROGRESS.md`, `bed2ed9`, 2026-12-14)

Expands `wiring/README.md` with bus bar sizing and slots, per-component fuse and
wire tables for Hydra, four Micro 4, the Fly Tool-Lite, U2C/UTOC-1 adapters and
the USB hub, single-ground-reference rules, component wiring diagrams and the
power-on sequence. The duplicated Micro 4 fusing/bus bar/USB hub sections become
cross-references. No settings changed; CI red.

## R173 — Wire gauge correction (`wiring/README.md`, `PROGRESS.md`, `984992a`, 2026-12-14)

Corrects the oversized wire gauge table: PSU feed 10 AWG, Hydra branch 16 AWG,
Tool-Lite 18 AWG, U2C 22 AWG, USB hub 18 AWG. Adds the note that voltage drop,
not ampacity, governs 24 V runs over about 2 m. No settings changed; CI red.

## R174 — Single 15 A AC circuit and per-component power (`wiring/README.md`, `PROGRESS.md`, `2e27b39`, 2026-12-14)

Adds the single-15 A AC circuit section: per-component live draw, retrofit vs
new build scenarios, the powered USB hub jack warning (do not wire 24 V into a
5 V/12 V hub jack), U2C pass-through vs UTOC-1 power distribution, and the note
that branch fuses and PSU capacity limit the build before the wall circuit does.
No settings changed; CI red.

## R175 — Universal AC power requirements (`wiring/README.md`, `PROGRESS.md`, `052f3e8`, 2026-12-14)

Adds AC current tables for 120 V/60 Hz and 230-240 V/50 Hz, circuit breaker
headroom for 10 A, 15 A, 16 A and 20 A, and retrofit/new-build sections with AC
bed draw. No settings changed; CI red.

## R176 — AC bed heater scenarios (`wiring/README.md`, `PROGRESS.md`, `64fabc2`, 2026-12-14)

Adds 750 W and 1000 W AC bed heater rows for Micro 4 and Hydra to the universal
AC table (up to about 12.4 A at 120 V) and updates breaker headroom. No settings
changed; CI red.

## R177 — Additional AC loads and all voltage/plug types (`wiring/README.md`, `PROGRESS.md`, `fd6133e` `1c8f722` `c371fab`, 2026-12-14)

Removes the impossible DC+AC bed heater row, adds LED lighting, chamber heater,
air scrubber, host PC and monitor loads with complete system scenarios, and
rewrites the universal AC section for 120 V/60 Hz, 240 V/60 Hz, 230 V/50 Hz and
240 V/50 Hz, including the worst case (~17.7 A at 120 V, requiring 20 A). The
three commits carry the R177 label and are one revision. No settings changed;
CI red.

## R178 — Power prerequisites and build-sheet power block (`docs/start.md`, `configure.py`, `9c4acb1` `cafe8c9`, 2026-12-14)

Adds the fuse and PSU prerequisite section to Pick your build, and adds the
`Power and fusing` block to `BUILD_SHEET.txt` (board, fuse, heater budget,
carriage block, PSU sizing). The block mislabelled own boards as Micro 4 and
kept a stale 5 A line; R185 fixes it. No settings changed; CI red.

## R179 — Example configs and user config guide (`Printer Config Converter/examples/`, `Printer Config Converter/my_printer/README.md`, `docs/adding-your-printer-config.md`, `Printer Config Converter/README.md`, `b7ba41d` `6b6aa2e`, 2026-12-15)

Adds `example_prebuilt_printer.cfg` and `example_new_build.cfg`, the `my_printer/`
README and the user config guide. The guide duplicates
`docs/bring-your-own-config.md`; its wrong example filename and command path are
fixed in R184, and the duplicate is removed there. Both commits carry the R179
label. No settings changed; CI red.

## R180 — Guide links, then consolidation (`README.md`, `docs/getting-started.md`, `docs/adding-your-printer-config.md`, `docs/bring-your-own-config.md`, `Printer Config Converter/README.md`, `de16b05` `dfded6f`, 2026-12-15)

Links the user config guide from README and Start here, then deletes the
duplicate guide and merges the backup warning into `docs/bring-your-own-config.md`.
The guide is re-added in R182 and removed again in R184. Both commits carry the
R180 label. No settings changed; CI red.

## R181 — Documentation simplification rewrite (`docs/`, `wiring/README.md`, `board-sets/`, `docs/offset-calibration.md`, `PROGRESS.md`, `298ce13` `1d44642` `53f4912`, 2026-12-15)

Commit messages label these commits R178, but they landed after R180; by git
order they are R181. Rewrites the start, hardware, interfaces, printing,
validation and verify pages, trims `wiring/README.md` from 806 to 118 lines
(dropping R169-R177 safety detail and headings), adds `docs/offset-calibration.md`
and changes the board-set pages. Nine `test_docs.py` tests and 20 links/anchors
break; CI stays red at Unit tests until R184 repairs them. No settings changed;
no tag moved.

## R182 — Re-add the user config guide (`docs/adding-your-printer-config.md`, `75dfe3b`, 2026-12-15)

Adds back the 321-line guide deleted in R180. The commit message says it also
updates the start pages and examples, but the diff only adds that file. CI red
(9 doc-test failures on `75dfe3b`); R184 removes the duplicate again.

## R183 — Review record (`PROGRESS.md`, `ab0ac91`, 2026-12-15)

Records the review of `75dfe3b`: CI red since R170, 9 doc-test failures, 20
broken links/anchors, the duplicate guide, and the build-sheet own mislabel;
`PROGRESS.md` trimmed from 346 to 213 lines. No docs or settings changed; CI red.

## R184 — Restore docs and links, fix doc tests and duplicate guide (`README.md`, `docs/`, `wiring/README.md`, `board-sets/`, `Printer Config Converter/`, `e1bee48`, 2026-12-15)

Rebuilds `docs/getting-started.md` as the 12-step flow with Hydra and Micro 4
flashing and the Tool-Lite CAN build settings, rebuilds `docs/start.md` around
the front-page table and board pages, restores the detailed `wiring/README.md`
without its duplicate sections, fixes 20 broken links/anchors and both missing
board images, corrects printing spool, hardware offset, interface firmware,
validation fuse/tool-state and verify wording, deletes the duplicate guide and
fixes the example filename/path. With R185, 198 unit tests pass and CI run
`49490161727` is green on `51539ff`. No tag moved and no zip rebuilt.

## R185 — Build-sheet power block for each variant (`configure.py`, `Virtual Testing/tests/test_heater_boards.py`, `51539ff`, 2026-12-15)

Fixes the R178 build-sheet block: own boards no longer say Fly Micro-4 or carry
the Micro-4 fuse text; Micro 4 no longer claims 16 A exceeds a 5 A per-board
fuse; the USB note matches the board count; and mains guidance covers 120 V and
230 V. Adds a unit test covering Hydra, Micro 4, own and Tool-Lite blocks. 198
tests pass; CI run `49490161727` is green with R184.

## R186 — Record the repair and green CI (`PROGRESS.md`, `f129129`, 2026-12-15)

Records the docs repair, build-sheet fix and CI run `49490161727` in
`PROGRESS.md` (143 lines). CI run `49490565724` is green on `f129129`. No
settings changed; no tag moved.

## R187 — Record the post-R168 revisions (`CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

Adds the R169-R187 table rows and entries in git order, groups commits that
shared a provisional label, records the R178-labelled simplification commits as
R181, and closes the revision-record item in `PROGRESS.md`. Frozen tags and zips
are untouched. Verified: 198 unit tests pass locally; CI follows this docs-only
push.

## R188 — Conversion branch, backup folder and converter guidance (`docs/getting-started.md`, `docs/bring-your-own-config.md`, `README.md`, `docs/upstream.md`, `docs/verify.md`, `conversion/README.md`, `Printer Config Converter/README.md`, `Printer Config Converter/my_printer/README.md`, `Printer Config Converter/convert_config.py`, `Printer Config Converter/check_conflicts.py`, `Printer Config Converter/inspect_config.py`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `2851f11`, 2026-12-15)

Adds `Choose your path` to Start here, with an existing-printer conversion branch
before steps 5-6. The branch, the converter guide, the front page, the
verification page and the converter README now share one flow: back up the
original configs to a chosen folder outside the repository (for example
`~/Desktop/yudx-printer-backup`), copy the config and every included `.cfg`
file into `my_printer/`, inspect, convert a separate copy, run `configure.py
--from-config`, then install the converted copy. The converter report now says
the original is untouched, shows how to uncomment a needed block by removing
`# ` from every line, says not to restore the stock toolhead MCU, extruder,
probe or fans because YUDX supplies the new toolhead design, and points to
`check_conflicts.py`, `configure.py --from-config` and the shared guide.

Researched upstream `dumplinglab/YUDX-tool-changer`: its Klipper example ships
`tool_0.cfg`, `tool_1.cfg` and a template, while this package ships all eight
hotend files `tool_0.cfg` through `tool_7.cfg` and their macro variables
(`_VARS_Tn` and `Tn`). The upstream comparison page now maps every compatible
upstream macro variable and notes the new variables. Plugin sections such as
`gcode_shell_command`, `probe_pressure` and `z_offset_calibration` stay in the
converted copy when they do not use a removed board. No frozen tag or zip moved.

Verified: 201 unit tests pass locally, including new guards for the conversion branch and report text. CI run `49496785312` is green on `2851f11`; frozen tags and zips are untouched.

## R189 — Example conversion verification and repairs (`configure.py`, `Printer Config Converter/convert_config.py`, `Printer Config Converter/inspect_config.py`, `Printer Config Converter/README.md`, `Printer Config Converter/my_printer/README.md`, `docs/bring-your-own-config.md`, `docs/verify.md`, `conversion/README.md`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `f6c0b71`, 2026-12-15)

Runs the documented conversion branch on both included example configs
(`example_prebuilt_printer.cfg` and `example_new_build.cfg`) and repairs the
mismatches it found. Both examples inspect as `ready`; the converter now
disables stock `[heater_fan]` and `[heater_fan hotend_fan]` sections as replaced
by `[fan_generic hotend_fan]` (the prebuilt example removes 8 sections, the new
build 7). `inspect_config.py` lists both stock fan names as removed and suggests
`HOTEND_FAN_PIN` from either section's `pin`, so both examples fill every pin
and exit 0 with all eight tool files `tool_0.cfg`-`tool_7.cfg`. `BUILD_SHEET.txt`
now links the real Start here step 8 anchor `#8-find-where-the-docks-are` (the
old `#step-by-step` anchor did not exist), makes `Z=` optional for
`flying_gantry`, says the converted copy already has the include line, and
matches Start here steps 8, 10, 11 and 12. Docs and the configure success message
use the same fan names and include wording. The build-sheet guard test now
checks the real anchor and step lines, and a new test covers both stock fan
names. No settings file, tag or zip changed.

Verified: 202 unit tests pass locally; both example configs were run end to end
through inspect, convert, `configure.py --from-config` and build-sheet review on
this computer with no physical printer. CI run `49499211881` is green on
`f6c0b71`; frozen tags and zips are untouched.

## R190 — Related toolchanger macro review and additions (`toolchanger/06_maintenance.cfg`, `toolchanger/02_setup.cfg`, `optional/filament_motion.cfg.example`, `optional/calibration.cfg.example`, `docs/macros.md`, `docs/glossary.md`, `docs/files.md`, `docs/upstream.md`, `docs/references.md`, `integrations/README.md`, `Virtual Testing/tests/test_config.py`, `Virtual Testing/tests/test_docs.py`, `CHANGELOG.md`, `PROGRESS.md`, `4fbef2c`, 2026-12-15)

Reviews the compatible GPL-3.0 Klipper toolchanger macro repositories and
records them with their licences and usable ideas in `docs/references.md`:
dumplinglab/YUDX-tool-changer, viesturz/klipper-toolchanger, PrintStructor/
klipper-toolchanger-extended, jwellman80/klipper-toolchanger-easy, Contomo/
klipper-toolchanger-hard, TypQxQ/KTC and DraftShift/StealthChanger, plus the
MIT-licensed heartland-eng/toolchainer post-processor for comparison. Projects
that need their own Python module, tool-presence sensor or Beacon/Nudge probe
are linked and credited rather than copied; the standalone YUDX config stays
self-contained and does not install `klipper-toolchanger` alongside it.

Adds `UNLOAD_ALL` to `toolchanger/06_maintenance.cfg`, adapted for the YUDX
eight-tool row, shared extruder and optional tool subset: it refuses to run
during a print or pause, requires homed axes, unloads each selected tool, then
switches all tool heaters off and parks the last tool. Adds
`TOGGLE_FILAMENT_SENSORS` and uses `variable_tool_count` in the optional
per-tool filament sensor file. Updates `optional/calibration.cfg.example` so
its guarded hooks call `CALIBRATE_TOOL_OFFSETS`, `CALIBRATE_ALL_OFFSETS`,
`NUDGE_CALIBRATE_ALL_TOOLS_XY` / `NUDGE_CALIBRATE_RING_XY` and
`BEACON_CALIBRATE_ALL_TOOLS_Z` when those projects are installed. Updates the
help line, macro reference, glossary, file map, integration notes and upstream
link. No frozen tag or zip moved; these macro additions are on `main` only.

Verified: 207 unit tests pass locally and the changed macro bodies parse with
Jinja's Klipper delimiters. CI run `49503146864` is green on `4fbef2c`; frozen
tags and zips are untouched. No physical printer validation.

## R191 — Easier setup profiles, board tables and premade Voron donors (`configure.py`, `machines/boards.json`, `README.md`, `docs/start.md`, `docs/getting-started.md`, `docs/bring-your-own-config.md`, `docs/references.md`, `wiring/README.md`, `mcu/README.md`, `board-sets/mellow-micro4-x4/README.md`, `Virtual Testing/tests/test_scripts.py`, `Virtual Testing/tests/test_docs.py`, `CHANGELOG.md`, `PROGRESS.md`, `5d7e48d`, 2026-12-15)

Researches premade Voron and toolchanger configs as permitted by the user. The
REA CLI (`npx -y rea-agents@6.10.1`) was available while no REA MCP server was
connected; it inspected a temp copy of the PrintStructor premade toolchanger
archive, which was removed afterwards. The official VoronDesign GPL-3.0 configs
for Voron 2.4 and Voron Trident supplied the verified board pins and donor path.

Adds `--profile NAME` and `--list-profiles` to `configure.py` for six shape
presets: `voron24-250`, `voron24-300`, `voron24-350`, `trident-250`,
`trident-300` and `trident-350`. A profile fills motion, AB drive, dock style and
build area; explicit flags and `--from-config` facts still win. Adds
`--dock-direction X+|X-|Y+|Y-` to set `variable_dock_direction`, and build B now
fills the Fly Tool-Lite's seven pins from the built-in `tool_lite` table without
also naming it as `--mainboard`. Direct wiring uses expanded
`machines/boards.json` tables for Manta M8P v1.1 and v2.0 and a complete Fysetc
Spider v2.2 table (Voron's fan roles: FAN0 PA13 hotend, FAN1 PA14 part cooling);
the Octopus source now also cites the official Voron configs. The wizard offers
the profiles and skips the shape questions when one is chosen. All 34 flags
match the README table.

Credits VoronDesign's GPL-3.0 Voron-2 and Voron-Trident configs in
`docs/references.md`, and documents using an official config as the donor for a
new Voron build in `docs/getting-started.md` and `docs/bring-your-own-config.md`.
Updates start-page examples, the build-sheet flag table and the Tool-Lite notes
in `wiring/README.md`, `mcu/README.md` and the Micro 4 page. No toolchanger
macro, hardware setting, frozen tag or zip changed.

Verified: 216 unit tests pass locally; a premade official Voron 2.4 Manta M8P
v2.0 config ran inspect (`ready`) -> convert -> `configure.py --from-config
--profile voron24-350 --mainboard btt_manta_m8p_v2_0` and exited 0 with no
placeholders. CI run `49508016047` is green on `5d7e48d`; frozen tags and zips
are untouched. No physical printer validation.

## R192 — Open CoreXY/Monolith printer catalogue beyond Voron (`configure.py`, `machines/printers.json`, `docs/printers.md`, `README.md`, `docs/start.md`, `docs/getting-started.md`, `docs/bring-your-own-config.md`, `docs/upstream.md`, `docs/references.md`, `docs/files.md`, `Virtual Testing/tests/test_scripts.py`, `Virtual Testing/tests/test_docs.py`, `CHANGELOG.md`, `PROGRESS.md`, `26c3a35`, 2026-12-15)

Generalizes the package beyond Voron as directed by the user. `machines/printers.json`
is the one open-printer catalogue: 15 families and 32 shape presets covering Voron
2.4, Trident and 0.2; Sovol SV08; SnakeOil XY; HevORT; Micron; Salad Fork; Rat Rig
V-Core 3 and 4; VzBot Vz330/Vz235; RailCore II 300ZL; Monolith Gantry V2 and VT;
and Mercury One.1 (no fixed preset). `configure.py` loads `PROFILES` and
`PRINTER_FAMILIES` from the JSON; `--list-profiles` prints family, shape, source
and licence; the wizard groups keys by family; `BUILD_SHEET.txt` records the
profile source and licence. Profiles still fill shape only; wiring, mainboard,
IDs and dock positions stay explicit.

GPL-3.0 configs were inspected for Voron 2.4/Trident/0.2, SV08, SnakeOil XY,
HevORT, Micron and Salad Fork, and the MIT RailCore configs for RailCore II
300ZL. Non-commercial families (Rat Rig, VzBot, Monolith, Mercury One.1) are
link-only: shape facts and links, no files copied. Micron and RailCore presets
use verified config travel (113 x 130 and 173 x 190; 290 x 290); SnakeOil 250 is
250 x 240; VzBot defaults to AWD; Monolith uses `--kinematics monolith` with
2WD default and optional `--xy-drive awd`. Monolith Gantry is documented as a
CoreXY platform; the printer's own config keeps its Klipper `[printer]`
kinematics.

New `docs/printers.md` explains fit rules (motion, dock mount, travel, carriage
and toolhead; excludes Cartesian, CoreXZ, delta, cross-gantry, IDEX and hybrid
builds), the catalogue, preset commands and how to add a family. README scope,
the profile flag table, Start here, bring-your-own-config, upstream, references
and files are rewritten so Voron is one family, not the default. REA Freebuff
registration completed (`rea setup --client freebuff --yes`; doctor healthy at
`%USERPROFILE%\.agents\mcp.json` with `.rea.backup`), and the REA CLI inspected
a temporary SnakeOil XY archive (removed). Tests updated to 219 pass locally,
including catalogue schema, non-Voron profile output, wizard list and docs/link
guards. No toolchanger macro, hardware setting, frozen tag or zip changed. CI
run `49512955648` is green on `26c3a35`; not physically validated.

## R193 — Remove the remaining Voron-first framing (`machines/printers.json`, `README.md`, `docs/printers.md`, `docs/start.md`, `docs/getting-started.md`, `docs/bring-your-own-config.md`, `docs/upstream.md`, `docs/references.md`, `configure.py`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `e3611fd`, 2026-12-15)

After the user repeated that the package must cover all open CoreXY and
Monolith printers, not only Voron, the open-printer catalogue in
`machines/printers.json` is reordered alphabetically so HevORT leads and Voron
0.2, 2.4 and Trident sit near the end. The catalogue note, `--list-profiles`
output and the scope text in README, Start here, bring-your-own-config,
upstream and `docs/printers.md` now state that no single brand is the default;
Voron is one family among 15.

Primary profile examples now use SnakeOil XY 250, Sovol SV08, HevORT, Rat Rig
V-Core and Monolith Gantry; the Start here configure example uses
`--profile snakeoil-250 --mainboard btt_octopus`. `docs/references.md` moves
VoronDesign later in the open-printer list. The wizard test now selects
`snakeoil-250`; the explicit-flags test uses `sv08-350`; a new docs test and
profile-order check guard that Voron does not lead the catalogue, scope pages,
example command or `--list-profiles` output. Local suite: 220 tests pass.
No toolchanger macro, hardware setting, frozen tag or zip changed. CI run
`49514677861` is green on `e3611fd`; not physically validated.

## R194 — Add the user's open-printer list and mechanical-fit reports (`machines/printers.json`, `docs/printers.md`, `docs/references.md`, `README.md`, `docs/start.md`, `docs/getting-started.md`, `docs/upstream.md`, `configure.py`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `9ebeded`, 2026-12-15)

Adds the user-supplied list of 24 printers and variants (2026-12-15) to the
open-printer catalogue. `machines/printers.json` grows from 15 families/32
presets to 27 families/53 presets. New families: Annex Denali (denali-250,
denali-350), BLV MGN Cube (blv-mgn-300, blv-mgn-350), ChaosCompiler
(chaoscompiler-310), CR-10 CoreXY (Thingiverse, no preset), CR-10 NG
(cr10ng-305), Icarus3D Dynasty (dynasty-300, config travel 325 x 324.5),
MaybeCube (maybecube-mc400, maybecube-mc450), MY-CoreXY (mycorexy-250/300/400,
flying gantry with fixed bed), SolidCore CoreXY (solidcore-350/400), Sovol SV08
Max (sv08-max-500, flying gantry), vn-corexy (vn-corexy-300), and SnakeOilXY-LFR
(no size published, unproven, no preset). HevORT gains hevort-315/415/515 and
Mercury One.1 gains mercuryone-235/370; Voron 2.4 notes record the user-reported
scaled 500/600 builds, and Rat Rig V-Core 3/4 notes list the user-reported
Hybrid/IDEX kit variants.

Adds optional `fit_status` (user-reported mechanical fit, not validation by
this repository) and prints it in `--list-profiles`. `docs/printers.md` now has
the full 24-row mechanical-fit report table with the user's statuses, a clear
"not tests run by this repository" disclaimer, the new families and notes, and
the caveat that Hybrid/IDEX frames fit mechanically but the Klipper intake only
accepts single-carriage CoreXY AB/AWD or Monolith configs. Non-commercial and
unlicensed projects stay link-only with no files copied (Annex EULA, BLV
CC-BY-NC-SA 3.0, Dynasty/MaybeCube/Mercury/MY-CoreXY/CR-10 NG/Rat Rig
CC-BY-NC-SA 4.0, SV08 Max no licence, Thingiverse licence unconfirmed);
ChaosCompiler (MIT), SolidCore (GPL-3.0), SnakeOilXY-LFR (GPL-3.0) and
vn-corexy (CC-BY-SA 4.0) were read only for shape facts, with no configs
copied. `docs/references.md` credits every new project and records the link-only
boundary. README, Start here, getting-started and upstream counts now say 27
families/53 presets.

Tests: 221 pass locally (`test_scripts.py` schema/profile/list guards and
`test_docs.py` catalogue, 24-row report and references guards). No toolchanger
macro, hardware setting, frozen tag or zip changed. CI run `49517543592` is
green on `9ebeded`; no physical validation.

## R195 — Cover closed-source and adapted printers (`machines/printers.json`, `configure.py`, `docs/printers.md`, `docs/references.md`, `README.md`, `docs/start.md`, `docs/getting-started.md`, `docs/bring-your-own-config.md`, `docs/upstream.md`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `b9764cc`, 2026-12-15)

Extends the catalogue to printers that can be modified to run this package,
open-source or closed-source. `machines/printers.json` grows from 27
families/53 presets to 40 families/73 presets with 13 new families and 20
profiles. `Ender 3 NG` (ender3-ng-235, 235 x 235 x 245, CC-BY-NC-SA 4.0,
link-only) is a conversion for Ender 3, Pro and V2. New optional family fields
`openness` and `klipper_route` cover 13 entries: 12 closed-source or partly open
families plus the Ender 3 NG open conversion: Anycubic Kobra S1 (kobra-s1-250, GoKlipper/Rinkhals is not vanilla;
needs board swap or port), Bambu Lab X1/P1 (bambu-x1-p1-256, BLKC controller
replacement beta; X1Plus is not Klipper), Creality K1 Series (k1-220,
k1c-220, k1-max-300; vendor Klipper with root/SSH), Creality K2 Series
(k2-260, k2-pro-300, k2-plus-350; vendor Klipper with root/SSH), Elegoo
Centauri Carbon (centauri-carbon-256, COSMOS Klipper/Kalico over USB),
FlashForge Adventurer 5M (ad5m-220, KlipperMod/ZMod), Prusa CORE One
(core-one-250, experimental community port on stock xBuddy), Prusa XL
(prusa-xl-360, KlipperXL; stock Dwarf toolchanger needs major rework), Qidi
Tech Klipper Series (qidi-q1-pro-245, qidi-x-plus-3-280, qidi-x-max-3-325,
qidi-plus-4-305; vendor Klipper SSH), Snapmaker U1 (snapmaker-u1-270, vendor
Klipper root/SSH; stock SnapSwap toolchanger needs major rework), Tronxy X5SA
(x5sa-330, mainline Klipper reflash via Chitu bootloader) and Two Trees
Sapphire Pro (sapphire-pro-235, mainline Klipper over SD). Profiles remain
shape-only and apply only after standard Klipper is reached; `fit_status`
stays user-reported only.

`configure.py` carries `openness` and `klipper_route` into the profile data,
prints them in `--list-profiles` and writes `source type`/`Klipper route` to
`BUILD_SHEET.txt`. `docs/printers.md` gains the closed-source/adapted table,
adaptation paths (vendor Klipper with root/SSH, mainline reflash, community
full firmware, controller replacement, existing toolchanger rework), mechanical
conversion bases (Ender 3/Pro/V2 to Ender 3 NG; CR-10 to CR-10 NG; Ender 5/Pro/
Plus to Mercury One.1; Ender 5 Plus to Capybara; Ender 5 S1 Printables
conversion) and not-direct-fit notes (stock Cartesian bed-slingers such as
Ender 3, CR-10, Ender 5, Kobra 3/Max, Neptune 4, A1, MK4/MK3S, SV06/SV07;
delta, CoreXZ, cross-gantry, hybrid and IDEX; AD5X needs its own check).
`docs/references.md` credits the projects. Non-commercial and vendor configs
stay link-only; no files copied. README, Start here, getting-started,
bring-your-own-config and upstream now state 40 families/73 presets and the
closed-source caveat. REA MCP was still not connected and was not needed:
official and community public configs supplied the facts.

Tests: 223 pass locally (40/73 counts, optional `openness`/`klipper_route`
schema, profile fills, list/build-sheet route output, adaptation table and
credit guards). No toolchanger macro, hardware setting, frozen tag or zip
changed. CI run `49521800821` is green on `b9764cc`; frozen tags and zips are
untouched. No physical validation.

## R196 — Review sibling repositories (`PROGRESS.md`, `CHANGELOG.md`, `5027bc3`, 2026-12-15)

Reviews `CNCTrix/corexy-klipper-config-gen` and
`CNCTrix/klipper-machine-catalog` at user request. Both are public, GPL-3.0
CNCTrix repositories, so both are licence-compatible with this GPL-3.0 package.
No code, profile data or other docs changed; no records were copied.

`corexy-klipper-config-gen` is already incorporated as a single-toolhead donor
generator: `docs/references.md` credits it, `inspect_config.py` reads its
bundle `manifest.json`, and `configure.py --from-config` accepts that manifest.
A fresh flying-gantry 300 mm bundle (generator at `8699f0f`; remote `8dcfaca`
differs only in `docs/HARDWARE.md` and `tools/source_status.json`) passed YUDX
inspect with `Verdict: ready` and convert exited 0, disabling the six clashing
sections and adding the toolchanger include. `configure.py --from-config`
wrote 17 files and exited 2 with the seven expected YUDX hardware placeholders
(E stepper pins, probe, part fan, hotend fan and Hydra ID) still open. Its
generator covers two generic single-toolhead CoreXY layouts (flying gantry and
moving bed, 250/300/350 or custom), 18 boards, 24 toolhead boards, 46 toolhead
designs and probes; it does not generate printer families or a toolchanger,
and its `data/machines.json` imports the 101-record catalog as reference only.
At `8699f0f` the Python matrix legs passed, one macOS leg was cancelled and
the `playwright` job failed at `npm run test:browser`; `8dcfaca` is a
docs/status-only commit whose Klipper drift, build and live-smoke checks pass.

`klipper-machine-catalog` is compatible in licence and intent but not ready to
consume: 101 records (90 cartesian, 11 corexy), all with
`provenance.verified_by: null`, so its own spec forbids generating configs
from them. Statuses are 3 `open` and 98 `stock-board-capable`, with no
`needs-board-swap` or `locked` example, so it adds no closed-source evidence.
Six CoreXY records match five YUDX families (Voron 2.4 350, Voron Trident 350,
Sovol SV08, Tronxy X5SA V6/Pro and Two Trees Sapphire Pro SP-3); five other
CoreXY records are not in YUDX (Sapphire Plus SP-5 x2, Ender 6, CR30 whose
`position_max` Z is 20,000,000, and Tronxy X5S). Its own next step is to pin a
snapshot into `yudx-klipper` with CI validation. No records copied; no profiles
added. CI run `49523665199` is green on `5027bc3`; frozen tags and zips are
untouched. No physical validation.

## R197 — Audit fixes: safe outputs, strict manifest checks, accurate docs (`Printer Config Converter/convert_config.py`, `configure.py`, `README.md`, `docs/printers.md`, `docs/bring-your-own-config.md`, `docs/getting-started.md`, `docs/start.md`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `5883628`, 2026-12-15)

A full audit of this repository against its own rules found two proven
data-loss paths and several stale statements; all are fixed here.

- `Printer Config Converter/convert_config.py`: `--out` is refused when it is,
  or contains, the source file or folder, the repository root or the home
  folder. Before, a single-file source with `--out` set to its own folder, or a
  folder source with `--out` set to its parent, deleted the original folder
  before writing the copy. The guard anchors on the script location, not a
  patched module global.
- `configure.py`: `--out` is refused when it is, or contains, the repository
  root, `toolchanger/`, the working folder or the home folder, or sits inside
  `toolchanger/`. `--force` now replaces only an empty folder or an earlier
  build (one holding `BUILD_SHEET.txt`); it refuses any other folder and keeps
  its files. Before, `--out . --force` could delete the whole project.
- `configure.py --from-config`: a bundle manifest with no `schema_version` or a
  different one is refused; `selection.xy_drive` must be `ab` or `awd`;
  `selection.kinematics` must be `corexy` or `monolith`; a non-object
  `build_area_mm` is refused. Unknown values used to build silently.
- Docs: the `openness` count is corrected to 13 entries (12 closed-source or
  partly open families plus Ender 3 NG); the `docs/printers.md` typo and
  open-printer wording in README and the start/guide pages are fixed; the
  personal Windows profile path in `PROGRESS.md` and `CHANGELOG.md` is replaced
  with `%USERPROFILE%`.
- Tests: 10 new guards (233 total at this commit): converter `--out` for the
  file parent, folder parent, source and repo root; builder `--out` for the
  repo, `toolchanger/` and its parent; `--force` on a non-build folder and on a
  real earlier build; manifest missing schema, moved schema, unknown
  `xy_drive`, non-CoreXY kinematics and accepted monolith kinematics.
- No toolchanger macro, setting, frozen tag or zip changed.

## R198 — Pin read-only klipper-machine-catalog snapshot (`machines/catalog-snapshot/`, `Virtual Testing/tests/test_catalog.py`, `docs/printers.md`, `docs/files.md`, `docs/references.md`, `CHANGELOG.md`, `PROGRESS.md`, `de17051`, 2026-12-15)

Incorporates the sibling `CNCTrix/klipper-machine-catalog` repository (public,
GPL-3.0, same author) as a pinned reference copy. All 101 catalog records are
unverified (`provenance.verified_by: null`), so nothing from it feeds profiles,
pins or config generation.

- `machines/catalog-snapshot/`: the 11 CoreXY records from catalog commit
  `0f3719713f0bf727a423604708b71f0d998b0c69` (2026-12-15), plus
  `schema/catalog.schema.json`, the upstream `LICENSE` and `PIN.json` with the
  full commit and a SHA-256 hash for every copied file. The 90 Cartesian
  records are not copied. Every pinned record has `verified_by: null`;
  `README.md` states the reference-only rule and notes the unreviewed CR30
  `z: 20000000` value.
- `Virtual Testing/tests/test_catalog.py` checks the commit format, licence,
  every hash, the 11-record CoreXY subset, unique IDs, required fields, the
  unverified state, that no snapshot file is left unpinned, and that
  `configure.py`, `inspect_config.py` and `machines/printers.json` never read
  or list the snapshot. 238 tests pass.
- Docs: `docs/printers.md` adds a read-only snapshot section (unverified, never
  used to generate a profile or config) and fixes a wording typo;
  `docs/references.md` credits the catalog; `docs/files.md` mentions the
  snapshot.
- No toolchanger macro, setting, frozen tag or zip changed. CI run `49529694020` is green
  on `de17051` (covers R197 and R198); frozen tags and zips are untouched. No physical
  validation.

## R199 — The printer catalogue is examples, not an allow-list (`configure.py`, `README.md`, `machines/printers.json`, `docs/printers.md`, `docs/bring-your-own-config.md`, `docs/start.md`, `docs/getting-started.md`, `docs/upstream.md`, `docs/files.md`, `docs/references.md`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `02fd939`, 2026-12-15)

The user asked for a printer-agnostic package that accepts any loaded printer
config, not only the catalogue examples. After review the user kept the motion
scope at CoreXY/Monolith (AB or AWD) and asked only to make clear that the
catalogue is examples, not a limit.

- `configure.py`: `--list-profiles` now states that the catalogue is examples,
  not an allow-list, that any other CoreXY or Monolith config works with
  `--from-config` or the generic flags, and that a custom CoreXY build can feed
  `--from-config` through a `corexy-klipper-config-gen` bundle `manifest.json`.
  `--profile` help now calls the profile an optional shortcut and names the
  generic route.
- `machines/printers.json`: the note states the catalogue is examples, not an
  allow-list; no family or profile changed (40 families, 73 presets).
- Docs: README, `docs/printers.md`, `docs/bring-your-own-config.md`,
  `docs/start.md`, `docs/getting-started.md` and `docs/upstream.md` say the
  catalogue is examples, not an allow-list and that no profile or catalogue
  entry is needed. `docs/bring-your-own-config.md` and `docs/printers.md` link
  `corexy-klipper-config-gen` for custom builds and its bundle manifest;
  `docs/references.md` gains the generator setup form; `docs/files.md` calls
  the presets optional.
- Tests: 2 new guards (240 total at this commit): every page and the JSON note
  say the catalogue is examples; `--list-profiles` and `--profile` help state
  it and name the generator manifest. No motion, board, pin, heater, toolchanger
  macro, setting, frozen tag or zip changed. CI run `49534441418` is green on
  `02fd939`; frozen tags and zips are untouched. No physical validation.

## R200 — Name the remaining toolchanger settings as variables (`toolchanger/00_config.cfg`, `toolchanger/02_setup.cfg`, `toolchanger/03_print.cfg`, `toolchanger/06_maintenance.cfg`, `docs/glossary.md`, `docs/hardware.md`, `docs/macros.md`, `docs/first-change.md`, `Virtual Testing/tests/test_config.py`, `Virtual Testing/tests/test_docs.py`, `CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

A review of the shipped settings found hard-coded values in the hotend fan
watcher, `END_PRINT` park defaults and the heating scheduler, and two tool
commands without the range check the other tool commands have. The defaults are
unchanged; each new setting is a variable so a builder edits one line instead
of a macro body.

- `_TOOLHEAD_CFG`: new `variable_hotend_fan_on_temp` (50), `variable_hotend_fan_off_temp` (45), `variable_hotend_fan_poll` (2 s), `variable_park_x` (0), `variable_park_y` (0) and `variable_park_z` (20). `_TCH_HOTEND_FAN_TICK` reads the fan thresholds and poll period; `END_PRINT` reads the park defaults, and explicit `X=`, `Y=`, `Z=` still win.
- `_TCH_HEAT_STATE`: new `variable_ramp_band` (5 °C). `_TCH_HEAT_TICK` and `HEAT_STATUS` use it instead of the repeated literal `5`.
- `06_maintenance.cfg` and `02_setup.cfg`: `CLEAR_TOOL_SPOOL` now rejects a missing or out-of-range `TOOL` like `SET_TOOL_SPOOL`; `SET_TOOL_LED` rejects `TOOL` above the tool count (and below -1).
- Docs: `docs/glossary.md` section 6 now lists every editable variable in `_TOOLHEAD_CFG`, `_TCH_NOZZLE_CFG` and `_TCH_HEAT_STATE` (previously many were missing); `docs/hardware.md` fan table, `docs/macros.md` END_PRINT row and `docs/first-change.md` heat budget mention the new variables.
- Tests: 6 new guards (246 total at this commit): fan watcher, END_PRINT park defaults, scheduler ramp band, CLEAR_TOOL_SPOOL/SET_TOOL_LED validation, and a doc test that every variable in those three macros is in the   glossary. Macro bodies compile with Jinja2's single-brace environment (41 bodies checked locally). CI run `49537445369` is green on `fa7cc01`; frozen tags and zips are untouched. No board, pin, heater, motion, frozen tag or zip changed. No physical validation.

## R201 — Write toolchanger variables from configure.py (`configure.py`, `README.md`, `docs/printers.md`, `docs/files.md`, `machines/printers.json`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

`configure.py` now writes the toolchanger variables added in R200 into the generated copy when the builder supplies a value or a profile carries a preset. Without a value, the shipped defaults in `toolchanger/` stay untouched.

- New flags: `--hotend-fan-on-temp`, `--hotend-fan-off-temp`, `--hotend-fan-poll`, `--park-x`, `--park-y`, `--park-z` and `--ramp-band`. Each writes its `variable_...` line in `00_config.cfg` or, for `ramp_band`, `02_setup.cfg`, and keeps the line's comment.
- `--set` accepts the same seven names (with or without the `variable_` prefix). A profile or family in `machines/printers.json` may carry an optional numeric `"toolchanger"` object with presets. Precedence is explicit flag, then `--set`, then profile preset, then the shipped default.
- `configure.py` checks numeric values: fan off temperature must be 0 or higher, fan on temperature must be higher than fan off, and fan poll and ramp band must be greater than 0. `BUILD_SHEET.txt` lists the toolchanger values written. `--list-profiles` shows any preset.
- Docs: README flag table and `--set` / `--profile` descriptions, `docs/printers.md`, `docs/files.md` and the `machines/printers.json` note. All 41 flags match `--help`.
- Tests: 6 new guards (252 total at this commit): defaults stay, flags write values and comments, `--set` names, profile preset and precedence, profile loader reading and merging family/profile presets, and invalid value refusal.   CI run `49632272501` is green on `a856bb7`; frozen tags and zips are untouched. No toolchanger `.cfg`, board, pin, heater, motion, frozen tag or zip changed. No physical validation.

## R202 — Name the open issues directly (`README.md`, `docs/files.md`, `Virtual Testing/KNOWN_LIMITS_ISSUES.md`, `Virtual Testing/tests/test_docs.py`, `CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

The README linked "issues #4-#7", but the issue list shows only three open
issues: #5 was closed on 2026-12-14. The README now links #4, #6 and #7
directly and names #5 as closed. `docs/files.md`, `KNOWN_LIMITS_ISSUES.md` and
`PROGRESS.md` use the same wording. A test guards the README links and the
note. 253 tests pass. CI run `49636442317` is green on `ac9d46e` (with R203).
No settings, config, tag or zip changed.

## R203 — Same wiring, all four pairs heat together (`layout_boards.py`, `configure.py`, `Virtual Testing/prepare_layouts.py`, `Virtual Testing/tests/test_heater_boards.py`, `Virtual Testing/tests/test_docs.py`, `README.md`, `board-sets/mellow-micro4-x4/README.md`, `board-sets/pulsar3d-hydra/README.md`, `docs/start.md`, `docs/getting-started.md`, `docs/printing.md`, `docs/verify.md`, `docs/validation.md`, `docs/references.md`, `docs/glossary.md`, `docs/first-change.md`, `docs/interfaces.md`, `docs/parts.md`, `wiring/README.md`, `Virtual Testing/README.md`, `Virtual Testing/KNOWN_LIMITS_ISSUES.md`, `CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

The Micro 4 pages now say what is true: one Hydra and four Micro 4 boards use
the same eight heater, thermistor and dock-fan connections, and the Micro 4 set
is not worse because it has four boards. The "why not" list, "four boards to
build" framing and the wrong 5 A Micro 4 fuse note are gone. The pages, board
comparison and README now say all four pairs can heat together, one USB image
serves all four boards, and the eight connections are split two per board.

The generated Micro 4 copy was limited by the Hydra's scheduler defaults. It now
writes `max_ramping: 8`, `max_watts: 400` and `hard_watts: 420` in `02_setup.cfg`,
with matching Micro 4 wording in `02_setup.cfg`, `03_print.cfg`, `07_recovery.cfg`,
the tool comments, `_TCH_POWER_STATUS` and `BUILD_SHEET.txt`. The shipped Hydra
template keeps `2 / 100 / 115`. `heat.test` now checks the Micro 4 all-pair
start and keeps the Hydra wait on the Hydra copy. Tests guard the scheduler
values, the generated wording, the build sheet and the docs. 256 tests pass.
CI run `49636442317` is green on `ac9d46e`; frozen tags and zips are untouched.
No physical validation.
## R204 — Remove Axiscope; Omron + sexball calibration workflow (`docs/offset-calibration.md`, `docs/hardware.md`, `docs/glossary.md`, `docs/getting-started.md`, `docs/references.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

`docs/offset-calibration.md` is now an ordered four-step sequence: machine
reference with the Omron probe and no hotend loaded; probe `z_offset` with T0;
sexball offsets for T1-T7 against T0; `SAVE_CONFIG`. The Omron description now
says its button touches the bed directly, not the nozzle, and that Z homing
cannot be done with a hotend loaded. The Axiscope method and its entries are
removed from `hardware.md`, `glossary.md` and `references.md`. Docs only; no
settings, tag or zip changed.
## R205 — Split Start here into per-step pages (`docs/getting-started.md`, `docs/getting-started-step-01`..`step-12`, `docs/start.md`, `docs/upstream.md`, `README.md`, `Printer Config Converter/README.md`, `configure.py`, `PROGRESS.md`, `this entry`, 2026-12-15)

`docs/getting-started.md` is now an index page with a 12-step table. Each step
lives in its own `docs/getting-started-step-NN-*.md` page and ends with a
"Continue to next step" link. Cross-links in `upstream.md`, `start.md`,
`README.md`, the converter README and the build-sheet URL follow the split.
Docs and build-sheet URL only; no settings, tag or zip changed. The docs tests
were not updated here; R214 repairs them.
## R206 — Remove klipper-machine-catalog snapshot (`machines/catalog-snapshot/`, `Virtual Testing/tests/test_catalog.py`, `docs/files.md`, `docs/printers.md`, `docs/references.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

Deleted the read-only snapshot of 17 unverified CoreXY records and its test.
`configure.py` never read the snapshot. `docs/files.md`, `docs/printers.md`
and `docs/references.md` no longer list it. Docs and files only; no settings,
tag or zip changed.
## R207 — Remove machines/printers.json profile catalogue (`machines/printers.json`, `configure.py`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `README.md`, `docs/bring-your-own-config.md`, `docs/files.md`, `docs/getting-started-step-07-fill-the-blanks.md`, `docs/printers.md`, `docs/references.md`, `docs/start.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

Removed the ~52 KB profile catalogue (40 families, 73 presets), the `--profile`
and `--list-profiles` flags, and `load_printers()`, `PRINTER_FAMILIES`,
`PROFILES`, `apply_profile()`, `profile_label()`, `print_profiles()` and
`read_toolchanger_preset()`. Profile test methods were removed from `test_docs.py`
and `test_scripts.py`, but one wizard profile test and the wizard answer
sequences stayed stale and broke CI; R214 fixes them. Shape now comes from
`--kinematics`, `--xy-drive`, `--size`, `--dock-style`, `--from-config` or
`--wizard`. No settings, tag or zip changed.
## R208 — Remove docs/printers.md and all cross-repository links (`docs/printers.md`, `README.md`, `docs/start.md`, `docs/getting-started.md`, `docs/getting-started-step-07-fill-the-blanks.md`, `docs/bring-your-own-config.md`, `docs/upstream.md`, `docs/references.md`, `Virtual Testing/tests/test_scripts.py`, `Virtual Testing/tests/test_workflows.py`, `this entry`, 2026-12-15)

Deleted `docs/printers.md` and removed its links and the
`corexy-klipper-config-gen` references from the docs. The remaining profile
tests were removed from `test_scripts.py`. Docs and tests only; no settings,
tag or zip changed.
## R209 — Remove premade printer config references (`docs/getting-started.md`, `docs/bring-your-own-config.md`, `this entry`, 2026-12-15)

Start here and the bring-your-own-config page describe "your own Klipper config"
and "your working printer" instead of a premade catalogue. Docs only; no
settings, tag or zip changed.
## R210 — Issue explanations and KAMP/HelixScreen docs (`Virtual Testing/KNOWN_LIMITS_ISSUES.md`, `docs/printing.md`, `integrations/README.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

Expanded the KAMP section in `integrations/README.md` (the Omron probe works as
a fixed bed reference), the HelixScreen per-tool filament section in
`docs/printing.md` (`SET_TOOL_SPOOL` / `SET_ACTIVE_SPOOL` workflow and Moonraker
`[spoolman]` config), and issues #4, #6 and #7 in `KNOWN_LIMITS_ISSUES.md` with
"why it's an issue", "the solution" and "what to report". The tag
`v0.1.9-test` and its zip `yudx-klipper-0.1.9-test.zip` were cut here. No
settings changed since R203.
## R211 — Fix stale references (`README.md`, `docs/start.md`, `docs/getting-started-step-04-download-the-release-zip.md`, `maintainers/invite.md`, `AGENTS.md`, `CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-15)

Replaced `v0.1.8-test` with `v0.1.9-test` across the docs, invite and PROGRESS,
fixed the `docs/start.md` wording ("profile flag" to "shape flags"), and added
the R204-R210 table rows. The R212 and R213 rows were added later. No settings
changed, no tag moved, no zip rebuilt.
## R212 — Trim PROGRESS.md (`PROGRESS.md`, `this entry`, 2026-12-16)

Removed old revision history from `PROGRESS.md`. The file was still 317 lines
after this commit, over the 300-line limit; R214 trims it fully.
## R213 — Add R211 entry to CHANGELOG table (`CHANGELOG.md`, `this entry`, 2026-12-16)

Added the missing R211 row to the revision table. Docs only.
## R214 — Fix red CI and stale records (`configure.py`, `README.md`, `docs/printing.md`, `Virtual Testing/tests/test_docs.py`, `Virtual Testing/tests/test_scripts.py`, `CHANGELOG.md`, `PROGRESS.md`, `.gitignore`, `this entry`, 2026-12-16)

CI had failed on every run since R204. Causes and fixes:

- `configure.py` `run_wizard` returned early when the mainboard answer was
  blank, so the wizard skipped the wiring, board ID and output questions. The
  code after the mainboard question now runs for both answers.
- Three wizard tests still answered the removed profile and printer-name
  questions. Their answers now match the current wizard. The dead profile
  wizard test is removed.
- The docs tests still checked the old single-page Start here. The build-choice
  checks now read the step 2 and step 7 pages, and the step numbering check
  reads the step table on the index page.
- The README step 8 link missed the `docs/` folder.
- `docs/printing.md` now says "does not switch the active spool" in plain text.
- The build-sheet link test now expects the step 8 page URL.
- Added CHANGELOG entries R204-R214 and rows R212-R214.
- Trimmed `PROGRESS.md` under 300 lines, removed the duplicate "Exact next
  step" section, and wrote the true CI status.
- Added `.cloud-attachments/` and `.freebuff/` to `.gitignore`.

Local suite: 234 tests pass. CI run `50216804423` is green on `3db2dc7`.
No settings, macro, board, pin, heater, tag or zip changed.

## R215 — Record green CI for R214 (`CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-16)

Recorded that CI run `50216804423` on `3db2dc7` (R214) is green, with 234 local
tests passing. `PROGRESS.md` now states CI is green and lists the live-printer
work as the next step. Docs only; no settings, tag or zip changed.

## R216 — Sibling repository fixes recorded (`PROGRESS.md`, `this entry`, 2026-12-18)

The two sibling follow-ups from the 2026-12-15 review are fixed and pushed.
`yudx-config-gen` already carried the `[pause_resume]`, `[virtual_sdcard]`,
`[display_status]` and `[respond]` notes; its GitHub repository was missing,
so it was re-created and pushed, and the retired `tool-lite-x9` layout, the
`bridge` CAN source and every `docs/testers.md` link were removed. The
`CNCTrix-profile` README now describes the current hardware. Docs and
PROGRESS only; no settings, tag or zip changed.

## R217 — Ownership and outside-repositories rule (`AGENTS.md`, `PROGRESS.md`, `this entry`, 2026-12-18)

`AGENTS.md` now states that every CNCTrix repository is the user's own
work and no other person may change it without the user's explicit
approval, including the owner of `dumplinglab/YUDX-tool-changer`. Outside
repositories are read-only reference only. The shared template, workspace
copy and sibling repositories carry the same rule. Docs only; no settings,
tag or zip changed.

## R218 — Cut the honest `v0.1.10-test` build (`README.md`, `docs/getting-started-step-04-download-the-release-zip.md`, `maintainers/invite.md`, `AGENTS.md`, `PROGRESS.md`, `CHANGELOG.md`, `this entry`, 2026-12-18)

The user asked for a fresh test build for a clean restart. `v0.1.10-test` is
tagged on this commit and carries `yudx-klipper-0.1.10-test.zip`.

**Settings are unchanged from `v0.1.9-test`.** No board, pin, heater, motion
or bed setting changed, and no config or macro file changed.

What is new in the build:
- R214: the wizard no longer stops early on a blank mainboard; corrected
  wizard tests, docs tests, README step 8 link and spool wording.
- R215-R217: records, sibling repository fixes and the ownership and
  outside-repositories rule.
- Release prep: normalized the 88 double-CR lines in this file; the README
  banner now says `v0.1.9-test` and older; every build reference names
  `v0.1.10-test`.

Tags `v0.1.0-test` through `v0.1.9-test` stay frozen with their zips.

## R219 — Record green CI for `v0.1.10-test` (`CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-18)

CI run `50249315329` on `a479aed` (R218) passed every step. The tag
`v0.1.10-test` stays on `a479aed` with its zip `yudx-klipper-0.1.10-test.zip`
(505078 bytes, sha256 `a9a13e20e57fee71f1d5483de3007ac62dba39573308d7f2f2dec96a4c5a402e`).
Docs only; settings unchanged from `v0.1.9-test`. That file was replaced on the
release on 2026-12-20; this entry records the 18 December zip.

## R220 — Record the private switch (`PROGRESS.md`, `this entry`, 2026-12-18)

`CNCTrix/yudx-klipper` and `CNCTrix/yudx-config-gen` were changed to private at
the user's request while the test group is set up. `PROGRESS.md` records it. No
tag moved and no zip was rebuilt; settings unchanged from `v0.1.9-test`.

## R221 — Record that both repositories are public again (`PROGRESS.md`, `this entry`, 2026-12-18)

Both repositories were changed back to public the same day. Neither had forks
at any point. No tag moved and no zip was rebuilt.

## R222 — The start page names where a starting printer config comes from (`docs/start.md`, `CHANGELOG.md`, `PROGRESS.md`, `this entry`, 2026-12-20)

`docs/start.md` now carries the paragraph "You need a starting printer config":
the package ships none, so a new build takes a donor config - the sample config
from your mainboard maker, or a Klipper example config for your CoreXY or
Monolith printer - puts it in `Printer Config Converter/my_printer/`, and runs
`configure.py --from-config`. Only the size and the pins change.

`CNCTrix/yudx-config-gen` is archived and read-only. This package adapts a
user's own `printer.cfg`; it does not generate one.

- Docs only. No config, macro, pin or board setting changed.
- `yudx-klipper-0.1.10-test.zip` is rebuilt from `main` and replaced on the
  release under the same filename (files at the top level, no wrapper folder,
  146 entries); the tag `v0.1.10-test` is unchanged. The size, sha256 and asset
  id of the current file are on the release page. They are not written into
  tracked files any more: a zip cannot carry its own checksum, so every record
  update made the copy inside the zip one step stale.
- Nothing ran on hardware.

## R223 — The audit mismatches are fixed and a test now guards them (2026-12-20)

A second audit compared every macro name, argument, default and file path in
`README.md` and the pages with `toolchanger/*.cfg`, `optional/` and
`configure.py --help`. Nine mismatches were found and fixed:

- `CHANGE_TOOL` and `SET_CURRENT_TOOL` described an `{ID}` argument; both read
  `TOOL`. Klipper prints that text in the macro list.
- The `--dock-direction` row said its default came from the donor config; the
  default is the shipped `Y+`.
- `docs/files.md` named a `docs/printers` page that was removed in R208, left the
  eight `variant_*.test` files out of the test list, and skipped `CANCEL_PRINT`
  on the `07_recovery.cfg` line.
- `Virtual Testing/README.md` called the shipped macro script `run.test`; that
  name is written by `prepare_layouts.py` into a case folder, and the shipped
  script is `yudx.test`.
- `docs/macros.md` did not name `QUERY_DOCK_SENSORS` from
  `optional/hall_sensors.cfg.example`.
- `PROGRESS.md` said 41 installer flags; `--help` has 39 and the front page
  lists those 39.
- Three documented defaults were wrong in the page and in the cfg usage text:
  `TEST_DOCK DRY`, `SCHEDULE_HEAT PRIORITY` and `SET_TOOL_LED SAVE` default to
  `0`; the pages said `1`.

`Virtual Testing/tests/test_contract.py` is new. Four tests read the cfg files and
`--help` and fail when:

- a macro `description:` names an `{ARG}` the macro does not read,
- a `[ARG=value]` default in `docs/macros.md` is not the shipped one,
- a `[ARG=value]` default in a cfg usage line is not the shipped one,
- a default in the front-page flag table is not the one `--help` prints.

Docs and test only. No heater, pin, scheduler, motion or board setting changed;
nothing ran on hardware. 237 tests pass.

## R224 — `--dock-direction` says what it does (2026-12-20)

The front page, the glossary, `--help` and the comment in `00_config.cfg` called
this value "the direction the dock row runs". The macros use it to place the
stand-off and push points of one dock (`01_core.cfg`), so a builder with a
left-to-right row along the front could read it as `X+` when the carriage enters
every dock from the front. All four places now say "the direction the toolhead
moves to enter a dock", and the flag help and the front page point at
`--dock-x`, `--dock-y`, `--pitch` and `--pitch-y` for the row itself.

Three tests in `Virtual Testing/tests/test_contract.py` keep that phrase in the
front page, the help text and the glossary, and fail if "row runs" comes back.
The shipped value is still `Y+`; no macro logic changed, and no heater, pin,
scheduler, motion or board setting changed. 241 tests pass. Nothing ran on
hardware.

## R225 — the file tree in `docs/files.md` reads again (2026-12-20)

The tree was saved with double-encoded box characters: the UTF-8 bytes of `├──`
and `│` had been read as windows-1252 and written back as UTF-8, so the page
showed garbled letters in place of the branch marks. The same fault hit the
arrows and the em dashes in that page.
All 79 affected lines were decoded back to the real characters; the tree and the
prose now read as intended.

Docs only. No macro, setting or test changed, and nothing ran on hardware.
241 tests pass.

## R226 — the unused Trident snapshot leaves the example folder (2026-12-20)

The folder held four snapshots. Three had a reader: `sv08/` is the default
sample for `Virtual Testing/prepare_chain_test.py` and
`board-sets/mellow-micro4-x4/prebuilt_check.py` and the subject of two tests,
`voron2_octopus/` backs the kit-config converter test, and
`spider_ab_350/manifest.json` backs the three bundle builds. Nothing opened
`trident_octopus/`, so it and its row in `examples/SOURCES.md` are removed. The
page also said "all three upstream projects" and "the two Voron files"; both
sentences now match what is left.

`sv08/` stays: it is the one real stock `printer.cfg` the chain check and the
board-set check load, and the tests that read it need it.

Fixtures and docs only. No macro or setting changed, and nothing ran on
hardware. 241 tests pass. CI run `50592186179` is green on `2ece4ed`.

## R227 — the SV08 example has plain colons in its comments (2026-12-20)

The imported SV08 snapshot carried four fullwidth colons (U+FF1A) in comment
lines such as `[stepper_z] #motherboard：Z3`. Klipper read them as comments, so
no printer behaved differently, but they came from the vendor keyboard and not
from the config, and a search for odd characters kept finding them. All four
are plain `:` now, and the file holds no non-ASCII character.

Example fixture only. No macro or setting changed, and nothing ran on
hardware. 241 tests pass. CI run `50593039642` is green on `124f51e`.

## R228 — Omron calibration docs, warnings and the `START_PRINT` guard (2026-12-20)

A review found the calibration pages mixed two different measurements and
could send a builder into a nozzle crash. The two layers are now stated apart:

- **Machine Z reference:** `[probe] z_offset` holds the Omron trigger height
  relative to the T0 nozzle tip. The Omron button sits above the nozzle, so
  this value is negative. Measure it with the T0 paper method, not
  `PROBE_CALIBRATE`, and set `[stepper_z] position_min` at least as negative as
  `z_offset` (for example `-5`) so homing, leveling and mesh can reach the
  trigger.
- **Per-hotend offsets:** the sexball measures T1–T7 relative to T0. Save them
  with `SAVE_TOOL_OFFSET`; they persist in `variables.cfg` through
  `SAVE_VARIABLE`, not `SAVE_CONFIG`.
- **No hotend while probing:** Z homing, `QUAD_GANTRY_LEVEL` /
  `Z_TILT_ADJUST` and `BED_MESH_CALIBRATE` run with no tool mounted
  (`current=T-1`). `START_PRINT` now raises an error before heating or motion
  if `current_tool_id` is 0 or higher, naming `PARK_TOOL` and
  `RESET_TOOL_STATE`.
- Invalid commands and stale wording are gone: `SET_GCODE_OFFSET TOOL=...`
  and `G0 X10 Y=200 Z=200` were replaced, and `README.md`,
  `docs/getting-started.md` now point at all twelve steps. Warnings were added
  to the entry pages, step pages, conversion pages, glossary, `printer_snippet.cfg`
  and `toolchanger/00_config.cfg`.

Tests: two new guards in `test_config.py` check the `START_PRINT` guard runs
before heating/motion and names both ways to clear it; three new guards in
`test_docs.py` keep the unsafe wording out and the safety pages and examples
consistent. Local suite: 246 tests pass. Jinja2 single-brace parse of all 97
macro bodies passes. WSL2 Ubuntu 24.04 virtual Klipper tests `heat.test` and
`yudx.test` each report one test case passed. No physical printer exists, so
nothing here proves real probe, heat or motion behavior. No board, pin, heater
or motion setting changed; frozen tags and zips are untouched.

## R229 — Record the green CI run for R228 (2026-12-20)

CI run `50604323684` on `2fd2759` (R228) passed every step, including the unit
tests, the virtual test matrix, the folder and chain installs, the Micro 4
build and the Klippy config smoke test. Local suite: 246 tests pass. Docs and
record only; no settings, tag or zip changed.

## R230 — Cut the `v0.1.11-test` build (2026-12-20)

The `v0.1.10-test` zip carries the old calibration instructions and has no
`START_PRINT` guard. Its tag and zip stay frozen; the fixes go into the next
build instead. `v0.1.11-test` is tagged on this commit and carries
`yudx-klipper-0.1.11-test.zip`.

What is new since `v0.1.10-test`:

- R223-R227: audit mismatches, `--dock-direction` wording, `docs/files.md` tree
  repair, unused Trident example removed, SV08 comments made ASCII.
- R228: Omron/sexball calibration separation (negative `z_offset`, T0 paper
  method, `position_min: -5`, valid commands), no-hotend warnings across docs
  and examples, and the `START_PRINT` mounted-tool refusal.
- R229: green CI record for R228.

`README.md`, step 4 of Start here, `maintainers/invite.md` and `AGENTS.md` now
name `v0.1.11-test`; `v0.1.10-test` and older stay pinned. No board, pin, heater
or motion setting changed; the `START_PRINT` macro gained the safety guard.
Frozen tags and older zips are untouched. Nothing ran on hardware.

## R231 — Publish the `v0.1.11-test` release (2026-12-20)

Release `v0.1.11-test` (id `489858434`) is published with
`yudx-klipper-0.1.11-test.zip`, built from tag `v0.1.11-test` on commit
`5abeb7b`. The download was checked after upload: 145 entries (121 files and 24
folders), `CHANGELOG.md` carries R230, step 4 names `v0.1.11-test`, and
`toolchanger/03_print.cfg` contains the `START_PRINT` guard. The `v0.1.10-test`
tag and zip were not moved or replaced.

CI run `50605272092` on `main` and `50605276161` on the tag are both green;
local suite: 246 tests pass. Docs and release record only; no board, pin, heater
or motion setting changed. Nothing ran on hardware.

## R232 — Finish the calibration and release guards (2026-12-20)

The remaining review items are fixed on `main`; `v0.1.11-test` stays frozen, so
its zip predates this docs-only follow-up:

- `docs/offset-calibration.md`: Step 1 no longer saves the mesh before
  `[probe] z_offset` is measured. The mesh is saved after Step 3, once the
  negative offset is final; `SAVE_CONFIG` stays distinct from `SAVE_TOOL_OFFSET`
  and `variables.cfg`.
- `maintainers/verify_release_zip.py` compares a local or uploaded release zip
  with a git tag or commit entry for entry and byte for byte, catching missing
  or extra entries, wrong entry types, line-ending changes and content drift.
  Checked against the actual `v0.1.11-test` URL it prints
  `OK: ... matches v0.1.11-test (121 files, 24 folders)`.
- `Virtual Testing/tests/test_release.py` adds five tests for the verifier
  using a temporary repository; `test_docs.py` now guards invalid
  `SET_GCODE_OFFSET ... TOOL` arguments, equals signs in motion G-code
  parameters, step references outside 1-12, and the twelve-step Start here
  wording. Local suite: 255 tests pass.
- `maintainers/next-build-notes.md` documents the verifier commands; the
  `v0.1.10-test` release page now notes that its docs predate R228/R232 while
  its tag and zip stay frozen.

CI run `50606992596` on commit `1b224d1` is green; local suite: 255 tests pass.
Docs, tool and tests only. No board, pin, heater or motion setting changed.
Nothing ran on hardware.

## R233 — Cut the `v0.1.12-test` build (2026-12-20)

`v0.1.11-test` was built before R232, so its frozen zip does not carry the
final calibration save-order fix or the release zip verifier. Testers following
step 4 download the named zip, so this build brings the zip up to date without
moving or replacing `v0.1.11-test` or any older tag/zip.

- `v0.1.12-test` is tagged on this commit and carries
  `yudx-klipper-0.1.12-test.zip`, built from the tag with
  `core.autocrlf=false`. It adds R232 to `v0.1.11-test`: the bed mesh is saved
  only after the Omron `[probe] z_offset` is measured, the release zip verifier
  and its tests are included, and the prose guards are stronger.
- `README.md`, step 4, `maintainers/invite.md`, `maintainers/next-build-notes.md`
  and `AGENTS.md` name `v0.1.12-test`; `v0.1.11-test` and older stay pinned.
- Local suite: 255 tests pass. No board, pin, heater or motion setting changed.
  Nothing ran on hardware.

## R234 — Publish the `v0.1.12-test` release (2026-12-20)

Release `v0.1.12-test` (id `489878062`) is published with
`yudx-klipper-0.1.12-test.zip`, built from tag `v0.1.12-test` on commit
`d878a3a`. The uploaded asset was downloaded and checked: SHA-256
`d4780ba18f276f883f8c9154612107ce66df7fb97f5e1984228b1e52c41663ca`, 147 entries
(123 files and 24 folders), matching the tag entry for entry and byte for byte.
The `v0.1.11-test` release page now notes its zip predates R232 and points to
`v0.1.12-test`; neither its tag/zip nor older tags/zips were changed.

CI runs `50608128840` on `main` and `50608128999` on the tag are green.
Docs and release record only; no board, pin, heater or motion setting changed.
Nothing ran on hardware.

## R235 — Micro 4 vendor ratings and factory Katapult (2026-12-20)

`board-sets/mellow-micro4-x4/README.md` now records three facts from Mellow's
FLY-Micro4 pages: each heater output is rated 10 A at 24 V, each fan output 1 A
at 24 V, and the board ships with Katapult pre-flashed over USB (press reset
twice and look for a blinking LED to confirm). The fusing section and the USB
flashing guide say where each applies. Docs only; no config, pin, heater or
motion setting changed. Nothing ran on hardware. CI run `50668203283` on
`f89c009` is green.

## R236 — Power and heater scheduling explanations (2026-12-20)

Added power and heater scheduling explanations for the three heater choices:

- `README.md` — new section after the "What heats the eight hotends" table: Hydra shares one 5 A fuse across all eight heaters (~120 W), limiting heat-ups to two at a time; four Micro 4 boards fuse each pair separately (~96 W per pair), so all eight can heat simultaneously; your own outputs put power sizing on the user.
- `docs/start.md` — power note after the fuse/PSU table in "Before you run configure.py".
- `board-sets/mellow-micro4-x4/README.md` — "Why four boards matter for tool changes": the Hydra's two-heater scheduler limit vs four Micro 4 boards running all eight heaters at once; your own outputs must size supply and fuses for simultaneous heating.
- `mcu/README.md` — power sizing note under "Your own heater boards".

Docs only; no config, macro, pin, board, heater or motion setting changed. Nothing ran on hardware.

## R237 — AI implementation guide, pre-flight check script, macro compatibility docs (2026-12-20)

Added `docs/ai-implementation.md` — a step-by-step guide for setting up YUDX
with an AI assistant (Claude, Cursor, Copilot, etc.), including what info to
gather, what commands to run, and honest caveats about what AI can and can't
verify.

Added `Printer Config Converter/preflight_check.py` — a pre-flight check script
that inspects your `printer.cfg` before conversion and reports missing sections,
invalid G-code syntax, and other common issues.

Added macro compatibility documentation to
`docs/bring-your-own-config.md` — explains how the converter handles macro
clashes from popular printer macro packages (Demon Klipper Essentials,
jschuh/klipper-macros, Ellis Print Tuning Guide).

Added macro warning in `docs/getting-started.md` at the "Existing Klipper
printer" path — warns testers about `START_PRINT`, `END_PRINT`, `PARK_TOOL`,
`T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT` name collisions.

Added README pointer to the AI implementation guide.


## R238 — Remove release zip workflow (2026-12-20)

Removed release zip workflow: `maintainers/verify_release_zip.py`,
`Virtual Testing/tests/test_release.py`, and all zip references from docs.
Testers clone the repo or use GitHub's "Code → Download ZIP"; no release tags
with zips. Docs and tooling only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware.

## R239 — Remove downloads, tester material and issue reporting (2026-12-21)

Removed all zip files and archive scripts from the repository and local temp
artifacts, and removed the remaining tester and reporting material:

- Deleted the tracked one-off scripts at the repository root (`build_zip_014.py`,
  `add_r238.py`, `fix_*.py`, `remove_dup.py`) and
  `Printer Config Converter/preflight_check.py`.
- Deleted `maintainers/` (`invite.md`, `next-build-notes.md`,
  `verify_release_zip.py`), `Virtual Testing/tests/test_release.py`,
  `Virtual Testing/GETTING_HELP.md`, `Virtual Testing/KNOWN_LIMITS_ISSUES.md` and
  the hardware validation issue template; added guards that they stay gone.
- Removed issue creation from the Klipper drift workflow and dropped issue
  references from README and docs.
- Removed the report step: Start here is now ten steps
  (`docs/getting-started-step-11.md` deleted), and the `validation.md` report
  section is gone.
- Fixed remaining step references in docs and the build sheet (dock row step 7,
  verify step 8, first tool change step 9, heating step 10) and removed the
  vacuous start-page test split.
- 250 unit tests pass (the 5 release verifier tests were removed). Docs and
  tooling only; no config, macro, pin, board, heater or motion setting changed.
  Nothing ran on hardware.

## R240 — Simpler Add Your Printer Config guide (2026-12-21)

Rewrote `docs/bring-your-own-config.md` into six numbered steps:

- Step 1 back up, Step 2 copy config into `my_printer/`, Step 3
  `inspect_config.py`, Step 4 `convert_config.py` plus report and
  `check_conflicts.py`, Step 5 `configure.py --from-config`, Step 6 install.
- Added a "Before you start" block stating the helpers are Python 3.8+ scripts
  (not PowerShell scripts), usable on Windows PowerShell/`cmd`, macOS and Linux,
  with `python`/`python3`, `$HOME` and `%USERPROFILE%` notes.
- Removed repeated stage descriptions and the duplicated macro-package tables;
  kept one concise macro reference, the intake troubleshooting notes, pin/value
  rules and safety warnings.
- Commands are single-line, quote paths with spaces and use concrete example IDs
  instead of angle brackets that break in PowerShell.
- Updated the two anchor links in `docs/start.md` and
  `Printer Config Converter/README.md`.

Docs only; no config, macro, pin, board, heater or motion setting changed.
Nothing ran on hardware. Local unit suite: 253 tests pass.

## R241 — Exact requirements for every configuration (2026-12-21)

`docs/bring-your-own-config.md` and `Printer Config Converter/my_printer/README.md`
now list exactly what each converted printer configuration needs:

- New `What every configuration needs` checklist: working config and included
  files, backup outside the repo, Python 3.8+, `variables.cfg` (copy only for a
  custom saved path), heater board IDs/pins, carriage board ID/pins, machine
  shape and dock row, `[pause_resume]`/conditional `[bed_mesh]`, Z endstop with
  negative `position_min`, and the installed output files.
- Step 5 now lists all six heater/carriage combinations: exact flags, IDs and
  pins to supply, and hardware for each (own-board JSON keys, four Micro 4 USB
  paths, seven direct-wiring mainboard pins, Tool-Lite UUID/CAN adapter), plus
  the shared shape, dock, `--tools`, `--part-fans` and `--folder` requirements.
- Step 6 lists the exact installed files (`00_config.cfg` through `08_compat.cfg`,
  `tool_0.cfg` through `tool_7.cfg` or `--tools N`), placeholder check, one live
  `[save_variables]` pointing at the preserved `variables.cfg`, `[pause_resume]`,
  conditional `[bed_mesh]`, and the Z endstop changes.
- `my_printer/README.md` marks `printer.cfg` and included `.cfg` files as Always
  and adds `variables.cfg` (conditional copy) and generator-bundle `manifest.json`
  rows.

Checked combinations 1, 2, 5 and 6 with `configure.py --from-config` on the
example new-build config; each exited 0 with no placeholders. Docs only; no
config, macro, pin, board, heater or motion setting changed. Nothing ran on
hardware. Local unit suite: 253 tests pass.

## R242 — Start here first; the existing-printer path starts at Step 4 (2026-12-21)

Removed the "Have a printer already?" shortcut and the duplicate conversion
summary from the main README, so every reader starts at Start here. The
existing-printer branch now appears in Step 4 and points to Add Your Printer
Config, then rejoins the checklist at Step 7.

- Rewrote steps 4-6: Step 4 separates the new-build upload from conversion;
  Step 5 covers the include line for new and converted configs plus the config
  checks; Step 6 documents `configure.py` (all six combinations, flags, output
  folder and include) and the manual placeholder path, including `[mcu]` blocks.
- Clarified the conversion guide's folder setup: no installation, ZIP or clone,
  open a terminal in the repository folder; same wording in the converter
  READMEs.
- Added docs guards for the README front page, the Step 4 branch, and the
  folder setup.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 255 tests pass.

## R243 — Show how to get the repository folder (2026-12-21)

The setup steps referred to "the downloaded repository folder" without saying
where to download it or what folder that meant. `README.md` only mentioned
"Code → Download ZIP" inside its Install list, and the conversion guide buried
it under "Before you start"; neither had a clickable download link.

- Added a `Get the repository folder` section to the top of `README.md` and
  `docs/getting-started.md`, with a clickable
  [main ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip)
  link, the extracted folder name (`yudx-klipper-main`), the clone command
  (`yudx-klipper/`) and how the steps use that folder.
- Linked that section from Steps 4 and 6, and added direct download/clone links
  to the conversion guide and both converter READMEs. The README and Start here
  say GitHub generates the ZIP on demand and no `.zip` file is stored in the
  repository file list.
- Added a docs guard for the front-page/Start-here download instructions and
  the Step 4/6 links. Checked the ZIP URL resolves (HTTP 200).

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 256 tests pass.

## R244 — Explain where each setup command runs (2026-12-21)

The ten setup steps used command boxes without saying which machine runs them
or whether a line is Python, a host shell command or Klipper G-code.

- Added a "Where commands run" legend to `docs/getting-started.md` for PC
  repository-folder Python, printer-host Linux/SSH and host Python tools,
  Mainsail/Fluidd Klipper console commands, and configuration-file edits.
- Steps 1-10 now open by naming the action kind: no scripts in Steps 1, 2 and
  5; printer-host commands in Step 3; PC Python helpers in Steps 4 and 6;
  Mainsail/Fluidd console commands in Steps 7-10. Step 6's existing-printer
  path now states that `configure.py` runs on the PC.
- Split command boxes into one-command boxes and labelled the location, with
  explicit notes that a trailing `\` is one continuation line. Split the
  "Back up first" block on Start here and README into host `mkdir`, host
  `tar` and PC `scp` boxes.
- Fixed Step 10's shutdown command: `COOL_ALL` cancels queued heating and
  turns all tool heaters off; `STOP_STANDBY` only cancels the queue and
  leaves started heaters running. Corrected variable names in Step 10,
  dock-row output wording in Step 7, dry-run travel wording in Step 9 and
  Step 3/6 file-copy wording.
- Linked the repository-folder section from Steps 4 and 6 again and added docs
  guards for the legend, step intros, location roles, one-command boxes and
  `COOL_ALL`.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 261 tests pass (39 docs).

## R245 — Spell out every firmware `make menuconfig` selection in Step 3 (2026-12-21)

Step 3 named each board's firmware in one line but did not list every
`make menuconfig` entry, did not explain the menu keys, and did not link the
vendor flashing pages for the Hydra, Micro 4 or Tool-Lite.

- Step 3 now lists every menu entry per board in a table: Micro-controller
  Architecture, Processor model, Bootloader offset, Clock Reference (Hydra),
  Communication interface, CAN RX/TX gpio and CAN bus speed (Tool-Lite),
  Optimize stepper code for 'step on both edges', and GPIO pins to set at
  startup (Not set). It explains arrow keys, Enter, Space, and `Q` then `Y`.
- The Hydra section adds the DFU sequence (BOOT, RESET, BOOT), `lsusb` for
  `0483:df11`, `make flash FLASH_DEVICE=0483:df11`, and the Katapult-USB
  alternative via `flashtool.py`.
- The Micro 4 and Tool-Lite sections link Mellow's Fly Micro4 docs, Tool-Lite
  CAN docs and both bootloader recovery pages.
- Each section links its vendor flashing page: Pulsar3D Hydra Flashing README
  and Hardware Reference; Mellow Fly Micro4 and Tool-Lite CAN docs and recovery
  pages.
- `docs/interfaces.md`, `mcu/README.md`, `board-sets/pulsar3d-hydra/README.md`
  and `board-sets/mellow-micro4-x4/README.md` now carry the same firmware table
  and menuconfig selections, so every page agrees.
- Added docs tests for Step 3's menu keys, every menuconfig selection per
  board, the vendor links, and the shared firmware-table settings.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 264 tests pass (42 docs).

## R246 — Rewrite Step 3 as numbered step-by-step flashing instructions (2026-12-21)

Step 3 listed every `make menuconfig` selection but still jumbled tables,
paragraphs and command boxes together, so it was unclear what to type and when.

- Rewrote Step 3 as numbered steps for the common flow and for each board:
  3a Hydra (open folder → clean build → menuconfig → build → DFU → `lsusb` →
  `make flash` → Katapult alternative → record ID), 3b four Micro 4 boards
  (open folder → clean build → menuconfig → build → `cp` → stop Klipper → flash
  each board one at a time → record paths → start Klipper), and 3c Fly Tool-Lite
  CAN (open folder → clean build → menuconfig → build → `cp` → stop Klipper →
  `canbus_query.py` → `flashtool.py` over CAN → confirm → start Klipper).
- Every command is in its own one-command box; boxes ending with `\` are noted
  as one continuation line.
- Each board section explicitly numbers its actions and links its vendor
  flashing page (Pulsar3D Hydra, Mellow Fly Micro4, Mellow Tool-Lite CAN).
- Kept all menuconfig selections, CAN RX/TX gpio and baud settings, DFU
  sequence, and vendor links from R245.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 264 tests pass (42 docs).

## R247 — Rewrite Step 4 as numbered step-by-step config instructions (2026-12-21)

Step 4 split its commands across two paths but still jumbled paragraphs with
command boxes without clearly saying what to type and when.

- Rewrote Step 4 as numbered steps for both paths:
  Path 1 — New build (open terminal in repository folder → copy toolchanger/
  via cp on the printer host or scp from your PC → understand placeholders).
  Path 2 — Have a printer already? (back up → copy config to my_printer/ via
  scp → inspect_config.py → convert_config.py → check_conflicts.py → build
  finished folder in Step 6).
- Every command is in its own one-command box; boxes ending with `\` are noted
  as one continuation line.
- Each step explicitly numbers its actions and states where it runs (PC
  terminal in the repository folder vs printer host over SSH) and what kind of
  command it is (Linux shell, Python helper script, or file copy).
- Kept all required phrases and links: `## Have a printer already?`,
  `bring-your-own-config.md`, `separate`, `plugin`, the `__...__` placeholder
  warning, and the repository-folder link.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 264 tests pass (42 docs).

## R248 — Fix Step 4 Path 1 new-build flow (2026-12-21)

R247's Path 1 implied that copying `toolchanger/` next to `printer.cfg` was
enough for a new build. It is not: you need a working `printer.cfg` first.

- Path 1 now says: write a working `printer.cfg` first (mechanics from
  dumplinglab/YUDX-tool-changer, machine side from your config), then copy
  `toolchanger/` next to it, then run Path 2's conversion steps
  (inspect_config.py → convert_config.py → check_conflicts.py → configure.py)
  using your new printer's `printer.cfg` as input.
- Added the repository-folder link to Path 1 Step 1.
- Clarified that `printer.cfg` must work on its own before adding the
  toolchanger; the toolchanger files add to, not replace, your machine config.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 264 tests pass (42 docs).

## R249 — Step 4 Path 1: own config or YUDX Klipper Config Gen (2026-12-23)

Path 1 (new build) named only the generator and had broken code fences
(`` `\bash ``) and skipped from step 1 to step 3.

- Path 1 now has two options in the same step-by-step, one-command-box style
  as Path 2:
  - **Option A — Supply your own config:** use a working machine
    `printer.cfg` you have or write it by hand (mechanics from
    dumplinglab/YUDX-tool-changer, machine side from your own or mainboard
    docs); copy it and every file it includes into
    `Printer Config Converter/my_printer/`.
  - **Option B — Generate a machine printer.cfg with YUDX Klipper Config Gen:**
    use the browser wizard or clone and run `generate.py` with the printer,
    gantry style, bed, board, carriage and probe flags; copy `printer.cfg`
    into `my_printer/` and copy `printer.cfg` and `essential_macros.cfg` to
    `~/printer_data/config/` on the printer host.
- Both options end at Step 3: continue with Path 2 from Step B (skip Step A
  for a new build) through inspect, convert, conflict check and Step 6 build.
- Fixed the broken code fences and put each command in its own box.
- Added `test_step_4_path_1_offers_own_config_or_config_gen` in
  `Virtual Testing/tests/test_docs.py`.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware.

## R251 — Step 4 explains how to add a macro package (2026-12-24)

The macro package option appeared only as a short note in Step 4. A reader
could not tell where to put the package files, how to make the converter read
them, or what to do with the clashing macros.

- Step 4 now has a `### Macro packages (optional)` section between Step B and
  Step C, used by both new builds and existing printers. It has five numbered
  steps: copy the package `.cfg` files and subfolders into
  `Printer Config Converter/my_printer/`; keep a live `[include ...]` line for
  each file in `printer.cfg`; run Steps C to E; read `CONVERSION_REPORT.txt`
  where each disabled macro is listed as
  `# YUDX converter: disabled [gcode_macro NAME]`; keep only macros that do not
  clash. `convert_config.py` comments out (does not delete) macros YUDX also
  defines: `START_PRINT`, `END_PRINT`, `PRINT_START`, `PRINT_END`, `PARK_TOOL`,
  `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`, and
  `PAUSE`/`RESUME` with `07_recovery.cfg`.
- Step 4 Path 1 Option B now copies the generated `essential_macros.cfg` into
  `my_printer/` with `printer.cfg`, because `printer.cfg` includes it. The new
  macro package section says its `PRINT_START`/`PRINT_END` are disabled like
  any other clashing macros.
- `docs/getting-started.md` points the macro package warning and the "What you
  need" bullet at the new section. `docs/bring-your-own-config.md` points its
  Step 2, Step 4 note and macro package section at it too.
- Added `test_step_4_explains_how_to_add_a_macro_package` in
  `Virtual Testing/tests/test_docs.py`.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware.

## R252 — Step 4: macro packages option sits right below its link (2026-12-24)

The Path 1 Step 3 link for Macro packages (optional) jumped to a heading
between Step B and Step C. A reader had to scroll back up to continue with
Step C.

- Moved `## Macro packages (optional)` so it sits directly below the Path 1
  Step 3 list, before `## Have a printer already?`. The link now opens the
  option right below the link, and the page continues down to Steps A-F and
  Step C.
- Step 1 now says to copy the macro files after `printer.cfg` is in
  `my_printer/` (Path 1 Option A or B, or Path 2 Step B). Step B in the
  existing-printer flow points to the section above.
- All anchor links (`#macro-packages-optional`) still resolve. The docs test
  checks the heading, the link position and that the section is before the
  existing-printer steps.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware.

## R250 — Step 5: add the include line by hand or use the converted copy (2026-12-23)

Step 5 named the include line, but a new-build reader could not tell whether to
edit `printer.cfg` by hand or let the conversion steps add the line.

- Step 5 now has two options in the same step-by-step style as Step 4 Path 1:
  - **Option A — Add the include line by hand:** for a new build that installs
    its own or generated `printer.cfg` directly; open `printer.cfg`, add
    `[include toolchanger/*.cfg]` (or `[include NAME/*.cfg]` with
    `--folder NAME`), save. `printer_snippet.txt` and `BUILD_SHEET.txt` from
    Step 6 repeat the exact line.
  - **Option B — Let the conversion steps add it:** `convert_config.py` already
    added the line to the converted copy's file that holds `[printer]`; check
    the line, do not edit the live `printer.cfg` or add a second include, and
    install the converted copy as in Add Your Printer Config. `configure.py`
    writes the exact line into `printer_snippet.txt` and `BUILD_SHEET.txt` but
    does not edit `printer.cfg`.
- Existing printers stay on Option B (the converted copy only).
- Added `test_step_5_offers_manual_include_or_conversion_copy` in
  `Virtual Testing/tests/test_docs.py`.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware.

## R253 — Step 4 consolidated config-preparation flow and command channels (2026-12-24)

Step 4 mixed Path 1 and Path 2 steps, linked down to a macro-package section
that dropped the reader past the conversion steps, repeated the macro-package
note inside the conversion step, and did not label which commands ran on the PC,
on the printer host, over SCP or in the Mainsail/Fluidd UI.

- Rewrote `docs/getting-started-step-04.md` as one linear flow: a four-channel
  table (PC terminal in the repository folder, printer host SSH shell,
  Mainsail/Fluidd Configuration files, Klipper console), one instruction box per
  command, and an explicit channel/location on every numbered operation.
- Path 1 New build offers Option A (your own machine `printer.cfg`, copied into
  `Printer Config Converter/my_printer/` and uploaded) or Option B
  (`CNCTrix/yudx-klipper-config-gen`, browser wizard or CLI, generated
  `printer.cfg` + `essential_macros.cfg` copied into `my_printer/` and uploaded).
  Path 2 (`# Path 2 — Have a printer already?`) backs up the existing config on
  the printer host or in Mainsail/Fluidd and copies it into `my_printer/`.
- Both paths continue below in one shared `# Conversion steps for both paths`
  sequence: optional `## Macro packages (optional)` (copy `.cfg` files and
  subfolders, add live `[include ...]` lines, list disabled clashing macros and
  `essential_macros.cfg` handling) → `inspect_config.py` → `convert_config.py`
  with `CONVERSION_REPORT.txt` review → `check_conflicts.py` → Step 6
  `configure.py --from-config` build and upload.
- Removed the in-page `#macro-packages-optional` anchor link from Step 4 (no
  forced scroll/down-and-back jump) and the duplicate macro-package note in the
  old conversion substep. External links from `docs/getting-started.md` and
  `docs/bring-your-own-config.md` still resolve to the macro section; updated
  the conversion guide's macro section wording.
- Updated `Virtual Testing/tests/test_docs.py` for the Path 2 heading, shared
  operation order, single inspect/convert/check commands, channel names and no
  in-page anchor jump, and removed the stale Step 3/nested-labels guard.
- Updated `PROGRESS.md` (under 300 lines) and `CHANGELOG.md`.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 268 tests pass.

## R254 — Step 4: explain every script in its own copyable box (2026-12-24)

Step 4 still left commands inside paragraphs (`python generate.py --list`,
host `cp` alternatives, inline connection text) and only some boxes said what
the command does or how to use it.

- Rewrote every Step 4 command as its own copyable box with an explanatory
  paragraph immediately before it: SSH login to the printer host; `scp` to copy
  an existing config into `my_printer/`; `scp` to upload a new machine config;
  `git clone` and `cd`; `python generate.py` and `python generate.py --list`;
  `cp` for the generated files; `scp` and the two printer-host `cp` commands;
  `mkdir` and `tar` for the backup; `inspect_config.py`; `convert_config.py`;
  and `check_conflicts.py`.
- Each explanation states where the command runs, what it reads or writes, how
  to replace `<user>` and `<printer-host>`, and when to wait for the prompt;
  the macro include line is now its own `ini` box with an example file name.
- Removed all executable commands left in prose and pointed the Step 6 build
  paragraph at Step 6's copyable command instead of repeating flags inline.
- Added `test_step_4_every_command_box_has_an_explanation_before_it` in
  `Virtual Testing/tests/test_docs.py`, requiring a real explanatory paragraph
  (ending in `:`) before every shell/Python box and no script left in prose.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 269 tests pass.

## R255 — Step 4: no scripts or options inside sentences (2026-12-24)

Step 4 still had generator flags, conversion options, placeholders and
include-line syntax embedded in paragraphs and sentences, unlike the option
tables and single-box commands in Steps 3, 5 and 6.

- Moved the YUDX Klipper Config Gen choices into a table (printer family,
  gantry style, bed size, mainboard, carriage, probe, output folder) followed by
  the same single example command box; moved converter options (`--out`,
  `--folder`, `--dry-run`, `--allow-motion-removal`) and the folder-name helper
  options into tables.
- Removed command names, option flags, angle-bracket placeholders, Windows
  shell shortcuts and config include syntax from Step 4 sentences; placeholders
  and Windows/home-folder replacements are now described in words, and include
  examples (`[include ...]`, the macro package example and the expected
  `toolchanger` line) are standalone `ini` boxes with an explanation before them.
- Kept every script in its own copyable box with an explanation before it, and
  aligned the page with the rest of the setup docs: explanation paragraph,
  option table when choices exist, one command block, then outcome and next
  action.
- Extended `Virtual Testing/tests/test_docs.py` to reject option flags and shell
  command text in Step 4 prose outside tables and code boxes, and to require
  each generator option to occupy its own table row.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 270 tests pass.

## R256 — Step 4: same layout as the other steps, no script mixed into paragraphs (2026-12-24)

Step 4 still read differently from the other step pages: its headings used the
page-title level, some prose mixed command/config syntax into sentences, and
the explanation before several boxes was incomplete.

- Restored the standard heading hierarchy: page title, main sections, Path 1
  and Path 2, then options and shared conversion operations. The page now
  follows the same explanation → option table → single command block flow as
  Steps 3, 5 and 6.
- Removed script, option, config-directive, placeholder and shell-shortcut
  syntax from ordinary paragraphs. Include examples stay in standalone `ini`
  boxes; disabled macro names and their conditions sit in a table; the
  disabled-block header is shown in a `text` box; and the review rule says to
  remove the comment marker from every line of a needed block without inline
  config text.
- Expanded the explanation before every standalone box: what the command is,
  where it runs, what it reads and writes, what to substitute, and when to wait
  for the prompt. Every command box remains one copyable command.
- Updated `Virtual Testing/tests/test_docs.py` for the heading levels and
  comment-marker wording, and strengthened the Step 4 prose guard to reject
  config and shell syntax (`[...]`, `# `, home-folder shortcuts, placeholders)
  inside sentences outside tables and code boxes.

Docs and tests only; no config, macro, pin, board, heater or motion setting
changed. Nothing ran on hardware. Local unit suite: 270 tests pass.

## R257 — Handoff items 4-7: dock-fit warning, AWD E-socket direct wiring, Kraken and Super8 notes (2026-12-24)

- The dock-row fit check now prints a terminal `warning:` and writes a matching
  `fit:` row in `BUILD_SHEET.txt` when the row does not fit the machine's travel.
  Added the 250 mm / 8 docks / 40 mm pitch / dock-x 10 test and updated
  `docs/bring-your-own-config.md` to mention the terminal warning and the sheet
  row.
- `machines/boards.json` entries for Octopus V1.1/Pro, Manta M8P v1.1/v2.0 and
  Spider v2.2 now mark `awd_reuses_e: true`. On an AWD direct-wiring build
  (`--xy-drive awd`, `--toolhead-board none`) with one of those boards,
  `configure.py` leaves the four E pins blank, prints a stderr `warning:` and a
  `BUILD_SHEET.txt` note recommending a Fly Tool-Lite carriage board
  (`--build b`) or verified `--pin` values; explicit `--pin` still wins. Added
  unit tests for Octopus, Spider and manifest AWD builds plus explicit-pin
  override.
- Documented that the Kraken has no changer direct-wiring pin table (its stock
  driver is a TMC5160 on SPI, not covered by the tables) and that Mellow Super 8
  boards use `[tmc2208 extruder]` with the same `uart_pin`/settings instead of
  `[tmc2209 extruder]` (Klipper's `tmc2208` and `tmc2209` are distinct drivers).
  Updated `toolchanger/tool_0.cfg`'s commented driver block accordingly.
- No hardware pins are guessed; physical validation remains the builder's job.
  Local unit suite: 275 tests pass.

## R258 — Combined wiring and BOM with yudx-klipper-config-gen (2026-12-25)

- `configure.py` now writes a combined `WIRING_AND_BOM.md` into every build
  folder. The printer side (mainboard pinout, 24 V and 48 V supplies, bed,
  fuses, mains AC distribution) comes from a `yudx-klipper-config-gen` bundle:
  `--from-config` with the bundle `manifest.json` (or the bundle folder) finds
  the sibling `WIRING_AND_BOM.md`, and the new `--wiring-and-bom PATH` flag
  accepts the file, the bundle folder or its `manifest.json`.
- The toolchanger side is generated from the run: heater boards (Hydra, four
  Micro 4, own), their USB cables and hub, the 24 V fuses and busbar, the
  heater-board PSU note, dock fans and LEDs, and the carriage rule. It follows
  with the mains and 24 V integration rules (one fused mains branch per PSU and
  the bed, heater-board current added to the inlet, one 24 V busbar per supply,
  star grounding, AC/DC bed and 48 V rail limits).
- Without a bundle the file states that the printer side is not included yet
  and how to add it. `BUILD_SHEET.txt` names the file and whether the printer
  side is included. Docs (`docs/files.md`, `docs/getting-started-step-06.md`,
  `README.md`) and unit tests are updated.
- No Klipper config, macro, pin, board, heater or motion setting changed.
  Nothing ran on hardware. Local unit suite: 280 tests pass.

## R259 — All 19 board tables, probe guards and reviewed-project credits (2026-12-29)

- Imported the remaining 15 direct-wiring mainboard tables from
  `CNCTrix/yudx-klipper-config-gen` `data/boards.json` into
  `machines/boards.json` (19 mainboards plus Tool-Lite): Octopus Pro V1.0/V1.1,
  Octopus Max EZ, Manta M8P V1.0, Kraken, Spider v1.x/v3.0, Spider King,
  Leviathan V1.2, Monster8 V1.0/V2.0, Mellow Super8/Super8 Pro/Super8 HV and
  Flyboard 407ZG. Each table fills the seven changer pins. Aliases map
  `octopus_v1_1`, `manta_m8p_v1_1` and `manta_m8p_v2_0` onto the existing
  tables. `awd_reuses_e` also marks Octopus Pro V1.0/V1.1, Manta M8P V1.0,
  Kraken, Spider v1.x and Spider v3.0. The Kraken table notes that
  `E_UART_PIN` is its SPI CS pin PD4 and that `[tmc5160 extruder]` applies.
  A new unit test generates every mainboard table and checks all seven pins.
- Added `toolchanger/09_guards.cfg`. It wraps Klipper's `PROBE`,
  `PROBE_CALIBRATE` and `PROBE_ACCURACY` with `rename_existing` and refuses them
  while a tool is mounted (`current_tool_id >= 0`), naming `PARK_TOOL` and
  `RESET_TOOL_STATE`. This follows BBox-Launchpad's tool-mounted guard rule.
  `G28`, leveling and bed mesh are not wrapped because those commands come
  from optional sections; `START_PRINT` still refuses a mounted tool.
- Fixed the KIAUH link to `dw-0/kiauh` in README and getting-started. Credited
  DraftShift/klipper-toolchanger, BBox-Launchpad, KIAUH and
  CNCTrix/yudx-klipper-config-gen in `docs/references.md`. Updated board, macro,
  file and warning docs; added board-table, alias, guard and credit tests.
- Nothing ran on hardware. Local unit suite: 285 tests pass. WSL Klippy test
  `yudx.test` passed (1 test case), so the new guard file loads with the macro
  set and needs no optional module. Physical validation remains the builder's job.

## R260 — DraftShift, BBox-Launchpad and StealthChanger website review (2026-12-29)

- Reviewed the DraftShift/StealthChanger `Klipper/printer.cfg`, the
  DraftShift fork of klipper-toolchanger, BBox-Launchpad, and the
  StealthChanger website (Software, Calibration, Resources and Usermods).
- DraftShift hooks cannot load here. StealthChanger includes the
  klipper-toolchanger Python module macros (`toolchanger.cfg`, `homing.cfg`,
  `tool_detection.cfg`) and expects per-tool `[tool Tn]`, `[tool_probe Tn]`,
  `[extruderN]` and `[fan_generic]` sections, `[rounded_path]` and a per-tool
  presence sensor. YUDX shares one extruder, has one Omron probe that only
  works with no tool mounted, and has no tool-presence sensor. StealthChanger
  also homes and probes with T0; YUDX homes, levels and meshes with no tool.
- BBox-Launchpad is the closer match: it has a YUDX toolchanger type
  (`toolchanger_type: 'yudx'`, E-retract latch) and guards `PROBE`,
  `PROBE_CALIBRATE`, `PROBE_ACCURACY`, `SCREWS_TILT_CALCULATE`,
  `Z_TILT_ADJUST`, `QUAD_GANTRY_LEVEL` and `BED_MESH_CALIBRATE` in Python at
  connect (the mesh guard unloads a tool first; the others refuse). Its full
  package is a Klipper Python extension plus web UI that replaces the T0-T7
  macros and renames `M104`, `M109`, `M106`, `M107` and `TURN_OFF_HEATERS`, so
  it does not mix with this standalone macro set. We already use its
  probe-guard rule.
- StealthChanger's Usermods page lists DraftShift community hardware mods
  (mounts, docks, cowls, umbilicals), not Klipper macro usermods. Its
  Software and Calibration pages describe KTC/KTC-Easy and the
  probe/dock/G-code-offset flow; the notes are recorded in
  `docs/references.md`.
- Credited Axiscope, kTAMV and NozzleAlign calibration tools in
  `docs/references.md`. No config changed.

## R261 — BBox-Launchpad Moonraker hooks and wider leveling guards (2026-12-29)

- Reviewed what BBox-Launchpad adds to Moonraker for Mainsail and Fluidd.
  In `moonraker.conf` it adds `[update_manager BBox-Launchpad]`
  (`type: git_repo`, `channel: dev`, `managed_services: klipper`,
  `install_script: install.sh`) so the update manager shows its repository, and
  `[webcam BBox Launchpad]` (`service: iframe`, `stream_url: /bbox/?embed=1`,
  `aspect_ratio: 4:3`) so its panel appears in Mainsail's Webcam page and
  Fluidd's camera card (Moonraker webcams are shared). It also adds a Mainsail
  `.theme/navi.json` sidebar entry to `/cam`, an Nginx `/bbox/` location block
  in each web client's site file (Mainsail and Fluidd use separate files and
  ports), a `~/printer_data/config/bbox-ui` link to its built panel, and serves
  the panel at `/bbox/`. Its installer edits those files with a backup and
  restarts Klipper or Moonraker through Moonraker's REST API.
- Those Moonraker and web-client hooks are not copied. They serve BBox's Python
  extension and web panel and a git-linked install; this package stays a
  standalone macro set, installs copies of config files, and its only Moonraker
  section is the optional `[spoolman]` example. `docs/references.md` records
  the details.
- Took BBox's wider guard rule as an opt-in file,
  `optional/level_guards.cfg.example`: it wraps `QUAD_GANTRY_LEVEL`,
  `Z_TILT_ADJUST`, `SCREWS_TILT_CALCULATE` and `BED_MESH_CALIBRATE` with
  `rename_existing` and `_TCH_GUARD_NO_TOOL`, so each refuses while a tool is
  mounted and names `PARK_TOOL`. It is opt-in because Klipper stops at load
  when `rename_existing` names a command the printer does not define; the file
  says which section each command needs. BBox does this in Python at connect
  (skipping missing commands and unloading a tool before `BED_MESH_CALIBRATE`);
  this macro version refuses every wrapped command instead of starting a tool
  change on its own. `toolchanger/09_guards.cfg` points at the optional file;
  `docs/files.md` lists it.
- No active config or macro changed. Two new unit tests check the optional
  wrappers and their links. Local unit suite: 287 tests pass in the final
  check; nothing ran on hardware.

## R262 — BBox-Launchpad YUDX retract and guard ideas as macros (2026-12-29)

- BBox-Launchpad's YUDX retract sequences use one `retract_during_dock`
  value (7-8 mm, with a 12 mm ceiling) and reduce the closing unretract on a
  load while a print is running or paused by `unretract_during_dock_delta`
  (1.0 mm). Our fixed open/close moves already close inside the dock before
  exit, like BBox's `unretract_over_nozzle_stop: 1`; added
  `variable_print_unretract_short: 1.0` to `_TOOLHEAD_CFG` and applied it to
  the pickup close only while printing or paused. Unloads and pickups outside
  a print close fully. Invalid values warn and close fully.
- BBox unloads a mounted tool before `BED_MESH_CALIBRATE`; our opt-in
  `optional/level_guards.cfg.example` now does the same with `PARK_TOOL`
  through `_TCH_LEVEL_GUARD` and `variable_park_before_mesh: True`. Parking
  needs all three axes homed; otherwise it refuses and names
  `RESET_TOOL_STATE`. Set it to `False` to make the mesh command refuse while
  a tool is mounted, like the leveling wrappers.
- Every tool file already had BBox's `max_extrude_cross_section: 5.0` cap;
  added a unit test so it stays. Added `TEST_TOOL TOOL=n [COUNT=1]`
  (`05_test.cfg`) with the same state, homing and mounted-tool checks as the
  other test macros; BBox's fan/heater tests and `BT_TEST_*` commands need its
  Python extension and are not copied. Docs, `_TCH_HELP`, validation runbook
  and references updated. Local unit suite: 292 tests pass; nothing ran on
  hardware, so the print-time shortfall still needs a physical latch check.

## R263 — Orange Pi 4 Pro host option and host setup sections 5-8 (2026-12-30)

- Added the Orange Pi 4 Pro as one host option (not the default) in `README.md`
  and `docs/getting-started.md`; every host stays a choice (Orange Pi 4 Pro,
  Pi 4/5, CB1/CB2, CM4/CM5, Linux PC). The 1 GB stock CB1 host is not assumed
  enough for the YUDX load (up to six MCUs, eight hotends, one extruder).
  AI-sourced details (fixed 5 V 4-5 A USB-C with no PD, Armbian 6.6.98, eMMC
  boot order, SM2263XT/Phison claim) are marked unverified.
- `docs/host-setup.md` sections 5-8: 5 Armbian microSD write and first login
  (plus the 32 GB eMMC option), 6 storage and CAN module checks (`modinfo
  gs_usb can_raw can_dev`, `lsmod`, `ip -details link show can0`, `dmesg`),
  7 mainboard CAN node or USB-to-CAN bridge, 8 stock SV08 and SV08 Max host
  notes (mainboard and toolhead CAN UUIDs quoted from Sovol's public configs,
  mainboard MCU load, terminators, node count). Docs only; no config, macro or
  generator change. CI green through `7a5438b`.

## R264 — PSU sizing from the fuse and scheduler ceiling (2026-12-30)

- The 445 W / 18.5 A nameplate (all eight heaters on) is not a PSU size. The
  Hydra's shared 5 A heater fuse caps the heaters at ~120 W (bounded draw
  ~182 W with fans, logic and Tool-Lite). The generated Micro 4 copy now sets
  `max_ramping: 4`, `max_watts: 200` and `hard_watts: 220`, so two boards
  (four heaters, ~192 W) ramp together until all are running; bounded draw is
  ~244 W with direct wiring and ~280 W with the Tool-Lite.
- Added 24 V supply: **240 W / 10 A** for a Hydra, **360 W / 15 A** for four
  Micro 4 boards. Main fuse before the bus bar: 10 A (Hydra) or 15 A (Micro 4);
  PSU-to-bus feed 14 AWG. `wiring/README.md` scenario tables and the
  `configure.py` build sheet and BOM use these figures; the 500-600 W and
  800-1000 W PSU wording and the "size for the nameplate" rule are gone.
- Docs updated: `README.md`, `docs/start.md`, `wiring/README.md`, both board
  READMEs, `docs/printing.md`, `docs/verify.md`, `docs/validation.md`,
  `docs/first-change.md`, `docs/glossary.md`, `docs/interfaces.md`,
  `docs/getting-started-step-08.md`, `docs/getting-started-step-10.md`,
  `docs/references.md`, `docs/troubleshooting.md`, `Virtual Testing/README.md`.
  `heat.test` Micro 4 case checks a fifth heater waits and is released when one
  finishes. Unit suite: 292 tests pass; no hardware run.

## R265 — Cartographer V4 eddy probe option page (2027-01-02)

- Added `docs/cartographer-v4.md`: the optional Cartographer V4 eddy probe in
  place of the Omron D2F-01 on a Fly Tool-Lite CAN build. Wiring keeps the
  existing umbilical: the V4 takes 5 V and GND from the Tool-Lite
  `Probe/servo/BLTouch` header and joins CAN_H/CAN_L in parallel with the
  Tool-Lite CAN pair. The UTOC-1 and Tool-Lite terminators stay; the V4
  terminator stays off (~60 Ω across CAN_H/CAN_L with power off).
- Setup order: switch the V4 from USB firmware to CAN firmware over USB first
  (`./fw_update.sh --switch-to-can`, 1,000,000 baud), wire it to CAN, install
  the Cartographer Klipper plugin, read the probe UUID with `canbus_query.py`,
  comment out `[probe]` in `00_config.cfg` and the `PROBE_CALIBRATE` guard in
  `09_guards.cfg`, and add `[mcu cartographer]`, `[cartographer]`, the V4
  accelerometer, `[temperature_sensor cartographer]` and the Z virtual endstop
  with `homing_retract_dist: 0`. It also notes the config-gen `--probe
  cartographer` path and that its serial placeholder becomes `canbus_uuid`.
- Linked from `README.md` (Reference guides), `docs/hardware.md` (Z probe
  section) and `wiring/README.md` (Tool-Lite pinout). Docs only: no config,
  macro or generator change, and no hardware run.

## R266 — Cartographer V4 page as full steps (2027-01-02)

- The V4 mounts on the shared extruder toolhead (the carriage), where the Omron
  sits. It is not on a hotend tool, so it stays available through every tool
  change. YUDX homes Z, runs QGL / Z tilt and runs the bed mesh with no tool
  mounted (`current=T-1`); the page now states this and where the work fits in
  the ten steps.
- Section 6 replaced the incorrect `CARTOGRAPHER_CALIBRATE METHOD=manual`
  command with the current Cartographer steps: scan calibration
  (`CARTOGRAPHER_SCAN_CALIBRATE`, `TESTZ Z=-0.01`, `ACCEPT`, `SAVE_CONFIG`),
  optional touch calibration (`CARTOGRAPHER_TOUCH_CALIBRATE`, `SAVE_CONFIG`)
  and Z offset (`SET_GCODE_OFFSET Z_ADJUST=+0.01 MOVE=1` / `-0.01`,
  `Z_OFFSET_APPLY_PROBE`, `SAVE_CONFIG`). Calibration that uses the nozzle loads
  T0 (the Z = 0 reference); park it again with `PARK_TOOL` before normal Z
  homing, leveling and meshing. `[bed_mesh] zero_reference_position` is now
  required, not optional.
- Docs only: no config, macro or generator change, and no hardware run.

## R267 — Cartographer V4 CAN UUID (2027-01-02)

- The V4 is its own CAN node and has its own 12-character UUID from its
  STM32G431 chip. It is not the Tool-Lite UUID, and the repository does not
  store a personal board UUID: the builder reads both UUIDs with
  `canbus_query.py can0` and enters them.
- Added the commented `[mcu cartographer]` / `canbus_uuid: <probe UUID>` block
  to `mcu/toolhead-can.cfg.example`, the two-UUID section to `mcu/README.md`, a
  `cartographer` row to the fill-in ID table in `docs/parts.md`, and the
  own-UUID warning plus the example link to `docs/cartographer-v4.md`.
- Docs and example only: no shipped config, macro or generator change, and no
  hardware run.

## R268 — Cartographer V4 probe template and docs sync (2027-01-02)

- Added `optional/cartographer_v4.cfg.example`: the optional probe sections in
  one opt-in file (`[mcu cartographer]` with `__CARTOGRAPHER_CAN_UUID__`,
  `[cartographer]`, `[adxl345]` V4.0/V4.1 and the commented V4.2 `[lis2dw]`
  block, `[temperature_sensor cartographer]`), with the header steps: flash to
  CAN first, comment out `[probe]` and the `PROBE_CALIBRATE` guard, install
  the plugin, measure the offsets.
- Docs synced: `docs/files.md` (tree and enable note), `docs/cartographer-v4.md`
  (template path and placeholder), `docs/glossary.md` (Cartographer V4, CAN,
  UUID, `can0`, `[mcu cartographer]`, `[cartographer]`, guards, template,
  placeholder), `docs/references.md` (Cartographer3D credit), `mcu/README.md`
  and `mcu/toolhead-can.cfg.example` (same placeholder).
- Template and docs only: no shipped config, macro or generator change, and no
  hardware run.

## R269 — Host power, USB hubs and shared 24 V sizing (2027-01-02)

- Added "Host power and USB hubs" to `wiring/README.md`: the mainboard Raspberry
  Pi header can power a Pi 5 from the 24 V PSU (Fysetc Spider V3.0 2×5 header,
  5 V 5 A, `DC5V` jumper; BTT Octopus V1.1 dedicated header, 5 V from its 8 A
  rail). Keep wires short and thick, do not connect two 5 V sources at once,
  and set `usb_max_current_enable=1` in `/boot/firmware/config.txt` only when
  the Pi 5 USB ports need more than 600 mA in total (then 1.6 A total).
- USB hubs: the Micro 4 boards take power from 24 V, so their USB cables carry
  data only and a bus-powered USB 2.0 hub is enough. A powered hub with its own
  5 V 2 A supply is needed when the hub also serves a USB-powered touchscreen
  such as the Mellow FLY-HDMI 5 (HDMI for picture, USB-C for touch and 5 V 2 A).
  The old "powered hub recommended" note for the four boards and the `docs/parts.md`
  hub note now match.
- PSU sizing: added optional host (Pi 5 + NVMe HAT, ~10–25 W, 0.4–1.2 A at
  24 V) and 24 V enclosure-fan (3–6 fans, ~10–40 W) loads; a shared 24 V PSU
  with an AC bed, Micro 4 boards, Pi 5 from the mainboard and enclosure fans
  needs **600 W / 25 A** with a 25 A main fuse and 10 AWG feed. Branch fuses stay
  as listed. A future 24 V chamber heater needs its own supply or an AC heater.
- Docs only: no shipped config, macro, pin or generator change; no personal
  build file added. Unit suite: `test_docs.py` 48 pass; no hardware run.


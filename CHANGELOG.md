# YUDX Klipper Conversion — Revision Reference Chart

A running record of every revision to this configuration package, in
chronological order. Each entry records the commit, the files touched, what
changed and why, so any decision can be traced back to the revision that
introduced it.

The summary table below lists every revision. The full entries for R1-R22 are
in [CHANGELOG-archive.md](CHANGELOG-archive.md); the ones from R23 onward sit
below the table, newest last.

A revision is listed by the commit that carried it into `main`. R23 arrived
in `b72e062` (PR #1). R24-R27 were squashed into `7af4e4e` (PR #3); the
branches they were written on are gone, and every change listed there is in
that commit.

R28-R51 name the `v0.1.0-test` release instead of their own commit: that tag
carried the tester-facing changes, so the entry resolves to the docs a tester
actually downloads. Since R52 the tag is frozen for the test window.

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
| R151 | 2026-12-14 | this entry | The main `README.md` now opens with all three choices (heater board, carriage board, bus), lists the nine combinations, the bus table, what each choice changes and every installer flag |
| R150 | 2026-12-14 | this entry | `docs/start.md` shows all nine heater-board × carriage-board combinations in one table, each row with its flags and a link to the page that covers it |
| R149 | 2026-12-14 | this entry | Fifth test build `v0.1.4-test`: `v0.1.3-test` plus the four Micro 4 boards on USB (R146), the hub correction (R147, R148) and validation step 1.1b. Older tags and zips stay |
| R148 | 2026-12-14 | this entry | The USB cable note on the Micro 4 page now says 1 m cables sit well inside the 5 m limit, because the real runs are short |
| R147 | 2026-12-14 | this entry | A USB hub for the four Micro 4 boards needs no supply of its own: the 24 V input makes the board's 5 V and 3.3 V, so R146's "powered hub" requirement was wrong and every page now says any USB 2.0 hub |
| R146 | 2026-12-14 | this entry | Four Micro 4 boards can run on USB through one hub: `--heater-bus usb` writes four `serial:` blocks, `--pin` fills the rear IDs, and CI loads that build |
| R145 | 2026-12-14 | this entry | Fourth test build `v0.1.3-test`: `v0.1.2-test` plus the own-boards LED hint (R144). The install files are identical and every older tag and zip stays in place |
| R144 | 2026-12-14 | this entry | An `--heater-board own` copy names the shape of the dock LED block it cannot fill in, and the `variable_led_layout` value to set, instead of only saying it has none |
| R143 | 2026-12-14 | this entry | Third test build `v0.1.2-test` from `afd2fce`: it carries the folder choice, the build's own snippet and the two conversion fixes; the two older tags and their zips stay |
| R142 | 2026-12-14 | this entry | The whole chain runs on every push: `Virtual Testing/prepare_chain_test.py` takes the SV08 snapshot through intake, conversion and build, installs it as `yudx/`, and CI loads both test files |
| R141 | 2026-12-14 | this entry | A higher `min_temp` is not carried over the copy's cold floor: `min_extrude_temp: 0` stays, so Klipper no longer stops with "must have minimum of 5.0" |
| R140 | 2026-12-14 | this entry | A section that names a removed board in `sensor_mcu` goes with it: `[temperature_sensor Toolhead_Temp]` no longer stays live and stops Klipper with "Unknown pin chip name" |
| R139 | 2026-12-14 | this entry | `PROGRESS.md` holds the current state only; the finished and removed work moves to `PROGRESS-archive.md` |
| R138 | 2026-12-14 | this entry | CI loads a copy installed as `yudx/`: `Virtual Testing/prepare_folder_test.py` writes it and both test files run against it, so the named include is checked on every push |
| R137 | 2026-12-14 | this entry | The builder takes the install folder from `machine.json`: `configure.py --from-config` uses the folder `inspect_config.py` recorded, unless `--folder` states one |
| R136 | 2026-12-14 | this entry | The build carries its own snippet: `configure.py` writes `printer_snippet.txt` with the include line for the folder it built, and the shipped `printer_snippet.cfg` says the name must match `--folder` |
| R135 | 2026-12-14 | this entry | The install folder is a choice: `--folder NAME` (for example `yudx`) names the folder and the one include line in `configure.py`, `convert_config.py`, `inspect_config.py` and `check_conflicts.py`, so the package can sit in `~/printer_data/config/yudx/`; `toolchanger` stays the default |
| R134 | 2026-12-14 | this entry | Issue #5 closes as documented scope: the converter stays a copy, not a chooser, and #4 stays open until a HelixScreen user reports |
| R133 | 2026-12-14 | this entry | Second test build `v0.1.1-test`: one tag, one zip and short notes, carrying the four-board set, the white LED channel, the own-boards file and the new pages; `v0.1.0-test` stays frozen |
| R132 | 2026-12-14 | this entry | `--heater-board own` writes a copy: `--own-boards FILE` names the builder's boards and each tool's heater, thermistor and dock fan pin, so the third answer no longer stops |
| R131 | 2026-12-14 | this entry | The dock-sensor stub leaves the eight tool files: they named a pin no macro reads, so a builder had to decide whether it was a blank; the block and its pin stay in `optional/hall_sensors.cfg.example` |
| R130 | 2026-12-14 | this entry | `SET_TOOL_LED` gets the white chip: `W=` and a per-tool `led_w` are saved and restored, and sent only when the copy's LEDs are RGBW (`led_white`, which the Micro 4 set turns on) |
| R129 | 2026-12-14 | this entry | The machine generator repository is deleted, and this package no longer names it anywhere: the generator workflow leaves `docs/start.md`, the references entry goes, and the manifest handoff stays for any bundle |
| R128 | 2026-12-14 | this entry | The nine-board Tool-Lite option is removed: `--heater-board tool-lite-x9`, its board set, its tests and every page that offered it; the Tool-Lite CAN flash list moves to the Micro 4 page |
| R127 | 2026-12-13 | this entry | Each dock keeps its own LED colour (`SET_TOOL_LED ... SAVE=1`, restored after a restart), and every virtual case now runs the heating scheduler beside the macros |
| R126 | 2026-12-13 | this entry | A copy stops naming a board the builder does not have: the Micro 4 and Tool-Lite copies drop every Hydra sentence, `_TCH_POWER_STATUS` names their own heater budget, and `SET_TOOL_LED` follows `led_layout` |
| R125 | 2026-12-13 | this entry | Every answer `configure.py` reads is loaded in virtual Klipper: nine axes as a 48-case covering array, five faults fixed on the way |
| R124 | 2026-12-13 | this entry | The whole case matrix loads in virtual Klipper: 3 layouts x CAN/USB/mixed/direct x 4-8 tools = 60 copies, and the direct copy puts the carriage pins on the test mainboard |
| R123 | 2026-12-13 | this entry | Every layout loads in virtual Klipper: a repeatable `prepare_layouts.py`, a 4-tool `hydra_fan` that no longer names missing heaters, and a test bed thermistor stated as a beta so klippy starts without a warning |
| R122 | 2026-12-13 | this entry | `configure.py --heater-board` writes the rear boards of the chosen layout and moves each tool's heater, thermistor and dock fan there; `own` stops at `mcu/` |
| R120 | 2026-12-13 | this entry | A generator bundle hands off to the builder: step 1 prints the machine, what the bundle covers, what to remove, where the docks go and what is still to get |

---

## R23 — Wiper direction, per-tool standby and preheat lead (`b72e062`, PR #1, 2026-12-05)

Four changes to the change/print path. Config and post-processor only; none
has been run on hardware.

- **Wipe geometry.** `_TCH_WIPE_AT_DOCK` no longer wipes 40 mm along −X.
  The YUDX docks sit on a 40 mm pitch, so that sweep crossed the
  neighbouring dock and its blocker, and the first move happened sideways
  at dock height before Z was raised. Each tool now carries
  `variable_wipe_dir` (`X+`/`X-`/`Y+`/`Y-`, default `Y-`), the wipe is
  18 mm, three passes at 250 mm/s, the nozzle raises to `raise_z` before
  any lateral move, and `SET_WIPE_POS` takes `DIR=` and persists it.
- **Wipe guard.** New per-tool `variable_wipe_set` (default `False`).
  Until a wiper is saved with `SET_WIPE_POS` (or restored from
  `variables.cfg`), the pickup and RESUME wipes are skipped with a console
  message instead of driving the nozzle to the 0/0 default. Existing
  installs that set `wipe_x`/`wipe_y` by hand must also set
  `variable_wipe_set: True` or run `SET_WIPE_POS` once.
- **Per-tool standby temperature.** New `variable_standby_temp` in every
  `_VARS_Tn` (0 = use `_TOOLHEAD_CFG.idle_temp`) and a persisted
  `SET_STANDBY_TEMP TOOL=n TEMP=…` macro. `START_PRINT` staging,
  `_TCH_POST_DOCK_COOL` and the PAUSE path use it, so a PLA tool can idle
  at 150 °C while a PETG/ABS tool holds 170 °C. A value below
  `min_extrude_temp` only affects parked tools: a change's gear E-moves run
  on the still-hot mounted tool (or the dummy extruder).
- **Preheat lead time.** `optional/orca_tools_order.py` now estimates print
  time per line and inserts `PREHEAT_TOOL TOOL=n TEMP=…` a configurable
  `--lead` seconds (default 45) before each `Tn`, on top of the existing
  `TOOLS_ORDER` one-change-ahead preheat. It never inserts a line before
  `START_PRINT`, so the initial tool is unchanged. `--time-scale`
  (default 1.6) biases the estimate for acceleration.

Why: at 48 W a swap from a 170 °C floor to 230–260 °C needs 30–55 s, while
the change mechanics take 4–6 s. The one-change-ahead preheat only gets one
pass of printing, so it arrived cold on short passes.

---

## R24 — Heater budget accounting (`7af4e4e`, PR #3, 2026-12-05)

Two fixes to the heating scheduler. Both are software-only and independent
of the thermal tuning constants.

- **Initial tool goes through the scheduler.** `START_PRINT` set the
  initial tool's target with a direct `SET_HEATER_TEMPERATURE`, after
  queuing the other used tools to standby. The scheduler's two-ramp cap
  never saw that heater, so a cold start could run three heaters at 100 %
  at once — 144 W nominal against the Hydra's ~120 W (5 A) heater budget.
  The initial tool is now queued with `PRIORITY=1`, after
  `_TCH_PREHEAT_NEXT` so it lands at the front, and `START_PRINT` waits on
  it. Cost: up to one scheduler tick (1 s) of extra delay before the ramp
  begins.
- **Incremental ramp accounting.** `_TCH_HEAT_TICK` added a full
  `heater_watts` per ramp it started, even though a tool holding at
  standby already draws part of that wattage and was already counted. A
  ramp now costs `(1 - power) * heater_watts`, and a new
  `variable_hard_watts` (default 115 W) lets the first ramp start when
  several tools are holding and `max_watts` alone is unreachable. Without
  this, a six-to-eight tool print could estimate 100+ W of holds, refuse
  every queued preheat on every tick, and leave the next tool cold at the
  swap.

Why: the preheat only makes a change instant if the ramp actually starts.
The 100 W soft budget still governs concurrent ramps; `hard_watts` only
covers the case where holding draw alone leaves no headroom under it, and
stays below the 120 W fuse.

---

## R25 — First-use correctness (`7af4e4e`, PR #3, 2026-12-05)

Fixes for defects that would stop a new install, found by a full read of the
package. Follows R24 (the heat budget fixes); no behaviour below depends on
hardware tuning.

- **Dock calibration is a gate, not a suggestion.** `variable_dock_position`
  in `tool_N.cfg` is a placeholder, but nothing said so and a change would
  happily drive to it. Each tool now has `variable_dock_set` (default
  `False`), written by `SET_DOCK` and `TOOL_ALIGN_DONE` and persisted as
  `dock_t<n>_set`. `CHANGE_TOOL` and `TEST_DOCK` refuse an uncalibrated
  dock with a message naming the tool, and `_TCH_HELP` paths are unchanged.
  Existing installs that edited `dock_position` by hand must add
  `variable_dock_set: True` or run `SET_DOCK` once.
- **Dock paths are bounds-checked.** The shipped placeholder row (Y=0 with
  `dock_clearance: 50`) computes a standoff at Y−50, outside the axis
  limits on most machines, and the old failure was a bare "Move out of
  range". The dock/load macro now compares the standoff and push points
  against `printer.toolhead.axis_minimum` / `axis_maximum` and names the
  tool, the coordinate and the limits.
- **`TEST_DOCK` works on a cold machine.** A live pass (no `DRY=1`) runs
  the same gear E-moves as a change, so it now calls
  `_TCH_ENSURE_GEAR_TEMP` first. Previously it failed with an extrusion
  error, which is a poor first command for a new user.
- **`TOOL_ALIGN_START` raises Z before moving.** It only moves in X/Y, so
  at print height it dragged the nozzle sideways across the bed.
- **`TOOLS_ORDER` keeps repeats.** `START_PRINT` de-duplicated the
  sequence, so `0,1,2,1` became `[0,1,2]` and the one-ahead preheat
  promoted the wrong hotend after the third change. The sequence is now
  stored as given (capped at 200 entries) and `_TCH_PRINT_STATE.order_pos`
  tracks the position, so `_TCH_PREHEAT_NEXT` resolves the real next
  entry. `optional/orca_tools_order.py` no longer de-duplicates either.
- **`FILAMENT_REMOVE STAGED=0` works.** The direct path issued one
  150 mm retract, above `max_extrude_only_distance: 101`, so it always
  errored. It is now split into segments under the limit.
- **The converter writes a real include.** `convert_config.py` emitted
  `[include ../generated/*.cfg]` — the virtual-test copy, which does not
  exist on a printer. It now writes `[include toolchanger/*.cfg]`, and
  `check_conflicts.py` flags any include that points at a `generated/`
  test copy.

Why: the package's promise is a working 8-tool changer, and four of these
seven items made a fresh install fail or behave unsafely on the first
tool change.

---

## R26 — One dock row and a cold-capable latch (`7af4e4e`, PR #3, 2026-12-05)

Two changes that remove the two things every new user had to work out by hand.

- **The docks are a row, not eight answers.** T0–T7 sit at a fixed spacing, so
  the package now ships `variable_dock_origin` and `variable_dock_pitch` in
  `_TOOLHEAD_CFG`, and `tool_N.cfg` carries `variable_dock_position: None`
  ("derive it from the row"). One command sets the whole machine:
  `SET_DOCK_ROW X=10 Y=200 PITCH=40`. It writes both dictionaries, persists
  them for the next restart, marks every tool calibrated and clears earlier
  per-tool overrides. A dock that is not on the row still gets its own
  `SET_DOCK TOOL=n X=.. Y=..`, which wins over the row.
- **The latch works cold.** `extruder_open_dist` / `extruder_close_dist` are
  mechanical clutch moves, but Klipper blocks every E-move below
  `min_extrude_temp`, which was 170 °C here. That forced a 170 °C floor on
  every hotend, and `_TCH_ENSURE_GEAR_TEMP` heated the active tool before a
  cold dock/pickup — a 30–90 s stall on a cold start that also fought any
  standby temperature below 170. Every extruder now uses
  `min_extrude_temp: 0`; the scheduler, not a temperature gate, brings a tool
  to print temperature before a change during a print.
  `_TCH_ENSURE_GEAR_TEMP`, `variable_use_dummy_extruder` and
  `optional/dummy_extruder.cfg.example` are gone with it — the dummy
  extruder existed only to work around that floor.
- Smaller consequences: `PRIME_LINES` picks its fallback tool set by
  `target > 0` (the old `>= min_extrude_temp` test would now match all
  eight), and RESUME / CANCEL no longer heat a cold tool before mounting it.

Migration: existing `variables.cfg` dock entries are per-tool overrides and
still load unchanged. Run `SET_DOCK_ROW` once to move those machines onto
the row.

---

## R27 — Offsets survive, one-command install, real tests (`7af4e4e`, PR #3, 2026-12-05)

- **Fixed: the new tool's nozzle offsets were thrown away.** `CHANGE_TOOL`
  applies them inside `_TOOLCHANGER_DOCK_LOAD_TOOL`, then ends with
  `RESTORE_GCODE_STATE`. Klipper's restore also reinstates `homing_position`,
  so every change silently reverted the offset it had just applied — the printer
  kept using the *previous* tool's X/Y/Z offset (and a parked tool's offsets
  after `PARK_TOOL`). The offset is now applied again after the restore. This
  affects every multi-tool offset calibration, so re-check offsets after
  updating.
- **The way back is no longer a diagonal through the part.** `CHANGE_TOOL`
  raises Z by `z_hop_dist` before `RESTORE_GCODE_STATE MOVE=1`, so the return
  travel happens above the print instead of descending across it.
- **RESUME no longer wipes twice.** `CHANGE_TOOL` already wipes the picked-up
  tool; `_TCH_RESUME_PREP` now only does its purge, and says so when the purge
  is disabled.
- **`configure.py`** writes a finished copy of `toolchanger/` for one machine:
  `[mcu]` blocks for CAN, USB, mixed or direct, `variable_tool_count`, the dock
  origin and pitch, and any `__PLACEHOLDER__` you pass with `--pin NAME=VALUE`.
  It reports the ones you left and exits 2 while any remain. It never edits the
  repository and never picks direction, clearance, offsets, PID or wipers.
- **Tests that did not exist:**
  `Virtual Testing/tests/test_scripts.py` (stdlib `unittest`) covers the Orca
  post-processor (repeated tools, temperatures, idempotent rewrite, order cap,
  preheat placement), the converter (clash commenting, include rewriting) and
  the conflict checker. `Virtual Testing/heat.test` drives the heating
  scheduler directly and asserts the two-ramp power cap: a third tool waits
  while two ramp, starts when they finish, and `STOP_STANDBY` empties the
  queue. `prepare.py` now turns the delayed-gcode bodies into callable macros
  so the harness, which never advances the clock, can run them.
- **The converter also disables stale `[include ../generated/*.cfg]` lines**
  instead of leaving a path that does not exist on a printer.
- **Docs cut again:** `docs/files.md` 161 → 116, `docs/hardware.md` 164 → 93,
  the converter README 175 → 98, `wiring/README.md` trimmed of duplicated
  harness sizing. The file tree now lists `configure.py` and the tests.

---

## R28 — Documentation for a first hardware tester (`8b8a728`–`0e2357a`, 2026-12-06, shipped in `v0.1.0-test`)

No config or script changes; this pass makes the package something a
non-developer can build, wire and report on.

- **The tester guide is in build order.** `docs/testers.md` (new in
  `8b8a728`, rewritten in `a4b4015`) now runs assemble, wire, flash the
  boards and record their IDs, install the settings, set the docks, cold
  first tool change, heating measurement, report. The earlier draft started
  at the Klipper install, which names boards and pins that do not exist
  until the wiring and firmware are done.
- **The build has an address.** The page links the upstream
  `dumplinglab/YUDX-tool-changer` for STLs, bill of materials, CAD and the
  assembly instruction PDF (`3b32514`), and a ready-to-assemble AliExpress
  kit in basic, expansion and all-inclusive versions (`5b7e342`), with a
  note to check the box against the published BOM. It also states what the
  package does not cover: the machine itself and the Hydra mounting.
- **Release page and invite match it.** "Start here" now precedes "Download",
  the kit is linked in the release notes, and the copy-paste invite is three
  short paragraphs instead of one that implied a settings-only package
  (`c2b4924`).
- **No prices.** The stale `~US$10` Nudge figure became "low-cost"
  (`cb3fa1a`); no tracked doc carries a price now.
- **Nothing unrelated in a public repo.** `PROGRESS.md` lost its iOS,
  REA-trial and Craft Anything sections plus the Apple developer fee note
  (`9db80e5`, `63ac88d`) and no longer names other repositories
  (`8e00812`). `AGENTS.md` gained the rules that keep it that way.
- **Agent handoff kept current.** `AGENTS.md` and `PROGRESS.md` record the
  release convention (`0e2357a`): the `v0.1.0-test` prerelease serves its
  zip from the tag of that name, which is moved on every change a tester
  reads, so the download matches the docs it links to.
- Smaller fixes: the tester page's download step no longer points at a green
  "Code" button a release page does not have, the README order table starts
  at step 0 (assemble), and the references page's closing warning line was put
  back after an earlier edit had replaced it (`1d39d85`).

Why: a package nobody can build, wire or report on is not testable, and the
first draft of the tester page sent a reader into the Klipper config before
the hardware existed.

---

## R29 — Invite links and a shorter changelog (2026-12-06)

- **The invite carries its own links.** The copy-paste block on
  `docs/testers.md` now ends with the release and issue URLs, and the line
  above it reads "Copy this as it is", so the page can be sent without the
  sender adding a link by hand (`57b885e`).
- **This file is split.** Entries R1-R22 moved to `CHANGELOG-archive.md`,
  unchanged; the summary table stays here and the full entries continue from
  R23. Why: one long file meant every new entry was a whole-file rewrite, and
  that is how transcription slips get in.
- `docs/files.md` lists the archive in the file tree, and `PROGRESS.md` notes
  the split.

Why: the invite was the last piece of the tester page that still needed
editing before sending, and the changelog had grown past the size where
appending one entry is a safe edit.

---

## R30 — Wiring page rebuilt around three schemes (2026-12-06, shipped in `v0.1.0-test`)

- **Title and scope corrected.** `wiring/README.md` was called *Power and CAN
  wiring*, which described half of it: the page also carries the USB links and
  the stock direct toolhead wiring. It is now *Wiring — YUDX with Hydra and
  optional toolhead board*, and the opening paragraph names power, USB, CAN and
  the toolhead wires.
- **Order follows the build.** The page now starts from the two choices that
  decide the layout — where the moving toolhead's wires go, and how the Hydra
  reaches the host — then gives the three schemes: A direct, B Fly Lite with the
  UTOC-1, C USB and power.
- **Then one section per board**, in the order the schemes use them: printer
  mainboard, extruder head components, Hydra, the optional Fly Lite, the BTT
  U2C and the FLY-UTOC-1, each marked with the schemes it belongs to. Grounding
  and termination now share one section after them. Every pin table, fuse note
  and harness order is carried over unchanged.
- The pages that point here no longer describe it as CAN-only
  (`docs/files.md`, `docs/testers.md`), and the tester page lists three schemes
  instead of two.

Why: a reader wiring the stock machine arrived at a page titled after a bus they
were not using, and the pin maps came before the choice of what to wire.

---

## R31 — Wiring pointers swept for the new page (2026-12-06, shipped in `v0.1.0-test`)

- **Every page that points at the wiring guide now matches it.** `docs/interfaces.md`,
  `docs/hardware.md` and `conversion/README.md` described the guide as 24 V and
  CAN routing only. They now name power, USB and CAN, and the conversion guide
  lists the three schemes and the per-board sections instead of a CAN-only
  checklist.
- No remaining page describes the guide as CAN-only or as having two schemes.
  The "CAN only" wording left in `mcu/README.md` and `docs/interfaces.md` is the
  name of a config interface, not the guide.

Why: a reader arriving from the conversion guide or the interface page got a
CAN-only summary of a page whose first scheme is direct wiring.

---

## R32 — Invite and release page describe the wiring the same way (2026-12-06, shipped in `v0.1.0-test`)

- **The invite no longer says "the Hydra wiring".** The copy-paste block on
  `docs/testers.md` now says what the download holds: the wiring (direct, USB or
  CAN), the board firmware and the Klipper settings.
- **The release page matches.** "wire the Hydra" became "wire it (power, USB and
  CAN)" and "What it is" names the three ways to wire the machine, instead of
  only an optional CAN toolhead board.
- The pre-power checklist on the tester page now applies the 60 Ω measurement to
  CAN setups only; a direct or USB build has no bus to measure.

Why: the invite and the release page are the first things a tester reads, and
they were still framing the package around one board's bus.

## R33 — The dock row carries its height (2026-12-06, shipped in `v0.1.0-test`)

- **Z was missing from the row.** `SET_DOCK_ROW` wrote X, Y and the pitch and
  nothing else. `variable_dock_position_z` existed but could only be edited in
  `00_config.cfg`, was never persisted, and the shipped file had
  `dock_fixed_to_gantry: True`, which skips Z entirely. The YUDX docks hang off
  the printer frame, so with that default a change would have entered the dock
  at whatever Z the print was at. The shipped value is now `False` with
  `dock_position_z: None`; `SET_DOCK_ROW X=.. Y=.. Z=..` saves the height (one
  value for the row, because all eight docks share a rail) to `save_variables`
  as `dock_z`, restores it on startup, and `TOOLCHANGER_STATUS` prints it
  (`z=unset` when it is missing).
- **A row without a height is refused.** `CHANGE_TOOL` and `TEST_DOCK` stop with
  "dock height is not set" and name the fix, instead of docking at printing
  height. `SET_DOCK` also takes an optional `Z=` (the shared height), so an
  uneven row set dock by dock can still carry it. `TEST_DOCK` goes to the saved dock Z before it travels and
  `TOOL_ALIGN_START` drops to that height after the lateral move, so a hand
  alignment only needs X/Y jogging. `TOOL_ALIGN_DONE` now saves the height too,
  so an operator who jogs into a dock saves X, Y and Z without typing numbers.
- **The tester flow finds dock 1 instead of guessing it.** Step 8 of
  `docs/testers.md` fits T0 by hand, homes, jogs the carriage into dock 1 with
  the Mainsail/Fluidd Move panel, reads X/Y/Z from the position display and
  saves the row. The same requirement is in `docs/first-change.md`,
  `docs/verify.md`, `conversion/README.md`, `README.md` and
  `Virtual Testing/REAL_PRINTER.md`.
- **40 mm is an example, not a fact.** Neither the upstream Klipper example nor
  its RRF macros state a dock pitch: the Klipper example carries one placeholder
  dock per tool (`{'x': 10.0, 'y': 0.0}` for T0) and `tpost0.g` moves to a single
  X value per tool. The 40 came from this package's example row. The config
  comment, `docs/testers.md`, `docs/macros.md`, `docs/validation.md`,
  `04_nozzle.cfg` and `configure.py --help` now say to measure it (dock 2 minus
  dock 1) and pass it in; the wipe note no longer claims a 40 mm row.
- `configure.py` gained `--dock-z`, writes it into the copy and warns when it is
  missing; the unit test covers the substitution. `Virtual Testing/yudx.test`
  saves a row with a height instead of two per-tool positions.

Why: a dock has three coordinates and the package shipped two. The height
cannot be inferred from X/Y, and the pitch cannot be inferred from anything -
both have to come off the machine.

## R34 — Docks can be mounted three ways (2026-12-06, shipped in `v0.1.0-test`)

- **One setting replaces the yes/no flag.** `dock_fixed_to_gantry: False` only
  expressed "frame or gantry" and read as a double negative. It is now
  `dock_mount` with the three arrangements a machine can have:
  `'flying_gantry'` (docks ride on the moving gantry and travel with it in Z),
  `'fixed_gantry'` (fixed gantry, bed moves in Z, docks bolted to the frame) and
  `'frame_front_top'` (docks on the front of the frame near the top,
  StealthChanger style, the shipped default). Options 2 and 3 move the same
  way; only the physical place, and therefore the numbers, differ.
- **A gantry-mounted row needs no height.** With `dock_mount: 'flying_gantry'`
  the docks rise and fall with the head, so `SET_DOCK_ROW` accepts X, Y and the
  pitch without Z and leaves the saved height alone; `CHANGE_TOOL`, `TEST_DOCK`,
  `TOOL_ALIGN_START` and `TOOL_ALIGN_DONE` make no dock-height move and save
  none. A frame-mounted row still refuses to save or change without Z.
  `TOOLCHANGER_STATUS` prints the chosen `mount=`.
- **The guides name all three.** `docs/hardware.md` has a "Where the docks can
  go" section with the setting for each; `docs/testers.md` (steps 1 and 8),
  `docs/first-change.md`, `docs/verify.md`, `docs/macros.md` and `README.md`
  say which need a height. `configure.py` gained `--dock-mount`, writes it into
  the copy, and only warns about a missing `--dock-z` for frame mounts.
- `Virtual Testing/yudx.test` switches to `'flying_gantry'`, clears the saved
  height, saves a row without Z and dry-runs a dock before restoring the frame
  row; a unit test covers the `--dock-mount` substitution.

Why: the docs asserted one mounting as the only one, and the single flag could
not say which of the two frame arrangements a machine had.

## R35 — No guide assumes frame-mounted docks any more (2026-12-06, shipped in `v0.1.0-test`)

- **The pages that still told everyone to save a Z now name the mounting.**
  Step 5 of `conversion/README.md`, `Virtual Testing/REAL_PRINTER.md`,
  `docs/first-change.md`'s "dock height is not set" note, `docs/validation.md`
  (the status header and the `TEST_DOCK` dry run), `docs/testers.md`'s
  `TOOL_ALIGN_*` paragraph, `docs/macros.md`'s `TOOL_ALIGN_DONE` row and
  `docs/files.md`'s `configure.py` example all said or implied a frame-mounted
  row. They now say what `'flying_gantry'` skips and what the two frame-mounted
  options need.
- `docs/files.md`'s installer example passes `--dock-mount frame_front_top` and
  explains the three values, including that `--dock-z` is used only by the
  frame-mounted options. `docs/validation.md` expects `mount=…` in
  `TOOLCHANGER_STATUS` and records no dock Z for a gantry mount.
- `05_test.cfg`'s `TOOL_ALIGN_DONE` description says the height is saved only on
  frame-mounted rows. No behaviour change: docs and one macro description.

Why: R34 introduced the three mountings, but the pages a converter or someone
running the virtual test reads first still gave one set of instructions.

## R36 — Docs name the exact dock-mounting line (2026-12-06, shipped in `v0.1.0-test`)

- **Every page that sends someone to the dock-mounting setting now names the
  line they will actually find:** `variable_dock_mount`, not the `dock_mount`
  variable the macros read. That covers `docs/hardware.md`, `docs/testers.md`
  (the mounting section and the error list), `docs/verify.md`,
  `docs/first-change.md`, `docs/macros.md`, `docs/validation.md`,
  `conversion/README.md`, `README.md`, `Virtual Testing/REAL_PRINTER.md` and
  the comment beside `variable_dock_position_z` in `00_config.cfg`.
- Value examples read `variable_dock_mount: 'flying_gantry'` and so on, which
  is the text in the shipped file. `configure.py --dock-mount` and the
  `dock_mount` macro variable are unchanged, so existing configs and the
  virtual test are unaffected.

Why: a tester who searches `00_config.cfg` for `dock_mount:` finds
`variable_dock_mount:` and nothing else; the docs should hand them the exact
string to look for.

## R37 — Other settings named by their exact line (2026-12-06, shipped in `v0.1.0-test`)

- **The rest of the settings the guides tell you to check or set now carry the
  `variable_` prefix they have in the files:** `variable_cmd_after_docking`,
  `variable_dock_clearance`, `variable_dock_direction`, `variable_dock_origin`,
  `variable_idle_temp`, `variable_push_distance`, `variable_max_watts`,
  `variable_hard_watts` and `variable_heater_watts`. That covers
  `docs/files.md`, `docs/verify.md`, `docs/first-change.md`, `docs/macros.md`,
  `docs/printing.md`, `docs/validation.md` and `integrations/README.md`.
- Only the names changed: values, defaults and macro behaviour are untouched.

Why: the same reason as R36 - a guide should hand you the string that is in the
file, not the macro's internal variable name.

## R38 — Last bare setting names given their exact line (2026-12-06, shipped in `v0.1.0-test`)

- **A full name scan of the guides found seven more settings written without
  the `variable_` prefix**, after R37's list: `variable_extruder_open_dist` and
  `variable_extruder_close_dist` (`docs/hardware.md`), `variable_max_ramping`
  (`docs/printing.md`, `docs/validation.md`), `variable_prime_x/y/z`
  (`docs/verify.md`) and `variable_wipe_on_pickup` (`docs/macros.md`).
  `PROGRESS.md`'s dock notes now use `variable_dock_clearance` and
  `variable_dock_mount` as well.
- **The scan found nothing else.** Every `variable_…` name, every
  `[gcode_macro …]` name and every `NAME=` parameter in the guides was compared
  against `toolchanger/*.cfg`: all 76 variables, all 80 macros and every
  documented macro parameter exists. The remaining capitalised words are Klipper
  commands, slicer placeholders, pin names or external tools, not this package's
  settings. Per-tool fields such as `standby_temp` and `spool_id` stay bare
  because that is how their macros read them.
- Only names changed: values, defaults and macro behaviour are untouched.

Why: R36 and R37 fixed the names they found by hand; a mechanical scan of the
whole tree is what proves the guides no longer hand a reader a string that is
not in the file.

## R39 — Macro table matches each macro's real arguments and defaults (2026-12-06, shipped in `v0.1.0-test`)

- **Every command in `docs/macros.md` was checked against its
  `[gcode_macro …]` block.** All 36 rows name macros that exist, and every
  parameter they list is one the macro reads. The fixes were defaults and
  optional arguments:
  - `SET_DOCK_ROW` shows `[Z=…] [PITCH=…] [PITCH_Y=0] [TOOLS=…]` — it also
    accepts `PITCH_Y` and `TOOLS` — and says that `Z` falls back to the saved
    dock height, so a frame row needs it the first time only.
  - `SAVE_TOOL_OFFSET` shows `[X=0] [Y=0] [Z=0]`; an axis left out is saved
    as 0.
  - `SCHEDULE_HEAT` shows `TEMP=180`, its real default.
  - `SET_TOOL_LED` shows the default colour `[R=0.2] [G=0.8] [B=0.2]`.
  - `UNLOAD_FILAMENT` and `FILAMENT_REMOVE` list `[STAGED=1]`, the staged
    retract their text already described.
  - `PAUSE` shows `[X=0] [Y=0] [Z=20]`, the park position it moves to.
- `[DRY=1]` and `[PRIORITY=1]` stay as opt-in flags: the macros default them
  to 0, which is why the value shown is the one you pass.
- Only documentation changed: no macro code, defaults or behaviour.

Why: the table is what people copy, so a missing argument or a bracketed value
that is not the real default sends them to the macro's error message instead.

## R40 — Reference pages use real macro arguments and defaults (2026-12-06, shipped in `v0.1.0-test`)

- **`docs/verify.md`, `docs/printing.md` and `docs/testers.md` were checked the
  same way as the macro table.** The commands and defaults that did not match:
  - `docs/verify.md` showed `PITCH=` and `DIR=Y-` as required; both have
    defaults, so they are `[PITCH=…]` and `[DIR=Y-]`, and the dock-row `Z` is
    `[Z=…]` (a gantry row has no height to save).
  - `docs/verify.md` listed `CANCEL_PRINT` among the macros with park
    coordinates. It takes none - it docks the tool - so only `START_PRINT`,
    `END_PRINT` and `PAUSE` (default `X0 Y0`) are named.
  - `docs/printing.md` said tools chosen with `TOOLS=` / `FILAMENTS=` /
    `COLORS=` fall back to `STANDBY_TEMP`. They wait at `variable_idle_temp`;
    `STANDBY_TEMP` (default 180) is used only with `STANDBY_ALL=1`.
- Everything else matched: `TOOL_ALIGN_START`/`DONE`, `SET_DOCK`,
  `SET_STANDBY_TEMP`, `PREHEAT_TOOL`, `SCHEDULE_HEAT PRIORITY=1`, the spool
  commands, the `START_PRINT`/`END_PRINT` park defaults (`X0 Y0`), `--lead`
  (default 45 s), `--time-scale` (1.6), and the 170 °C / 100 W / 115 W values
  quoted.
- Only documentation changed: no macro code, defaults or behaviour.

Why: these are the pages someone reads while commissioning, so a
required-looking argument that is optional, or a default that is not the one
the macro uses, costs them a refused command.

## R41 — File map and runbooks use the macros' real calls and arguments (2026-12-06, shipped in `v0.1.0-test`)

- **`docs/files.md`, `docs/first-change.md`, `docs/hardware.md` and
  `docs/validation.md` were checked against the config.** Two kinds of fix:
  - `docs/files.md` said `START_PRINT` calls `PRIME_LINES`, `CLEAN_NOZZLE`
    and `START_STANDBY`. It actually calls `SCHEDULE_HEAT`, `STOP_STANDBY`
    and, with `PRIME=1`, `PRIME_LINES`; `CLEAN_NOZZLE` and `START_STANDBY`
    are manual macros only.
  - `PITCH` and `DIR` were written as required in `SET_DOCK_ROW` and
    `SET_WIPE_POS` on the other pages. Both have defaults (the configured dock
    pitch, and `Y-`), so they are shown as `[PITCH=…]` and `[DIR=Y-]`.
- Everything else matched: the shipped speeds (60/120/30 mm/s), dock origin and
  pitch, direction/clearance/push, `configure.py` flags and exit code 2, the
  `TEST_DOCK` / `TEST_ALL_TOOLS` messages, `RESUME`'s 10 mm purge, the probe's
  3 samples and 0.05 tolerance, `verify_heater` 20 s / gain 1, wipe Z 2.5, the
  `END_PRINT` / `START_PRINT` park defaults, and the startup check's per-tool
  sections (`[extruder]`, `dock_fan_tn`, `_VARS_Tn`, `Tn`).
- Only documentation changed: no macro code, defaults or behaviour.

Why: `docs/files.md` is the map used when removing a macro, and the runbooks
are followed command by command, so a wrong caller or a required-looking
optional argument sends the reader to an error the page did not predict.

## R42 — The macro reference lists every macro (2026-12-06, shipped in `v0.1.0-test`)

- **Six user-facing macros and the `T0`–`T7` group were missing from
  `docs/macros.md`.** Added with their real parameters and defaults:
  - `T0` … `T7` — mount that tool, then set the Spoolman active spool when
    one is assigned.
  - `CHANGE_TOOL TOOL=n` — dock the mounted tool and mount Tn; `TOOL=-1`
    docks only. `TOOL` is required.
  - `PARK_TOOL` — `CHANGE_TOOL TOOL=-1`.
  - `SET_CURRENT_TOOL TOOL=n` — declare a hand-mounted tool; saves it,
    zeroes the gcode offset and does not move.
  - `START_PRINT` — the slicer values it reads (`BED_TEMP=60`,
    `EXTRUDER_TEMP=220`, `INITIAL_TOOL=0`, `TOOLS_ORDER=''`,
    `ADAPTIVE_MESH=0`, `PRIME=0`, `STANDBY_ALL=0`, `STANDBY_TEMP=180`),
    per-tool temperatures and the `TOOLS`/`FILAMENTS`/`COLORS` fallback
    that defaults to 1.
  - `END_PRINT [X=0] [Y=0] [Z=20]` — parks, stops the queue, cools, moves.
  - `CLEAR_PAUSE` — clears the host pause state and the crash flag.
- Also names the internal `_`-prefixed helpers (`_TOOLHEAD_CFG`,
  `_VARS_T0` … `_VARS_T7`, `_CONFIG_CHECK_END`, `_PRINT_CONFIG_ERROR`,
  `_TOOLCHANGER_DOCK_LOAD_TOOL`, `_APPLY_TOOL_SETTINGS`, the `_TCH_*`
  macros and the two test assertions), so no macro in `toolchanger/` is
  unaccounted for, and says they are not for direct use. The only `_`
  commands meant to be typed remain `_TCH_HELP` and `_TCH_POWER_STATUS`.
- Only documentation changed: no macro code, defaults or behaviour.

Why: a reference that leaves out the macros people use every day (`Tn`,
`CHANGE_TOOL`, `PARK_TOOL`) and the two print-lifecycle macros sends readers
to the source or to guesswork, even when the arguments are correct elsewhere.

## R43 — README and interfaces page match the dock and hall commands (2026-12-06, shipped in `v0.1.0-test`)

- **`README.md`** showed `SET_DOCK_ROW X=… Y=… Z=… PITCH=…` without brackets
  even though `Z` and `PITCH` have fallbacks (the saved dock height and
  `variable_dock_pitch`), and the same paragraph says a flying gantry needs no
  Z. It now reads `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…]`.
- **`docs/interfaces.md`** said the hall-sensor placeholders are commented out
  in `02_setup.cfg`; they live in the per-tool `tool_N.cfg` files. Corrected.
- Checked and unchanged: `START_PRINT` (`ADAPTIVE_MESH=1`),
  `SET_TOOL_PA TOOL=n ADVANCE=0.04`, the `_TCH_PA` variable names,
  `_TCH_HEAT_TICK` in `02_setup.cfg`, `_TCH_FILAMENT_RUNOUT` (defined in the
  optional filament example and called with `TOOL=n`),
  `TEST_DOCK TOOL=0 DRY=1`, `CHANGE_TOOL TOOL=1`, and the configure example
  (flags, default mount, non-zero exit while placeholders remain).
  `docs/references.md` names no macros.
- Only documentation changed: no macro code, defaults or behaviour.

Why: the README is the install path, so a required-looking `PITCH`/`Z` there is
followed literally, and the interfaces page is where people look before
enabling hall sensors.

## R44 — Status page matches CI; one latch threshold in the docs (2026-12-06, shipped in `v0.1.0-test`)

- **`PROGRESS.md` said CI Test 1 was still red** and that the next step was to
  chase a Klippy error. The workflow has passed on the current commit; the
  status and the "exact next step" now say so and point at hardware validation.
- **The latch threshold was stated three ways.** `docs/hardware.md` has the
  mechanism right: the first ~3 mm of retraction is normal, then the one-way
  bearing locks and opens the clamp; the configured open move is 5 mm.
  `docs/macros.md` said "more than ~5 mm" opens the gears, and
  `docs/verify.md` / `docs/validation.md` told testers the clamp should not
  release at 5-40 mm. All now say opening starts past ~3 mm, a 5 mm pull opens
  the clamp, and that is why `UNLOAD_FILAMENT` uses a staged retract.
- Only documentation changed: no macro code, defaults or behaviour.

Why: a status page that contradicts a green CI run sends the next session
chasing a fixed bug, and a tester following the clamp test would record a
failure where the machine is behaving as designed.

## R45 — Handoffs, agent rules and status point at the current docs (2026-12-06, shipped in `v0.1.0-test`)

- **The three tester handoffs were audited against the current pages.** Their
  links, release and issue references still resolve (#4-#7 exist; #7 is the
  hardware-validation issue). Two statements were sharpened: the frame-mounted
  dock height is needed the first time only (it is saved after that), and the
  evidence line now says the smoke-test macros run, not just that macros
  compile.
- **`AGENTS.md` gained the rules this docs pass relied on:** every macro name,
  argument, default and config location in the docs must match the config;
  paths, links and anchors must resolve; and the three handoff messages must be
  refreshed whenever tester instructions change. It also requires `PROGRESS.md`
  to state the latest CI result and the real next step.
- **`PROGRESS.md`** records the latest full link/path/anchor audit (25 files,
  138 links, 97 local, none broken) and the green CI run.
- Only documentation changed: no macro code or defaults.

Why: the handoffs are sent as-is to strangers, so a stale dock-height rule or a
claim weaker than the evidence undersells or misleads the first tester.

## R46 — Python bytecode is ignored so test runs leave the tree clean (2026-12-06, `09a6c4d`)

- **`.gitignore` now ignores `__pycache__/` and `*.pyc`.** Running the 16 unit
  tests left four untracked `__pycache__` directories, and a careless
  `git add -A` would have committed bytecode. Verified by running the suite:
  exit 0, `git status` empty afterwards, and `git check-ignore` resolving both
  patterns.
- **`PROGRESS.md`** records the rule in its workspace list.
- No configuration, macro or default changed, and nothing a tester runs is
  affected, so `v0.1.0-test` did not move.

Why: a dirty tree hides real changes, and bytecode in a config repository is
noise a reviewer has to rule out before trusting a diff.

## R47 — The tester invites share one structure, and the bug list admits its count (2026-12-06, shipped in `v0.1.0-test`)

- **The three send-as-is tester messages were aligned** on one skeleton: what the
  build is, what the goal is, the same eight milestones in the same order - build,
  wire, flash and record the IDs, install, set the dock row, check the machine's
  own values, first cold tool change, and the heater measurement - what to send
  back, and the same links. The dock row is its own milestone now, and the novice
  version gained the verification step it was missing. The technical, plain and
  novice versions keep their own register and their own detail.
- **The copy-paste invite on this page** follows that skeleton and carries all
  four links: the machine project, this release, the report issue, and the
  "For testers" page itself.
- **"Two things that look like bugs and are not" now says three.** The section
  has listed three items since it was written - dock not calibrated, dock height
  not set, and the placeholder row sitting off the bed.
- **`v0.1.0-test` was moved to the commit that carries these changes**, so the
  release a tester downloads has the wording and the heading they were sent.
- The three tester messages live in the chat, not in this repository; this entry
  records the page fix and the in-repo copy of the invite.

Why: the invites are read by a stranger deciding whether to spend an evening on
this, and a heading that miscounts its own list is exactly the detail that makes
a careful reader trust the rest of the page less.

## R48 — The shared handoff may run to 100 lines (2026-12-06, `903067e`)

- **The line cap moved from 80 to 100**, in `AGENTS.md` rule 3 and in the
  header of `PROGRESS.md`, so the shared state record has room to explain
  itself instead of compressing each fact into a fragment.
- **`PROGRESS.md` was rewritten inside the new room and lands at 98 lines.**
  The CI run history is now a nested list of the runs that shaped the
  workflow, and the docs-pass revisions are grouped by area instead of
  living in one 1,400-character line: wiring and docks (R30-R33), settings
  named by their exact line (R34-R38), macros (R39-R42), status and handoffs
  (R43-R45), housekeeping and invites (R46-R47). Every fact survives - the
  workspace, `gh`, Python and no-hardware limits are word for word.
- **Nothing a tester reads changed**, so `v0.1.0-test` stayed at `c9bd1aa`.

Why: a cap that is too tight does not shorten the record, it turns each
bullet into a run-on line that has to be read twice to be believed.

## R49 — Reports are filed by the same eight milestones the invites send (2026-12-06, shipped in `v0.1.0-test`)

- **Issue #7 now asks by milestone, in the invite's words.** It carried a
  capability list and asked "which item", while the invites told testers to
  report "for each milestone", so a report saying "milestone 6" had nothing
  to attach to. The issue lists the eight - build, wire, flash and record IDs,
  install, dock row, per-printer values, first cold tool change, heater
  measurement - asks for the Klipper and package versions, pass or fail, the
  console text, and which milestones were not done.
- **The release notes say the same eight** in the start-here sentence, and the
  report line asks which milestone was reached.
- **`Virtual Testing/KNOWN_LIMITS_ISSUES.md`** keeps the same text, as the
  record of what issue #7 covers.
- Nothing in the package changed, and `docs/testers.md` already said eight;
  the tag moves so the download and the published issue agree.

Why: an instruction to report "milestone 6" is decoration unless milestone 6
exists where the report is filed.

## R50 — The tester page counts the same eight milestones it asks testers to report (2026-12-06, shipped in `v0.1.0-test`)

- **`docs/testers.md` was carrying two counts and a missing step.** "The order,
  at a glance" listed seven, the step-by-step had eleven, and neither contained
  the per-printer verification that the invites call milestone 6. The glance
  list is now the eight milestones with the step range each covers, and the page
  gained step 9, checking the values that vary, which moves the first tool
  change to 10, the heating measurement to 11 and the report to 12.
- **It no longer reads as one recipient.** "If you are thinking about being the
  first" became "It is going out to a pre-release test group", and the
  copy-paste invite inside the page opens on the group and says early build,
  like the three sent versions.
- **`README.md`** says "real machine results are what it needs most" instead of
  "a first machine result", and its For testers line names the eight rather than
  "assemble, wire, flash, install, test".
- The settings, macros and wiring did not change, so a tester's install is the
  same; only the reading is.

Why: the invites ask for a report by milestone number, so the page they link to
has to show those numbers, or every tester has to translate.

## R51 — Hardware validation reports arrive through an issue form (2026-12-06, shipped in `v0.1.0-test`)

The invites, the tester page and issue #7 all ask for the same facts, but a
free-text comment lets every tester answer a different subset of them.
`.github/ISSUE_TEMPLATE/hardware-validation.yml` now asks for them in one order:
the furthest milestone reached (0-8), printer, Hydra revision, toolhead board,
connection, Klipper version, build, heater rating, the measured current with all
eight heaters on, what each milestone did, console text, what went untested, and
a confirmation that the machine can be offline.

Two fields are chosen rather than typed - milestone and connection - because
those are the two that decide which part of the runbook a report belongs to. The
build arrives prefilled with `v0.1.0-test`, and the console field is a plain text
box that asks for a paste rather than a photo.

`docs/testers.md` step 12 and the copy-paste invite inside it now send testers to
the form, and the page states the build the whole group is on.

Why: eight reports in the same shape can be compared, counted and closed; eight
free-form comments cannot.

## R52 — `v0.1.0-test` stays put for the whole test window (2026-12-06, this entry)

Agent rule 3 used to move the tag to every commit that touched something a tester
reads, so the zip always matched the docs. That works while the docs are being
polished and breaks the moment a group is reporting: two testers' reports then
describe different files without either of them knowing.

The rule is now the opposite. The tag stays on one commit for the window; a fix
that truly cannot wait is cut as a new tag (`v0.1.1-test`) with its own release
notes, and testers are told which build they are on. The three invites gained a
line naming the build and saying it is fixed, and the release body says the same.

Why: a report is only comparable to another report if both name the same
download, and a pinned tag is the cheapest way to guarantee that.

## R53 — The tester page is linked at the frozen tag, not `main` (2026-12-06, this entry)

With the tag frozen but `main` still moving, a page reached through
`blob/main/docs/testers.md` would eventually describe files the tester does not
have. Every reference to the page from outside it now points at
`blob/v0.1.0-test/`: both `README.md` entries, the issue form (and its runbook
link), the copy-paste invite inside the page, and the three sent invites.

The page's own relative links to `wiring/`, `mcu/` and the other guides are left
alone: viewed at the tag they resolve inside the tag, which is the tree the
tester downloaded.

Why: the instructions and the download have to be the same tree for the length
of the window, and a pinned link is cheaper than remembering not to edit.

## R54 — Reports go through the form only, not into issue #7 (2026-12-06, this entry)

Issue #7 and the release body still offered a comment as a way to report, and the
technical invite said so outright ("if you'd rather just comment"). That is the
one thing a report form cannot fix: a report in a comment arrives in whatever
shape the commenter chose.

Both now send reports to the form and say what the form asks for, and the three
invites dropped the comment alternative and the "Discussion: #7" link beside it.
Issue #7 stays as the record of the limit, with the milestone list and the
warning against reporting a simulated result as a hardware result.

Why: one channel is only one shape if there is no second channel.

## R55 — README reports through the form as well (2026-12-06, this entry)

`README.md` still told anyone testing on a machine to "report results in the issue
tracker", which is the second route R54 removed everywhere else. It now links the
hardware validation form in that sentence.

Why: a route named in one file is a route people use, however many other files
were fixed.

## R56 — The invite is an invite again (2026-12-06, this entry)

The three invites had grown into the whole testing plan: a numbered eight-step
walkthrough, a list of what to send back, and a links block. That duplicated the
tester page and made each message a wall of text. They are now what an invite
should be - what the build is, what it is for, how honest its status is - with
three links in it: the test build, the tester page, and the report form.

The milestones moved to where they are used. `docs/testers.md` opens with the
eight, one line each, and now links each one to the page it needs: the upstream
project, wiring, MCU options and interfaces, the install steps, dock placement,
verification, first tool change and the validation runbook. The numbered steps
follow, unchanged. The copy-paste invite inside that page shrank to the same
short shape.

The issue form and issue #7 stop citing "the milestones the invite names" and
point at the page instead, because the invites no longer contain them.

Why: an invite that contains the instructions has to be re-sent whenever an
instruction changes, and nobody reads an eight-step plan in a DM.

## R57 — The invite ends at the download, and the page carries the instructions (2026-12-06, `0bbcf1c`, superseded by R60)

Two sections were still duplicating the tester page: a link to the instructions
and a link to the report form. Both are gone from all three invites and from the
copy-paste invite inside `docs/testers.md`. A message is now the project, what the
build is for, the honest status, the test-build link and the one warning about not
printing until the first tool change passes. The release page is what leads to the
page, and the page contains the instructions, the eight linked milestones and the
report step.

Changing the page under a frozen tag means a new download, so this revision cuts
`v0.1.1-test` and moves every live reference to it: the zip link and the root
folder name in step 4, the build name in step 12, both `README.md` entries, the
issue form's two doc links and its build field, the release body and issue #7.
`v0.1.0-test` stays published and is marked superseded, so links already sent
still resolve.

Why: an invite is a reason to look, not a manual, and a page that cannot be
updated in place has to ship as a new download.

## R58 — One invite, a plain milestone list, and the credits on the page (2026-12-06, `312814b`, superseded by R60)

Three invites became one. The version written for someone who has never used a
terminal explained the job best, so it is now the only invite: kept in
`maintainers/invite.md`, no longer called novice, and without the aside about a
ready-to-assemble kit, which an invitation does not need.

`docs/testers.md` lost two things and gained one. The eight milestones are a plain
list again - linking each one made the summary look like the whole job, when the
instructions are the numbered steps below it, and the page now says that outright.
The "If you are the one inviting someone" section moved out of the tester package
into `maintainers/invite.md`, where testers will not trip over it. And the page
ends with credit links for every project the package builds on, repeated in short
at the bottom of the release notes.

Why: a tester does not need an invite, and a summary with links competes with the
steps it summarises.

## R59 — The last references to three invites and to reporting in #7 are gone (2026-12-06, `d531eed`, superseded by R60)

A sweep for the two claims this run of revisions retired found one of each still
live. `docs/validation.md` closed by telling testers to paste its four report
blocks into issue #7; it now sends them to the hardware validation form.
`PROGRESS.md` still described three invites and "the invites' eight milestones";
both now say one invite and the same eight milestones.

The tag was re-cut to this commit as well, so the download's copy of the runbook
matches the rest - nothing has been sent yet.

Why: one stale sentence in a page testers read is enough to send their report to
the wrong place.

## R60 — `v0.1.1-test` is folded back into `v0.1.0-test` (2026-12-06, shipped in `v0.1.0-test`)

The two tags differed in nine files, every one of them documentation: the tester
page, the runbook's report line, `README.md`, the issue form, the agent rules, the
records, and the new `maintainers/invite.md`. Not one settings file differed -
`toolchanger/`, `optional/`, `mcu/`, `wiring/`, `integrations/` and the converter
are byte-identical.

A version number that claims a change the download does not have is worse to hand
a tester than a single release, so `v0.1.1-test` is gone, tag and release, and
`v0.1.0-test` was moved one last time - still before anything was sent - onto the
commit that carries the corrected docs. R57-R59 now cite their commits rather than
the deleted tag. `v0.1.0-test` is the frozen download from here.

Why: one build, one name, one place to report against.

## R61 — Link audit before sending: four links that would have wasted a tester's time (2026-12-06, shipped in `v0.1.0-test`)

A full pass over the thirty markdown files - relative paths, heading anchors, and
every external URL in the tester-facing docs and the README - found the document
links sound and four links wrong:

- Step 4's zip link pointed at `archive/refs/tags/v0.1.0-test` without the `.zip`,
  which is a 404. It downloads again.
- The same step named the folder `yudx-klipper-0.1.1-test`, left over from the
  folded tag: a tester would have looked for a folder that does not exist.
- `mellow.knotlogic.com` no longer resolves at all, so both credits entries and
  the release body point at Mellow's GitHub instead.
- `github.com/hartk096/sexbolt` is gone; the Sexbolt endstop lives in hartk1213's
  MISC repository, which is where the reference now points.

Everything else checked out: all local paths and heading anchors resolve, both
invite links answer, and the Mainsail, Klipper, Katapult, Moonraker, Hydra,
Fluidd, Mainsail-Crew, Spoolman, OrcaSlicer, KAMP and LDO links return 200. The
AliExpress item and Raspberry Pi documentation answer in a browser but refuse
this machine, which is bot protection rather than a dead link.

## R62 — Rendered-page check: one code block was hiding which command was which (2026-12-06, shipped in `v0.1.0-test`)

The tester page was read on GitHub at the tag, not just in the source. It renders
correctly: eight milestones as an ordered list, all twelve steps in order with
their bold lead-ins, no literal markup anywhere, the zip link downloading and the
form link opening, the credits list and the GPL line intact, and the page header
showing `v0.1.0-test`.

One thing was wrong on screen. Step 3's ID commands were one block with the
`# CAN` and `# USB` comments padded out to the right-hand edge, so at a normal
window width both comments fell outside the visible area: the two commands looked
identical, and the one that matters - the CAN query - was the one whose label was
cut off. Each label is now on its own line above its command, so the block reads
correctly at any width and the longest line fits without sideways scrolling.

## R63 — The tester page gets an anchor per step and a longer expected-failure list (2026-12-06, no tag move)

The twelve steps were bold paragraphs, so the page had no outline and no way to
link one. "I'm stuck at step 8" could not be sent as a link. Each step is now a
heading, numbered as before, so the page has a contents list on GitHub and every
step has a URL. It also says at the top that it is kept current while the build it
installs stays pinned.

The expected-failure section grew from three entries to five: Klipper refusing to
start with `__` still in the files, and heaters sitting queued rather than
ramping, are both the design working. Each of those has cost a tester a confused
hour when it goes unnamed.

No tag move: the download is the build, this is instructions.

## R64 — The front page says which build testers are on (2026-12-06, no tag move)

`main` has run ahead of the release and will keep doing so. Someone who lands on
the repository's front page was reading docs newer than the build they were
handed, with nothing to tell them. A line at the top now names `v0.1.0-test`,
links the tester page and the release, and says it has not run on a printer.

The two tester-page links in the README were pinned to the tag and are relative
again, so they follow the page as it is clarified.

## R65 — The download is a file on the release, not a generated archive (2026-12-06, no tag move)

Every download link pointed at GitHub's auto-generated archive of the tag, which
changes if the tag ever moves and disappears if it is deleted. The archive is now
attached to the release as `yudx-klipper-0.1.0-test.zip`, and the tester page and
the release notes point at that file.

The file is built from the same tree as the tag - the settings inside are
identical - and rebuilt after documentation fixes, so the page and the download
agree. The tag itself has not moved.

## R66 — The heater reading has a decision attached (2026-12-06, no tag move)

Stage 2 asked for the peak heater current and stopped at "if it is over 5 A,
stop". That leaves the one hardware number the whole test exists to get with no
path after it. The runbook now carries the three cases and what each one changes:
under 5 A nothing; 5-6 A means bigger cartridges, so `variable_heater_watts` gets
the real rating and `variable_max_ramping` drops to 1; a single heater alone over
5 A means the cartridge is outside the 120 W the fuse assumes, so the machine
stays offline and the report decides a new build.

The numbers are the shipped ones - `variable_max_watts: 100`,
`variable_hard_watts: 115`, `variable_heater_watts: 48`, `variable_max_ramping: 2`
against a 5 A time-delay fuse at 24 V - so the table can be checked against the
files rather than taken on trust.

## R67 — The invite asks the one question that makes reports comparable (2026-12-06, no tag move)

Three wiring schemes with different boards and different failure modes: without
knowing which one a tester is on, two reports can disagree and both be right. The
invite now asks for one line - stock direct, Mellow Fly Lite with a UTOC, or USB
and power with no CAN bus - and the maintainer notes say to aim for one of each
before calling the wiring covered.

It also says how the test ends now that there is no schedule: report as you go,
half a run is a report, no deadline, and the build stays put until the reports
stop. A tester who thinks they must finish sends nothing.

## R68 — The download is frozen, and the page says so honestly (2026-12-06, no tag move)

Step 4 said the attached zip "cannot change under you". It had already been
rebuilt and re-uploaded twice in one evening, so the sentence promised something
the repository had not done. The file is now final: one last upload carrying this
wording, then no more rebuilds for the rest of the window.

The page and the release notes say what is actually frozen - the settings inside
the zip - and where corrections go: to this page, which is edited freely because
it is instructions, not the build. `AGENTS.md` carries the same rule, so a later
session cannot quietly replace the download testers already have.

If the settings themselves turn out to be wrong, that is a new tag and a new file
with its own release notes and a line saying which build testers are on. That was
the rule for the tag; it now covers the file as well.

## R69 — The report form is checked before anyone is asked to use it (2026-12-06, no tag move)

The form was read field by field and a filled-in report was rendered from dummy
values, because the live form needs a signed-in session this host does not have.
The template itself is sound: fourteen elements - thirteen answers and one
confirmation checkbox - three dropdowns, ten of them required, a title prefix,
and a markdown intro that renders.

Two links were wrong. Both pointed at `blob/v0.1.0-test`, which is the older copy
of the pages: no step anchors, three expected failures instead of five, and the
download sentence that was corrected in R68. A tester arriving from the current
page and clicking through the form would have read the superseded text. Both now
point at `main`.

Two descriptions were ambiguous. The milestone dropdown now says it means the
eight milestones and not the step numbers, because both are numbered on the page;
and the heater rating says "unknown" is a valid answer, matching what the Hydra
field already said and what the current field allows.

The first attempt at that wording used a colon inside an unquoted YAML scalar,
which made the template invalid and would have broken the form for everyone. It
was caught by parsing the file before the next push and fixed with a dash.

## R70 — The report form asks one question at a time, and a zip user can answer it (2026-12-06, no tag move)

Two things in the form were set up to collect contradictory answers. The toolhead
dropdown offered "None - direct wiring" and the connection dropdown offered
"Stock direct wiring, no toolhead board", so a tester could choose no toolhead
board in one field and CAN in the other and nothing objected. The duplicate option
is gone: connection now asks only what bus the Hydra and mainboard use, and says
that a machine with no toolhead board can still run the Hydra on CAN. The toolhead
field says it is a different question.

The runbook's report template asked for "Package commit (git rev-parse HEAD)",
which nobody who installs from the release zip can produce - there is no clone in
the folder they extracted. The form gained "Package commit or zip", optional,
where the zip file name is a complete answer and the commit is for anyone who
cloned. The runbook block asks for the same thing in the same words, so the form
and the page no longer disagree about what to send.

The form is now fifteen elements, ten required. Parsed after editing, because a
stray colon in this file once invalidated the whole template (R69).

## R71 — The page stops asking testers to translate between two numberings (2026-12-06, no tag move)

The eight milestones each carried "(step 1)", "(steps 4-7)" and so on, so a
tester who reached step 7 had to work out which milestone that was before they
could say where they were - and the report form asks for a milestone. The
brackets are gone. The milestone list is now only checkpoints, one line above the
steps says the steps are the work and the milestones are what they add up to, and
the section intro no longer explains brackets that no longer exist.

Nothing renumbered: the milestones stay one to eight, the steps stay one to
twelve, and the runbook keeps its stages. What changed is that no page asks the
reader to convert between them.

## R72 — The report form was finally filled in, and one option was too long for it (2026-12-06, no tag move)

A signed-in session appeared, so the form was opened for real and filled with
dummy values from top to bottom - milestone 4, eight 48 W heaters, 4.6 A peak, a
failed dock, console text, the confirmation ticked. Nothing was submitted and no
issue was created; the tab was closed.

What worked: the template renders, every description shows, the title carries its
"[hardware validation]" prefix, the build field arrives prefilled with
`v0.1.0-test`, the new "Package commit or zip" field appears without a required
mark, the three dropdowns keep their selection, and the page links resolve.

What did not: the chosen toolhead option was cut to "None - the carriage is wired
straight to the main..." in the closed control, so a tester could not confirm what
they had picked without reopening the menu. It now reads "None - carriage wired to
the mainboard", which fits.

Also worth knowing: Create stays enabled with the form incomplete - GitHub only
complains on the click - so a half-filled report can be sent by accident, and the
optional fields arrive as "No response" rather than being omitted.

A 404 appears in the browser console on load; it is a GitHub static asset, not
this template.

*Entries are appended at the bottom as new revisions land.*

## R73 — One sample report filed through the form, then closed (2026-12-07, no tag move)

The form was submitted for real, to see what a finished report looks like rather
than a filled-in tab. Title marked SAMPLE, and every machine field says DUMMY:
milestone 4, an example 350 x 350 mm printer, Hydra rev 0.0, no toolhead board,
CAN, a made-up Klipper version, the build prefilled, 8 x 0 W heaters, current "not
measured", a pass/pass/fail milestone list, console text, the skipped milestones
and a closing note. The confirmation box was ticked and Create was pressed.

The issue was filed as #10 and closed straight away (not planned) with a comment
saying no machine was involved, so it stays out of the open list and nobody reads
it as a result. The four real issues were untouched.

What the submission confirmed: the template fills the body in form order with one
`###` heading per question, the console text arrives in a fenced `text` block, the
optional fields still appear when filled, and the build field keeps its prefill.
The closed issue stays readable as an example of the layout, which is the point of
having filed it.

## R74 — The converter run on all three examples, and two bugs it found (2026-12-07, no tag move)

Ran the whole prep chain on the three tracked configs - Voron 2.4 Octopus,
Voron Trident Octopus and the stock SV08 - because it had only ever been
reported against SV08.

| Config | Clashes before | Changes made | Clashes after |
|---|---|---|---|
| Voron 2.4 | 3 sections | extruder, probe, fan, PRINT_START, PRINT_END | none |
| Trident | 3 sections | the same five | none |
| SV08 | 5 sections, 8 macros | 19, including the stock toolhead MCU | none |

Every step exited 0 and every converted copy re-checked clean. On SV08 the
stock toolhead MCU and the five sections using its pins were disabled as
intended, which is the case the fixtures were built for.

Two bugs, both still open:

1. The console print drops the first line of the report. `main()` inserts five
   header lines, then prints `report[6:]`, so the first real change - `[extruder]`
   on both Vorons, `CLEAN_NOZZLE` on SV08 - is invisible on screen while the
   file has it. `report[5:]` is the fix.
2. Only a toolhead MCU literally named `extra_mcu` is detected. A probe config
   with `[mcu EBBCan]`, `[neopixel]`, `[adxl345]`, `[temperature_sensor]` and
   `[extruder]` naming its pins came out with the MCU section and three pin users
   untouched, so Klipper would fail on a machine whose stock CAN toolhead board
   had been removed. The Voron kit configs the group is using name their board
   something else, so this is the gap that matters before any of them converts.

Neither is fixed here: the page still tells people to read every report line and
to remove the stock toolhead MCU by hand, so the damage is a confusing run rather
than a silent one.

## R75 — The stock toolhead is removed whatever its MCU is called (2026-12-07, no tag move)

R74 found the converter only recognised a toolhead board named exactly
`extra_mcu`, which is the SV08's name for it. A Voron kit calls the same thing
`EBBCan` or `SB2209`, so those configs converted with the removed board's sections
still live, and the page never said clearly that the stock toolhead goes with it.

Converter, both bugs from R74:

- every `[mcu <name>]` that is not the unnamed mainboard is disabled, whatever the
  name, and each section whose pins name it goes with it (`neopixel`, `adxl345`,
  `temperature_sensor`, `extruder`, ...), each one listed in the report;
- the report is printed from its first change, so the console and the file agree.

The tester page gained a section before the milestones: the changer replaces the
stock toolhead in the same spot, and the config loses that board's `[mcu]`, its
extruder, fan, TMC, probe and every pin that named it. The converter README and
the Test 3 page say the same thing in one line each.

Verified: 17 unit tests pass; all three example configs convert with 6, 6 and 20
changes, zero clashes on re-check, exactly one `[mcu]` left each; the kit-style
`[mcu EBBCan]` probe now loses the board and all three sections that used its
pins. Not run on hardware, and no config was booted in Klipper.

## R76 — One page to pick the build, and the installer stopped duplicating an MCU (2026-12-07, no tag move)

Choosing between the combinations meant reading the wiring schemes, the firmware
page and the install steps and assembling them yourself. `docs/start.md` now does
that: two questions, four builds (direct wiring; Fly Lite with everything on CAN;
Fly Lite on CAN with the Hydra on USB; all USB), the parts each one adds, the
firmware builds it needs, and one `configure.py` command per build. It says which
seven pins are still to fill, and gives the command that finishes them. It is
linked from `README.md`, the tester page and the converter page.

Testing the command before writing it down found a real fault: `configure.py`
replaced the `[mcu Hydra]` block but left the template's `[mcu toolhead]` in place,
so every CAN, USB and mixed copy came out with two `[mcu toolhead]` sections - a
duplicate Klipper refuses to load. The toolhead block is now removed first and the
new text inserted after it; direct wiring still writes no toolhead block at all.
Two unit tests cover the counts.

Verified: 19 unit tests pass; the four interfaces write one `[mcu Hydra]`, and one
`[mcu toolhead]` except direct, with no `__TOOLHEAD_CAN_UUID__` left; a direct run
given the seven pins exits 0 and says "No placeholders left"; every relative link
on the new page resolves. Not run on hardware.

## R77 — One input for which machine this is (2026-12-07, no tag move)

The chooser knew the wiring but not the printer, so the dock mount was a guess
every builder had to make. `configure.py` now takes `--printer`:

| Value | Sets `variable_dock_mount` |
|---|---|
| `voron-24` (Voron 2.4, Formbot 2.4 kit) | `flying_gantry` |
| `voron-trident` | `fixed_gantry` |
| `sv08` | `flying_gantry` |
| `custom` (the default) | nothing; you pass `--dock-mount` |

It presets only the mount, because that is the one setting that follows from the
machine's kinematics rather than from a measurement, and it prints what it set and
why. An explicit `--dock-mount` still wins, the default stays `frame_front_top`,
and an unknown name stops with the list of accepted ones.

Verified: 22 unit tests pass, including preset, override and custom; the four
values write the mount in the table above; an unknown name exits with the list.
`docs/start.md` carries the table and `docs/files.md` the flag. Not run on
hardware.

## R78 — A machine catalogue instead of three hard-coded names (2026-12-07, no tag move)

R77 hard-coded three printers in the code, which is the wrong shape for a package
that any CoreXY, CoreXZ or bed-slinger can be converted to. Profiles now live in
`machines/printers.json`, and the code reads them:

| Profile | Covers |
|---|---|
| `voron-24`, `voron-trident`, `sv08` | the three machines with fixtures in this repo |
| `corexy-gantry` | CoreXY/CoreXZ where the gantry moves in Z - V-Core 4, VzBot, Mercury One and their copies |
| `corexy-movebed` | CoreXY with a Z-moving bed and fixed gantry |
| `bed-slinger` | Cartesian bed-slinger, Ender 3 class |
| `cartesian-gantry` | Cartesian with a Z-moving gantry |
| `custom` | anything else; the builder passes the mount |

Each profile carries label, kinematics, which axis moves in Z, the mount it
presets and a note saying why, so the reasoning is visible rather than implied.
`--list-printers` prints all of them and exits (it no longer needs `--out`), an
unknown name stops with the list, an explicit `--dock-mount` still wins, and
adding a machine is one JSON entry - no code change and no new test.

The run also prints the build it inferred, because the wiring choice and the
printer choice only make sense together: toolhead board, number of firmware builds
(two direct, three otherwise) and whether a CAN adapter is needed.

Verified: 26 unit tests pass, including listing every profile, refusing an unknown
name with the list, `--out` still required for a real run, and the catalogue
loading from the JSON file; two profiles were run for real (`bed-slinger` and
`corexy-gantry`) and wrote the mount each advertises. Not run on hardware, and no
GPIO numbers or dock rows are guessed for any machine.

## R79 — The catalogue is a grid: three motions, three dock styles (2026-12-07, no tag move)

R78 shipped seven profiles picked by hand, which is not the shape of the problem.
The changer fits three motion systems and the docks park in three ways, so the
catalogue is now that grid:

| | `gantry` | `fixed` | `front` |
|---|---|---|---|
| `corexy` | `corexy-gantry` | `corexy-fixed` | `corexy-front` |
| `corexz` | `corexz-gantry` | `corexz-fixed` | `corexz-front` |
| `cartesian` | `cartesian-gantry` | `cartesian-fixed` | `cartesian-front` |

- `gantry` - the docks ride the gantry that moves in Z, so no dock height
- `fixed` - fixed gantry with a moving Z bed, docks on the frame, height absolute
- `front` - flying gantry, docks fixed to the front extrusion, height absolute

`voron-24` and `sv08` remain as shortcuts to `corexy-gantry`, `voron-trident` to
`corexy-fixed`, and `custom` stays for anything the builder specifies.
`--list-printers` prints the grid, each cell with its note.

The file is validated on load: a kinematics outside corexy/corexz/cartesian, a
style outside gantry/fixed/front, or a mount that disagrees with the style stops
the tool and names the entry. Delta and polar machines are out of scope, and the
page now says so rather than implying `custom` covers them.

Verified: 29 unit tests pass, including that all nine cells exist with the mount
their style implies, and that a mismatched or unknown entry is refused;
`--list-printers` prints the grid; `corexy-front` was run for real and wrote
`frame_front_top`. Not run on hardware.

## R80 — CoreXY and Monolith only, two dock mountings (2026-12-07, no tag move)

R79 offered CoreXZ and Cartesian as well, which the changer is not intended for.
The catalogue is now four cells:

| | `gantry` (docks ride the Z-moving gantry) | `fixed` (fixed gantry, moving Z bed) |
|---|---|---|
| `corexy` | `corexy-gantry` | `corexy-fixed` |
| `monolith` | `monolith-gantry` | `monolith-fixed` |

Monolith is the Monolith3D gantry platform, which LDO sells as milled kits for
both a V2.4 frame and a Trident frame, so it gets both columns. Shortcuts:
`voron-24` and `sv08` to `corexy-gantry`, `voron-trident` to `corexy-fixed`,
`monolith-24` to `monolith-gantry`, `monolith-trident` to `monolith-fixed`, and
`custom` for anything the builder specifies.

`frame_front_top` stays a supported mounting - docks on the front extrusion of a
flying-gantry machine - but it is a choice on a machine rather than a machine
class, so it is not a catalogue cell; `--dock-mount frame_front_top` still works
and the page says so. Bed-slingers, CoreXZ and delta machines are now stated as
out of scope.

Validation narrowed with it: kinematics must be `corexy` or `monolith`, style
`gantry` or `fixed`, and the mount must match the style, or the tool stops and
names the entry.

Verified: 29 unit tests pass, including all four cells present with the mount
their style implies and a mismatched entry refused; `--list-printers` prints
`Kinematics: corexy, monolith   Dock styles: gantry, fixed`. Not run on hardware.

## R81 — Custom builds describe themselves (2026-12-07, no tag move)

R80 left `custom` as an empty profile that only accepted `--dock-mount`, which
read as "the catalogue is the list of supported printers". Most Monolith and
CoreXY machines are not in any list - custom frames, modified kits, conversions -
so the custom path is now first class:

| Flag | Values | Effect |
|---|---|---|
| `--kinematics` | `corexy`, `monolith` | names the motion in the build summary |
| `--dock-style` | `gantry`, `fixed` | sets `flying_gantry` or `fixed_gantry` |

Precedence is `--dock-mount`, then `--dock-style`, then the profile's own style,
then the shipped `frame_front_top`; a run with neither flag still works and says
what it chose. The catalogue is now only for naming a machine you want to reuse,
and `docs/start.md` says so: a custom build, a kit modification or a conversion
needs no entry, just the two flags, and the conversion commands for an existing
printer sit right after.

Verified: 30 unit tests pass, including five custom combinations (monolith/gantry,
corexy/fixed, style only, neither flag, and `--dock-mount` overriding the style);
four of those were also run for real and wrote the mount each time, with
`machine: custom build - ...` explaining the choice. Not run on hardware.

## R82 — Custom CoreXY is the way in (2026-12-07, no tag move)

R81 gave custom builds the flags; this makes them the route the page leads with,
because most CoreXY and Monolith machines are one-off frames, modified kits or
conversions rather than a named product.

`configure.py` now writes `BUILD_SHEET.txt` into `--out` on every run. It is
generated from the same values as the configs - machine, dock row, placeholders
still open, install order - so it cannot disagree with them, and a builder who has
never seen this repository has one page to follow instead of five. `docs/start.md`
is reordered to match: "Describe your machine" leads with the two custom flags and
the sheet, the 2x2 cell table and the named shortcuts come after under "Or start
from a name", and the page says plainly that the catalogue is not the list of
supported machines.

Two defects found while wiring the sheet up:

- it recorded `sys.argv`, so a run started from Python (or the test runner) wrote
  the wrong command line; it now takes the argv `main` was given;
- `CAN adapter` said "UTOC-1 or U2C" for `--interface direct`, where the toolhead
  is wired to the mainboard and no adapter is used. Fixed in both the sheet and the
  end-of-run summary.

Verified: 31 unit tests pass, including the new sheet test (machine line, a missing
placeholder, `SET_DOCK_ROW`, and the real command line). Ran custom corexy/gantry,
corexy/fixed with a dock height, and Monolith/fixed for real: each wrote the mount
it printed, `direct` reported `CAN adapter: none`, and each folder got a sheet.
Not run on hardware.

## R83 — One revision across the whole repo (2026-12-07, no tag move)

Five owners worked the repository at once - generator, converter, reference docs,
tester docs, root pages and links - and a read-only verifier re-ran every check
afterwards. Single-step changes were producing one defect per turn; this closes
the backlog in one pass.

Generator (`configure.py`):

- **Mixed wiring was inverted.** `--interface mixed` wrote a CAN UUID into a
  `serial:` line and a USB path into `canbus_uuid:`, the inverse of
  `mcu/mixed.cfg.example` Variant C1, the only arrangement sanctioned with a Fly
  Lite. It now writes Hydra on USB and the toolhead on CAN.
- `--pin` with an unknown name, a duplicate with a different value, an empty
  value, or no name is refused and lists the real placeholders.
- Pins, tool count and pitch are validated **before** `--force` deletes an
  existing copy, so a typo no longer destroys a filled-in config.
- `--out` naming a file gives a clear message instead of a `NotADirectoryError`.
- `--tools` is bounded by the shipped `tool_*.cfg` files (1..8 today).
- `--pitch` of zero or less is refused; `--pitch-y` stays free to be negative.
- `--dock-z` is not written for `flying_gantry`, matching `--help` and the
  template comment; the summary and sheet say the height is not used.
- The sheet title follows `--tools`, and its dock row is one line with the height
  in one of three honest states.
- The still-placeholder warning also covers `direct` wiring.
- `--list-printers` columns no longer collide, and the help/docstring theming
  matches the ten profiles.

Converter (`Printer Config Converter/convert_config.py`):

- Stock-MCU names are collected across the whole input folder, so a `[mcu
  EBBCan]` declared in one file no longer leaves live `EBBCan:` pins in another.
- The `extra_mcu` text heuristic is gone: a comment mentioning the stock board
  could previously delete the mainboard block, leaving zero `[mcu]` sections.
- Single-file input no longer writes to the directory and dies; report paths
  outside the repo fall back to absolute.
- README matches the code, including the third report heading.

Docs:

- Tester step 7 was undoable: three `__`-shaped tokens must not be edited (the
  header comment, the commented dock-sensor blocks, `T{ t }__SPOOL_ID`). It now
  defines a blank precisely and lists them.
- `CANCEL_PRINT` was described as heating cold tools; `_TCH_CANCEL_CLEANUP` heats
  nothing because the latch E-moves are legal cold. The macro comment said the
  same stale thing and is corrected.
- `_TCH_POST_DOCK_COOL` never sets a tool to 0 mid-print; `_TCH_POWER_STATUS` and
  `HEAT_STATUS` output formats were swapped; there is no "carousel".
- Build D no longer claims the Fly Lite, `--printer` no longer claims to only
  pre-fill a mount, and the mixed/USB restrictions are stated where they apply.
- Four internal macros added to the list; two duplicated headings removed.

Gates:

- `virtual-test.yml` now runs the unit suite before the Klipper layers, so the
  generator and converter are covered by CI for the first time.
- Verified: 40 unit tests pass, 70 macro bodies compile through
  `jinja2.Environment('{%','%}','{','}')`, 31 Markdown files with zero broken
  paths or anchors, `--list-printers` and a real mixed run checked field by
  field. Not verified: anything on hardware.

## R84 — The build page is the interface (2026-12-07, no tag move)

"The four builds" was a table a user had to translate into an `--interface`
value, and two of the page's own choices were not reachable at all: no toolhead
board with a USB Hydra printed an instruction to delete a block by hand, and a
USB toolhead board on a CAN Hydra was not offered.

The three choices the page actually asks for are now the interface:

- `--build a|b|c|d` reproduces the four rows exactly, one letter per row, and
  `--list-builds` prints them with the two choices behind each.
- `--toolhead-board none|flylite|usb` with `--hydra-bus can|usb` covers all six
  combinations. The two the table leaves out now work, so the "delete the block
  yourself" paragraph is gone.
- `--wizard` asks machine, dock style, build and IDs on a terminal, then writes
  the same folder; without a TTY it says so instead of hanging in a script.

IDs are validated against the bus each one lands on, before `--force` can touch an
existing copy: a CAN slot needs the twelve hex characters `canbus_query.py can0`
prints, a USB slot the `/dev/serial/by-id/...` path `ls /dev/serial/by-id/`
prints. Passing the wrong form used to write a config that could not connect; it
is now refused with the command that prints the right value.

The end-of-run summary and `BUILD_SHEET.txt` carry the build letter, the toolhead
board, the Hydra bus, the firmware count and the adapter that build needs -
including that UTOC-1 also feeds the Fly Lite 24 V, and that U2C is toolhead-only
on build C.

Docs: the table is described as a flag, the four commands use `--build`, the flag
table gained the five new flags, and `--tools` no longer claims 1 to 32 when the
package ships eight tool files.

Verified: 45 unit tests pass, including each build letter's `[mcu]` blocks, both
extra combinations, the wizard through a fake terminal, wrong-form ID refusal and
`--list-builds`. All four letters and both extra combinations were also run for
real and checked by hand. Not verified: anything on hardware, including whether
the Fly Lite's 24 V really comes off the UTOC-1 on a given bench.

## R85 — The machine-side generator, vetted and joined (2026-12-07, no tag move)

`CNCTrix/corexy-klipper-config-gen` was offered as a second repository. It is the
machine side of the same problem - a printer.cfg for any CoreXY or Monolith frame
from a guided form or the CLI - and it is sound:

- 392 unit tests pass on this host (`OK (skipped=8)`, invoked as
  `PYTHONPATH=<repo> python -m unittest discover -s . -t .` from `tests/`); the
  6 loader errors on a naive run are only the import path, not the code. A 147-test
  Playwright suite covers its browser form, four configs are pinned byte-for-byte
  in `tests/golden/`, and CI parses every bundle with Klipper's own
  `ConfigFileReader` and loads them through `klippy` with per-chip dictionaries.
- Data lives in JSON catalogs with a generated schema per catalog and a drift
  check; every value carries a source, and unpriced options are left out. GPL-3.0,
  so text can move between the two repositories without a licence question.

Vetted join, tested rather than assumed: its four golden configs, run through this
package's converter, lose exactly the stock toolhead chain - `[mcu toolhead]`,
`[extruder]`, `[tmc2209 extruder]`, `[probe]`, `[fan]`, `[heater_fan hotend_fan]`
and `[adxl345]` when the accelerometer sat on the toolhead - and gain
`[include toolchanger/*.cfg]`. The conflict checker then reports no shared sections
and no shared macros, because the generator keeps start/end macros in
`essential_macros.cfg`, which this package does not define.

What was deliberately not taken: its generator, catalogs, Pyodide browser form and
Klipper load harness are not copied here. Duplicating them would make this package
a second config generator, and the two failure modes stay separate - a machine
that does not home is the generator's, a changer that does not dock is ours. What
this package did adopt from the review: nothing in code, a documented join in
`docs/start.md` and a credit in `docs/references.md`.

Verified: 45 of our tests still pass, its 392 pass here, and the convert step above
ran against all four of its golden configs with the sections listed. Open question
for the upstream repo, not this one: whether the generator should offer the
changer as an output option.

## R86 — The join keeps the slicer's start gcode (2026-12-07, no tag move)

R85 proved the chain on committed samples. Running it on a **freshly generated**
bundle (`generate.py --printer flying_gantry --bed 300 --board octopus_v1_1
--toolhead btt_ebb36_42_can_v1_2 --connection can`) found a gap that the samples
had hidden:

- The generator writes `[gcode_macro PRINT_START]` and `[gcode_macro PRINT_END]`.
  This package writes `START_PRINT` and `END_PRINT`. The converter lists the stock
  names in `EXTRA_TARGETS` and disables them as "functional equivalents defined by
  YUDX" - so after conversion the slicer's start gcode called a macro that no
  longer existed. Klipper would answer `Unknown command: PRINT_START` at the start
  of the first print, with the machine homed but nothing heated.

Fix: `toolchanger/08_compat.cfg` defines `PRINT_START` and `PRINT_END` as thin
aliases forwarding `{rawparams}` to `START_PRINT` and `END_PRINT`. The converter's
claim is now true, Voron-derived configs work unchanged, and a slicer profile needs
no edit. Two tests hold it: every name in `EXTRA_TARGETS` must exist in the shipped
package, and the compat file must define both aliases with the forwarding bodies.

Re-ran the full chain after the fix: generated bundle with 0 errors, converter
disables `[mcu toolhead]`, `[extruder]`, `[tmc2209 extruder]`, `[probe]`, `[fan]`,
`[heater_fan hotend_fan]`, `[adxl345]`, `PRINT_START`, `PRINT_END`, then 19 files
merge to 150 sections with **zero duplicates**, `PRINT_START`/`PRINT_END` coming
from `08_compat.cfg` and `START_PRINT`/`END_PRINT` from `03_print.cfg`.

Also found and documented: both converted files must be copied. Keeping the
original `essential_macros.cfg` beside the changer leaves two `PRINT_START` macros
and Klipper refuses to load - `docs/start.md` now says which copy to use.

Verified: 47 unit tests, 72 macro bodies compiled, 31 docs pages with 0 broken
paths. The end-to-end run above is the evidence for the join.

## R87 — Intake: read your config, do not ask (2026-12-07, no tag move)

The catalogue answered "which printer?" with a list, which is the wrong question
for a prebuilt, a kit with vendor files or a one-off frame. What the changer
actually needs is four facts, and the printer's own `printer.cfg` already holds
them.

`Printer Config Converter/inspect_config.py` is that intake. It reads a file or a
`printer_data/config` folder and writes `MACHINE_INVENTORY.txt` plus
`machine.json`. It reports kinematics, AB (two motors) or AWD (four), Z count,
whether `[quad_gantry_level]` puts the docks on the moving gantry or `[z_tilt]`
means a fixed gantry and a moving bed, the stock toolhead MCU, and the exact
sections the changer replaces. It never prints an MCU identifier, only `set` or
`placeholder`.

Two classification defects were found while testing it against real generated
bundles: Klipper names the four-motor CoreXY kinematics `generic_cartesian`, so
the label read as a bed-slinger, and its Z motors are `[stepper z]` rather than
`[stepper_z]`. The analyzer reads the carriages and both spellings instead of
trusting the label.

`convert_config.py` gained `--out`, `--dry-run` and a **motion guard**: a
conversion that would disable a `stepper`, `carriage` or `tmc2209 stepper`
section is refused before anything is written. That is the AWD case where the
second X and Y motors share the toolhead board for want of driver slots; the
printer would load and drive half its axes. `--allow-motion-removal` overrides it
and records the decision in the report.

`configure.py --from-config` takes that `machine.json`, fills kinematics and dock
style (explicit flags still win), refuses a stopped or out-of-scope inventory,
and writes a **Detected from your config** block into `BUILD_SHEET.txt` so the
sheet states where the machine description came from.

New page: `docs/bring-your-own-config.md`, the three ways in (working prebuilt,
new custom build, vendor config you do not want to edit), linked from `README.md`,
`docs/start.md` and the converter README.

Verified: 62 unit tests (15 new: AB vs AWD, `generic_cartesian` mapping, a motor
on the toolhead board, out-of-scope, an existing changer, no identifiers in the
report, converter refusal and override, dry run writing nothing, `--from-config`
filling and refusing), the analyzer run on real AB and AWD bundles from the
sibling generator, and `--from-config` producing a copy whose `00_config.cfg`
carries `flying_gantry` from that inventory. Not verified: hardware.

## R88 — Fewer than eight tools, and a row that has to fit (2026-12-07, no tag move)

A machine too small for eight docks is the common case, not an edge case, and
`--tools` did not really support it: the copy still contained `tool_4..7.cfg`, so
a four-tool machine received `[extruder4]`..`[extruder7]` on live Hydra heater
pins with nothing attached, `[heater_fan dock_fan_t4..7]`, and `T4`..`T7` macros
that the core then refused at call time. That is a start-up fault on a machine
that was asked for four tools.

`configure.py` now copies `tool_0..tool_{n-1}.cfg` only and names the files it
left out. Every macro already worked from `variable_tool_count`, so `T0..T2` on a
three-tool machine behave as they do on eight.

With an inventory in hand the build sheet also states whether the dock row fits:
`position_max` is read for X, the row is compared against it, and a run that
overflows warns and writes the reason into `BUILD_SHEET.txt`. Eight docks at
40 mm pitch need 280 mm of travel past the first dock's offset, which is where a
250 mm machine runs out.

Verified: 66 unit tests (four new: a four-tool copy carries only four tool files
and no `[extruder4]`, a row that does not fit is reported, one that fits says so,
and travel is read from the config), plus a real `--tools 4` run. Not verified:
hardware.

## R89 — The intake stops lying, in four places (2026-12-07, no tag move)

Four failures found by running the tools on real shapes instead of fixtures.

1. **A config not named `printer.cfg` never got the changer.** The converter only
   appended `[include toolchanger/*.cfg]` when the output file was called
   `printer.cfg`; handing it `mymachine.cfg` produced a copy with no include and a
   report that said nothing about it. It now finds the file that holds `[printer]`
   and writes the include there, and the report names that file.
2. **The inventory contradicted the converter.** A hotend wired to the mainboard
   (no toolhead board) was reported as "nothing replaced" while the converter
   disabled `[extruder]` and `[fan]` as sections the package defines. The list is
   now the converter's own list, with a reason per section: on the stock toolhead
   board, or defined by the changer.
3. **`[include]` was not followed.** Passing a single `printer.cfg` read that file
   only, so a machine whose leveling and macros live in included files looked like
   it had no gantry leveling. Includes inside the config folder are resolved and
   read, with a cycle guard and no walking outside the folder.
4. **`--out` could sit inside the source.** A converted copy in the source folder
   was converted again on the next run; it is refused now.

Also: the fit check reads Y as well as X, so a diagonal row (`--pitch-y`) is
checked against `position_max` of both axes; and `--from-config` accepts a bundle
`manifest.json` from `CNCTrix/corexy-klipper-config-gen`, which makes the join a
record rather than a re-parse. AWD from a manifest carries a note that the extra
X/Y motors must stay on the mainboard, because the changer removes that board.

Verified: 72 unit tests (six new: include target, `--out` inside source, a
mainboard hotend listed as replaced, includes followed from a single-file source,
the Y fit check, and a generated manifest accepted). Real runs: `mymachine.cfg`
now gets the include, a 6-tool install writes 15 files and names the two tool
files it skipped, `--tools 9` is still refused. Not verified: hardware.

## R90 — Three configs from the wild, and what the intake got wrong (2026-12-07, no tag move)

The fixture suite had been passing while three real configs each broke something.
Tested: a Voron 2.4 gist with an EBB36 on CAN, an LDO Trident template with a
NiteHawk toolhead board on USB, and a four-motor AWD V2.4 (`jontek2/V2-AWD-klipper_config`,
`[stepper_x] [stepper_x1] [stepper_y] [stepper_y1]` plus a Fly NH36).

1. **The motion guard missed `stepper_x`.** Its pattern required `stepper` followed
   by whitespace or end of name, so `[stepper_x]` - the spelling every CoreXY uses -
   was not a motion section. On the 2.4, whose X endstop sits on the EBB
   (`endstop_pin: EBB:PB6`), the converter disabled `[stepper_x]` with the toolhead
   board and reported success: a config that cannot move, from a "ready" verdict.
   The pattern now covers `stepper_x`, `carriage_x`, `extruder_stepper` and their
   `tmc2209` blocks, and the inventory imports it rather than keeping a copy.
2. **The refusal now names the pin.** It says `[stepper_x] - uses endstop_pin on
   the removed stock toolhead MCU EBB`, so the fix is obvious: rewire that endstop
   to the mainboard. "Move those motors to the mainboard" was wrong advice for an
   endstop.
3. **`key = value` was unreadable.** The AWD config writes `position_max = 300`
   (Klipper accepts `=` as well as `:`); the intake reported travel as unknown, so
   the row-fit check silently did nothing. Both separators are read now.
4. **Eddy-current probes were invisible.** The AWD machine's `[beacon]` section
   reported as "probe: none found". `beacon`, `cartographer`, `scanner` and
   `eddy` are recognised.
5. **Missing includes were silent.** The 2.4 includes `mainsail.cfg`, `heatsoak.cfg`,
   `KAMP_Settings.cfg` and a speed-test macro that were not in the folder; the
   inventory read one file and said nothing. It now lists them under `not read:`
   with the reason, because a `PRINT_START` in an unseen file survives conversion
   and collides with this package's.
6. Smaller: fan and heater counts include `heater_fan`, `controller_fan` and
   `heater_bed`; the AWD provenance reads `stepper_x/stepper_y with x1/y1`; and the
   printed next command points at the `--out` folder actually written instead of
   the default `inspection/`.

Verified: 77 unit tests (five new: underscore motion section refused end-to-end,
`=` travel, Beacon detection, missing include reported, next command path). Real
runs: 2.4 now `stop: motion sections would be disabled` and the converter exits 1;
the AWD reads `awd (4 motors)`, travel X300 Y300, probe `beacon`, 5 fans; the Trident
reads `fixed` with 3 Z motors and reports its commented-out `position_max`. Not
verified: hardware.

## R91 — Direct wiring, which never worked (2026-12-07, no tag move)

Build A wires the extruder stepper, both fans and the probe straight to the
printer mainboard: there is no toolhead board. The package writes those seven
pins as `toolhead:__NAME__`, and nothing rewrote the prefix, so a build-A copy
came out with `[mcu Hydra]` only and `step_pin: toolhead:gpio24` — an unknown pin
chip name, from a run that reported "No placeholders left".

Worse, typing `--pin PROBE_PIN=toolhead:gpio22` (which the help text suggested)
produced `^toolhead:toolhead:gpio22`, because the template already carried the
prefix.

Both are fixed by deciding the prefix from the wiring instead of from the text a
user types: `clean_pin` drops any `MCU:` prefix it is given, and a direct build
rewrites `toolhead:` out of the copies. Board builds are unchanged at one prefix.
The seven signals are the same seven in every build; the table in
`docs/interfaces.md` now says which board each lands on, and the generated header
in `00_config.cfg` no longer claims direct builds keep a `[mcu toolhead]`.

The intake now also offers the donor's own pins: when the stock extruder, fans
and probe were wired to the mainboard, `inspect_config.py` reports them as
`suggested_pins`, and `--from-config` prints them as ready `--pin NAME=value`
lines in `BUILD_SHEET.txt`. Those pins are free once the stock toolhead goes and
they are exactly what a direct build needs. They are suggested, never applied: a
toolhead-board pin is not offered at all, since it leaves with the board.

CI gained a **both wiring extremes** step: a direct build must contain no
`toolhead:` and no `[mcu toolhead]`, a board build must contain `toolhead:PA6`
once and never `toolhead:toolhead:`.

Verified: 81 unit tests (four new: no doubled prefix, direct pins on the
mainboard, freed pins suggested, toolhead pins not suggested), real build-A and
build-B runs with the same seven pins, and the generated `00_config.cfg` checked
by eye for both. Not verified: hardware.

## R92 — Two part-cooling blowers at one speed (2026-12-07, no tag move)

The head carries two part-cooling blowers, and the package offered one `[fan]`
output with no guidance: parallel wiring worked but was never stated, and two
sockets had no supported path at all. Either way the two sides must run at the
same speed, which is a wiring fact, not a slicer setting.

`--part-fans 1` (default) keeps the single output and now says in the build
sheet that the two blowers go in parallel on it, with the current to check.
`--part-fans 2` asks for `PART_FAN2_PIN`, inserts a `[multi_pin part_fans]`
block and points `[fan]` at it, so Klipper writes both pins on every fan change:
one `M106`, two sockets, one speed, no macro and no slicer change. Klipper
documents this exact use (`pin=multi_pin:my_fan` in `[fan]`), and Mellow's own
fan reference shows the same pattern.

Socket count is where it bites. The Fly Lite has **two** controllable fan
outputs, not three, and the heatsink fan takes one — so a Fly Lite build with
`--part-fans 2` gets a note saying to wire the blowers in parallel or move the
second fan to another board. A generic USB toolhead board is told to check for
three outputs. Direct wiring is told the mainboard needs two spare part-fan
outputs plus the heatsink fan.

Verified: 85 unit tests (four new: two pins reach `[fan]` through the multi_pin,
the default leaves the second socket commented, `PART_FAN2_PIN` is required only
when asked for, a Fly Lite is warned), and both builds generated and read back.
Not verified: the multi_pin block loaded by Klipper itself — the CI smoke test
runs a fixed config, and the unit tests check the generated text, not Klippy.
Not verified: hardware.

## R95 — Three outside machines, and an endstop mistaken for an axis (2026-12-07, no tag move)

Formbot Voron 2.4 R2 (350 cubed), Formbot Voron Trident R2 (350x350x250) with the
CAN wiring system, and a stock Sovol SV08.

Both Formbot kits stopped the intake with "motion sections would be disabled". The
cause was not a lost motor: `[stepper_x]` has `step_pin: PE6`, `dir_pin: PE5`,
`enable_pin: !PC14` on the mainboard and only `endstop_pin: ^EBBCan:gpio24` on the
toolhead board. A section was removed wholesale if *any* live line named the stock
MCU, so a live axis was being refused, and with `--allow-motion-removal` it would
have been deleted.

The rule is now the driver, not the section: a motion section is refused only when
`step_pin`, `dir_pin` or `enable_pin` names the removed board. Otherwise the
section is kept, the offending line is commented with the reason, and the copy and
report both say which pin needs a new home on the Fly Lite or the mainboard. The
conversion no longer refuses for this reason; it asks.

Read results: 2.4 - corexy, 4 Z motors, QGL, `gantry` docks on the flying gantry;
Trident - corexy, 3 Z motors, `z_tilt`, `fixed` docks on the frame; SV08 - corexy,
4 Z motors, QGL, `gantry`. All three converted, passed the clash check and produced
a build sheet with the right kinematics, mount and dock style. SV08 travel reads
X 355 Y 364 from its own `position_max`; both Formbot kits leave `position_max`
commented with 250/300/350 variants, so travel is reported as unknown and the
dock-row fit is left unchecked rather than guessed.

SV08 also shows a donor with **two** part-cooling fans (`[fan_generic fan0]` back,
`[fan_generic fan1]` front, plus `fan3` exhaust). Both are on its toolhead MCU, so
the YUDX copy drives one part-cooling output; on a Fly Lite they splice in
parallel, and `--part-fans 2` is the option when the board has the sockets.

Verified: 85 unit tests (one rewritten: endstop on the toolhead board keeps the
stepper, driver on it still refuses), all three runs above, macro compile clean.
Not verified: Klipper loading these copies (no host here), hardware.

## R96 — The three tracked fixtures, and a size nobody could state (2026-12-07, no tag move)

The fixtures in `Virtual Testing/examples` (`voron2_octopus`, `trident_octopus`,
`sv08`) ran the same chain as the outside machines: intake, converter, clash
check, `--from-config`, build sheet. All three: verdict ready, nothing relocated
(single Octopus mainboard, no stock toolhead MCU), five or thirteen sections
replaced, and the expected machine line - 2.4 `gantry`/QGL, Trident `fixed`/
`z_tilt`, SV08 `gantry`/QGL with fit checked at 355 mm.

Every section the converter disables as "defined by YUDX" was checked against
`toolchanger/*.cfg` by name: 5, 5 and 13, and all of them exist there. That audit
matters because the alternative is a macro the printer needed being commented out
on the strength of a claim.

The one gap: both Voron files comment out `position_max` for 250, 300 and 350 and
pick none, so travel was unknown. The intake said so, but the build sheet simply
had no fit line, which reads as "fits". Now the sheet says "fit: not checked - no
X travel in the source config; pass --travel-x <mm> or measure the dock row by
hand", and `--travel-x`/`--travel-y` supply the size, so an 8-tool row at 40 mm
pitch is checked against 350 instead of skipped.

Also learned about the tool itself: `configure.py` refuses to write into a folder
that already exists without `--force`, which is why two earlier sheet reads looked
stale. The guard is right; the runs above use `--force`.

Verified: 87 unit tests (two new: travel supplied, travel absent), the three
fixtures end to end, macro compile clean. Not verified: Klipper loading the
copies, hardware.

## R97 — A machine that exists only as screenshots (2026-12-07, no tag move)

The fourth machine came as two photos of the generator's review-and-download page,
not as a config. What the page states: flying gantry, AB motors (2 XY drivers),
4 Z motors, 350 mm bed with a 350x350x350 build area, 750 W DC bed, 48 W hotend,
24 V board plus a 48 V driver rail, enclosed 60 C, B3950 bed thermistor, 20T XY
pulleys, 120 V/60 Hz mains, **Fysetc Spider v2.2 (F446 @ 12 MHz)**, traditional
cable bundle, connection `n/a`, dragon_burner toolhead, 2510 hotend fan,
**probe: sensorless**, **XY homing: sensorless**, **Z homing: endstop at bed
centre**, start macros none.

It is stored as `Virtual Testing/examples/spider_ab_350/manifest.json` so the
generator's bundle path stays exercised, and `SOURCES.md` records where it came
from and that it is a transcription rather than a download.

Reading it through: corexy, AB, 4 Z, QGL, `gantry` docks, fit checked at 350 mm,
and - because the machine says cable bundle and no CAN - build A, direct wiring.
All seven toolhead pins land on the Spider with no `toolhead:` prefix.

The page describes a printer being **built** - the donor as it stands - not the
machine after conversion. Three of its rows are therefore donor state the changer
is designed to supersede, and none of them is a conflict with this repo:

- **probe: sensorless** - the stock toolhead has no probe. Each YUDX toolhead
  carries the Omron, which becomes `[probe]` and the Z datum, so a build from this
  manifest asks for `PROBE_PIN` because the package supplies that switch.
- **Z homing: endstop at bed centre** - replaced by `probe:z_virtual_endstop`, the
  package's own setting, for the same reason.
- **XY homing: sensorless** - untouched: `[stepper_x]` and `[stepper_y]` keep their
  driver endstops and the changer never rewrites them. It stays the builder's
  choice; dock repeatability is worth measuring, which is advice, not a refusal.

Board arithmetic checked for the fan question: the Spider v2.2 has three fan
outputs (FAN0 PA13, FAN1 PA14 on v2.2, FAN2) plus 12/24 V RGB headers that
Fysetc's own docs say can serve as fans. So direct wiring covers heatsink plus one
part-cooling output without splicing; a second part-fan output needs an RGB header
repurposed, which is why the default here stays one output with the blowers in
parallel.

Verified: 88 unit tests (one new: the manifest builds a direct-wiring copy with no
`toolhead:` and a 350 mm fit), both runs above, macro compile clean.
Not verified: hardware, and the Spider pin names above are the board's documented
ones - the copy still needs the real pins from the machine.

## R99 - The manifest decides the build, and one marker per pin (`configure.py`, 2026-12-07)

Re-running the Spider v2.2 fixture on 2026-12-07 showed R97 had overstated it:
with only `--from-config`, the copy came out as build B (Fly Lite on CAN) on a
`frame_front_top` mount, because `normalise_detection` read the manifest's
kinematics and travel and threw away its wiring and its printer choice. The test
that covered it had been handed `--build a --dock-style gantry` by hand, so it
never noticed.

- `normalise_detection` now reads `electronics.toolhead_wiring` (falling back to
  `electronics.connection`) and `selection.printer`: a cable bundle means no
  carriage board, CAN or USB means one on that bus, and a flying-gantry printer
  means gantry docks. `--build`, `--toolhead-board`, `--hydra-bus` and
  `--interface` still win; `--interface` defaults to nothing only so the
  manifest can fill it in.
- `fill_placeholders` no longer writes two markers on one pin. The templates
  invert the extruder direction and enable and pull the probe up, and the intake
  offers the donor's freed pin with its own marker attached, so following the
  sheet produced `enable_pin: !!PD4`, which Klipper refuses. The same marker
  twice is now kept once; two different markers (`!` in the file, `^` from the
  builder) are refused with the pin named.
- The build sheet names the tester page by URL, not as a repo-relative path that
  does not exist inside the copied folder.

Verified: 93 unit tests; the Spider manifest alone (build A, `flying_gantry`,
six pins, `enable_pin: !PE4`, no `toolhead:` anywhere); the Voron 2.4 fixture
re-read and its freed pins applied (`enable_pin: !PD7`, no `!!` in any file);
the tester link fetched (200, with `## Step by step` and `### 8.` present).
Not verified: hardware.

## R100 - Any config, and every gap explained (`configure.py`, `inspect_config.py`, 2026-12-07)

The ask was that a generic or prebuilt machine work "no matter what", and that
anything the tool cannot know be explained rather than left as a blank. Three
changes:

- **The donor's wiring picks the build.** When the extruder, part fan and hotend
  fan were wired straight to the mainboard and no pin names another board, the
  copy is build A. Before, every config without a stated interface fell back to
  build B (Fly Lite on CAN), which is wrong for a direct-wired machine and was
  silent about it. The sheet now prints a `wiring:` line saying which way it went
  and what to pass to choose the other. Pins that name a board the config does
  not define (an EBB whose `[mcu]` lives in another file) keep the machine on a
  board build, which is why `inspect_config.py` records `toolhead_pins`.
- **Every blank explains itself.** Each remaining `__PLACEHOLDER__` prints, and
  is written into the sheet under *What each blank is, and how to find it*, four
  lines: what it is, why the copy cannot start without it, how to find it on the
  board or with which command, and where to read more. The two CAN UUIDs also
  name their own flags.
- **Every guess explains itself.** Dock style, travel and dock height, when the
  config could not supply them, are listed under *Facts this run had to guess,
  and how to settle each* with the symptom to look for on the printer and the
  flag or macro that settles it. `inspect_config.py` gained the same block, *What
  this config does not say, and how to supply it*, and `--from-config` now says
  exactly how to make the `machine.json` it wants instead of just naming the
  file.

Verified: 97 unit tests (four new: a mainboard-wired donor builds direct by
itself, a board-wired donor says why it stays B, every blank prints what/why/find,
the sheet lists the guesses); a synthetic generic `printer.cfg` (mainboard only,
no leveling section, commented travel) through inspect and configure, reaching
build A, "Where this run had to guess" for dock style and travel, and the full
blank guide; the three tracked fixtures - Voron 2.4 and Trident build A because
their configs are mainboard-wired, SV08 stays B because `extra_mcu` is on the
carriage - and the Spider manifest unchanged at build A. Not verified: hardware.

## R101 - Plug and play: the pins come from the repo (`machines/boards.json`, 2026-12-07)

The package should not need a person - or an agent - to work out which pin goes
where. Two sources now fill the changer's own pins before anything is asked:

- **The board table.** `machines/boards.json` holds a pin set per board, each with
  the file its pins were read from: `btt_octopus` (the extruder and both fan pins
  from the two tracked Octopus configs, plus the PROBE input PB7 that the Voron
  config itself names), `fly_lite` (wiring/README.md's Mellow pinout), `spider_v2_2`
  (FAN0 PA13 / FAN1 PA14 from docs/interfaces.md), and `sovol_sv08` as an entry
  that deliberately fills nothing because its pins sit on the stock toolhead
  board. `--mainboard <name>` applies the table, `--list-mainboards` prints every
  table with its source, and the entry's `role` also decides the build: a mainboard
  means direct wiring, a carriage board means a board build.
- **The donor's own pins.** `--from-config` now applies the pins it found on the
  sections the changer replaces, instead of printing them as lines to copy. They
  are the same physical wires the stock toolhead used, and those sections are gone
  from the copy. The sheet lists them under *Filled for you* with their source.

Verified: 100 unit tests (three new: the Octopus table fills every pin with nothing
typed, the donor's pins are applied, an explicit `--pin` still wins); a Voron 2.4
fixture through intake and build with `--mainboard btt_octopus` reaches "No
placeholders left" with only the Hydra UUID on the command line, writing
`enable_pin: !PD4`, `pin: PA8` and `pin: ^PB7`; the Spider manifest keeps asking
for the four pins this repo has no verified names for, which is the honest result.
CI gained a step that builds from the Octopus table and fails if any pin is left.
Not verified: hardware.

## R102 - Any mainboard, AB or AWD, one package (`configure.py`, 2026-12-07)

The repo should not care which board a machine uses, or whether its CoreXY runs
two XY motors or four. Both were still visible:

- **`--mainboard` only accepted the four table entries**, so a Manta M8P, an SKR 3
  or a Leviathan was an argparse error before anything ran. The flag now takes any
  name and matches a table entry however it is written (`BTT Octopus`,
  `btt-octopus`, `BTT_OCTOPUS`). A name with no table fills nothing, prints why
  and continues, and `--list-mainboards` says how to add an entry. A near miss
  names the entry it meant.
- **The build sheet never said the drive design did not matter.** It printed the
  detected AB/AWD, and now also states that AB and AWD take the same copy because
  nothing in the package defines or changes the XY motors, drivers, carriages or
  endstops. The inventory prints the same line, and the sheet's guess list now
  carries a `mainboard table` entry when the board was unknown, with the strike
  path (per-pin `--pin`, the donor's freed pins, or a table entry).

Verified: 104 unit tests (four new: an unknown board name is accepted and
explained, `BTT Octopus` matches `btt_octopus`, a misspelt board names the entry
it meant, and an AWD manifest's sheet states the drive design is untouched);
`--list-mainboards` prints the add-a-board instructions; the Octopus table still
fills every pin. Not verified: hardware.

## R103 - The start page stops naming parts (`docs/start.md`, `configure.py`, 2026-12-07)

"Pick your build" is the link every path goes through, and it was written around
this repository's own hardware: three closed lists (Mellow Fly Lite or a USB board
"not the Fly Lite"; a host list of four computers; a UTOC-1/U2C adapter column)
and a `--toolhead-board` whose only CAN value was `flylite`. A builder with an
EBB, an SB2209, a Manta or a host nobody listed had to translate their machine
into ours before they could start.

- **The page asks about the user's machine, not our parts.** Four questions, each
  with how to answer it from the hardware in hand (follow the extruder's stepper
  wires for the carriage board; the cable to the host for the bus; watch which
  part climbs for the dock mount; read `[printer] kinematics` for the motion).
  The build table's letters are stated to be combinations, not products, the
  adapter column is "whatever your host and boards need", and the machine-name
  catalogue is labelled a shortcut for two flags that no machine needs.
- **`--toolhead-board can`.** The same wiring as `flylite`, which stays as an
  accepted alias, so "a board on the carriage, over CAN" has a name that belongs
  to the user's board. Build labels in `--list-builds`, the build sheet and the
  wizard prompt are neutral ("CAN carriage board"), the adapter note says what
  the adapter must do instead of which board it powers, and the two-part-fan
  warning now says to check your board's fan outputs rather than asserting the
  Fly Lite's two. Placeholders in examples read `<carriage-board-uuid>`.

Verified: 105 unit tests (one new: `--toolhead-board can` produces build B with
`toolhead:` pins and a neutral sheet); `--list-builds` and `--help` inspected; a
real `--toolhead-board can` run's build sheet and configs read; the one anchor
other pages link (`start.md#the-four-builds`) still resolves. Not verified: the
`--wizard` prompt (it needs a terminal) and hardware.

## R104 - The removal is complete, and proved on the copy (`convert_config.py`, 2026-12-07)

The changer's job on a donor printer is narrow and absolute: take out what the
stock toolhead owned, add the YUDX, leave the machine alone. Two holes against
that, both found on real configs:

- **A mainboard-wired extruder driver was left behind.** The package defines
  `[extruder]`, so the donor's `[extruder]` went - but `[tmc2209 extruder]`
  was only removed when its pins named the stock board. A Voron 2.4 keeps its
  extruder driver on the Octopus (`uart_pin: PE1`), so its conversion left a
  live TMC block carrying the old motor's `run_current` for the YUDX motor.
  Every `[tmc... extruder]` is now removed, with the reason and a pointer to
  the YUDX block in `tool_0.cfg`.
- **Dependent sections were orphaned.** The SV08's `[adxl345]` was removed
  with `extra_mcu`, and `[resonance_tester]` stayed, pointing at an
  accelerometer that no longer existed. A section that only exists for a
  removed one now goes with it, across files, until nothing changes.

And the copy is now checked before it is written: `verify_copy()` re-reads every
planned file and refuses the run when a live section is one the YUDX defines or
a live pin still names a removed board - with the file and section in the
message. References inside `gcode_macro` bodies cannot break the load, so they
are listed as warnings in the report instead. The report now opens with the
count and names of what was removed, and says that motion, endstops, bed and
leveling were copied unchanged.

Verified: 110 unit tests (five new: the extruder driver goes, the accelerometer
takes the resonance tester, the verifier separates hard errors from macro
warnings, and the tracked Voron 2.4 and SV08 fixtures convert with no orphan and
their motion sections intact); six real configs converted - the three tracked
fixtures and the Formbot 2.4, Formbot Trident and SV08 copies - each naming its
removals (SV08: 19 sections including `[adxl345]` and `[resonance_tester]`;
Voron: 6 including `[tmc2209 extruder]`). Not verified: hardware.

## R105 - One manual, in plain language (`docs/testers.md`, `README.md`, 2026-12-07)

Three lists, three numberings: the README had a thirteen-row order of operations,
the tester page had twelve steps and a separate "eight milestones" list, and
`start.md` added its own stages. A reader had to work out which list they were in.

- **The tester page is the manual.** It now opens with what the job is, what you
  need (browser, clamp meter, about two hours, a printer that already prints) and
  a twelve-line checklist that is exactly the twelve numbered steps below it.
  Each step ends with something to check before the next one. The milestones
  section, the "what you are signing up for" section and the standalone
  terminal section are folded into that opening; the facts stayed, the drama
  went.
- **The README uses the same twelve numbers**, one row each, linking to the step
  or to the reference page. Backup and the fresh-host image are stated as things
  to do *before* step 1, not as steps 1 and 2 of a competing list. The install
  section says it is steps 4 to 8 written out in detail.
- **Tone.** Absolutes and asides were replaced with the plain fact: "do not skip
  this" became what the check rules out, "never `/dev/ttyUSB0`" became why the
  full path is used, "it refuses to start, that is expected" became "Klipper
  will not start yet, and that is expected".

Verified: every anchor both pages link still resolves (`#back-up-first`,
`#host-and-firmware`, `#install`, `testers.md#step-by-step` and
`testers.md#8-find-where-the-docks-are`); no remaining reference to the removed
milestones section; 110 unit tests still pass. Not verified: how the page reads
to someone who has never used a terminal - that needs a reader.

## R106 - The frozen build against main, on three printers (test record, 2026-12-07)

The same three tracked configs through `v0.1.0-test` (the build testers
downloaded) and `main`, each through its own path: the tag's converter then
`configure.py --interface can`; main's `inspect_config.py` ->
`convert_config.py` -> `configure.py --from-config`. Same wiring (build B), same
Hydra and toolhead IDs, no `--pin` in any run.

| Printer | Version | Sections removed | Left live that should not be | Pins to type | Build sheet |
|---|---|---|---|---|---|
| Voron 2.4 (Octopus) | `v0.1.0-test` | 5 | `[tmc2209 extruder]` | 7 | none |
| Voron 2.4 (Octopus) | `main` | 6 | none | 1 (`__PROBE_PIN__`) | yes |
| Trident (Octopus) | `v0.1.0-test` | 5 | `[tmc2209 extruder]` | 7 | none |
| Trident (Octopus) | `main` | 6 | none | 1 (`__PROBE_PIN__`) | yes |
| SV08 (stock) | `v0.1.0-test` | 19 | `[resonance_tester]` | 7 | none |
| SV08 (stock) | `main` | 19 | none | 6 | yes |

What the difference is:

- the tag keeps a live `[tmc2209 extruder]` when the extruder driver is on the
  mainboard, and a `[resonance_tester]` whose accelerometer it just removed. Both
  are fixed on `main` (R104);
- the tag's converter ignores `--out` and always writes its own `converted/`
  folder, so two runs overwrite each other (fixed on `main`, R89);
- `main` applies the pins the donor freed, so a Voron needs one typed pin instead
  of seven, and writes `BUILD_SHEET.txt` (R100, R101) where the tag writes none;
- both versions exit 2 until the remaining pins are supplied, as documented.

Testers on `v0.1.0-test` will meet the first two with their own configs. Whether
that earns a `v0.1.1-test` tag is a release decision, and it was not taken here.

The three fixtures are mainboard-wired Octopus machines, so `main` chose build A
for both Vorons and build B for the SV08, whose stock toolhead sits on
`extra_mcu`. Verified: six runs on the Windows host with Python 3.15, reading
each converted copy and each configure log; the run outputs are not committed.
Not verified: whether either converted copy loads in Klipper - that needs the
virtual harness pointed at a converted donor, not the package smoke test.

## R107 - The values your config already set, kept (`inspect_config.py`, `configure.py`, 2026-12-07)

The converter replaces `[extruder]`, the fans and the probe, and the copy's own
`[extruder]` shipped 0.4 mm, 32 microsteps, `Generic 3950` and `max_temp: 270`.
So a machine that had set 0.6 mm nozzles, 16 microsteps or a 305 cap came out of
the conversion with the reference values, and the only record of what the owner
had chosen was the commented-out block the converter left behind.

- **The intake now reports every value those sections state**, with what the
  conversion does with it: carried, carried only where stricter, or left out
  because it described the hardware that comes off. The same table appears in
  `MACHINE_INVENTORY.txt`, in `machine.json` under `settings`, and on the build
  sheet.
- **`configure.py --from-config` applies the carried ones**: `nozzle_diameter`
  and `filament_diameter` in every tool file, `microsteps`, `min_temp` and
  `max_temp` on the one shared extruder, and both extrude limits where the donor
  states them. A temperature limit only moves in the stricter direction, and
  `--set NAME=VALUE` overrides it deliberately.
- **Nothing hotend- or motor-specific is copied.** `rotation_distance`,
  `gear_ratio`, PID, `pressure_advance`, `sensor_type` and the old driver's
  `run_current` describe the extruder being removed, so carrying them would put
  a plausible wrong number where a retune is owed. They are listed with the
  reason instead of being dropped in silence.

Verified on the three fixtures: the SV08 yields `microsteps: 16`, `min_temp: 5`
and `filament_diameter: 1.75`, and holds `max_temp` at 270 against the donor's
305 with the reason on screen and in the sheet; Voron and Trident yield
`microsteps: 32` and `min_temp: 10`, and keep the YUDX `rotation_distance: 10.0`
rather than the Bondtech 22.679. `--set nozzle_diameter=0.6` reaches all eight
tool files. 115 unit tests pass. Not verified: any of it on hardware.

## R108 - Coverage sweep: which printer variables hold, and which do not (test record, 2026-12-07)

Thirty-one generated printers through the real pipeline (inspect -> convert ->
conflict check -> `configure.py --from-config` -> fill every remaining pin), plus
every `--printer` preset and a `generic_cartesian` four-motor donor. Each run
checked: the intake's verdict and XY reading, that no section the package defines
is left live, that `[printer]` still holds the include line, that motion survived,
that the conflict check is clean, that the build has the MCU blocks its letter
implies, that `--tools` produced that many tool files, and that no placeholder
remains once the pins are supplied.

| Axis | Values tested | Result |
|---|---|---|
| Carriage wiring | direct, CAN board, USB board, board defined in a file not read | 4/4 |
| Docks | `quad_gantry_level` (gantry), `z_tilt` (fixed), neither (asks for `--dock-style`) | 3/3 |
| XY drive | AB (2 motors) and AWD (4, both legacy `x1/y1` and `generic_cartesian` `a*/b*` + `[carriage]`) | pass |
| Kinematics | corexy, monolith | pass |
| Config shape | one file, split across `[include]`s, `key = value` syntax | pass |
| Probe | `[probe]` with a pin, `[probe_eddy_current]`, none at all | pass |
| Extruder driver | `[tmc2209 extruder]`, `[tmc5160 extruder]` | pass |
| Tool count | 1, 4, 8 | pass |
| Mainboard | Octopus, Fly Lite, Spider tables, a name with no table | pass, and the unknown name fills nothing and says so |
| Overrides | CAN donor forced to build A, direct donor forced to C, `frame_front_top` mount | pass |
| Presets | all ten `--printer` keys | 10/10 build a sheet |
| Bed slinger / non-CoreXY | — | refused on purpose (`out of scope`) |

What the sweep found that is not a bug but is worth knowing:

- **Auto-detected wiring needs three functions.** The build is chosen as A only
  when the donor's own config shows the extruder, part fan and hotend fan on the
  mainboard. A donor that has no `[heater_fan hotend_fan]` section at all keeps
  the package default (B) and the sheet does not say why; pass `--build a` if the
  toolhead really is wired to the mainboard.
- **A toolhead board whose `[mcu]` block is not in the files read** is still
  recognised through the pins that name it, so the build stays B. The pins and
  the board itself stay in the donor copy, which is correct only if the file that
  defines that board is still included after the conversion.
- Everything here ran on generated configs and the three tracked fixtures. No
  untracked machine config was read, and nothing was loaded by Klipper: the
  copy is checked by the converter's own pass and by `check_conflicts.py`, not by
  a real `Config Check`. Not verified: heat, motion, CAN, fuses, docking.

## R109 - CoreXY only, AB or AWD, said the same way everywhere (`inspect_config.py`, 2026-12-07)

The scope was already enforced - R80 dropped Cartesian, CoreXZ and delta from the
catalogue - but the intake said it badly. A config with no `[printer] kinematics`
line defaulted to `cartesian` and was refused as "a Cartesian machine, and
bed-slingers are out of scope", which tells a CoreXY owner that their frame is a
bed-slinger and never says what the package does adapt.

- **No guessed motion.** A missing line is now `unspecified`, and the report says
  so: no `[printer] kinematics` line, this package adapts CoreXY only, add
  `kinematics: corexy` if that is what the frame is. Nothing is inferred from
  stepper names, because a CoreXY and a Cartesian both have `[stepper_x]` and
  `[stepper_y]`.
- **The refusal names the supported scope**: "CoreXY is the only motion adapted
  here: AB (2 XY motors) or AWD (4), Monolith included. This config says
  kinematics: <what it says>".
- **Same words at the entry points.** `README.md` states the scope under Status,
  `docs/start.md` says AB and AWD are the same package, and
  `docs/bring-your-own-config.md` names a Cartesian, a CoreXZ and a delta when it
  lists what is refused. `--kinematics` help says corexy is AB or AWD.

Verified: the three fixtures still read `ready`; `kinematics: cartesian` and a
config with the line removed are both refused with the new text and no mention of
"Cartesian" in the missing-line case; 117 unit tests pass (2 new); the 31-run
variable matrix from R108 is still 31/31. Not verified: hardware, as before.

## R110 - Eight CoreXY shapes loaded by virtual Klipper (test record, 2026-12-07)

The virtual harness loaded exactly one machine: AB, flying gantry, four Z motors,
`[quad_gantry_level]`, build B. Every claim about AWD or a fixed gantry was an
argument, not a test result.

`Virtual Testing/variants.py` now derives eight configs from `printer.cfg` by
changing one axis each - AWD adds `[stepper_x1]`/`[stepper_y1]`; the fixed-gantry
set replaces `[quad_gantry_level]` with `[z_tilt]`, `[bed_mesh]`,
`[screws_tilt_adjust]`, or removes leveling entirely - and writes a matching
`.test` file that runs `yudx.test` unchanged. CI builds the three MCU
dictionaries and runs the batch harness against each.

| Variant | XY motors | Leveling | Result |
|---|---|---|---|
| `variant_ab-gantry` | AB | `[quad_gantry_level]` (4 motors) | pass |
| `variant_awd-gantry` | AWD | `[quad_gantry_level]` (4 motors) | pass |
| `variant_ab-z-tilt` | AB | `[z_tilt]` | pass |
| `variant_awd-z-tilt` | AWD | `[z_tilt]` | pass |
| `variant_ab-bed-mesh` | AB | `[bed_mesh]` only | pass |
| `variant_awd-bed-mesh` | AWD | `[bed_mesh]` only | pass |
| `variant_ab-screws-tilt` | AB | `[screws_tilt_adjust]` | pass |
| `variant_ab-no-leveling` | AB | none | pass |

Each pass is a real Klipper load plus the smoke script: `SET_KINEMATIC_POSITION`,
`SET_DOCK_ROW`, `SET_DOCK`, `TEST_DOCK`, `CHANGE_TOOL` both ways, `PAUSE`,
`RESUME`, `CANCEL_PRINT`, `HEAT_STATUS`, `_TCH_POWER_STATUS`. The baseline
`yudx.test` still runs as its own step.

One defect was the harness, not the package: the first AWD attempt put
`endstop_pin` and `position_endstop` in `[stepper_x1]`, which Klipper rejects -
secondary axes carry neither. Fixed in the generator; all eight then passed on
run 47773895409.

Not verified: heat, motion, CAN timing, fuses, docking - the batch harness
advances no clock and drives no hardware. Eight shapes is the whole supported
scope, not every printer ever built: a CoreXY with different stepper names, or
leveling outside Klipper's five sections, is not covered here.

## R111 - Any CoreXY by name, or a custom frame by type and size (`configure.py`, 2026-12-07)

The preset list had become a gate. `--printer` refused any name that was not one
of the ten keys, so a VzBot, a V-Core, a RatRig or a one-off frame had to pretend
to be "custom" and there was no way to say how big it was: the dock row fit check
had nothing to check against unless the donor config stated `position_max`.

- **A name is a label, not a requirement.** `--printer "VzBot 330"` is accepted.
  A preset key still pre-fills the dock mount; a name with no preset is built as a
  custom machine, says so once, offers the closest key if it was a typo, and
  assumes nothing about motion or docks.
- **`--xy-drive ab|awd`** records two or four XY motors. It changes nothing in the
  copy - both take the same package - and it is what a custom build has instead of
  a preset.
- **`--size 350x350`** sets the build area, with a third Z number accepted and not
  used, and feeds the existing dock-row fit check. A row that cannot fit is
  reported before installation.
- **The sheet records it**: `printer:`, `XY drive: AWD (4 motors)`, `build area:
  350 x 350 mm`, so the copy says what machine it was built for.
- **The wizard got the same shape**: name a printer or say custom; a custom frame
  is then asked motion, XY motors and build area, and a name it has no preset for
  says so and asks the same three. `--list-printers` now says the presets are
  shortcuts, not the supported list, and prints the flags for any other model.

Verified by hand: `--printer "VzBot 330" --xy-drive awd --size 330x330` writes a
sheet saying exactly that; `--printer voron-24 --size 350x350` fills the dock
mount from the preset and prints the area; `--size 200x200` with eight 40 mm docks
reports that the row does not fit; `--size huge` is refused with the format.
120 unit tests pass (three new, one rewritten: the old test asserted that an
unknown printer name was refused, which is the behaviour this revision removes),
and the 31-run variable matrix is still 31/31. Not verified: hardware.

## R112 - One menu: a prebuilt printer or a new build (`configure.py`, 2026-12-07)

R111 accepted every name but left the reader with ten keys where five are machines
and five are answers ("corexy-fixed" is not a printer anyone owns), and the start
page still opened with a six-row question table before saying which machine it was
about. That is the difficulty this revision removes: one numbered choice, then only
what that choice leaves open.

- **`machines/printers.json`** marks the five real machines `"prebuilt": true`.
  The four combination keys stay valid for scripts but are no longer menu items.
- **`--list-printers`** prints that menu: `1` Voron 2.4, `2` Voron Trident, `3`
  SV08, `4` Monolith on a 2.4 frame, `5` Monolith on a Trident frame, `0` new
  build.
- **`--printer`** takes the number, the name, or `0`. A number outside the menu is
  refused with the range; any other name is still a new build and says so once.
- **The wizard** prints the same menu and asks a prebuilt only the wiring and the
  IDs. A new build is asked motion, XY motors, build area and dock side.
- **`docs/start.md`** is now built around the choice: the menu, "Prebuilt: one
  number", "New build: your parts" (four flags), then the wiring table both paths
  share. `README.md` step 4 uses `--printer 1`.

Verified by hand: the menu prints five machines and a new build; `--printer 1`
writes a sheet with `printer: Voron 2.4 ...`, `dock mount: flying_gantry`;
`--printer 0 --xy-drive awd --size 300x300` writes `printer: new build`,
`XY drive: AWD (4 motors)`, `build area: 300 x 300 mm`; `--printer 9` is refused
with `menu runs 0 to 5`; the wizard answered only with `2`, `c` and two IDs writes
a Voron Trident sheet with `fixed_gantry` and consumes no further answers.
124 unit tests pass (four new, one rewritten to test the menu instead of the old
key list) and the 31-run variable matrix is still 31/31. Not verified: hardware.

## R113 - The wizard shows each question (`configure.py`, 2026-12-07)

`ask()` printed the prompt with `end=""` and no flush, so on a terminal the text
sat in the buffer until the next newline: the menu appeared, then a blank line, and
the answer had to be typed blind. The prompt is flushed now, so the question is on
screen before the cursor waits.

Seen while checking the interactive path: the prompt line is in the captured output
immediately after the menu. That run is a pipe, not a keyboard, and this desktop
terminal did not deliver the Enter, so the full question-and-answer loop is covered
by the unit tests rather than by a live session. Not verified: a hand-driven
wizard on a real terminal.

## R114 - The wizard asks for your mainboard (`configure.py`, 2026-12-07)

The pins were already in `machines/boards.json`, but a builder who started the
wizard still ended with six of them to type: `--mainboard` is a flag, not a
question. The wizard now prints the boards it has tables for and asks which one
you have, before the wiring question, so the answer decides what the wiring
question defaults to - a mainboard means build A (no carriage board), a carriage
board means build B. A Voron 2.4 and a BigTreeTech Octopus is then: `1`, the
board name, Enter, one CAN UUID, and the run ends at "No placeholders left".

- Any name is accepted, as with the flag: one that has no table fills nothing,
  leaves the pins to `--pin`, and the existing suggestion note names the closest
  match. A blank answer keeps the old behaviour.
- `--mainboard` given on the command line is the default answer, and an explicit
  `--build` still wins over the board-derived default.
- The board question is asked for prebuilt machines and new builds alike, and
  `--wizard` still asks a prebuilt nothing about motion or size.

`test_the_wizard_fills_the_pins_from_your_mainboard` drives the whole thing
through a fake terminal and asserts exit 0, "No placeholders left", and the
Octopus pin names in the written config. 125 unit tests pass. Not verified: a
hand-driven wizard on a real terminal, and hardware.

## R115 — An ID blank names the bus its board is on (`configure.py`)

Build C puts the Hydra on USB, but the untouched `--hydra` default carried the
CAN name into the copy: `[mcu Hydra]` was written with `serial:` (correct) and
`__HYDRA_CAN_UUID__` (wrong name and wrong instructions - the help told the
builder to power the Hydra alone and run `canbus_query.py can0`, a board that is
not on that bus). `align_id_placeholders` now picks the blank per board:
`__HYDRA_USB_ID__` / `__TOOLHEAD_USB_ID__` for a USB board,
`__HYDRA_CAN_UUID__` / `__TOOLHEAD_CAN_UUID__` for CAN, and the two USB entries
have their own `ls /dev/serial/by-id/` help. The file `mcu/usb.cfg.example` and
`docs/verify.md` already used those names, so the generator now matches them.
`test_an_id_blank_names_the_bus_its_board_is_on` covers builds B, C and D. 126
unit tests pass. Not verified: hardware.

## R116 — The `--printer` menu is removed (`configure.py`, 2026-12-13)

`machines/printers.json` held a menu of machine shapes, and `--printer 1` to `5`
picked one. The repository now stores no machine at all. The shape of a machine
comes from four flags, so any printer can be built without adding it here.

| Old command | What to run now |
|---|---|
| `--printer 1` … `--printer 5` | `--kinematics corexy\|monolith --dock-style gantry\|fixed` |
| `--printer voron-24`, or any preset name | `--kinematics corexy --dock-style gantry` |
| `--printer 0` | the same four flags; this is the only way in now |
| `--list-printers` | nothing: every flag is in `--help` |

**These commands stop working:**

- `--list-printers` exits with `error: unrecognized arguments: --list-printers`.
- `--printer 1` to `5`, and preset names such as `voron-24` or `corexy-gantry`,
  no longer choose the motion or the dock mount. They are accepted as a name on
  `BUILD_SHEET.txt` and select nothing. The dock mount falls back to
  `frame_front_top`, so an old command needs `--dock-style gantry` or
  `--dock-mount flying_gantry` to get the result it used to have.
- `--mainboard sovol_sv08` fills nothing now: that pin table is gone from
  `machines/boards.json`, and the run says so.

`--printer NAME` stays for a label only: the name appears in the run summary and
on `BUILD_SHEET.txt`. The new `docs/glossary.md` explains every board, section,
file, command and setting in one place.

`test_the_printer_flag_is_only_a_name` and `test_there_is_no_printer_menu` cover
the new behaviour; the menu tests are gone. 127 unit tests pass. Not verified:
hardware.

## R117 — A generated machine in, and an include that was never read (`configure.py`, `inspect_config.py`, 2026-12-13)

Five faults, found by running bundles from
`CNCTrix/corexy-klipper-config-gen` through this package.

| Fault | What happened | Now |
|---|---|---|
| Manifest wiring | `wiring_from_manifest` read only `electronics`, which the generator's manifest does not carry, so a machine with no carriage board was silently given a Tool-Lite and build B | it reads `selection.wiring` and `selection.connection` too: a direct bundle is build A, a CAN bundle build B |
| Build area | `selection.build_area_mm` reached the inventory but was never applied, so the sheet said `build area: not given` and the dock-row fit was skipped | the manifest's area becomes the travel when no flag states one, so the sheet and the fit line use it |
| Probe pin | a generated probe pin `~!PB7` was refused with "give the pin with one marker or none", which also refused `!PB7`; the run stopped dead with no usable command | the pin is left open with a warning that names the bare pin to pass, and the run ends with that placeholder in the sheet |
| Schema | `schema_version` was never read | the sheet says when the schema is not the one this copy reads (1), or is absent |
| Missing include | a lone `printer.cfg` whose include was absent still reported `ready` | the verdict is `stop: an include file is missing`, and the first next step is to copy the file beside it |

The marker rule itself is unchanged: a `^` in the file and a `~!` from a donor pin
describe different parts, and the copy must not guess which one is fitted. What
changed is that a contradiction no longer ends the run: the pin stays open and
is still asked for.

Five new tests cover the four manifest fields, the missing include and the open
pin; `test_a_contradicting_marker_is_refused` became
`test_a_contradicting_marker_leaves_the_pin_open`. 131 unit tests pass. Not
verified: hardware, and no run against real Klipper.

## R118 — One all-inclusive kit (`docs/testers.md`, `README.md`, 2026-12-13)

The tester page offered a kit in basic, expansion and all-inclusive versions.
That made the reader compare boxes before they could start, and the listing the
user found is the all-inclusive one.

- `docs/testers.md` step 1 names one ready-to-assemble, all-inclusive kit and
  links that listing. The check against the published bill of materials stays,
  because kit contents still change between sellers and revisions.
- The listing was opened in a browser on 2026-12-13: the short link answers 302
  to `aliexpress.us/item/3256813129964405.html`, then 200, and the title reads
  "YUDX Tool Changer Extruder Kit for Multi-Color 3D Printing". Its Color list
  offers All-inclusive kit, Basic kit and Expansion kit, and opens on **Basic
  kit**, so the page now says to choose the all-inclusive one. Prices on the
  page are not copied into this repository.
- `README.md` step 1 of the order-of-operations table links the same kit beside
  the upstream build files.
- The self-build path is unchanged: `dumplinglab/YUDX-tool-changer` holds the
  STLs, bill of materials, CAD and assembly PDF.

No config, script, pin or macro changed, and no price is stated. The link and
the variant names were seen in a browser; what a box holds is not verified, so
check it against the bill of materials.

## R119 — The generator join, and an include that was dropped (`convert_config.py`, `docs/`, 2026-12-13)

Compared the machine generator (deleted 14 Dec, R129) with this package. Three changer bundles
(flying gantry AB, moving bed AB, flying gantry AWD) went through the generator
and one single-toolhead bundle through the converter.

| Check | Result |
|---|---|
| Section names shared with `toolchanger/*.cfg` | none, for all three changer bundles |
| `gcode_macro` names shared | none |
| Include line | exactly `[include toolchanger/*.cfg]` |
| Manifest | schema 1, `selection.wiring`, `build_area_mm` and `dock_row` read; `configure.py --from-config` accepted it and asked for 1 pin |
| Intake on a changer bundle | `stop: a changer include or its macros are already there`, as designed |
| Converter on a single-toolhead bundle | 6 sections and the two starter macros disabled, include added, conflict check then reports none |

One fault found and fixed. Converting a bundle that already carried this
package's include commented that line out ("replaced include") and added
nothing back, so the copy kept `endstop_pin: probe:z_virtual_endstop` with no
`[probe]` to supply it: Klipper would refuse that file. The include is now kept
in place, once; a new test covers it. The docs also named that generator as the
matching one, in `docs/start.md`, `docs/references.md` and
`docs/bring-your-own-config.md`; those links were removed on 14 Dec (R129).

132 unit tests pass. Not verified: no Klipper load of a merged copy, no
hardware.

## R120 — The generator hands off to the builder (`inspect_config.py`, `docs/`, 2026-12-13)

Step 1 reads a `manifest.json` from a machine generator and prints one
intermingled report, so the machine generator and this builder join without the
user matching two documents by hand.

| It prints | From |
|---|---|
| **From the machine generator (bundle handoff)**: the prebuilt record or `custom build`, frame shape, build area, mainboard | `selection.machine_id`, `printer`, `xy_drive`, `z_motors`, `build_area_mm`, `board` |
| what the bundle covers, what the package adds | fixed: the generator writes no extruder, hotend, probe, dock or tool macro |
| `remove: nothing` or the section list | whether the bundle already carries the include |
| dock mounting | the dock style the intake found |
| **Still to get for the changer** | the items this package owns: Hydra or four Micro 4 boards, Tool-Lite or direct wiring, the hotends with fans and probe, eight docks, wiring |

The generator now records `selection.machine_id`, so the prebuilt record
survives `--from-config` and appears in the handoff (462 tests there). A custom
build prints `custom build`. 135 tests here.

Not verified: no hardware, no Klipper load of a merged copy.

## R122 — The heater boards become a choice (`configure.py`, `layout_boards.py`, 2026-12-13)

The four ways to heat eight hotends were described but not selectable, so a
builder on four Micro 4 boards or nine Tool-Lite CAN boards still received the
single-Hydra copy and had to rewrite it by hand.

| `--heater-board` | What the copy gets |
|---|---|
| `hydra` (default) | the shipped copy: one `[mcu Hydra]`, `hydra_fan`, eight dock LEDs |
| `micro4` | four `[mcu HOTEND_*]` blocks; each tool's heater, thermistor and dock fan on its pair; `hydra_fan` dropped; dock LEDs from `board-sets/mellow-micro4-x4/00_leds.cfg.example` |
| `tool-lite-x9` | eight `[mcu HOTEND_1..8]` blocks; `gpio6`, `gpio28` and `gpio13` per tool; `hydra_fan` dropped; no `[neopixel]`, because the board has no LED output |
| `own` | nothing: the run stops with a pointer to `mcu/README.md` |

Rear boards are always CAN and keep `__HOTEND_*_CAN_UUID__` placeholders, so
the copy still reports what it cannot know. `layout_boards.py` holds the table,
and sentences that named the Hydra are rewritten for the chosen layout.
`BUILD_SHEET.txt` names the layout and its page. Six tests in
`Virtual Testing/tests/test_heater_boards.py` cover the three layouts and the
refusal; 141 tests pass.

Not verified: no Klipper load of the Micro 4 or x9 copy, no hardware.

## R123 — Every heater layout loads in virtual Klipper (`Virtual Testing/`, 2026-12-13)

The three buildable layouts now have a repeatable klippy check, and that check
found two faults.

| Item | Change |
|---|---|
| `Virtual Testing/prepare_layouts.py` | runs `configure.py --heater-board` once per layout into a temp folder, applies the test-only pin and CAN substitutions, and writes `run.test` with a dictionary for every board. `--tools 4` and `--interface usb\|mixed` check those cases too |
| `Virtual Testing/prepare.py` | the per-file substitutions moved into `test_copy()`, so both scripts share them; a real CAN ID now becomes `serial: /dev/null` for any board name |
| `configure.py` | a copy with fewer than eight tools rewrites `hydra_fan`'s `heater:` list and drops the `[verify_heater extruderN]` blocks it has no heater for. Klipper refused the fan before |
| `Virtual Testing/printer.cfg`, `board-sets/mellow-micro4-x4/printer_micro4.cfg` | the test bed thermistor states `beta: 3950` instead of three points that did not sit on one curve; klippy used to fall back to beta and warn at every start |

Verified on WSL2 Ubuntu 24.04 with Klipper `e6c3e65`: Hydra, Micro 4 and
Tool-Lite x9 each pass at 8 and 4 tools, on CAN, USB and mixed wiring - 13
runs, exit 0, no warnings. The baseline and the Micro 4 board-set check are
also clean. 143 unit tests pass.

Not verified: no heat, motion, CAN bus, fuses or docking; no hardware.

## R124 — Every case of the matrix loads (`Virtual Testing/`, 2026-12-13)

`prepare_layouts.py --matrix` now writes every combination a builder can ask
for, so the layouts are checked the same way in each one.

| Axis | Values |
|---|---|
| heater boards | `hydra`, `micro4`, `tool-lite-x9` |
| carriage wiring | `can`, `usb`, `mixed`, `direct` |
| tool count | 4, 5, 6, 7, 8 |

That is 60 copies. On direct wiring there is no carriage board, so the copy
puts the part fan, hotend fan, probe and extruder pins on the test mainboard
(STM32F103: PB0, PB1, PC6, PC7, PC8, PC9, PC10). Each case gets its own
variables file, so saved state never leaks from one run to the next.

Two more faults turned up and are fixed. A direct copy kept the
`~/printer_data/config/variables.cfg` path, because the swap lived in the map
that direct wiring skips. The shared comment that explained the dropped prefix
named it literally, so the direct copy read `drops the  prefix`.

Verified on WSL2 Ubuntu 24.04 with Klipper `e6c3e65`: 60 of 60 cases pass,
exit 0, no warnings. 145 unit tests pass.

Not verified: no heat, motion, CAN bus, fuses or docking; no hardware. A CAN
daisy chain is the wiring the package assumes; that is not tested here.

## R125 — Every answer the builder gives loads (`Virtual Testing/`, 2026-12-13)

`configure.py` is written for any CoreXY or Monolith a builder starts from,
so the virtual check no longer picks one shape. `Virtual Testing/scenarios.py`
lists the nine answers that change a copy, and keeps every PAIR of answers in
at least one case: a full cross product is 57,600 copies, a pairwise list is
48, and a fault that needs two answers at once still shows up.

| Axis | Values |
|---|---|
| heater boards | `hydra`, `micro4`, `tool-lite-x9` |
| carriage wiring | `can`, `usb`, `mixed`, `direct`, `direct_usb`, `usb_can` |
| tool count | 4, 5, 6, 7, 8 |
| part fans | 1, 2 |
| board table | `btt_octopus`, `spider_v2_2`, `tool_lite`, none |
| dock mounting | `flying_gantry`, `fixed_gantry`, `frame_front_top` |
| build area | `350x350`, not given |
| motion | `corexy`, `monolith` |
| machine shape | the eight of `variants.py` |

`prepare_layouts.py --scenarios` writes the 48 copies, and each one carries
the machine shape it names, so AB or AWD and all four leveling sections are in
the same run. The list is fixed: the same answers give the same cases.

Five faults turned up that the 60-case layout matrix could not reach:

- A USB carriage board on a CAN Hydra (one of the two combinations the four
  builds leave out) was asked for a CAN UUID and written as
  `canbus_uuid: /dev/serial/by-id/...`. `interface_for` and `toolhead_slot` now
  put a USB board on its own serial path, and a new `split` block writes
  Hydra on CAN and the carriage board on USB.
- A mainboard table filled the carriage board's seven pins, and Klipper
  stopped at `Pin 'PA8' is not a valid pin name on mcu 'toolhead'`. A table
  now fills only the board that carries those pins, and the run says so when
  it does not.
- `--part-fans 2` wrote `[multi_pin part_fans]` after `[fan]`, and Klipper
  stopped at `Unknown pin chip name 'multi_pin'`: it reads the `[fan]` pin when
  it creates that section. The block now comes before `[fan]`.
- `machines/boards.json` gave the Tool-Lite entry Mellow's silkscreen names
  (`io13`, `io14`, `io22`), which Klipper rejects; they are `gpio13`, `gpio14`
  and `gpio22`, as every page already writes them.
- The virtual mainboard shared PE2, PE3, PE5 and PD4 with the Octopus table,
  so a direct copy stopped at `pin PE5 used multiple times`. The test machine
  now uses PB3, PB4, PC4 and PA5, and a two-fan direct copy uses PB10.

Verified on WSL2 Ubuntu 24.04 with Klipper `e6c3e65`: 48 of 48 scenario cases
pass, exit 0, no warnings; the 60-case layout matrix and the baseline
`yudx.test` with its eight variant shapes also pass. 152 unit tests pass.

Not verified: no heat, motion, CAN bus, fuses or docking; no hardware. A
simulated load does not prove a pin is right for a given board.

## R126 — A copy names only the boards it has (`configure.py`, `layout_boards.py`, `toolchanger/`, docs, 2026-12-13)

`--heater-board micro4` and `--heater-board tool-lite-x9` wrote the right MCU
blocks and pins, but the rest of the copy still spoke of the Hydra. A tester
with four Micro 4 boards read "The Hydra's eight heater outputs share one
120 W fuse", and the build sheet said `Hydra bus: USB` although those boards
are always one CAN daisy chain.

What each copy now says:

- `01_core`, `02_setup`, `03_print`, `06_maintenance` and `07_recovery` word the
  heater budget for the boards that carry it: eight hotends on one Hydra, two
  on each Micro 4, or one per Tool-Lite CAN. The numbers do not change.
- `_TCH_POWER_STATUS` ends with that layout's limit, for example "one 5 A fuse
  per board, ~120 W".
- `SET_TOOL_LED` reads a new `_TOOLHEAD_CFG.led_layout`. The values name the
  LED wiring, not a pair of docks: `per_dock` keeps the shipped loop over
  `dock_led_tN` with one LED on its own output; `two_in_series` picks the
  section from the tool number and the position on that output, so the Micro 4
  dock LEDs light; `none` answers that the wiring has no addressable output
  instead of finding nothing.
- The build sheet and the console name the rear board bus, not a Hydra bus, and
  a `--hydra-bus usb` on a multi-board layout prints a note that the rear
  boards are CAN and the choice applies to the Hydra only.
- A Hydra ID left as a placeholder is no longer reported as missing from a copy
  that has no Hydra.

Pages that said not to run the installer are repaired: `docs/testers.md` and
both board-set pages give the `--heater-board` command and keep the hand edits
as the alternative. The two `.example` headers, `docs/macros.md`,
`docs/glossary.md` and `docs/files.md` follow. Link and anchor check: 0
problems over 35 tracked pages.

Found by the virtual run: `SET_LED` counts its LEDs from 1, so the pair index
is `i % 2 + 1`; with `INDEX=0` every Micro 4 case failed on four warnings.

Verified on WSL2 Ubuntu 24.04 with Klipper `e6c3e65`: 48 scenario cases and 60
matrix cases load, exit 0, no warnings, and so do the baseline `yudx.test` and
its eight variant shapes. 153 unit tests pass.

Not verified: no heat, motion, CAN bus, fuses or docking; no hardware. The LED
colours were not seen on a real strip.

## R127 — Each dock keeps its LED colour, and every case runs the heater queue (`toolchanger/`, `Virtual Testing/`, 2026-12-13)

A dock colour was typed again after every restart, because `SET_TOOL_LED` had
no memory. Each tool's `_VARS_Tn` now carries `led_r`, `led_g` and `led_b`.
`SET_TOOL_LED TOOL=n` uses them when R, G and B are left out, and
`SET_TOOL_LED TOOL=n R=.. G=.. B=.. SAVE=1` writes them to `variables.cfg`;
`_TCH_RESTORE_STATE` puts them back at startup, so a colour is set once. The
new variables are also in `optional/tool_X.cfg.example`.

The virtual cases checked the macros but not the heating scheduler. Every
case now gets a `heat.test` beside its `run.test`, with that case's board
dictionaries, so a case passes only when the macros and the heat queue both
run. That is 108 cases and 216 loads.

`Virtual Testing/README.md` now says what a green run proves and what only
hardware can prove, and why Moonraker, Mainsail and Fluidd need nothing from
these files beyond a clean Klipper start: they read Moonraker, not this
config. The shared pages (`README.md`, `docs/validation.md`, `docs/verify.md`,
`docs/printing.md`) now say that 5 A / ~120 W is the Hydra build, so a
micro-board builder is not told to check a fuse they do not have.

Verified on WSL2 Ubuntu 24.04 with Klipper `e6c3e65`: 108 cases, 216 loads,
exit 0, no warnings; the baseline `yudx.test` and `heat.test` pass, and so do
the eight variant shapes. 153 unit tests pass.

Not verified: no heat, motion, CAN bus, fuses or docking; no hardware. A saved
colour was proved to be written and read back by the simulator, not seen on a
strip.

## R128 — The nine-board option is removed (`board-sets/`, `configure.py`, `layout_boards.py`, `Virtual Testing/`, docs, 2026-12-14)

One Tool-Lite at every dock cost more than the alternative for the same job:
four Micro 4 boards heat the eight hotends, and one Tool-Lite on the carriage
moves the extruder. The nine-board set also lost its dock LEDs, because that
board has no addressable output.

- `board-sets/mellow-tool-lite-x9/` is deleted.
- `--heater-board` takes `hydra`, `micro4` or `own`. `tool-lite-x9` is refused by
  the argument parser, and a new test says so.
- `layout_boards.py` loses the `X9_PINS` table and its layout entry;
  `Virtual Testing/prepare_layouts.py` loses its board dictionaries, so the
  layout matrix is 2 layouts x 4 interfaces x 5 tool counts = 40 cases instead
  of 60, and `Virtual Testing/scenarios.py` drops the value.
- Every page that offered the set loses it: `README.md`, `docs/testers.md`,
  `docs/start.md`, `docs/files.md`, `docs/glossary.md`, `docs/parts.md`,
  `docs/host-setup.md`, `docs/recovery.md`, `mcu/README.md`,
  `wiring/README.md` and the Micro 4 page. The choice tables say three ways.
- The Tool-Lite CAN flash list lived only on the deleted page, so it moved to
  the Micro 4 page as `### Flashing a Tool-Lite`. That board is still flashed
  over the bus through the adapter.

Verified: 153 unit tests pass. Link and anchor check: 0 problems over the
remaining pages.

Not verified: no hardware. The nine-board set was never loaded in Klipper and
never flashed, so nothing physical is lost by removing it.

## R132 — Your own heater boards write a copy (`configure.py`, `layout_boards.py`, `mcu/`, `docs/`, `Virtual Testing/`, 2026-12-14)

The third answer to "what heats the eight hotends" wrote nothing: `own` stopped
and told the builder to edit pins by hand. It now writes the same copy the other
two answers write, from a small file the builder makes.

- `--own-boards PATH` is a JSON file: each board has a `name`, an optional
  `id_key` for its ID blank (default `<NAME>_CAN_UUID`), and the `tools` it
  heats, with `heater`, `sensor` and `fan` pins. Every tool from 0 up must
  appear exactly once.
- `layout_boards.load_own_layout()` checks the file before anything is written:
  a legal MCU name, a pin on every tool without a space in it, no tool twice,
  no tool outside the range, and a named error for the first tool that is
  missing. The run builds the same layout dictionary the other answers use, so
  the rear `[mcu]` blocks, `apply_tool_pins` and `relayout_heat` all apply.
- A file with no `"leds": "hydra"` writes no `[neopixel]` section, because the
  shipped ones name Hydra pins that the copy does not define. `SET_TOOL_LED`
  then reports that the wiring has no addressable output.
- No file still stops the run with exit 2, with one added sentence naming
  `--own-boards FILE` and `mcu/own-example.json`.
- `mcu/own-example.json` (two boards, four tools each) and a section in
  `mcu/README.md` show the shape and the command. The build sheet lists each
  board with its ID blank.

Verified: 156 unit tests pass. A copy built from `mcu/own-example.json` loads in
WSL2 Klipper `e6c3e65` and runs its smoke macros (`All 1 test cases passed`).
The whole harness also runs clean after the LED change (R130): 50 scenario
cases and 40 matrix cases, 180 loads, exit 0, no failures.

Not verified: no hardware, and no builder's own file has been tried on a real
board. The example pins are examples.

## R133 — A second test build (`v0.1.1-test`, 2026-12-14)

The test group's download was cut before the four-board set, the white LED
channel, the own-boards file and the new pages existed. It is now
`v0.1.1-test`, built from commit `c58c048` with `git archive`, so the zip is the
whole tree at that tag and the folder inside is `yudx-klipper-0.1.1-test`.

`v0.1.0-test` keeps its tag, its release and its zip, so a tester who already
started on it reports against a file that still exists. Every page that names
the build now names the new one: `README.md`, `docs/testers.md`,
`maintainers/invite.md`, the hardware validation form, `AGENTS.md`.

Verified: CI run `49190696175` passed on the tagged commit; the uploaded asset
is 418620 bytes and matches the zip built from the tag; the release is a
pre-release, like the first one.

Not verified: nobody has downloaded and installed this build. It holds no
change that hardware proved.

## R129 — The machine generator is deleted (`docs/`, `Printer Config Converter/`, 2026-12-14)

The generator repository is deleted by user decision, so this package stops
naming it and stops sending a reader to a repository that no longer exists.

- `docs/start.md` no longer has the "If you have no printer.cfg yet" workflow
  that cloned it. The section now says what a new build needs: the machine side
  in your own `printer.cfg`, then `[include toolchanger/*.cfg]`.
- `docs/references.md` loses its entry. The entries for Klipper, the vendor
  boards, Moonraker, Spoolify-side tools and the single-toolhead generator stay.
- `docs/bring-your-own-config.md` no longer links it. The manifest handoff is
  kept and worded generically: any bundle's `manifest.json` still fills the
  inventory and `--from-config`, because that code reads a file, not a service.
- Two code comments and one test comment drop the name.

Verified: 153 unit tests pass. Link and anchor check: 0 problems over the
remaining pages.

Not verified: no hardware. The manifest path was checked by the existing
`spider_ab_350` fixture, not by a fresh bundle from a live generator.

## R134 — Issue #5 closes as documented scope (`Virtual Testing/KNOWN_LIMITS_ISSUES.md`, 2026-12-14)

The converter was published as a limit because it is the most common source of
confusion on a first conversion. It is now decided, not pending. A config holds
pins, MCU IDs, offsets, interface and firmware that only the builder's own
machine can settle, so the converter copies and comments out, and the tester
page gives the order that covers the rest. A guess would be worse than none.

- `Virtual Testing/KNOWN_LIMITS_ISSUES.md` section 4 records the decision, and
  the list at the top marks the issue closed. The section stays as the record of
  what the limit covers.
- Issue #5 is closed, reason not planned. It reopens if a decision is still
  unclear after `Printer Config Converter/README.md` and `docs/testers.md`; that
  is a docs fault, not a feature request.
- Issue #4 stays open. HelixScreen may not show its per-tool panel for a
  macro-based changer, and no user has reported yet.

Verified: `gh issue view 5` returns `CLOSED` / `NOT_PLANNED`, and #4 returns
`OPEN`. No config file, macro, script or test changed.

Not verified: nothing to check on hardware, and no HelixScreen user has
reported.

## R135 — The install folder is a choice (`configure.py`, `Printer Config Converter/`, 2026-12-14)

User direction: the package is a folder of its own, not files posted into
`printer.cfg`, and only one line in `printer.cfg` refers to it. That line had the
folder name `toolchanger` built in, so a copy installed as `yudx/` got a line
that pointed nowhere.

- `configure.py --folder NAME` writes the folder and the include line on
  `BUILD_SHEET.txt` and in the closing message: `--folder yudx` says
  `~/printer_data/config/yudx/` and `[include yudx/*.cfg]`.
- `convert_config.py --folder NAME` writes that line into the converted copy,
  and replaces a `toolchanger` line it finds there instead of keeping it.
- `inspect_config.py --folder NAME` reports the same line under **What it
  keeps**, carries it in `machine.json` as `include` and `folder`, and treats an
  include of that folder as an installed changer.
- `check_conflicts.py --folder NAME` prints the same line as its advice.
- One plain name only: letters, digits, dot, dash and underscore, starting with
  a letter or digit. A path, `..` or a glob is refused. The folder stays inside
  `~/printer_data/config/`, or the Moonraker editor and the config backup do not
  see the files.
- `toolchanger` stays the default everywhere, so every page, test and CI step
  that names it is unchanged.

Verified: 162 unit tests pass (6 new, covering the converter, the builder and the
intake). By hand on a sample config: `convert_config.py --folder yudx` wrote
`[include yudx/*.cfg]`, the intake reported that line and called the copy an
installed changer, and `--folder ../x` was refused with the reason.

Verified later the same day (R136): a copy installed as `yudx/` loads in virtual
Klipper. `Virtual Testing/yudx.test` and `heat.test` both pass with
`[include yudx/*.cfg]` in the test `printer.cfg` (WSL2, Klipper `e6c3e65`), so
the include resolves from the folder holding `printer.cfg`
(`klippy/configfile.py`, `_resolve_include`), which is what the line relies on.

Not verified: no hardware.

## R136 — The build carries its own snippet (`configure.py`, `printer_snippet.cfg`, 2026-12-14)

With the folder name a choice (R135), the shipped `printer_snippet.cfg` could
name a folder the copy does not live in. A snippet that points at nothing fails
on the first start and says why only to a reader who knows the flag exists.

- `configure.py` writes `printer_snippet.txt` into the build: the include line
  for the folder it built, plus the four notes the shipped snippet carries. It
  is a `.txt` on purpose, because a `.cfg` in the build root would be matched by
  the wildcard in its own line and Klipper would stop on a recursive include.
- `printer_snippet.cfg` says the name below is the default, and that a copy
  built with `--folder NAME` needs `[include NAME/*.cfg]`.
- `docs/files.md` says both, and one test reads the snippet from a build.

Verified: 162 unit tests pass. In virtual Klipper (WSL2, `e6c3e65`) a copy at
`yudx/` with `[include yudx/*.cfg]` in `printer.cfg` passes `yudx.test` and
`heat.test`.

Not verified: no hardware.

## R137 — The builder takes the folder from the inventory (`configure.py`, 2026-12-14)

R135 and R136 gave the folder name a flag on each script. A user who ran the
intake with `--folder yudx` then had to remember the same flag on the builder,
or the copy would land in `toolchanger/` with a line that named `yudx/`.

- `inspect_config.py` already wrote `folder` and `include` into `machine.json`.
  `configure.py --from-config` now reads `folder` from that file, so one run of
  the intake carries the name through the whole chain.
- A `--folder` given on the builder's own run still wins. A name in the file
  that is not one plain folder name is ignored, and the default applies, so a
  hand-edited or older `machine.json` cannot write a bad include line.
- `--folder` now defaults to unset instead of `toolchanger`; the resolved value
  is written back before anything reads it, so the sheet, the snippet and the
  closing message still say `toolchanger` when nothing else names a folder.

Verified: 168 unit tests pass (6 new). By hand: the intake with `--folder yudx`
wrote `"folder": "yudx"`, and `configure.py --from-config` on that file put
`[include yudx/*.cfg]` in `BUILD_SHEET.txt` and `printer_snippet.txt`.

Not verified: no hardware.

## R138 — CI loads a copy installed as `yudx/` (`Virtual Testing/`, `.github/workflows/`, 2026-12-14)

The named folder was checked by hand once. CI only loaded the default
`toolchanger/`, so a change that broke the named include would pass every push.

- `Virtual Testing/prepare_folder_test.py` writes the test install under
  `--folder NAME`: the generated copies in that folder, a `printer.cfg` whose
  include names it, and the two test files beside it. It changes nothing in the
  repository.
- A new CI step runs it as `yudx` and loads `yudx.test` and `heat.test`, so the
  line is proven against a folder that holds `printer.cfg` on every push.
- Three unit tests cover the script: the layout, a refused name, and the
  message when `prepare.py` has not run.

Verified: the step's commands run here in WSL2 `e6c3e65`; both test files pass.
The first CI run on this commit is in the workflow history.

Not verified: no hardware.

## R139 — `PROGRESS.md` keeps the current state only (`PROGRESS.md`, 2026-12-14)

`PROGRESS.md` had reached 298 lines against a 300-line cap and carried the
record of work that no longer applies: the deleted generator, the removed
nine-board set, the `--printer` menu, the naming sweeps of 13 Dec.

- The live file is now the state a session needs: stage, location, stack, what
  works, CI, limits, test builds, exact next step.
- The finished and removed work moved, in its own words, to
  `PROGRESS-archive.md`. It is the record only; nothing in it is an instruction.
- Every fact that still decides something stays in the live file: the three ways
  to heat the eight hotends, the adapter-only rule, the frozen test tags, the
  issue states and the open build items.

Verified: the live file is 88 lines, down from 298. No code, config or test
changed.

Not verified: nothing to check on hardware.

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

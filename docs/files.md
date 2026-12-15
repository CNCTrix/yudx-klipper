# Files and installation

## Files

```text
yudx-klipper/
â”œâ”€â”€ README.md                 start here: the choices, install order and links
â”œâ”€â”€ configure.py              writes a filled-in copy of toolchanger/ for one printer
â”œâ”€â”€ layout_boards.py          the rear-board layouts configure.py writes (Hydra, Micro 4, own)
â”œâ”€â”€ printer_snippet.cfg       the lines to add to printer.cfg
â”œâ”€â”€ CHANGELOG.md              every revision, with the entries from R140 onward
â”œâ”€â”€ CHANGELOG-archive.md      the full entries for R1-R139
â”œâ”€â”€ PROGRESS.md, PROGRESS-archive.md, AGENTS.md   repository notes (not needed to install)
â”œâ”€â”€ LICENSE                   GPL-3.0
â”œâ”€â”€ toolchanger/              â† include with: [include toolchanger/*.cfg]
â”‚   â”œâ”€â”€ 00_config.cfg         MCUs, save_variables, shared config, dock row
â”‚   â”œâ”€â”€ 01_core.cfg           config check, CHANGE_TOOL, PARK_TOOL, SET_CURRENT_TOOL
â”‚   â”œâ”€â”€ 02_setup.cfg          setup/calibration/status, heating scheduler
â”‚   â”œâ”€â”€ 03_print.cfg          START_PRINT / END_PRINT
â”‚   â”œâ”€â”€ 04_nozzle.cfg         wiper strips, PRIME_LINES, print state
â”‚   â”œâ”€â”€ 05_test.cfg           test/demo macros, dock alignment, TOOL_ALIGN_*
â”‚   â”œâ”€â”€ 06_maintenance.cfg    per-tool PA / Z trim / LEDs / filament handling
â”‚   â”œâ”€â”€ 07_recovery.cfg       PAUSE / RESUME / CLEAR_PAUSE with state capture
â”‚   â”œâ”€â”€ 08_compat.cfg         PRINT_START / PRINT_END aliases for stock configs
â”‚   â”œâ”€â”€ tool_0.cfg            T0 + [extruder] (owns the shared toolhead stepper)
â”‚   â””â”€â”€ tool_1.cfg â€¦ tool_7.cfg   (only up to --tools n are copied)
â”œâ”€â”€ mcu/                      â† the two [mcu] arrangements, and your own boards
â”‚   â”œâ”€â”€ README.md             decision guide, firmware notes, how to find IDs
â”‚   â”œâ”€â”€ own-example.json      your own heater boards, for --heater-board own
â”‚   â”œâ”€â”€ toolhead-can.cfg.example  Hydra on USB + the Fly Tool-Lite on CAN (shipped)
â”‚   â””â”€â”€ direct.cfg.example        Hydra on USB, nothing on the carriage
â”œâ”€â”€ machines/boards.json      mainboard pin tables, for --mainboard
â”œâ”€â”€ machines/printers.json    example CoreXY/Monolith printer catalogue and optional shape presets
â”œâ”€â”€ board-sets/               â† one folder per heater way
â”‚   â”œâ”€â”€ pulsar3d-hydra/       the shipped example: one board for eight hotends
â”‚   â”‚   â””â”€â”€ README.md         pins, 5 A fuse, USB, firmware, checks
â”‚   â””â”€â”€ mellow-micro4-x4/     four Micro 4 boards in place of the one Hydra
â”‚       â”œâ”€â”€ README.md         pin map, power budget, USB hub, firmware, checks
â”‚       â”œâ”€â”€ 00_boards.cfg.example  the four [mcu] blocks
â”‚       â”œâ”€â”€ 00_leds.cfg.example    four outputs, two dock LEDs in series each
â”‚       â”œâ”€â”€ prepare_virtual.py     test copy for virtual Klipper
â”‚       â””â”€â”€ prebuilt_check.py      the same, inside a bundled prebuilt config
â”œâ”€â”€ wiring/README.md          power, USB wiring, and the one CAN link
â”œâ”€â”€ conversion/               converting an existing Klipper printer
â”‚   â”œâ”€â”€ README.md             generic procedure
â”‚   â”œâ”€â”€ prebuilt-printer.md   worked example: factory toolhead board
â”‚   â””â”€â”€ single-board-printer.md  worked example: one mainboard
â”œâ”€â”€ Printer Config Converter/ prepare a converted copy of an existing config
â”‚   â”œâ”€â”€ README.md             guide for a first conversion
â”‚   â”œâ”€â”€ inspect_config.py     read the printer and write the inventory
â”‚   â”œâ”€â”€ check_conflicts.py    report clashing sections and macros
â”‚   â”œâ”€â”€ convert_config.py     make a reversible converted copy
â”‚   â””â”€â”€ my_printer/           your private downloaded files (Git-ignored)
â”œâ”€â”€ Virtual Testing/          prove the config loads without hardware
â”‚   â”œâ”€â”€ README.md             Test 1 â€” Klippy config and macros
â”‚   â”œâ”€â”€ DOCKER_UI.md          Test 2 â€” Moonraker and Mainsail
â”‚   â”œâ”€â”€ REAL_PRINTER.md       Test 3 â€” integration with a real config
â”‚   â”œâ”€â”€ GETTING_HELP.md       how to report a failed test
â”‚   â”œâ”€â”€ KNOWN_LIMITS_ISSUES.md  the records behind issues #4, #5, #6 and #7 (three open, #5 closed)
â”‚   â”œâ”€â”€ prepare.py            build the test copies in generated/
â”‚   â”œâ”€â”€ prepare_layouts.py    one copy per --heater-board, for the layout check
â”‚   â”œâ”€â”€ prepare_folder_test.py  the test install under a named folder (yudx/)
â”‚   â”œâ”€â”€ prepare_chain_test.py   stock config through inspect, convert, build, load
â”‚   â”œâ”€â”€ scenarios.py          every answer configure.py reads (40 cases)
â”‚   â”œâ”€â”€ variants.py           eight machine shapes, from printer.cfg
â”‚   â”œâ”€â”€ printer.cfg, yudx.test, heat.test   the three test configs
â”‚   â”œâ”€â”€ tests/                unit tests for the Python tools (unittest)
â”‚   â””â”€â”€ examples/             stock config snapshots and their sources
â”œâ”€â”€ docs/                     the pages: start, getting-started, printers, glossary, validation and the rest
â”œâ”€â”€ integrations/README.md    optional KAMP / mesh / sensor features
â”œâ”€â”€ maintainers/invite.md     the invite message (not part of the package)
â”œâ”€â”€ optional/                 opt-in files, all `.example` except the script
â”‚   â”œâ”€â”€ pause_resume.cfg.example        basic PAUSE/RESUME (alternative to 07_recovery)
â”‚   â”œâ”€â”€ hall_sensors.cfg.example        dock/toolhead sensor stubs
â”‚   â”œâ”€â”€ filament_motion.cfg.example     one inline motion sensor per tool; TOGGLE_FILAMENT_SENSORS
â”‚   â”œâ”€â”€ tool_X.cfg.example              template for a 9th tool
â”‚   â”œâ”€â”€ spoolman_moonraker.conf.example [spoolman] section for moonraker.conf
â”‚   â”œâ”€â”€ calibration.cfg.example         Tier 3: hooks for external calibration macros
â”‚   â”œâ”€â”€ m104_m109_override.cfg.example  Tier 3: M104/M109 T overrides
â”‚   â””â”€â”€ orca_tools_order.py             Orca post-processor: writes TOOLS_ORDER
â””â”€â”€ .github/                  CI workflows and the hardware validation issue form
```

Files in `optional/` end in `.example` so the wildcard include ignores them.
Enable one by copying it into the active folder with a `.cfg` extension, or by
adding one `[include path/to/file.cfg]` to `printer.cfg` â€” not both, which would
define the sections twice. `spoolman_moonraker.conf.example` goes in
**moonraker.conf**, not `printer.cfg`. `07_recovery.cfg` and
`pause_resume.cfg.example` both define PAUSE/RESUME â€” enable **only one**.

Files in `mcu/` are `.example` too: copy the `[mcu]` blocks from the chosen
arrangement into `toolchanger/00_config.cfg`, or let `configure.py` write them.
Every heater board is on USB; `[mcu toolhead]` is the Fly Tool-Lite on CAN, and
it is deleted for direct wiring.
Do not rename them to `.cfg` inside `toolchanger/` â€” that makes duplicate
`[mcu]` sections.

## Where the files go

`toolchanger/` goes next to `printer.cfg`, normally
`~/printer_data/config/toolchanger/`, because Klipper resolves relative includes
from the folder holding `printer.cfg`. Keep the folder **inside**
`~/printer_data/config/`: outside it the files still load, but the Moonraker
editor and the config backup do not see them.

The include line goes **inside `printer.cfg`**: `[include toolchanger/*.cfg]`.
It is one line, not a section and not a file. `configure.py --folder yudx`
builds for `yudx/` and writes `[include yudx/*.cfg]`; give the same name to
`convert_config.py` and `inspect_config.py`. The build also holds
`printer_snippet.txt` with that line. It is a `.txt` on purpose: a `.cfg` there
would be matched by its own wildcard and Klipper would stop on a recursive
include. [README.md](../README.md) has the install order.

## Composing the config from the command line

`configure.py` writes a finished copy instead of you editing eight files:

```bash
python configure.py --out ~/yudx-install \
    --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 \
    --toolhead <tool-lite-uuid> \
    --dock-x 10 --dock-y 200 --dock-z 200 --pitch 40 \
    --dock-mount frame_front_top \
    --pin PROBE_PIN=toolhead:gpio22
```

It fills the `[mcu]` blocks and the dock row, replaces every `__...__` you give
it with `--pin`, and lists the ones you left. No complete machine is stored in the
repository: `machines/printers.json` holds printer shape presets and optional toolchanger presets only.
`--kinematics`, `--dock-style` and `--dock-mount` describe a custom frame.
`--printer "Name"` only labels the build sheet when you do not pick a profile. Every flag is in
[README.md](../README.md#every-choice-on-the-command-line).

Each run writes `BUILD_SHEET.txt` into `--out`: the machine, the dock row, the
open placeholders and the install order, generated from the values that wrote
the configs. It prints the build it inferred (carriage board, firmware count,
adapter yes or no), exits 0 when complete and 2 while placeholders remain, and
never modifies the repository. It does not choose dock direction, clearance,
offsets, PID or wiper points.

## Disabling features

Comment out the whole block â€” header, options and every line of a `gcode:`
body, keeping the indentation. Commenting only the header leaves orphaned
options and is a config error:

```ini
# [gcode_macro STAGGER_HEAT]
# description: Heat all tools with a delay between each.
# gcode:
#   {% set temp = params.TEMP|default(180)|float %}
#   SET_HEATER_TEMPERATURE HEATER=extruder TARGET={temp}
```

To drop a whole file, rename it so it no longer ends in `.cfg`
(`05_test.cfg.disabled`); the wildcard include skips it. To drop an included
file, comment its `[include ...]` line in `printer.cfg`.

**Check references first.** Remove or replace
`variable_cmd_after_docking: '_APPLY_TOOL_SETTINGS'` in `00_config.cfg` if that
macro goes. `START_PRINT` calls `SCHEDULE_HEAT` and `STOP_STANDBY`, and
`PRIME_LINES` when `PRIME=1`; `PRIME_LINES` reads `_TCH_PRINT_STATE`; `Tn` calls
`SET_ACTIVE_SPOOL` when a spool is assigned. The startup check expects one
`[extruder]`, `_VARS_Tn`, `dock_fan_tn` and `Tn` per tool â€” lower
`variable_tool_count` and drop the tool from the `heater:` lists when removing
one. Then `FIRMWARE_RESTART` and confirm `Config Check [OK]`.

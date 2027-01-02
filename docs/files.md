# Files and installation

## Files

```text
yudx-klipper/
├── README.md                 start here: the choices, install order and links
├── configure.py              writes a filled-in copy of toolchanger/ for one printer
├── layout_boards.py          the rear-board layouts configure.py writes (Hydra, Micro 4, own)
├── printer_snippet.cfg       the lines to add to printer.cfg
├── CHANGELOG.md              every revision, with the entries from R140 onward
├── CHANGELOG-archive.md      the full entries for R1-R139
├── PROGRESS.md, PROGRESS-archive.md, AGENTS.md   repository notes (not needed to install)
├── LICENSE                   GPL-3.0
├── toolchanger/              ← include with: [include toolchanger/*.cfg]
│   ├── 00_config.cfg         MCUs, save_variables, shared config, dock row
│   ├── 01_core.cfg           config check, CHANGE_TOOL, PARK_TOOL, SET_CURRENT_TOOL
│   ├── 02_setup.cfg          setup/calibration/status, heating scheduler
│   ├── 03_print.cfg          START_PRINT / END_PRINT
│   ├── 04_nozzle.cfg         wiper strips, PRIME_LINES, print state
│   ├── 05_test.cfg           test/demo macros, dock alignment, TOOL_ALIGN_*
│   ├── 06_maintenance.cfg    per-tool PA / Z trim / LEDs / filament handling
│   ├── 07_recovery.cfg       PAUSE / RESUME / CLEAR_PAUSE / CANCEL_PRINT with state capture
│   ├── 08_compat.cfg         PRINT_START / PRINT_END aliases for stock configs
│   ├── 09_guards.cfg         PROBE / PROBE_CALIBRATE / PROBE_ACCURACY guards
│   ├── tool_0.cfg            T0 + [extruder] (owns the shared toolhead stepper)
│   └── tool_1.cfg … tool_7.cfg   (only up to --tools n are copied)
├── mcu/                      ← the two [mcu] arrangements, and your own boards
│   ├── README.md             decision guide, firmware notes, how to find IDs
│   ├── own-example.json      your own heater boards, for --heater-board own
│   ├── toolhead-can.cfg.example  Hydra on USB + the Fly Tool-Lite on CAN (shipped)
│   └── direct.cfg.example        Hydra on USB, nothing on the carriage
├── machines/boards.json      mainboard pin tables, for --mainboard
├── board-sets/               ← one folder per heater way
│   ├── pulsar3d-hydra/       the shipped example: one board for eight hotends
│   │   └── README.md         pins, 5 A fuse, USB, firmware, checks
│   └── mellow-micro4-x4/     four Micro 4 boards in place of the one Hydra
│       ├── README.md         pin map, power budget, USB hub, firmware, checks
│       ├── 00_boards.cfg.example  the four [mcu] blocks
│       ├── 00_leds.cfg.example    four outputs, two dock LEDs in series each
│       ├── prepare_virtual.py     test copy for virtual Klipper
│       └── prebuilt_check.py      the same, inside a bundled prebuilt config
├── wiring/README.md          power, USB wiring, and the one CAN link
├── conversion/               converting an existing Klipper printer
│   ├── README.md             generic procedure
│   ├── prebuilt-printer.md   worked example: factory toolhead board
│   └── single-board-printer.md  worked example: one mainboard
├── Printer Config Converter/ prepare a converted copy of an existing config
│   ├── README.md             guide for a first conversion
│   ├── inspect_config.py     read the printer and write the inventory
│   ├── check_conflicts.py    report clashing sections and macros
│   ├── convert_config.py     make a reversible converted copy
│   ├── examples/             two sample starting configs
│   └── my_printer/           your private downloaded files (Git-ignored)
├── Virtual Testing/          prove the config loads without hardware
│   ├── README.md             Test 1 — Klippy config and macros
│   ├── DOCKER_UI.md          Test 2 — Moonraker and Mainsail
│   ├── REAL_PRINTER.md       Test 3 — integration with a real config
│   ├── prepare.py            build the test copies in generated/
│   ├── prepare_layouts.py    one copy per --heater-board, for the layout check
│   ├── prepare_folder_test.py  the test install under a named folder (yudx/)
│   ├── prepare_chain_test.py   stock config through inspect, convert, build, load
│   ├── scenarios.py          every answer configure.py reads (40 cases)
│   ├── variants.py           eight machine shapes, from printer.cfg
│   ├── printer.cfg, yudx.test, heat.test   the test configs, plus variant_*.test
│   ├── tests/                unit tests for the Python tools (unittest)
│   └── examples/             stock config snapshots and their sources
├── docs/                     the pages: start, getting-started, glossary, validation and the rest
├── integrations/README.md    optional KAMP / mesh / sensor features
├── optional/                 opt-in files, all `.example` except the script
│   ├── pause_resume.cfg.example        basic PAUSE/RESUME (alternative to 07_recovery)
│   ├── hall_sensors.cfg.example        dock/toolhead sensor stubs
│   ├── filament_motion.cfg.example     one inline motion sensor per tool; TOGGLE_FILAMENT_SENSORS
│   ├── tool_X.cfg.example              template for a 9th tool
│   ├── spoolman_moonraker.conf.example [spoolman] section for moonraker.conf
│   ├── calibration.cfg.example         Tier 3: hooks for external calibration macros
│   ├── level_guards.cfg.example        opt-in guards for leveling and mesh commands; parks before mesh
│   ├── cartographer_v4.cfg.example    optional Cartographer V4 probe sections (see docs/cartographer-v4.md)
│   ├── m104_m109_override.cfg.example  Tier 3: M104/M109 T overrides
│   └── orca_tools_order.py             Orca post-processor: writes TOOLS_ORDER
└── .github/                  CI workflows
```

Files in `optional/` end in `.example` so the wildcard include ignores them.
Enable one by copying it into the active folder with a `.cfg` extension, or by
adding one `[include path/to/file.cfg]` to `printer.cfg` — not both, which would
define the sections twice. `cartographer_v4.cfg.example` also needs the `[probe]`
block in `00_config.cfg` and the `PROBE_CALIBRATE` guard in `09_guards.cfg`
commented out first; follow [Cartographer V4](cartographer-v4.md). `spoolman_moonraker.conf.example` goes in
**moonraker.conf**, not `printer.cfg`. `07_recovery.cfg` and
`pause_resume.cfg.example` both define PAUSE/RESUME — enable **only one**.

Files in `mcu/` are `.example` too: copy the `[mcu]` blocks from the chosen
arrangement into `toolchanger/00_config.cfg`, or let `configure.py` write them.
Every heater board is on USB; `[mcu toolhead]` is the Fly Tool-Lite on CAN, and
it is deleted for direct wiring.
Do not rename them to `.cfg` inside `toolchanger/` — that makes duplicate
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
repository: no printer catalogue is stored. `--kinematics`, `--dock-style` and
`--dock-mount` describe a custom frame. `--printer "Name"` only labels the build
sheet. Every flag is in
[README.md](../README.md#every-choice-on-the-command-line).

Each run writes `BUILD_SHEET.txt` into `--out`: the machine, the dock row, the
open placeholders and the install order, generated from the values that wrote
the configs. It prints the build it inferred (carriage board, firmware count,
adapter yes or no), exits 0 when complete and 2 while placeholders remain, and
never modifies the repository. It does not choose dock direction, clearance,
offsets, PID or wiper points.

Each run also writes `WIRING_AND_BOM.md` into `--out`: one combined wiring and
bill of materials for the whole printer. The toolchanger side (heater boards,
their 24 V fuses and branches, dock fans, and the PSU and grounding rules) is
generated from this run's choices. The printer side (mainboard pinout, 24 V and
48 V supplies, bed, fuses and mains AC distribution) comes from a
`yudx-klipper-config-gen` bundle: pass the bundle folder or its `manifest.json`
to `--from-config`, or pass its `WIRING_AND_BOM.md` with `--wiring-and-bom`,
and the two parts go into the one file. Without a bundle the file holds the
toolchanger side only and says what is missing.

## Disabling features

Comment out the whole block — header, options and every line of a `gcode:`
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
`[extruder]`, `_VARS_Tn`, `dock_fan_tn` and `Tn` per tool — lower
`variable_tool_count` and drop the tool from the `heater:` lists when removing
one. Then `FIRMWARE_RESTART` and confirm `Config Check [OK]`.

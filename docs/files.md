# Files and installation

## Files

```text
yudx-klipper/
├── README.md                 start here: install order and links
├── CHANGELOG.md              every revision, in order
├── CHANGELOG-archive.md      revisions R1-R22 in full
├── configure.py              writes a filled-in copy of toolchanger/ for one printer
├── printer_snippet.cfg       the lines to add to printer.cfg
├── toolchanger/              ← include with: [include toolchanger/*.cfg]
│   ├── 00_config.cfg         MCUs, save_variables, shared config, dock row
│   ├── 01_core.cfg           config check, CHANGE_TOOL, PARK_TOOL, SET_CURRENT_TOOL
│   ├── 02_setup.cfg          setup/calibration/status, heating scheduler
│   ├── 03_print.cfg          START_PRINT / END_PRINT
│   ├── 04_nozzle.cfg         wiper strips, PRIME_LINES, print state
│   ├── 05_test.cfg           test/demo macros, dock alignment, TOOL_ALIGN_*
│   ├── 06_maintenance.cfg    per-tool PA / Z trim / LEDs / filament handling
│   ├── 07_recovery.cfg       PAUSE / RESUME / CLEAR_PAUSE with state capture
│   ├── tool_0.cfg            T0 + [extruder] (owns the shared toolhead stepper)
│   └── tool_1.cfg … tool_7.cfg   (only up to --tools n are copied)
├── mcu/                      ← pick CAN, USB, mixed, or direct here
│   ├── README.md             decision guide, firmware notes, how to find IDs
│   ├── own-example.json      your own heater boards, for --heater-board own
│   └── canbus / usb / mixed / direct .cfg.example
├── board-sets/               ← alternative rear board layouts, one folder each
│   └── mellow-micro4-x4/     four Micro 4 boards in place of the one Hydra
│       ├── README.md         pin map, power budget, CAN chain, install, checks
│       ├── 00_boards.cfg.example  the four [mcu] blocks
│       ├── 00_leds.cfg.example    four outputs, two dock LEDs in series each
│       ├── prepare_virtual.py     test copy for virtual Klipper
│       └── prebuilt_check.py      the same, inside a bundled prebuilt config
├── wiring/README.md          power, USB and CAN wiring, board by board
├── conversion/               converting an existing Klipper printer
│   ├── README.md             generic procedure
│   ├── prebuilt-printer.md   worked example: factory toolhead board
│   └── single-board-printer.md  worked example: one mainboard
├── Printer Config Converter/ prepare a converted copy of an existing config
│   ├── README.md             guide for a first conversion
│   ├── check_conflicts.py    report clashing sections/macros
│   ├── convert_config.py     make a reversible converted copy
│   └── my_printer/           your private downloaded files (Git-ignored)
├── Virtual Testing/          prove the config loads without hardware
│   ├── README.md             Test 1 — Klippy config and macros
│   ├── DOCKER_UI.md          Test 2 — Moonraker and Mainsail
│   ├── REAL_PRINTER.md       Test 3 — integration with a real config
│   ├── heat.test             the heating scheduler and its power cap
│   ├── prepare.py            build the test copies in generated/
│   ├── prepare_layouts.py    copy per --heater-board, for the layout check
│   ├── prepare_folder_test.py  the test install under a named folder (yudx/)
│   ├── prepare_chain_test.py   stock config through inspect, convert, build, load
│   ├── scenarios.py          every answer configure.py reads (50 cases)
│   ├── variants.py           eight machine shapes, from printer.cfg
│   ├── tests/                unit tests for the Python tools (unittest)
│   ├── GETTING_HELP.md       how to report a failed test
│   └── examples/             stock config snapshots
├── integrations/README.md    optional KAMP / mesh / sensor features
└── optional/                 opt-in files, all `.example`
    ├── pause_resume.cfg.example        basic PAUSE/RESUME (alternative to 07_recovery)
    ├── hall_sensors.cfg.example        dock/toolhead sensor stubs
    ├── filament_motion.cfg.example     one inline motion sensor per tool
    ├── tool_X.cfg.example              template for a 9th tool
    ├── spoolman_moonraker.conf.example [spoolman] section for moonraker.conf
    ├── calibration.cfg.example         Tier 3: external alignment hooks
    ├── m104_m109_override.cfg.example  Tier 3: M104/M109 T overrides
    └── orca_tools_order.py             Orca post-processor: writes TOOLS_ORDER
```

Files in `optional/` end in `.example` so the wildcard include ignores them.
Enable one by copying it into the active folder with a `.cfg` extension, or by
adding a single `[include path/to/file.cfg]` to `printer.cfg` — not both, that
would define the sections twice. `spoolman_moonraker.conf.example` goes in
**moonraker.conf**, not `printer.cfg`. `07_recovery.cfg` and
`pause_resume.cfg.example` both define PAUSE/RESUME — enable **only one**.

Files in `mcu/` are `.example` too: copy the `[mcu]` blocks from the chosen
interface into `toolchanger/00_config.cfg`, or let `configure.py` write them.
Do not rename them to `.cfg` inside `toolchanger/` — that would create duplicate
`[mcu]` sections.

## Where the files go

`toolchanger/` goes next to `printer.cfg`, normally
`~/printer_data/config/toolchanger/`. Klipper resolves relative includes from
the folder holding `printer.cfg`, so keep them together. The include line goes
**inside `printer.cfg`**: `[include toolchanger/*.cfg]` — it is a single line,
not a section and not a file of its own.

The folder name is your choice. `configure.py --folder yudx` builds for
`~/printer_data/config/yudx/` and the line becomes `[include yudx/*.cfg]`. Give
the same NAME to `convert_config.py` and `inspect_config.py`, or the line the
converter writes will not match the folder the copy sits in. Keep the folder
**inside** `~/printer_data/config/`: a folder outside it still loads, but the
Moonraker editor and the config backup do not see those files.

`configure.py` writes `printer_snippet.txt` into the build, with the exact line
for the folder you chose. It is a `.txt` on purpose: a `.cfg` there would be
matched by the wildcard in the line it holds, and Klipper would stop on a
recursive include. Copying it into another file only works
if that file is itself included from `printer.cfg`. [README.md](../README.md)
has the full install order.

## Composing the config from the command line

`configure.py` writes a finished copy instead of you editing eight files:

```bash
python configure.py --out ~/yudx-install --interface can \
    --hydra <uuid> --toolhead <uuid> \
    --dock-x 10 --dock-y 200 --dock-z 200 --pitch 40 \
    --dock-mount frame_front_top \
    --pin PROBE_PIN=toolhead:gpio22
```

It fills the `[mcu]` blocks and the dock row (mounting, centre, height and
spacing), replaces every `__...__` you give it with `--pin`, and lists the ones
you left. No machine is stored in the repository: `--kinematics
corexy|monolith` and `--dock-style gantry|fixed` describe the frame, and every
frame, kit modification or conversion uses those two flags. They also pick the
dock mount (`--dock-mount` wins over both, including `frame_front_top` for docks
on the front extrusion, and `frame_front_top` is the default when neither is
given). `--dock-z` is used only by the two frame-mounted options.
`--printer "Name"` only labels the build sheet. `docs/start.md` has the full flag table. `--build a|b|c|d` picks one of the
four wiring builds, `--toolhead-board` and `--hydra-bus` pick a combination the
four leave out, and `--wizard` asks the same questions on a terminal, plus which
mainboard you have so the seven pins come from `machines/boards.json`.

Every run also writes `BUILD_SHEET.txt` into `--out`: the machine it settled
on, the dock row it was given, the placeholders still open, and the install
order. It is generated from the values that wrote the configs, so it cannot
drift from them. The run ends
by printing the build it inferred: toolhead board, number of firmware builds
and whether a CAN adapter is needed. It exits 0 when complete and 2 while
placeholders remain, so it can gate a script. It never modifies the repository,
and it does not choose dock direction, clearance, offsets, PID or wiper points.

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

**Check references first.** The `variable_cmd_after_docking:
'_APPLY_TOOL_SETTINGS'` line in `00_config.cfg` must be removed or replaced
if that macro goes; `START_PRINT`
calls `SCHEDULE_HEAT`, `STOP_STANDBY` and, with `PRIME=1`, `PRIME_LINES`;
`PRIME_LINES` reads `_TCH_PRINT_STATE`; `Tn` calls `SET_ACTIVE_SPOOL` when a
spool is assigned. The
startup check expects one `[extruder]`, `_VARS_Tn`, `dock_fan_tn` and `Tn` per
tool — lower `variable_tool_count` and drop the tool from the `heater:` lists
when removing one. Then `FIRMWARE_RESTART` and confirm `Config Check [OK]`.

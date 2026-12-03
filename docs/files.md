# Files and installation

## Files

```
yudx-klipper/
├── README.md                 this file
├── CHANGELOG.md              revision reference chart — every change, in order
├── printer_snippet.cfg       add these lines to printer.cfg
├── toolchanger/              ← include with: [include toolchanger/*.cfg]
│   ├── 00_config.cfg         MCUs, save_variables, shared config, all 8 extruders' shared settings
│   ├── 01_core.cfg           config check, CHANGE_TOOL, PARK_TOOL, SET_CURRENT_TOOL (upstream YUDX)
│   ├── 02_setup.cfg          setup/calibration/status + Spoolman macros
│   ├── 03_print.cfg          START_PRINT / END_PRINT
│   ├── 04_nozzle.cfg          Tier 1: CLEAN_NOZZLE / PRIME_LINES
│   ├── 05_test.cfg            Tier 1: TOOLCHANGE_DEMO / TEST_ALL_TOOLS / TOOL_ALIGN_*
│   ├── 06_maintenance.cfg     Tier 2: per-tool PA / Z trim / LEDs / filament handling
│   ├── 07_recovery.cfg        Tier 1: PAUSE / RESUME / CLEAR_PAUSE with state capture
│   ├── tool_0.cfg            T0 + [extruder] (owns the shared toolhead stepper)
│   ├── tool_1.cfg … tool_7.cfg
├── mcu/                      ← pick CAN, USB, mixed, or direct here
│   ├── README.md             decision guide, firmware notes, how to find IDs
│   ├── canbus.cfg.example    CAN only
│   ├── usb.cfg.example       USB only
│   ├── mixed.cfg.example     one board on CAN, the other on USB
│   └── direct.cfg.example    umbilical: no toolhead board, mainboard pins
├── wiring/                   ← 24 V distribution and CAN wiring diagrams
│   └── README.md             PSU/UTOC/U2C/Hydra/Fly Lite routing, grounding, termination
├── conversion/               ← converting an existing Klipper printer to YUDX
│   ├── README.md             generic conversion procedure
│   ├── sv08.md               worked example from the stock config snapshot
│   └── voron.md              Voron 2.4 / Trident worked example
├── Printer Config Converter/ ← prepare a converted copy of an existing config
│   ├── README.md             full beginner guide
│   ├── check_conflicts.py    report clashing sections/macros
│   ├── convert_config.py     make a reversible converted copy
│   └── my_printer/           your private downloaded files (Git-ignored)
├── Virtual Testing/          ← prove the config loads without hardware
│   ├── README.md             Test 1 — Klippy config and macros
│   ├── DOCKER_UI.md          Test 2 — Moonraker and Mainsail
│   ├── REAL_PRINTER.md       Test 3 — integration with a real config
│   ├── GETTING_HELP.md       how to report a failed test
│   └── examples/             stock config snapshots
├── integrations/             ← optional KAMP / mesh / sensor features
│   └── README.md             adaptive mesh, exclude_object, per-tool PA, filament sensors
└── optional/
    ├── pause_resume.cfg.example        basic PAUSE/RESUME (alternative to 07_recovery)
    ├── hall_sensors.cfg.example        dock/toolhead sensor stubs
    ├── filament_motion.cfg.example     one inline motion sensor per tool (opt-in)
    ├── dummy_extruder.cfg.example      no-tool extruder (recommended for cold commissioning; needs a spare GPIO)
    ├── tool_X.cfg.example              template for a 9th tool
    ├── spoolman_moonraker.conf.example [spoolman] section for moonraker.conf
    ├── calibration.cfg.example         Tier 3: external alignment hooks
    ├── m104_m109_override.cfg.example  Tier 3: M104/M109 T overrides
    └── orca_tools_order.py             Orca post-processor: writes TOOLS_ORDER into START_PRINT
```

Files in `optional/` end in `.example` so Klipper's wildcard include ignores
them. To enable one, copy it into the active config folder as `.cfg` —
`cp optional/pause_resume.cfg.example ~/printer_data/config/toolchanger/pause_resume.cfg`
— and the wildcard include picks it up. Alternatively, leave it where it is
and add one explicit `[include path/to/file.cfg]` line to printer.cfg. Do not
do both; that would define the same sections twice.
`spoolman_moonraker.conf.example` goes in **moonraker.conf**, not printer.cfg.

Files in `mcu/` are also `.example`: open the one for the chosen interface and copy
its `[mcu]` blocks into `toolchanger/00_config.cfg`. Do not rename them to
`.cfg` inside `toolchanger/` — that would create duplicate `[mcu]` sections.

`07_recovery.cfg` and `pause_resume.cfg.example` both define PAUSE/RESUME —
enable **only one**.

## Where the files go

- The **`toolchanger/` directory** goes next to `printer.cfg` in Klipper's
  config folder — normally `~/printer_data/config/toolchanger/` on any of the
  hosts listed above. Klipper resolves relative include paths from the folder
  containing `printer.cfg`, so keep them together unless an absolute path is
  used.
- The **include directive** goes **inside `printer.cfg`**, as a single line:
  `[include toolchanger/*.cfg]`. It is not a section of its own and does not
  need a separate file. Adding it to a different file is only useful if that
  file is itself included from `printer.cfg`.
- Files in **`mcu/`** are never included directly. Copy the `[mcu]` blocks
  from the chosen example into `toolchanger/00_config.cfg`.
- Files in **`optional/`** are not picked up by the wildcard. Enable one by
  copying it into `toolchanger/` with a `.cfg` extension, or by adding one
  explicit `[include ...]` line to `printer.cfg` pointing at its location.
- The Spoolman section goes in **`moonraker.conf`**, which is a different
  configuration file on the same host.

## Installation

See **"Start here — install in this order"** at the top of this file for
the full step-by-step install, including how to download the files. The
short version:

1. Copy `toolchanger/` into `~/printer_data/config/` next to `printer.cfg`.
2. Add `[include toolchanger/*.cfg]` to `printer.cfg` (from
   `printer_snippet.cfg`).
3. Copy the `[mcu]` blocks from the chosen example in `mcu/` into
   `toolchanger/00_config.cfg`, then replace every `__...__` placeholder.
4. Set real dock coordinates and nozzle offsets, then restart Klipper and
   confirm `Config Check [OK]` before moving the machine.

## Disabling features (commenting out sections)

Any section, option or macro in these files can be taken out of service by
commenting it out. Prefix **every line of the block** with `#`, including the
section header, its options, and each line of a `gcode:` body. Leave the
indentation in place. Commenting only the header leaves orphaned options and
causes a Klipper config error.

To disable a whole optional file, comment out its `[include ...]` line in
`printer.cfg`:

```ini
# [include toolchanger/pause_resume.cfg]
```

To disable a single section inside an included file, comment the entire
block:

```ini
# [fan_generic hotend_fan]
# pin: toolhead:__HOTEND_FAN_PIN__
# max_power: 1.0
```

The same applies to a macro — comment the header, its `description:`, and
every indented gcode line:

```ini
# [gcode_macro STAGGER_HEAT]
# description: Heat all tools with a delay between each.
# gcode:
#   {% set cfg = printer['gcode_macro _TOOLHEAD_CFG'] %}
#   {% set temp = params.TEMP|default(180)|float %}
#   SET_HEATER_TEMPERATURE HEATER=extruder TARGET={temp}
```

Files inside `toolchanger/` are loaded by the wildcard include
`[include toolchanger/*.cfg]`. To disable one of those files entirely,
rename it so it no longer ends in `.cfg`, for example `05_test.cfg.disabled`.
Klipper's wildcard will skip it. Renaming `tool_X.cfg.example` already uses
this mechanism.

**Check references before commenting.** Other sections may call the macro
being disabled. Common dependencies in this package:

- `cmd_after_docking: _APPLY_TOOL_SETTINGS` in `00_config.cfg` — if
  `_APPLY_TOOL_SETTINGS` is disabled, remove or replace that setting.
- `START_PRINT` calls `PRIME_LINES`, `CLEAN_NOZZLE` and `START_STANDBY`.
- `PRIME_LINES` reads `_TCH_PRINT_STATE`.
- `Tn` macros call `SET_ACTIVE_SPOOL` when a `spool_id` is assigned.
- `01_core.cfg`'s startup check expects one `[extruder]`, `_VARS_Tn`,
  `dock_fan_tn` and `Tn` per tool; reduce `variable_tool_count` when
  removing a tool, and remove references to that tool from the `heater:`
  lists and macros.

After commenting anything out, run `FIRMWARE_RESTART` and confirm
`Config Check [OK]` before moving the printer.

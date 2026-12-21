# AI Prompt Template — YUDX Klipper Config Conversion

Copy and paste this into your AI assistant to get help converting your printer config for the YUDX toolchanger:

---

I'm installing the YUDX 8-tool Klipper package on my printer. Please help me convert my existing Klipper config.

## My printer

- **Kinematics:** [CoreXY or Monolith]
- **Mainboard:** [e.g. BTT Octopus, BTT Manta M8P, BTT Spider, SKR 1.3/1.4]
- **Heater boards:** [one Pulsar3D Hydra / four Mellow Fly Micro 4 / your own outputs]
- **Carriage board:** [Mellow Fly Tool-Lite CAN / nothing (direct wiring)]
- **Build size:** [250 / 300 / 350 mm]

## My current printer.cfg

```
[PASTE YOUR FULL printer.cfg HERE]
```

## Please help me

1. Identify what sections need to change for YEP configuration compatibility
2. Tell me if my Z motors are on the toolhead board (which would block conversion)
3. List any macros that clash with YUDX macros (`START_PRINT`, `END_PRINT`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`)
4. Generate the converted `toolchanger/` folder structure
5. List what values I still need to measure (dock row, Omron `z_offset`, per-tool nozzle offsets)

**Important:** YUDX requires:
- `[probe] z_offset` is **negative** (Omron button sits above nozzle tip)
- `[stepper_z] position_min` must be at least as negative as `z_offset` (e.g. `-5`)
- No `PROBE_CALIBRATE` with a hotend loaded — use T0 paper method instead
- `SAVE_TOOL_OFFSET` writes to `variables.cfg`; `SAVE_CONFIG` does not save tool offsets
- Invalid G-code like `Y=200` is not valid — use `Y200`
- `SET_GCODE_OFFSET` has no `TOOL` argument

Please explain each change clearly and warn me before suggesting anything that could break my printer.

---

## What to expect

The AI will analyze your `printer.cfg` and give you:

1. A list of sections that need changes
2. The exact commands to run (`inspect_config.py`, `convert_config.py`, `configure.py`)
3. Any macros that need to be removed or renamed
4. What values you'll need to measure physically (dock coordinates, probe offset, nozzle offsets)

**Remember:** The AI can make mistakes. Always verify its suggestions against the docs before running anything on your printer.

---

## Next — return to the main build flow

When you're done with AI help, continue with [Step 2 — Wire the boards](getting-started-step-02-wire-the-boards.md) in [Start here](getting-started.md).

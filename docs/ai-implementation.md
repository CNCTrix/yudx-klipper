# AI Implementation Guide — YUDX Klipper Config Conversion

This page is written for someone who is **setting up YUDX with an AI assistant** (Claude, Cursor, Copilot, etc.). It tells you exactly what information to gather, what commands to run, and what to check at each step.

## Before you start: gather these

Your AI assistant will need this information to help you:

| Item | Where to find it |
|------|-----------------|
| Printer kinematics | CoreXY or Monolith only. Check your current `printer.cfg` `[printer] kinematics` |
| Mainboard model | BTT Octopus, BTT Manta M8P, BTT Spider, SKR 1.3/1.4, etc. |
| Heater board(s) | One Pulsar3D Hydra, four Mellow Fly Micro 4, or your own outputs |
| Carriage board | Nothing (direct wiring) or Mellow Fly Tool-Lite CAN |
| Build size | 250 / 300 / 350 mm |
| Current `printer.cfg` | Mainsail/Fluidd → Machine → Configuration files → Download |

**Have your current `printer.cfg` open.** The AI will need to read it.

---

### Before anything: back up

Before changing anything:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data/config/
```

Keep this backup until you have printed successfully with YUDX.

---

### Step 1: Copy your config into the converter folder

```bash
mkdir -p "Printer Config Converter/my_printer/"
cp ~/printer_data/config/printer.cfg "Printer Config Converter/my_printer/"
cp ~/printer_data/config/*.cfg "Printer Config Converter/my_printer/" 2>/dev/null || true
```

Copy **every** file your `printer.cfg` includes (macro packs, board definitions, etc.). Missing includes will stop the converter.

---

### Step 2: Read the config with the inspector

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

This writes `machine.json` and an inventory report. It does **not** modify anything.

If it reports missing `position_max`, missing `sensor_type`, or Z motors on the toolhead board, fix those in your `printer.cfg` before continuing.

---

### Step 3: Convert (with macro warning)

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" \
    --out ~/yudx-converted
```

**⚠️ Macro packages:** If your printer uses Demon Klipper Essentials, jschuh/klipper-macros, or Ellis Print Tuning Guide macros, read the macro compatibility notes first. YUDX defines its own `START_PRINT`, `END_PRINT`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, and `UNLOAD_FILAMENT`. Macros with the same names will be commented out.

Add `--dry-run` to see every change without writing anything.

---

### Step 4: Build the YUDX config

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build \
    --hydra /dev/serial/by-id/<your-hydra-id> \
    --toolhead <your-toolhead-uuid> \
    --kinematics corexy --dock-style gantry \
    --dock-x 10 --dock-y 200 --pitch 40
```

Replace the IDs with your actual board serials. Run `configure.py --help` to see all flags.

---

### Step 5: Install and calibrate

Put the converted `toolchanger/` folder next to your `printer.cfg` in `~/printer_data/config/`, add the include line, restart Klipper, then follow [Getting started step 8 — Find where the docks are](getting-started-step-07.md) onward.

---

### Common failures and fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `Refusing: this conversion would disable sections the machine needs to move` | Z motors are on the stock toolhead board | Rewire Z motors to the mainboard, or pass `--allow-motion-removal` after checking the copy yourself |
| `Option 'sensor_type' in section 'heater_bed' must be specified` | `sensor_type` is commented out in the bed heater section | Add `sensor_type: temperature_mcu` (or your thermistor type) |
| `Option 'position_max' in section 'stepper_z' must be specified` | Build size not set | Add `position_max: 260` (for 300 mm), `310` (for 350 mm), etc. |
| `invalid SET_GCODE_OFFSET command` | You have a macro package that defines invalid G-code offset syntax | Remove or fix the macro before converting |
| `Malformed G-code parameter (use spaces, not =)` | You have motion G-code with equals signs in parameters somewhere | Change equals signs to spaces in motion G-code |

---

### What YUDX provides vs. what you must measure

| Provided by YUDX | You must measure |
|-----------------|-----------------|
| All eight hotend files (`tool_0.cfg`–`tool_7.cfg`) | Dock row position (`SET_DOCK_ROW`) |
| All macros (`START_PRINT`, `CHANGE_TOOL`, etc.) | Omron `[probe] z_offset` (paper method) |
| All safety guards (no-hotend probing, `START_PRINT` guard) | Per-tool nozzle offsets (`SAVE_TOOL_OFFSET`) |
| Heater scheduler and power budget | Bed mesh save profile |

---

### ⚠️ Honest caveats

**The AI can misread your config.** It might miss a `[mcu]` block, misread a pin name, or suggest a flag that doesn't exist in your Klipper version. **Verify every suggestion the AI makes.**

**The AI doesn't know your physical wiring.** It can't tell if your Z motors are actually on the mainboard or still on the toolhead board. Wrong pins, wrong USB IDs, wrong fuse ratings — those are on you.

**The AI might suggest `PROBE_CALIBRATE`.** Do not use it with a hotend loaded. The Omron sits above the nozzle tip; `PROBE_CALIBRATE` cannot work with this geometry. Use the T0 paper method instead.

**`START_PRINT` will refuse to run if a tool is mounted.** This is intentional safety behavior, not a bug.

**No tool in this repo proves real probe, heat, or motion behavior.** Your machine, your wiring, your fuse ratings — none of that is proven by docs, scripts, or AI. The first real test is your printer.

---

## Next — return to the main build flow

When you're done with AI help, continue with [Step 2 — Wire the boards](getting-started-step-02-wire-the-boards.md) in [Start here](getting-started.md).

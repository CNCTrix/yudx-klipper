# Printer Config Converter

Reads a copy of an existing Klipper configuration and writes a **separate
YUDX-ready converted copy**. It never touches the real printer and never deletes
anything from your files, so every change can be undone by removing a `# `.

Nothing needs to be installed:
[download this repository as a ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip)
(or on [GitHub](https://github.com/CNCTrix/yudx-klipper) choose **Code →
Download ZIP**), extract it, or clone it with
`git clone https://github.com/CNCTrix/yudx-klipper.git`. Open a terminal in
that folder — the repository folder, containing `configure.py` — and run the
commands from there.

**Before you start:** back up your original printer configurations to a folder
**outside this repository**, for example `~/Desktop/yudx-printer-backup` or any
folder you choose. Keep the backup until the first successful print. The
converter changes only the converted copy; the original backup is your way back
to the old configuration.

Full guide: [docs/bring-your-own-config.md](../docs/bring-your-own-config.md).
The same steps are in [Start here](../docs/getting-started.md).

| File | Purpose |
|------|---------|
| `inspect_config.py` | reads any printer.cfg and reports the machine, what the changer replaces, and what stops it; changes nothing |
| `check_conflicts.py` | reports sections and macros that clash with YUDX; changes nothing |
| `convert_config.py` | writes a converted copy: comments the clashing blocks, adds the include, writes a report |
| `my_printer/` | your private workspace (Git-ignored) — **put your printer.cfg and included files here** |
| `converted/` | generated output (Git-ignored) |

The practice configs live in
[`../Virtual Testing/examples/`](../Virtual%20Testing/examples/SOURCES.md) —
they are test fixtures, not your files. Two starting examples are in
[`examples/`](examples/): `example_prebuilt_printer.cfg` (SV08-style prebuilt
with a stock toolhead) and `example_new_build.cfg` (custom CoreXY with mainboard
pins). Copy one into `my_printer/` as `printer.cfg` to try the commands first.

## 0 — Back up the original configs first

Choose one folder on your computer outside the repository. For example:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data/config/
```

Save every included `.cfg` file and `variables.cfg`. From Mainsail/Fluidd, use
**Machine → Configuration files → Download** and save the files in that chosen
folder. Do not store the backup inside `my_printer/` or the repository.

## 1 — Put your files in `my_printer/`

Download `printer.cfg` (Mainsail: **Machine → Configuration files**; Fluidd: the
configuration icon) plus every file it includes — macro packs are included from
`printer.cfg`, and the report needs them to name the clashes. Keep subfolders.

From a terminal on the printer host:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* \
    "Printer Config Converter/my_printer/"
```

A missing included file stops the analysis. If `printer.cfg` includes
`mainsail.cfg` or files in a macro folder, copy them into the folder too. The
intake needs to read them so an unseen `PRINT_START` cannot survive conversion.
G-code files, slicer profiles and webcam settings are not needed.

## 2 — Read the config

Run from the repository folder (the extracted ZIP or cloned folder containing
`configure.py`):

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

Writes `inspection/MACHINE_INVENTORY.txt` and `inspection/machine.json`: motion,
AB or four-motor XY, Z motors, gantry style, the stock toolhead board, the
sections the changer replaces, and any reason to stop. `configure.py` reads that
JSON with `--from-config`, so the machine description is the printer's own
config rather than a guess from a catalogue.

Full page: [docs/bring-your-own-config.md](../docs/bring-your-own-config.md).

## 3 — See what clashes

```bash
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

It reports sections and macros both configs define. For example:

```text
Sections defined by both your config and this package:
  [extruder]  yours: printer.cfg  package: tool_0.cfg
  [fan]       yours: printer.cfg  package: 00_config.cfg
  [probe]     yours: printer.cfg  package: 00_config.cfg

Macros defined by both:
  gcode_macro START_PRINT  yours: Macro.cfg  package: 03_print.cfg

Include lines found in your config:
  none
  -> convert_config.py comments the clashes in a copy and adds [include toolchanger/*.cfg]
```

This is advisory only. `convert_config.py` comments the clashing blocks in the
separate copy and writes `CONVERSION_REPORT.txt`.

## 4 — Make the converted copy

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" \
    --out ~/yudx-converted
```

Add `--dry-run` to see the changes without writing. `--out` must be outside the
source folder (the default output is `Printer Config Converter/converted/`).
The original files are not modified.

The converted copy gets these changes:

- sections and macros the package also defines are **commented out**, not
  deleted;
- the printer's stock toolhead MCU — whatever it is called, `extra_mcu`, `EBBCan`,
  `SB2209` — and every section whose live pins name it are commented out,
  whichever file those sections are in; the mainboard's own `[mcu]` is left
  alone, and commented-out pins are ignored;
- the stock extruder, its TMC block, stock probe, part fan, stock hotend fan
  (`[heater_fan]` or `[heater_fan hotend_fan]`) and clashing print macros are
  commented out. The YUDX design replaces the stock toolhead with its own
  sections in `toolchanger/`;
- any `[include …toolchanger…]` or `[include …generated…]` line is commented
  out, and `[include toolchanger/*.cfg]` is added to the file that holds
  `[printer]` unless that exact line is already there and live; `--folder NAME`
  changes the name in that line and in that check, for a copy installed as
  `yudx/`;
- `CONVERSION_REPORT.txt` lists every change.

Your own fork's **plugin sections stay as they are**: `[gcode_shell_command]`,
`[probe_pressure]`, `[z_offset_calibration]` and the like. They belong to your
printer, and it keeps the firmware that runs them, so the conversion leaves them
alone. A virtual test run has to drop them, because mainline Klipper has none of
them; that is a limit of the test, not a change to your files.

## 5 — Read the report and decide what to uncomment

Open the converted copy's `CONVERSION_REPORT.txt` and check every line. Disabled
blocks keep `# ` at the start of every line.

- To use a needed block again, remove `# ` from **every line** of that block:
  the header, its options and every line of a macro body. Do not comment only
  part of a block.
- **Do not restore the stock toolhead MCU, stock `[extruder]`, stock probe,
  stock fans or stock print macros.** YUDX supplies the new toolhead design and
  its own extruder, probe, fans and print macros. Restoring the old toolhead
  gives you two toolhead designs at once.
- Keep exactly one `[save_variables]`. The package supplies one at
  `~/printer_data/config/variables.cfg`; the report lists your old block as
  disabled. If your printer uses another path, edit the package block or move
  your saved variables file to that path.
- Macros that still name a removed board are listed as warnings. Fix or remove
  them before testing; they fail when they run.
- Plugin sections stay unchanged unless a pin names the removed board.

Then confirm the converted copy has no clashes:

```bash
python "Printer Config Converter/check_conflicts.py" "~/yudx-converted"
```

The sections and macros headings should read "none". The third heading lists
include lines: `[include toolchanger/*.cfg]` is expected there.

## 6 — Build all eight hotends and install

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" \
    --out ~/yudx-build --build b \
    --hydra /dev/serial/by-id/<hydra> --toolhead <tool-lite-uuid>
```

`configure.py` writes all eight hotend files `tool_0.cfg` through `tool_7.cfg` by
default, with their `[extruderN]`, dock fans, `_VARS_Tn` and `Tn` variables and
`BUILD_SHEET.txt`. Use `--tools N` for fewer tools. It carries compatible values
from your config and lists dropped old-extruder values. The YUDX macro variables
live in the built `toolchanger/` folder; old variables from disabled stock
macros do not carry. See
[the variable rules](../docs/bring-your-own-config.md#what-is-kept-filled-and-left-open).

Copy the converted config and the built `toolchanger/` folder to the printer's
`~/printer_data/config/`, keep the original backup folder you chose, and follow
[Start here](../docs/getting-started.md) steps 8-10. Manual values and hardware
work are in [`../conversion/README.md`](../conversion/README.md).

`my_printer/` and `converted/` are Git-ignored, so device IDs, UUIDs and Wi-Fi
names are never committed. If a command fails, see
[Troubleshooting](../docs/troubleshooting.md).

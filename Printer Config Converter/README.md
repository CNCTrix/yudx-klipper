# Printer Config Converter

Turns a copy of an existing Klipper configuration into a **YUDX-ready draft**.
It never touches the real printer and never deletes anything from your files,
so every change can be undone by removing a `# `.

**Before you start:** Back up your printer's configuration. The converter
modifies your config by commenting out sections that conflict with YUDX. If
something goes wrong, you will need your original files to print with your
original configuration again. See **[Adding Your Printer Config — Start Here](../docs/bring-your-own-config.md)** for complete backup and conversion instructions.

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
[`examples/`](examples/): `example_prebuilt_printer.cfg` (SV08-style prebuilt with
a stock toolhead) and `example_new_build.cfg` (custom CoreXY with mainboard pins).
Copy one into `my_printer/` as `printer.cfg` to try the commands first.

## 0 — Read the config first

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

Writes `inspection/MACHINE_INVENTORY.txt` and `inspection/machine.json`: motion,
AB or four-motor XY, Z motors, gantry style, the stock toolhead board, the
sections the changer replaces, and any reason to stop. `configure.py` reads that
JSON with `--from-config`, so the machine description is the printer's own
config rather than a guess from a catalogue.

Full page: [docs/bring-your-own-config.md](../docs/bring-your-own-config.md).

## 1 — Put your files in `my_printer/`

Download `printer.cfg` (Mainsail: **Machine → Configuration files**; Fluidd: the
configuration icon) plus every file it includes — macro packs are included from
`printer.cfg`, and the report needs them to name the clashes. Keep subfolders.

From a terminal on the printer host:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

G-code files, slicer profiles and webcam settings are not needed.

## 2 — See what clashes

```bash
cd ~/yudx-klipper
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

```text
Sections defined by both your config and this package:
  [extruder]  yours: printer.cfg  package: tool_0.cfg
  [fan]       yours: printer.cfg  package: 00_config.cfg
  [probe]     yours: printer.cfg  package: 00_config.cfg

Macros defined by both:
  gcode_macro START_PRINT  yours: Macro.cfg  package: 03_print.cfg

Include lines found in your config:
  none
  -> add [include toolchanger/*.cfg] after removing clashes
```

This is advisory only. Review each item before editing.

## 3 — Make the converted copy

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
```

This writes `Printer Config Converter/converted/` and, for each file:

- sections and macros the package also defines are **commented out**, not
  deleted;
- the printer's stock toolhead MCU - whatever it is called, `extra_mcu`, `EBBCan`,
  `SB2209` - and every section whose pins name it are commented out, whichever
  file those sections are in; the mainboard's own `[mcu]` is left alone, and
  commented-out pins are ignored;
- any `[include …toolchanger…]` or `[include …generated…]` line is commented
  out, and `[include toolchanger/*.cfg]` is added to `printer.cfg` unless that
  exact line is already there and live; `--folder NAME` changes the name in that
  line and in that check, for a copy installed as `yudx/`;
- `CONVERSION_REPORT.txt` lists every change.

What it cannot do: choose pins, MCU IDs, dock coordinates, nozzle offsets, wiper
points, park coordinates, the carriage wiring (direct, or the Fly Tool-Lite),
or the firmware. Those are the manual steps in [`../conversion/README.md`](../conversion/README.md).

Your own fork's plugin sections stay as they are: `[gcode_shell_command]`,
`[probe_pressure]`, `[z_offset_calibration]` and the like. They belong to your
printer, and it keeps the firmware that runs them, so the conversion leaves them
alone. A virtual test run has to drop them, because mainline Klipper has none of
them; that is a limit of the test, not a change to your files.

## 4 — Read the report

Open `converted/CONVERSION_REPORT.txt` and check every line. If a block was
disabled but you need it, remove the `# ` prefix from each of its lines.

## 5 — Confirm nothing still clashes

```bash
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/converted"
```

The first two headings should now read "none". The third lists include lines:
`[include toolchanger/*.cfg]` is expected there. If a section or macro still
clashes, comment the remaining block by hand.

## 6 — Continue

The two builds, and the one command each, are on
[Pick your build](../docs/start.md). Otherwise:

1. Manual values and hardware work: [`../conversion/README.md`](../conversion/README.md).
2. Rebuild the test copies with
   `python "Virtual Testing/prepare.py"` ([Test 1](../Virtual%20Testing/README.md)).
3. Run [Test 3](../Virtual%20Testing/REAL_PRINTER.md) with `converted/` as the
   starting folder.

`my_printer/` and `converted/` are Git-ignored, so device IDs, UUIDs and Wi-Fi
names are never committed. If a command fails, see
[Getting help](../Virtual%20Testing/GETTING_HELP.md).

## ⚠️ Important: Back Up Before You Start

Before you copy any configuration from your printer into `my_printer/`, make a
complete backup of your current `printer_data/config/` folder. The converter
modifies your config by commenting out sections that conflict with YUDX. If
something goes wrong, you will need your original files to print with your
original configuration again.

See **[docs/bring-your-own-config.md](../docs/bring-your-own-config.md)** for complete instructions on:

- Backing up your existing printer configuration before any changes
- What files to copy into `my_printer/` and what to leave out
- What the converter will change in your config
- How to recover if something goes wrong

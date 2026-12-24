# Step 4 — Prepare and upload the config

## Where these commands run

Run these **on your PC**, in a terminal opened in the repository folder (the
folder containing `configure.py`). These are Python 3 helper scripts and Linux
shell commands for copying files — they are **not Klipper console commands** and
they do **not** run on the printer.

Run **one box at a time.** Wait for the command to finish and the terminal
prompt to return before running the next box. A box whose line ends with `\`
is one command continued on the next line: copy all lines of that box together.
**One box is one command.**

Pick **one** path below. Do not run both.

- **Path 1 — New build:** you are building a printer from scratch. Supply your
  own working `printer.cfg`, or generate one with YUDX Klipper Config Gen. Then
  run the same conversion steps as Path 2.
- **Path 2 — Have a printer already?:** you are converting an existing Klipper
  printer. Follow the conversion guide, which runs the Python helper scripts on
  your PC.

# Path 1 — New build

You are building a printer from scratch. Before the toolchanger can work, you
need a working machine `printer.cfg` for your printer. It holds your mainboard,
XY and Z steppers, endstops, bed heater and probe. The YUDX package adds the
toolchanger, hotends and print macros to that file; it does not replace the
machine config.

Pick **one** of the two options below. Do not run both. Both end at Step 3.

## Option A — Supply your own config

Use this option if you already have a working machine `printer.cfg` for this
printer, or if you want to write it by hand. Take the mechanics from the
upstream build docs at
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer)
and the machine side (mainboard, steppers, endstops, bed heater, probe) from
your own printer or mainboard docs.

The config must:

- load in Klipper with no errors on its own
- match the boards and pins you wired in Step 2
- hold no `[extruder]`, hotend fan, part fan or toolchanger sections — the
  YUDX package supplies those

**1. Copy your config into `my_printer/`.**

On your PC, in the yudx-klipper repository folder
([Get the repository folder](getting-started.md#get-the-repository-folder)),
put `printer.cfg` and every file it includes (`[include ...]`) into
`Printer Config Converter/my_printer/`, keeping subfolders. This includes any
macro package you want to keep. The macro package files must be included from
`printer.cfg`; the analysis needs them to name the clashes. If the config is on
the printer host, run this `scp` command from the PC terminal in the repository
folder (replace `<user>` and `<printer-host>` and remove the `< >`):

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

If the file is not in `~/printer_data/config/` on the printer host yet, copy it
there too.

**2. Go to Step 3 below.**

## Option B — Generate a machine printer.cfg with YUDX Klipper Config Gen

Use this option to let a companion tool write the machine `printer.cfg` from
your hardware choices.
[CNCTrix/yudx-klipper-config-gen](https://github.com/CNCTrix/yudx-klipper-config-gen)
runs on PC, macOS and Linux (Python 3.10+), or in your browser with no
installation.

**1. Choose how to run the generator.** Pick one way only.

Open the browser wizard, fill in the five steps and download the bundle:

[Open the setup generator](https://cnctrix.github.io/yudx-klipper-config-gen/)

Or clone the generator on your PC, one box at a time:

```bash
git clone https://github.com/CNCTrix/yudx-klipper-config-gen.git
```

```bash
cd yudx-klipper-config-gen
```

**2. Generate the bundle.** Run one command in the generator folder. Choose
your printer (`--printer yudx_corexy` or `--printer yudx_monolith`), gantry
style (`--gantry-style flying_gantry` or `fixed_gantry`), bed size (`--bed
250`, `300`, `350`, or any mm value), mainboard (`--board octopus_v1_1`,
`octopus_pro_v1_0`, `spider_v2_2`, `manta_m8p_v1_1`, etc.), carriage
(`--carriage none` for direct wiring or `--carriage tool-lite` for Fly
Tool-Lite CAN), and probe (`--probe inductive`, `--probe yudx_omron` for the
stock YUDX microswitch, or another from the list). This example makes a CoreXY
machine with a 300 mm bed on an Octopus V1.1:

```bash
python generate.py --printer yudx_corexy --bed 300 --board octopus_v1_1 --out out/my-machine
```

`python generate.py --list` shows every choice. The generated bundle includes:

- `printer.cfg` — machine config (MCU, steppers, heater bed, fans, probe,
  leveling, G32/PARK macros) — no extruder or toolchanger sections
- `essential_macros.cfg` — PRINT_START, PRINT_END, bed mesh, input shaper
- `FIRMWARE.md` — MCU, bootloader, clock, flash commands per board
- `WIRING_AND_BOM.md` — wiring, power budget, fuse sizing
- `VERIFY.md` — commissioning checklist
- `manifest.json` — every selection and placeholder to fill

**3. Copy the files into the repository folder and the printer host.**

Copy the generated `printer.cfg` and `essential_macros.cfg` into
`Printer Config Converter/my_printer/` in the yudx-klipper repository folder
on your PC (from the yudx-klipper repository folder, with the generator folder
next to it). `printer.cfg` includes `essential_macros.cfg`, so the analysis
needs both files:

```bash
cp ../yudx-klipper-config-gen/out/my-machine/printer.cfg ../yudx-klipper-config-gen/out/my-machine/essential_macros.cfg "Printer Config Converter/my_printer/"
```

Copy `printer.cfg` and `essential_macros.cfg` to `~/printer_data/config/` on
the printer host. When the yudx-klipper repository folder is on the printer
host, run these two boxes there:

```bash
cp ~/yudx-klipper-config-gen/out/my-machine/printer.cfg ~/printer_data/config/
```

```bash
cp ~/yudx-klipper-config-gen/out/my-machine/essential_macros.cfg ~/printer_data/config/
```

When the generator folder is on your PC, run this one `scp` command from the
generator folder instead (replace `<user>` and `<printer-host>` and remove the
`< >`):

```bash
scp out/my-machine/printer.cfg out/my-machine/essential_macros.cfg <user>@<printer-host>:~/printer_data/config/
```

**4. Go to Step 3 below.**

## Step 3 — Continue with the conversion steps

Now follow **Step 4 Path 2 below** from **Step B**:

- **Step B** copies your machine `printer.cfg` into
  `Printer Config Converter/my_printer/` on your PC. Skip it if you already
  put the file there in Option A or B.
- **Macro packages (optional)** — before Step C, add any macro package files to
  `Printer Config Converter/my_printer/` and keep their `[include ...]` lines in
  `printer.cfg`. See [Macro packages (optional)](#macro-packages-optional)
  right below.
- **Step C** reads the config with `inspect_config.py`.
- **Step D** converts a separate copy with `convert_config.py`.
- **Step E** checks the converted copy with `check_conflicts.py`.
- **Step F** builds the filled YUDX folder in Step 6 with `configure.py`.

Step A (back up the old config) is only for an existing printer. Your new
printer's `printer.cfg` is the input to `inspect_config.py`, just like an
existing printer's config.

## Macro packages (optional)

Add them before Step C. Use this if you want to keep macros from a macro package (for example Demon
Klipper Essentials, jschuh/klipper-macros or the Ellis Print Tuning Guide). Add
the package before Step C: `convert_config.py` must read the files so it can
disable the macro names that clash with YUDX. Two macros with the same name
stop Klipper.

**1. Copy the macro files into `my_printer/`.** After `printer.cfg` is in
`Printer Config Converter/my_printer/` (Path 1 Option A or B, or Path 2
Step B), put every `.cfg` file of the package, and its subfolders, there
beside `printer.cfg`.

**2. Include them from `printer.cfg`.** Each package file that should load
needs a live `[include ...]` line in `printer.cfg` (for example
`[include demon_print_start_end.cfg]`). Add a missing include line to
`printer.cfg` or to the copy in `my_printer/` now. Keep the file name and
subfolder path exact. Without the include line, `inspect_config.py` does not
read that file, and its clashing macros stay live.

**3. Run Steps C to E as usual.** `inspect_config.py` reads the included
files. `convert_config.py` then comments out (does not delete) every macro
whose name YUDX also defines: `START_PRINT`, `END_PRINT`, `PRINT_START`,
`PRINT_END`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`,
`UNLOAD_FILAMENT`, and `PAUSE`/`RESUME` (when `07_recovery.cfg` is used).
Macros that do not clash stay live and unchanged. The generated
`essential_macros.cfg` is treated the same way: its `PRINT_START` and
`PRINT_END` are disabled, and the rest stays.

**4. Read `CONVERSION_REPORT.txt`.** Each disabled macro is listed as
`# YUDX converter: disabled [gcode_macro NAME]`. Do not restore the clashing
macros: use the YUDX macro of the same name instead. A warning names any macro
that still points at a removed board; move its pin to the mainboard or
Tool-Lite, or remove the macro.

**5. Keep only macros that do not clash.** Non-clashing macros need no edit. To
keep a safe disabled block (for example a macro disabled only because it used
the removed stock board), remove `# ` from every line of that block: header,
options and macro body.

More per-package notes are in the conversion guide's
[macro compatibility notes](bring-your-own-config.md#macro-packages-from-other-printers).

## Have a printer already?

Do **not** upload the raw `toolchanger/` folder over a working config, and do not
edit the only copy of your existing files. Instead, follow the conversion guide,
which reads your existing config, writes a **separate** converted copy, and never
touches your running printer. Plugin sections stay unchanged.

**These scripts run on your PC**, in a terminal opened in the repository folder.
They are Python 3 scripts, not Klipper console commands, and nothing is
installed.

Follow [Add Your Printer Config](bring-your-own-config.md) for the complete
procedure. Here is the summary of each step, with the command boxes:

**Step A — Back up the original config.**

Choose one folder **outside this repository**, for example
`~/Desktop/yudx-printer-backup`
(`%USERPROFILE%\Desktop\yudx-printer-backup` on Windows). Save the complete
`~/printer_data/config/` folder, including every included `.cfg` file and
`variables.cfg`.

From Mainsail/Fluidd: open **Machine → Configuration files** (Fluidd: the
configuration icon), select all files and **Download** into that folder. Or from
a terminal on the printer host:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
```

```bash
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz ~/printer_data/config/
```

The first box makes the backup folder; the second box archives the config. The
`\` continues the tar command on the next line — copy both lines together.

Keep this backup until you have printed successfully with the YUDX changer.

**Step B — Copy your config into `my_printer/`.**

Download `printer.cfg` and every file it includes (`[include ...]`), keeping
subfolders, into
`Printer Config Converter/my_printer/` inside the repository folder. Macro packs
are included from `printer.cfg`; the analysis needs them to name clashes. Also
copy `variables.cfg` if your config uses a custom saved-variables path. Do not
copy G-code files, slicer profiles or webcam settings.

From your PC's terminal inside the repository folder, run:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

Replace `<user>` and `<printer-host>` and remove the `< >`. A missing included
file stops the next step: copy `mainsail.cfg` and every macro `.cfg` file too.
If you use a macro package, add its files now as in
[Macro packages (optional)](#macro-packages-optional) above. If your config
already includes a YUDX toolchanger, stop here and do not convert twice.

**Step C — Read the config with `inspect_config.py`.**

In the same terminal on your PC, run this read-only Python script. It changes
nothing on your PC or the printer:

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

It writes:

- `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` — readable
  inventory of your machine
- `Printer Config Converter/inspection/machine.json` — machine data used by
  `configure.py` in Step 6

Check the verdict at the bottom of the inventory:

- `ready` — continue to Step D. Note anything under "What this config does not
  say"; you will supply it in Step 6 or on the machine.
- `stop` or out of scope (Cartesian, CoreXZ, delta, hybrid/IDEX) — fix what it
  names first. See the conversion guide's "When the intake stops, and why"
  section.

If your folder is a generator bundle with `manifest.json`, `configure.py` can
read that `manifest.json` directly instead of `machine.json`.

**Step D — Convert a separate copy with `convert_config.py`.**

> **Macro package?** If your config uses Demon Klipper Essentials,
> jschuh/klipper-macros, Ellis Print Tuning Guide or similar, make sure its
> files and include lines were added in
> [Macro packages (optional)](#macro-packages-optional). Read the conversion
> guide's [macro compatibility notes](bring-your-own-config.md#macro-packages-from-other-printers)
> for per-package details.

In the same terminal on your PC, run:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" --out "$HOME/yudx-converted"
```

This is one Python command on one line; run it from your PC's terminal inside
the repository folder. On Windows `cmd.exe`, replace `$HOME` with
`%USERPROFILE%`. Add `--dry-run` to see the changes without writing. `--out`
must be outside the source folder; without it the copy goes to
`Printer Config Converter/converted/`. Your `my_printer/` files and the live
printer are never modified.

Now read `"$HOME/yudx-converted/CONVERSION_REPORT.txt"` line by line:

- **Restore only blocks that are not part of the stock toolhead** (for example a
  custom macro or printer-specific section) by removing `# ` from every line of
  that block: header, options and macro body.
- **Do not restore** the stock toolhead MCU, stock `[extruder]`, stock probe,
  stock fans or stock print macros. YUDX supplies its own toolhead design,
  extruder, probe, fans and print macros.
- **Keep exactly one `[save_variables]`.** The package supplies one using
  `~/printer_data/config/variables.cfg`. If your config used a different path,
  copy that file or change the package block before installing.
- **Fix macros still naming a removed board.** The report lists them as warnings;
  they will fail when run. Move the pin to the mainboard/Tool-Lite or remove the
  macro.

**Step E — Check the converted copy with `check_conflicts.py`.**

In the same terminal on your PC, run:

```bash
python "Printer Config Converter/check_conflicts.py" "$HOME/yudx-converted"
```

This advisory Python script changes nothing. The sections and macros headings
should read `none`; the expected include line is `[include toolchanger/*.cfg]`.

**Step F — Build the filled YUDX folder in Step 6.**

In Step 6, run `configure.py` from your PC's terminal in the repository folder
to build the finished folder from `machine.json`. That command is described in
full in Step 6, not here.

---

If you install under another folder name, pass the same `--folder NAME` to
`inspect_config.py`, `convert_config.py`, `check_conflicts.py` and
`configure.py`. On Windows `cmd.exe`, replace `$HOME` with `%USERPROFILE%`.

That conversion guide has every command and more detail on macro packages. It
covers Steps 4-6 for an existing printer, then rejoins this checklist at Step 7.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

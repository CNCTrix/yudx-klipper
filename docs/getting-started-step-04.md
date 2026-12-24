# Step 4 — Prepare and upload the config

## Where these commands run

Step 4 uses four channels. Each operation below names the one it uses.

| Channel | Where it is | What you do there |
|---|---|---|
| **PC terminal** | A terminal on your PC opened in the repository folder (the folder containing `configure.py`; see [Get the repository folder](getting-started.md#get-the-repository-folder)) | Run the Python 3 helpers (`inspect_config.py`, `convert_config.py`, `check_conflicts.py`, later `configure.py`) **on your PC**, and run `scp` from here. Nothing is installed. |
| **Printer host** | A Linux shell on the computer that runs Klipper (Raspberry Pi, CB1/CB2, CM4/CM5 or Linux PC), usually over SSH | Linux shell commands (`mkdir`, `tar`, `cp`, `ls`). From a PC terminal, connect first with `ssh <user>@<printer-host>`. |
| **Mainsail/Fluidd Configuration files** | **Machine → Configuration files** in Mainsail (the configuration icon in Fluidd) | Download, edit or upload `printer.cfg` and `.cfg` files. These are text files, not commands to run. |
| **Klipper console** | The **Console** in Mainsail/Fluidd | G-code and macros, sent one at a time. Step 4 has no Klipper console commands: the boxes below are PC Python or Linux shell commands. |

**One box is one command.** Wait for the command to finish and the terminal prompt
to return before running the next box. A box whose line ends with `\` is one
command continued on the next line: copy all lines of that box together. Run
every box **on your PC** in a **repository folder** terminal unless the box is
labelled *Printer host*; they are **not Klipper console commands**. In the
boxes below, replace `<user>` and `<printer-host>` and remove the `< >`. On
Windows `cmd.exe`, replace `$HOME` with `%USERPROFILE%`.

## Choose your starting point

Both paths put one machine `printer.cfg` into
`Printer Config Converter/my_printer/` on your PC, then continue with the same
conversion steps below.

- **Path 1 — New build:** write or generate the machine `printer.cfg`, put it in
  `my_printer/`, and upload it to the printer host.
- **Path 2 — Have a printer already?:** back up the working printer config, copy
  it into `my_printer/`, and convert a separate copy.

# Path 1 — New build

You are building a printer from scratch. Before the toolchanger can work, you
need a working machine `printer.cfg` for your printer. It holds your mainboard,
XY and Z steppers, endstops, bed heater and probe. The YUDX package adds the
toolchanger, hotends and print macros to that file; it does not replace the
machine config.

Pick **one** of the two options below. Do not run both. Both end with a machine
`printer.cfg` in `Printer Config Converter/my_printer/`; then continue below at
the shared conversion steps.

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

**1. Put `printer.cfg` and every included file into `Printer Config Converter/my_printer/` — PC file manager, or PC terminal in the repository folder.**

On your PC, in the yudx-klipper repository folder, put `printer.cfg` and every
file it includes (`[include ...]`), keeping subfolders, into
`Printer Config Converter/my_printer/`. Include any macro package you want to
keep; the analysis needs those files to name the clashes. If the config is on
the printer host, copy it down with this `scp` command from the PC terminal in
the repository folder:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

If the config file is on your PC already, put it in `my_printer/` with your file
manager.

**2. Upload the machine config to the printer host — PC terminal in the repository folder, or Mainsail/Fluidd Configuration files.**

From the PC terminal in the repository folder, copy the machine config and all
its included files to the printer's config folder:

```bash
scp -r "Printer Config Converter/my_printer/"* <user>@<printer-host>:~/printer_data/config/
```

You can instead upload the same files with Mainsail/Fluidd's **Configuration
files** page. `printer.cfg` and every file it includes, including
`essential_macros.cfg` when generated, must arrive together.

**3. Continue below at the shared conversion steps.**

## Option B — Generate a machine printer.cfg with YUDX Klipper Config Gen

Use this option to let a companion tool write the machine `printer.cfg` from
your hardware choices.
[CNCTrix/yudx-klipper-config-gen](https://github.com/CNCTrix/yudx-klipper-config-gen)
runs on PC, macOS and Linux (Python 3.10+), or in your browser with no
installation.

**1. Choose how to run the generator — browser, or PC terminal.**

Open the browser wizard, fill in the five steps and download the bundle:

[Open the setup generator](https://cnctrix.github.io/yudx-klipper-config-gen/)

Or clone the generator on your PC with these two boxes, one box at a time in a
PC terminal:

```bash
git clone https://github.com/CNCTrix/yudx-klipper-config-gen.git
```

```bash
cd yudx-klipper-config-gen
```

**2. Generate the bundle — PC terminal inside the `yudx-klipper-config-gen` folder.**

Run one command in the generator folder. Choose your printer
(`--printer yudx_corexy` or `--printer yudx_monolith`), gantry style
(`--gantry-style flying_gantry` or `fixed_gantry`), bed size (`--bed 250`,
`300`, `350`, or any mm value), mainboard (`--board octopus_v1_1`,
`octopus_pro_v1_0`, `spider_v2_2`, `manta_m8p_v1_1`, etc.), carriage
(`--carriage none` for direct wiring or `--carriage tool-lite` for Fly
Tool-Lite CAN), and probe (`--probe inductive`, `--probe yudx_omron` for the
stock YUDX microswitch, or another from the list). This example makes a CoreXY
machine with a 300 mm bed on an Octopus V1.1:

```bash
python generate.py --printer yudx_corexy --bed 300 --board octopus_v1_1 --out out/my-machine
```

`python generate.py --list` shows every choice. Fill in any `REPLACE_WITH_YOUR_...`
value the generator reports in `printer.cfg` (for example `[mcu] serial` from
Step 3 and `[heater_bed] sensor_type` for your bed thermistor). The generated
bundle includes:

- `printer.cfg` — machine config (MCU, steppers, heater bed, fans, probe,
  leveling, G32/PARK macros) — no extruder or toolchanger sections
- `essential_macros.cfg` — PRINT_START, PRINT_END, bed mesh, input shaper
- `FIRMWARE.md` — MCU, bootloader, clock, flash commands per board
- `WIRING_AND_BOM.md` — wiring, power budget, fuse sizing
- `VERIFY.md` — commissioning checklist
- `manifest.json` — every selection and placeholder to fill

**3. Copy the generated files into `Printer Config Converter/my_printer/` — PC terminal in the repository folder, or your file manager.**

In the PC terminal, go back to the yudx-klipper repository folder (with the
generator folder next to it) and copy the two files the conversion reads. If
you used the browser wizard, download `printer.cfg` and `essential_macros.cfg`
and put both in `Printer Config Converter/my_printer/` with your file manager
instead. `printer.cfg` includes `essential_macros.cfg`, so the analysis needs
both files:

```bash
cp ../yudx-klipper-config-gen/out/my-machine/printer.cfg ../yudx-klipper-config-gen/out/my-machine/essential_macros.cfg "Printer Config Converter/my_printer/"
```

**4. Upload the generated machine files to the printer host — PC terminal in the repository folder, or Mainsail/Fluidd Configuration files.**

From the PC terminal in the repository folder, run:

```bash
scp "Printer Config Converter/my_printer/printer.cfg" "Printer Config Converter/my_printer/essential_macros.cfg" <user>@<printer-host>:~/printer_data/config/
```

When the generator folder is on the printer host instead, copy the same two
files from a *Printer host* terminal: run `cp ~/yudx-klipper-config-gen/out/my-machine/printer.cfg ~/printer_data/config/`
and then the same `cp` with `essential_macros.cfg`. Or upload both files with
Mainsail/Fluidd's **Configuration files** page.

**5. Continue below at the shared conversion steps.**

# Path 2 — Have a printer already?

Do **not** upload the raw `toolchanger/` folder over a working config, and do not
edit the only copy of your existing files. The conversion guide reads your
existing config, writes a **separate** converted copy, and never touches your
running printer. Plugin sections stay unchanged. Follow
[Add Your Printer Config](bring-your-own-config.md) for the full procedure; the
steps here keep the exact order and command boxes.

**These scripts run on your PC**, in a terminal opened in the repository folder.
They are Python 3 scripts, not Klipper console commands, and nothing is
installed.

**1. Back up the original config — Printer host terminal (Linux shell over SSH), or Mainsail/Fluidd Configuration files.**

Choose one folder **outside this repository**, for example
`~/Desktop/yudx-printer-backup` (`%USERPROFILE%\Desktop\yudx-printer-backup` on
Windows). Save the complete `~/printer_data/config/` folder, including every
included `.cfg` file and `variables.cfg`.

From Mainsail/Fluidd: open **Machine → Configuration files** (Fluidd: the
configuration icon), select all files and **Download** into that folder.

Or in a *Printer host* terminal, make the backup folder with the first box and
archive the config with the second box. The `\` continues the `tar` command on
the next line; copy both lines together:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
```

```bash
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz ~/printer_data/config/
```

Keep this backup until you have printed successfully with the YUDX changer.

**2. Copy your config into `Printer Config Converter/my_printer/` — PC terminal in the repository folder.**

Download `printer.cfg` and every file it includes (`[include ...]`), keeping
subfolders, into `Printer Config Converter/my_printer/` inside the repository
folder. Macro packs are included from `printer.cfg`; the analysis needs them to
name clashes. Also copy `variables.cfg` if your config uses a custom
saved-variables path. Do not copy G-code files, slicer profiles or webcam
settings.

From your PC's terminal inside the repository folder, run:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

Replace `<user>` and `<printer-host>` and remove the `< >`. A missing included
file stops the next step: copy `mainsail.cfg` and every macro `.cfg` file too.
If you use a macro package, add its files in the next shared step. If your
config already includes a YUDX toolchanger, stop here and do not convert twice.

**3. Continue below at the shared conversion steps.**

Do not upload the converted copy yet: Step 5 checks the include line and Step 6
installs the converted files together with the built folder.

# Conversion steps for both paths

Both paths continue here, in this order. Every command box runs in the PC
terminal inside the repository folder unless the operation says otherwise.

## Macro packages (optional)

Use this before conversion if you want to keep macros from a macro package (for
example Demon Klipper Essentials, jschuh/klipper-macros, or the
Ellis Print Tuning Guide). Two macros with the same name stop Klipper, and `convert_config.py`
must read your package files so it can disable the macro names that clash with
YUDX.

**1. Copy the macro files into `Printer Config Converter/my_printer/` — PC file manager, or PC terminal in the repository folder.**

After `printer.cfg` is in `Printer Config Converter/my_printer/` (Path 1
Option A or B, or Path 2), put every `.cfg` file of the package, and its
subfolders, there beside `printer.cfg`.

**2. Include them from `printer.cfg` — text editor on your PC, not a shell command.**

Each package file that should load needs a live `[include ...]` line in
`printer.cfg` (for example `[include demon_print_start_end.cfg]`). Add a
missing include line to `printer.cfg` or to the copy in `my_printer/` now.
Keep the file name and subfolder path exact. Without the include line,
`inspect_config.py` does not read that file, and its clashing macros stay live.

**3. Continue through the conversion steps below — PC terminal in the repository folder.**

`inspect_config.py` reads the included files. `convert_config.py` then comments
out (does not delete) every macro whose name YUDX also defines: `START_PRINT`,
`END_PRINT`, `PRINT_START`, `PRINT_END`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`,
`LOAD_FILAMENT`, `UNLOAD_FILAMENT`, and `PAUSE`/`RESUME` (when
`07_recovery.cfg` is used). Macros that do not clash stay live and unchanged.
The generated `essential_macros.cfg` is treated the same way: its `PRINT_START`
and `PRINT_END` are disabled, and the rest stays. More per-package notes are in
the conversion guide's
[macro compatibility notes](bring-your-own-config.md#macro-packages-from-other-printers).

## Read the config with `inspect_config.py`

**Where:** PC terminal, repository folder. Read-only Python 3 script; it changes
nothing on your PC or the printer.

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

It writes:

- `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` — readable
  inventory of your machine
- `Printer Config Converter/inspection/machine.json` — machine data used by
  `configure.py` in Step 6

Check the verdict at the bottom of the inventory:

- `ready` — continue to `convert_config.py` below. Note anything under
  "What this config does not say"; you will supply it in Step 6 or on the
  machine.
- `stop` or out of scope (Cartesian, CoreXZ, delta, hybrid/IDEX) — fix what it
  names first. See the conversion guide's
  [When the intake stops, and why](bring-your-own-config.md#when-the-intake-stops-and-why).

If your folder is a generator bundle with `manifest.json`, `configure.py` can
read that `manifest.json` directly instead of `machine.json`.

## Convert a separate copy with `convert_config.py`

**Where:** PC terminal, repository folder. Run this Python 3 command on one
line.

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" --out "$HOME/yudx-converted"
```

Add `--dry-run` to see the changes without writing. `--out` must be outside the
source folder; without it the copy goes to `Printer Config Converter/converted/`.
Your `my_printer/` files and the live printer are never modified.
`convert_config.py` adds `[include toolchanger/*.cfg]` to the converted copy's
file that holds `[printer]`; with `--folder NAME`, it adds
`[include NAME/*.cfg]` instead.

Open `"$HOME/yudx-converted/CONVERSION_REPORT.txt"` in a text editor on your PC
(on Windows, `%USERPROFILE%\yudx-converted\CONVERSION_REPORT.txt`) and read it
line by line. Disabled blocks start with `# YUDX converter: disabled [...]` and
`# ` on every line:

- **Restore only blocks that are not part of the stock toolhead** (for example
  a custom macro or printer-specific section). For a needed block, remove `# `
  from every line of that block: header, options and macro body.
- **Do not restore** the stock toolhead MCU, stock `[extruder]`, stock probe,
  stock fans or stock print macros. YUDX supplies its own toolhead design,
  extruder, probe, fans and print macros.
- **Do not restore clashing macro-package macros.** Any macro from the macro
  package step above that YUDX also defines is listed here; keep only
  non-clashing macros.
- **Keep exactly one `[save_variables]`.** The package supplies one using
  `~/printer_data/config/variables.cfg`. If your config used a different path,
  copy that file or change the package block before installing.
- **Fix macros still naming a removed board.** The report lists them as
  warnings; they will fail when run. Move the pin to the mainboard/Tool-Lite or
  remove the macro.

## Check the converted copy with `check_conflicts.py`

**Where:** PC terminal, repository folder. Advisory Python 3 script; it changes
nothing.

```bash
python "Printer Config Converter/check_conflicts.py" "$HOME/yudx-converted"
```

The sections and macros headings should read `none`; the expected include line
is `[include toolchanger/*.cfg]`.

## Build the filled YUDX folder in Step 6

**Where:** PC terminal, repository folder, when you reach Step 6. Do not run
`configure.py` as part of the conversion commands above.

In Step 6, run `configure.py --from-config` from your PC terminal in the
repository folder to build the finished folder from
`Printer Config Converter/inspection/machine.json` (or the generator bundle's
`manifest.json`). It writes all eight hotend files `tool_0.cfg` through
`tool_7.cfg` by default with their `_VARS_Tn` and `Tn` macro variables. Step 6
then installs the converted copy and the built folder into
`~/printer_data/config/` on the printer host; the exact upload commands are in
[Step 6](getting-started-step-06.md) and
[Add Your Printer Config](bring-your-own-config.md).

---

If you install under another folder name, pass the same `--folder NAME` to
`inspect_config.py`, `convert_config.py`, `check_conflicts.py` and
`configure.py`. On Windows `cmd.exe`, replace `$HOME` with `%USERPROFILE%`.

The conversion guide [Add Your Printer Config](bring-your-own-config.md) has
every command and more detail on macro packages. It covers Steps 4-6 for an
existing printer, then rejoins this checklist at Step 7.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

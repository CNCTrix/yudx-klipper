# Step 4 — Prepare and upload the config

## Where these commands run

Step 4 uses four channels. Each operation below names the one it uses.

| Channel | Where it is | What you do there |
|---|---|---|
| **PC terminal** | A terminal on your PC opened in the repository folder (the folder containing `configure.py`; see [Get the repository folder](getting-started.md#get-the-repository-folder)) | Run the Python 3 helpers (`inspect_config.py`, `convert_config.py`, `check_conflicts.py`, later `configure.py`) **on your PC**, and run `scp` from here. Nothing is installed. |
| **Printer host** | A Linux shell on the computer that runs Klipper (Raspberry Pi, CB1/CB2, CM4/CM5 or Linux PC), reached over SSH | Linux shell commands (`mkdir`, `tar`, `cp`, `ls`). Connect from a PC terminal with the SSH command below before running a *Printer host* operation. |
| **Mainsail/Fluidd Configuration files** | **Machine → Configuration files** in Mainsail (the configuration icon in Fluidd) | Download, edit or upload `printer.cfg` and `.cfg` files. These are text files, not commands to run. |
| **Klipper console** | The **Console** in Mainsail/Fluidd | G-code and macros, sent one at a time. Step 4 has no Klipper console commands: the boxes below are PC Python or Linux shell commands. |

**One box is one command.** Wait for the command to finish and the terminal prompt
to return before running the next box. A box whose line ends with `\` is one
command continued on the next line: copy all lines of that box together. Run
every box **on your PC** in a **repository folder** terminal unless the box is
labelled *Printer host*; they are **not Klipper console commands**. In the
boxes below, replace `<user>` and `<printer-host>` and remove the `< >`. On
Windows `cmd.exe`, replace `$HOME` with `%USERPROFILE%`.

To use any *Printer host* box below, open a PC terminal and connect to the
computer that runs Klipper first. Run this one command and answer its password
prompt if asked; replace `<user>` and `<printer-host>` and remove `< >`:

```bash
ssh <user>@<printer-host>
```

This logs your terminal into the printer host; your prompt changes to that
machine, and *Printer host* commands run there. Close the SSH session when a
later box says **PC terminal**, or open a second PC terminal for PC commands.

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
your PC already, put the files in `my_printer/` with your file manager.

If the config is on the printer host, copy the whole config folder down to
`my_printer/` over SSH. Run this one command from the PC terminal opened inside
the repository folder; replace `<user>` and `<printer-host>` and remove `< >`:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

This downloads every file in `~/printer_data/config/` on the printer host into
`Printer Config Converter/my_printer/` on your PC, keeping its subfolders. Wait
for the prompt to return before continuing.

**2. Upload the machine config to the printer host — PC terminal in the repository folder, or Mainsail/Fluidd Configuration files.**

Copy the machine config and all of its included files from `my_printer/` up to
the printer host's config folder. Run this one command from the PC terminal
inside the repository folder; replace `<user>` and `<printer-host>` and remove
`< >`:

```bash
scp -r "Printer Config Converter/my_printer/"* <user>@<printer-host>:~/printer_data/config/
```

This uploads `printer.cfg` and every included file in `my_printer/` over SSH to
`~/printer_data/config/` on the printer host. `printer.cfg` and every file it
includes, including `essential_macros.cfg` when generated, must arrive
together. Wait for the prompt to return. You can instead upload the same files
with Mainsail/Fluidd's **Configuration files** page.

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

Or clone the generator on your PC. In a PC terminal opened in the folder where
you want the generator folder to appear, run this one command to download it
into a new `yudx-klipper-config-gen` folder:

```bash
git clone https://github.com/CNCTrix/yudx-klipper-config-gen.git
```

Wait for the clone to finish. Then, in the same PC terminal, run this one
command to enter the new generator folder:

```bash
cd yudx-klipper-config-gen
```

This changes the terminal's working folder to `yudx-klipper-config-gen`;
the generator commands in the next operation run there.

**2. Generate the bundle — PC terminal inside the `yudx-klipper-config-gen` folder.**

Run one command in the generator folder. Choose your printer
(`--printer yudx_corexy` or `--printer yudx_monolith`), gantry style
(`--gantry-style flying_gantry` or `fixed_gantry`), bed size (`--bed 250`,
`300`, `350`, or any mm value), mainboard (`--board octopus_v1_1`,
`octopus_pro_v1_0`, `spider_v2_2`, `manta_m8p_v1_1`, etc.), carriage
(`--carriage none` for direct wiring or `--carriage tool-lite` for Fly
Tool-Lite CAN), and probe (`--probe inductive`, `--probe yudx_omron` for the
stock YUDX microswitch, or another from the list). This example makes a CoreXY
machine with a 300 mm bed on an Octopus V1.1. Run this one command from the
generator-folder terminal:

```bash
python generate.py --printer yudx_corexy --bed 300 --board octopus_v1_1 --out out/my-machine
```

This writes a new bundle into `out/my-machine/` inside the generator folder;
wait for it to finish. To print every printer, board, bed, carriage and probe
choice instead, run this separate command in the same generator-folder
terminal:

```bash
python generate.py --list
```

This only prints the available choices and writes no files. Fill in any
`REPLACE_WITH_YOUR_...` value the generator reports in `printer.cfg` (for
example `[mcu] serial` from Step 3 and `[heater_bed] sensor_type` for your bed
thermistor). The generated bundle includes:

- `printer.cfg` — machine config (MCU, steppers, heater bed, fans, probe,
  leveling, G32/PARK macros) — no extruder or toolchanger sections
- `essential_macros.cfg` — PRINT_START, PRINT_END, bed mesh, input shaper
- `FIRMWARE.md` — MCU, bootloader, clock, flash commands per board
- `WIRING_AND_BOM.md` — wiring, power budget, fuse sizing
- `VERIFY.md` — commissioning checklist
- `manifest.json` — every selection and placeholder to fill

**3. Copy the generated files into `Printer Config Converter/my_printer/` — PC terminal in the repository folder, or your file manager.**

Open a PC terminal inside the yudx-klipper repository folder, with the
`yudx-klipper-config-gen` generator folder next to it. Run this one command to
copy the two generated files that the conversion reads into `my_printer/`:

```bash
cp ../yudx-klipper-config-gen/out/my-machine/printer.cfg ../yudx-klipper-config-gen/out/my-machine/essential_macros.cfg "Printer Config Converter/my_printer/"
```

This copies `printer.cfg` and `essential_macros.cfg` from the generator bundle
into `Printer Config Converter/my_printer/`. `printer.cfg` includes
`essential_macros.cfg`, so the analysis needs both files. If you used the
browser wizard, download those two files and put both in
`Printer Config Converter/my_printer/` with your file manager instead.

**4. Upload the generated machine files to the printer host — PC terminal in the repository folder, or Mainsail/Fluidd Configuration files.**

From the PC terminal inside the repository folder, run this one command to send
the two generated files to the printer host; replace `<user>` and
`<printer-host>` and remove `< >`:

```bash
scp "Printer Config Converter/my_printer/printer.cfg" "Printer Config Converter/my_printer/essential_macros.cfg" <user>@<printer-host>:~/printer_data/config/
```

This uploads both files over SSH into `~/printer_data/config/` on the printer
host. Wait for the prompt to return.

If the generator folder is on the printer host instead, copy the files from a
*Printer host* terminal. First run this one command to copy `printer.cfg`:

```bash
cp ~/yudx-klipper-config-gen/out/my-machine/printer.cfg ~/printer_data/config/
```

Then run this second command on the same *Printer host* terminal to copy
`essential_macros.cfg`:

```bash
cp ~/yudx-klipper-config-gen/out/my-machine/essential_macros.cfg ~/printer_data/config/
```

Or upload both files with Mainsail/Fluidd's **Configuration files** page.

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

Or use a *Printer host* terminal. First run this one command on the printer
host to create the backup folder:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
```

This creates `~/Desktop/yudx-printer-backup` on the printer host (the `-p`
choice also succeeds if the folder already exists). Then run this one command
on the same *Printer host* terminal to archive the config into a timestamped
file:

```bash
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz ~/printer_data/config/
```

This writes the compressed backup from `~/printer_data/config/` to
`~/Desktop/yudx-printer-backup/`; wait for the prompt to return. Keep this
backup until you have printed successfully with the YUDX changer.

**2. Copy your config into `Printer Config Converter/my_printer/` — PC terminal in the repository folder.**

Download `printer.cfg` and every file it includes (`[include ...]`), keeping
subfolders, into `Printer Config Converter/my_printer/` inside the repository
folder. Macro packs are included from `printer.cfg`; the analysis needs them to
name clashes. Also copy `variables.cfg` if your config uses a custom
saved-variables path. Do not copy G-code files, slicer profiles or webcam
settings.

From a PC terminal inside the repository folder, run this one command to copy
the printer host's config files into `my_printer/` over SSH; replace `<user>`
and `<printer-host>` and remove `< >`:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

This downloads every file from `~/printer_data/config/` on the printer host
into `my_printer/`, keeping subfolders. Wait for the prompt to return. A
missing included file stops the next step: copy `mainsail.cfg` and every macro
`.cfg` file too. If you use a macro package, add its files in the next shared
step. If your config already includes a YUDX toolchanger, stop here and do not
convert twice.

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
`printer.cfg`. For example, if you placed a package file named
`demon_print_start_end.cfg` in `my_printer/`, open `printer.cfg` in your text
editor and add this one line:

```ini
[include demon_print_start_end.cfg]
```

The file name and any subfolder path must match the file in `my_printer/`
exactly (for a file inside `macros/`, use `[include macros/NAME.cfg]`). Add a
missing include line to `printer.cfg` or to the copy in `my_printer/` now.
Without the include line, `inspect_config.py` does not read that file, and its
clashing macros stay live.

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

**Where:** PC terminal, repository folder. This is a read-only Python 3 helper;
it changes nothing on your PC or the printer, and it is not a Klipper console
command. Run this one command from the PC terminal inside the repository folder
to read `my_printer/` and write its machine inventory:

```bash
python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
```

This reads `printer.cfg` and every included file in `my_printer/`, then writes
the inventory and machine data described below. Wait for the prompt to return.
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

**Where:** PC terminal, repository folder. This Python 3 helper writes a
separate converted copy; it never edits your `my_printer/` files or the live
printer. Run this one command on one line from the PC terminal inside the
repository folder:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" --out "$HOME/yudx-converted"
```

This reads `my_printer/` and writes the converted copy plus its report to
`$HOME/yudx-converted/` on your PC; wait for the prompt to return. On Windows
`cmd.exe`, replace `$HOME` with `%USERPROFILE%`. Add `--dry-run` to see the
changes without writing. `--out` must be outside the source folder; without it
the copy goes to `Printer Config Converter/converted/`. `convert_config.py`
adds `[include toolchanger/*.cfg]` to the converted copy's file that holds
`[printer]`; with `--folder NAME`, it adds `[include NAME/*.cfg]` instead.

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

**Where:** PC terminal, repository folder. This is an advisory Python 3 helper;
it changes nothing. Run this one command from the PC terminal inside the
repository folder to check the converted copy for remaining clashes:

```bash
python "Printer Config Converter/check_conflicts.py" "$HOME/yudx-converted"
```

This reads the converted copy written above and prints its conflict check;
wait for the prompt to return. The sections and macros headings should read
`none`; the expected include line is `[include toolchanger/*.cfg]`.

## Build the filled YUDX folder in Step 6

**Where:** PC terminal, repository folder, when you reach Step 6. Do not run the
`configure.py` build during the conversion commands above.

In Step 6 you run the Python helper `configure.py` from your PC terminal in the
repository folder to build the finished folder from
`Printer Config Converter/inspection/machine.json` (or the generator bundle's
`manifest.json`). The exact copyable build command, including your board IDs
and pin flags, is in [Step 6](getting-started-step-06.md); it writes all eight
hotend files `tool_0.cfg` through `tool_7.cfg` by default with their `_VARS_Tn`
and `Tn` macro variables. Step 6 then installs the converted copy and the built
folder into `~/printer_data/config/` on the printer host; the exact upload
commands are in [Step 6](getting-started-step-06.md) and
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

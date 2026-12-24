# Step 4 — Prepare and upload the config

## Where these commands run

Step 4 uses four channels. Each operation below names the one it uses.

| Channel | Where it is | What you do there |
|---|---|---|
| **PC terminal** | A terminal on your PC opened in the repository folder (the folder containing `configure.py`; see [Get the repository folder](getting-started.md#get-the-repository-folder)) | Run the Python 3 helper scripts on your PC and use secure file copies (SCP) from here. Nothing is installed. |
| **Printer host** | A Linux shell on the computer that runs Klipper (Raspberry Pi, CB1/CB2, CM4/CM5 or Linux PC), reached over SSH | Linux shell file commands. Connect from a PC terminal with the SSH login box below before running a *Printer host* operation. |
| **Mainsail/Fluidd Configuration files** | **Machine → Configuration files** in Mainsail (the configuration icon in Fluidd) | Download, edit or upload `printer.cfg` and `.cfg` files. These are text files, not commands to run. |
| **Klipper console** | The **Console** in Mainsail/Fluidd | G-code and macros, sent one at a time. Step 4 has no Klipper console commands: every command box below is a PC Python or Linux shell command. |

**One box is one command.** Wait for the command to finish and the terminal prompt
to return before running the next box. Where a box wraps a command onto a second
line, copy all the lines of that box together. Run every box **on your PC** in a
**repository folder** terminal unless the box is labelled *Printer host*; they
are **not Klipper console commands**. Replace the angle-bracket user and
printer-host placeholders in the boxes below and remove the angle brackets. On
Windows Command Prompt, use your user-profile folder path in place of the
home-folder shortcut.

Any operation marked *Printer host* runs on the computer that runs Klipper. To
reach it, open a PC terminal and run this one command; answer its password
prompt if asked. Replace the angle-bracket user and printer-host placeholders
and remove the angle brackets:

```bash
ssh <user>@<printer-host>
```

This logs your terminal into the printer host. Your prompt changes to that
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

## Path 1 — New build

You are building a printer from scratch. Before the toolchanger can work, you
need a working machine `printer.cfg` for your printer. It holds your mainboard,
XY and Z steppers, endstops, bed heater and probe. The YUDX package adds the
toolchanger, hotends and print macros to that file; it does not replace the
machine config.

Pick **one** of the two options below. Do not run both. Both end with a machine
`printer.cfg` in `Printer Config Converter/my_printer/`; then continue below at
the shared conversion steps.

### Option A — Supply your own config

Use this option if you already have a working machine `printer.cfg` for this
printer, or if you want to write it by hand. Take the mechanics from the
upstream build docs at
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer)
and the machine side (mainboard, steppers, endstops, bed heater, probe) from
your own printer or mainboard docs.

The config must:

- load in Klipper with no errors on its own
- match the boards and pins you wired in Step 2
- hold no extruder, hotend fan, part fan or toolchanger sections — the YUDX
  package supplies those

**1. Put the machine config into the converter folder.**

**Where:** PC file manager on your PC, or the PC terminal in the repository
folder.

On your PC, put `printer.cfg` and every file it includes through an include
line, keeping subfolders, into `Printer Config Converter/my_printer/`. Include
any macro package you want to keep; the analysis needs those files to name the
clashes. If the config is on your PC already, put the files in `my_printer/`
with your file manager.

If the config is on the printer host, copy the whole config folder down to
`my_printer/` over SSH. Open a PC terminal inside the repository folder and run
this one command to download every file in the printer host's config folder into
`Printer Config Converter/my_printer/` on your PC. Replace the angle-bracket
user and printer-host placeholders and remove the angle brackets:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

This downloads every file in `~/printer_data/config/` on the printer host into
`Printer Config Converter/my_printer/` on your PC, keeping its subfolders. Wait
for the prompt to return before continuing.

**2. Upload the machine config to the printer host.**

**Where:** PC terminal in the repository folder, or Mainsail/Fluidd
Configuration files.

Copy the machine config and all of its included files from `my_printer/` up to
the printer host's config folder. From the PC terminal inside the repository
folder, run this one command to upload them over SSH into
`~/printer_data/config/` on the printer host. Replace the angle-bracket user and
printer-host placeholders and remove the angle brackets:

```bash
scp -r "Printer Config Converter/my_printer/"* <user>@<printer-host>:~/printer_data/config/
```

This uploads `printer.cfg` and every included file in `my_printer/` over SSH to
`~/printer_data/config/` on the printer host. `printer.cfg` and every file it
includes, including `essential_macros.cfg` when generated, must arrive
together. Wait for the prompt to return. You can instead upload the same files
with Mainsail/Fluidd's **Configuration files** page.

**3. Continue below at the shared conversion steps.**

### Option B — Generate a machine printer.cfg with YUDX Klipper Config Gen

Use this option to let a companion tool write the machine `printer.cfg` from
your hardware choices.
[CNCTrix/yudx-klipper-config-gen](https://github.com/CNCTrix/yudx-klipper-config-gen)
runs on Windows, macOS and Linux (Python 3.10+), or in your browser with no
installation.

**1. Get the generator.**

**Where:** Web browser, or PC terminal in the folder where you want the
generator folder to appear.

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

This changes the terminal's working folder to `yudx-klipper-config-gen`. The
generator commands in the next operation run there.

**2. Generate the machine config bundle.**

**Where:** PC terminal inside the `yudx-klipper-config-gen` folder.

Run one command in the generator folder. The choices in the table are all parts
of that same one command; a flag is not a separate script to run. Pick the value
for each row that matches the boards and machine you built in Step 2:

| What you choose | Generator option | Accepted values |
|---|---|---|
| Printer family | `--printer` | `yudx_corexy`, `yudx_monolith` |
| Gantry style | `--gantry-style` | `flying_gantry`, `fixed_gantry` |
| Bed size | `--bed` | `250`, `300`, `350`, or any size in mm |
| Mainboard | `--board` | `octopus_v1_1`, `octopus_pro_v1_0`, `spider_v2_2`, `manta_m8p_v1_1`, and others from the list |
| Carriage | `--carriage` | `none` for direct wiring, `tool-lite` for Fly Tool-Lite CAN |
| Probe | `--probe` | `inductive`, `yudx_omron` for the stock YUDX microswitch, or another from the list |
| Output folder | `--out` | Folder inside the generator folder where the new bundle is written |

This example makes a CoreXY machine with a 300 mm bed on an Octopus V1.1. Run
this one command from the generator-folder terminal:

```bash
python generate.py --printer yudx_corexy --bed 300 --board octopus_v1_1 --out out/my-machine
```

This writes a new bundle into `out/my-machine/` inside the generator folder;
wait for it to finish, then fill in every placeholder the generator reports in
`printer.cfg`, such as the MCU serial path from Step 3 and the heater-bed
sensor type for your thermistor. The generated bundle includes:

- `printer.cfg` — machine config (MCU, steppers, heater bed, fans, probe,
  leveling, G32/PARK macros) — no extruder or toolchanger sections
- `essential_macros.cfg` — PRINT_START, PRINT_END, bed mesh, input shaper
- `FIRMWARE.md` — MCU, bootloader, clock, flash commands per board
- `WIRING_AND_BOM.md` — wiring, power budget, fuse sizing
- `VERIFY.md` — commissioning checklist
- `manifest.json` — every selection and placeholder to fill

To print every available printer, board, bed, carriage and probe choice instead,
run this separate command from the same generator-folder terminal:

```bash
python generate.py --list
```

This only prints the available choices and writes no files.

**3. Copy the generated files into the converter folder.**

**Where:** PC terminal in the repository folder, or your file manager.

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

**4. Upload the generated machine files to the printer host.**

**Where:** PC terminal in the repository folder, or Mainsail/Fluidd
Configuration files.

From the PC terminal inside the repository folder, run this one command to send
the two generated files to the printer host. Replace the angle-bracket user and
printer-host placeholders and remove the angle brackets:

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

## Path 2 — Have a printer already?

Do **not** upload the raw `toolchanger/` folder over a working config, and do not
edit the only copy of your existing files. The conversion guide reads your
existing config, writes a **separate** converted copy, and never touches your
running printer. Plugin sections stay unchanged. Follow
[Add Your Printer Config](bring-your-own-config.md) for the full procedure; the
steps here keep the exact order and command boxes.

**These scripts run on your PC**, in a terminal opened in the repository folder.
They are Python 3 scripts, not Klipper console commands, and nothing is
installed.

**1. Back up the original config.**

**Where:** Printer host terminal over SSH, or Mainsail/Fluidd Configuration
files.

Choose one folder **outside this repository**, for example
`~/Desktop/yudx-printer-backup` on the printer host (on Windows, the equivalent
Desktop folder under your user profile). Save the complete
`~/printer_data/config/` folder, including every included `.cfg` file and
`variables.cfg`.

From Mainsail/Fluidd: open **Machine → Configuration files** (Fluidd: the
configuration icon), select all files and **Download** into that folder.

Or use a *Printer host* terminal. First run this one command on the printer
host to create the backup folder:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
```

This creates `~/Desktop/yudx-printer-backup` on the printer host; it succeeds
even if the folder already exists. Then run this one command on the same
*Printer host* terminal to archive the config into a timestamped file:

```bash
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz ~/printer_data/config/
```

This writes the compressed backup from `~/printer_data/config/` to
`~/Desktop/yudx-printer-backup/`; wait for the prompt to return. Keep this
backup until you have printed successfully with the YUDX changer.

**2. Copy the config into the converter folder.**

**Where:** PC terminal in the repository folder, or your file manager.

Download `printer.cfg` and every file it includes through an include line,
keeping subfolders, into `Printer Config Converter/my_printer/` inside the
repository folder. Macro packs are included from `printer.cfg`; the analysis
needs them to name clashes. Also copy `variables.cfg` if your config uses a
custom saved-variables path. Do not copy G-code files, slicer profiles or
webcam settings.

From a PC terminal inside the repository folder, run this one command to copy
the printer host's config files into `my_printer/` over SSH. Replace the
angle-bracket user and printer-host placeholders and remove the angle brackets:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

This downloads every file from `~/printer_data/config/` on the printer host
into `my_printer/`, keeping subfolders. Wait for the prompt to return. A missing
included file stops the next step: copy `mainsail.cfg` and every macro `.cfg`
file too. If you use a macro package, add its files in the next shared step. If
your config already includes a YUDX toolchanger, stop here and do not convert
twice.

**3. Continue below at the shared conversion steps.**

Do not upload the converted copy yet: Step 5 checks the include line and Step 6
installs the converted files together with the built folder.

## Conversion steps for both paths

Both paths continue here, in this order. Every command box runs in the PC
terminal inside the repository folder unless the operation says otherwise.

### Macro packages (optional)

Use this before conversion if you want to keep macros from a macro package (for
example Demon Klipper Essentials, jschuh/klipper-macros, or the
Ellis Print Tuning Guide). Two macros with the same name stop Klipper, so the
converter must read your package files and disable the macro names that clash
with YUDX. Do the macro package first, then run the conversion steps below.

**1. Copy the macro package files into `Printer Config Converter/my_printer/`.**

**Where:** PC file manager, or PC terminal in the repository folder.

After `printer.cfg` is in `Printer Config Converter/my_printer/` (Path 1
Option A or B, or Path 2), put every `.cfg` file of the package, and its
subfolders, there beside `printer.cfg`. The conversion reads every included
file, so the package files must be present for the clash check.

From a PC terminal inside the repository folder, run this one command to copy a
package folder from the printer host into `my_printer/`. Replace the
angle-bracket user and printer-host placeholders and remove the angle brackets:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/macros "Printer Config Converter/my_printer/"
```

This downloads the `macros` folder from `~/printer_data/config/` on the printer
host into `my_printer/` on your PC, keeping subfolders. Wait for the prompt to
return. If the package files are already on your PC, copy every `.cfg` file and
its subfolders into `my_printer/` with your file manager instead. A missing
include target stops the next step: copy `mainsail.cfg` and every macro `.cfg`
file too.

**2. Add the include line to `printer.cfg`.**

**Where:** Text editor on your PC, not a shell command.

Each package file that should load needs a live include line in `printer.cfg`.
Add one line in this form, using the file's own name and any subfolder path:

```ini
[include ...]
```

For example, if you placed a package file named `demon_print_start_end.cfg` in
`my_printer/`, open `printer.cfg` in your text editor and add this one line:

```ini
[include demon_print_start_end.cfg]
```

The file name and any subfolder path must match the file in `my_printer/`
exactly; for a file inside a `macros/` subfolder, the include line names that
subfolder too. Add a missing include line to `printer.cfg` or to the copy in
`my_printer/` now. Without the include line, the config reader does not read
that file, and its clashing macros stay live.

**3. Convert; the converter disables clashing macros.**

**Where:** PC terminal in the repository folder.

The config reader reads included files. The converter then comments out (does
not delete) every macro whose name YUDX also defines. Macros that do not clash
stay live and unchanged:

| Macro names | When they are disabled |
|---|---|
| `START_PRINT`, `END_PRINT`, `PRINT_START`, `PRINT_END`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT` | Whenever the package and YUDX both define that macro name |
| `PAUSE`, `RESUME` | When `07_recovery.cfg` is loaded |

The generated `essential_macros.cfg` is treated the same way: its print-start
and print-end macros are disabled, and the rest stays. More per-package notes
are in the conversion guide's
[macro compatibility notes](bring-your-own-config.md#macro-packages-from-other-printers).

YUDX defines its own `START_PRINT`, `END_PRINT` (with `PRINT_START`/`PRINT_END`
aliases), `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`,
`UNLOAD_FILAMENT` and `PAUSE`/`RESUME` when `07_recovery.cfg` is used. If your
config defines the same name, the converter comments your old one out in the
converted copy — it is not deleted, but the YUDX macro is the one that runs.

- **Demon Klipper Essentials:** defines `PRINT_START` and `START_PRINT` as
  error-raising macros. Do not use Demon's versions with YUDX; use YUDX's
  `START_PRINT`. Non-clashing Demon macros (bed fans, chamber heater, etc.) can
  stay if they do not reference a removed board.
- **jschuh/klipper-macros:** defines `LOAD_FILAMENT` and `UNLOAD_FILAMENT` (same
  names as YUDX). Do not restore those two; use YUDX's versions. Its lowercase
  `print_start`/`print_end` and `park` do not clash with YUDX names.
- **Ellis Print Tuning Guide:** `Parking` does not clash with `PARK_TOOL`; its
  Pause/Resume macros may clash depending on their exact names. Check
  `CONVERSION_REPORT.txt` and remove or fix any macro that clashes or names a
  removed board.

Keep custom macros that do not clash — homing, filament, LCD or other helper
macros stay in the converted copy. Do not bring in macro packs that re-define
`T0`–`T7`, `START_PRINT`/`END_PRINT`, `CHANGE_TOOL`, `PARK_TOOL`,
`LOAD_FILAMENT` or `UNLOAD_FILAMENT`; duplicate definitions stop Klipper.

**The rule:** if your config and YUDX define the same macro name, YUDX's version
runs. Restore an old macro only after confirming it does not clash.

### Read the config with `inspect_config.py`

**Where:** PC terminal, repository folder.

This is a read-only Python 3 helper. It changes nothing on your PC or the
printer, and it is not a Klipper console command. Run this one command from the
PC terminal inside the repository folder to read `printer.cfg` and every
included file in `my_printer/`, then write the machine inventory and the machine
data used by the Step 6 build:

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

- `ready` — continue to the conversion command below. Note anything under
  "What this config does not say"; you will supply it in Step 6 or on the
  machine.
- `stop` or out of scope (Cartesian, CoreXZ, delta, hybrid/IDEX) — fix what it
  names first. See the conversion guide's
  [When the intake stops, and why](bring-your-own-config.md#when-the-intake-stops-and-why).

If your folder is a generator bundle with `manifest.json`, the build helper in
Step 6 can read that file directly instead of `machine.json`.

### Convert a separate copy with `convert_config.py`

**Where:** PC terminal, repository folder.

This Python 3 helper reads `my_printer/` and writes a separate converted copy
plus a report. It never edits your `my_printer/` files or the live printer. Run
this one command on one line from the PC terminal inside the repository folder:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" --out "$HOME/yudx-converted"
```

This reads `my_printer/` and writes the converted copy plus its report to the
`yudx-converted` folder in your home folder on your PC. Wait for the prompt to
return. On Windows Command Prompt, replace the home-folder shortcut in the
command with your user-profile folder path. The converter adds the toolchanger
include line to the converted copy's file that holds the printer section.

The command above is all you normally need. These optional settings are parts
of that same command; add one only when it applies to your installation:

| Optional setting | What it does |
|---|---|
| `--out DIR` | Writes the converted copy and its report to `DIR` instead of the example folder. `DIR` must be outside the source folder; if you leave it out, the copy goes to `Printer Config Converter/converted/`. |
| `--folder NAME` | Uses `NAME` in the include line instead of `toolchanger`. Use the same name with `inspect_config.py`, `check_conflicts.py` and `configure.py`. |
| `--dry-run` | Prints the changes without writing any files. |
| `--allow-motion-removal` | Advanced override for after you have checked the converted copy yourself. It skips the motion-section removal check but does not move pins or fix anything; see [Advanced: stock toolhead board carries motion sections](start.md#advanced-stock-toolhead-board-carries-motion-sections). |

Open the conversion report `CONVERSION_REPORT.txt` in the output folder in a
text editor on your PC and read it line by line. Disabled blocks start with this
header, and every line of the block carries the comment marker:

```text
# YUDX converter: disabled [gcode_macro NAME]
# ...
```

Review the report with these rules:

- **Restore only blocks that are not part of the stock toolhead** (for example
  a custom macro or printer-specific section). For a needed block, remove the comment marker from every line of that block: header, options and macro body.
- **Do not restore** the stock toolhead MCU, stock extruder, stock probe,
  stock fans or stock print macros. YUDX supplies its own toolhead design,
  extruder, probe, fans and print macros.
- **Do not restore clashing macro-package macros.** Any macro from the macro
  package step above that YUDX also defines is listed here; keep only
  non-clashing macros.
- **Keep exactly one saved-variables section.** The package supplies one using
  `~/printer_data/config/variables.cfg`. If your config used a different path,
  copy that file or change the package block before installing.
- **Fix macros still naming a removed board.** The report lists them as
  warnings; they will fail when run. Move the pin to the mainboard/Tool-Lite or
  remove the macro.

### Check the converted copy with `check_conflicts.py`

**Where:** PC terminal, repository folder.

This is an advisory Python 3 helper. It changes nothing. Run this one command
from the PC terminal inside the repository folder to check the converted copy
for remaining clashes:

```bash
python "Printer Config Converter/check_conflicts.py" "$HOME/yudx-converted"
```

This reads the converted copy written above and prints its conflict check. Wait
for the prompt to return. The sections and macros headings should read `none`.
The expected include line is:

```ini
[include toolchanger/*.cfg]
```

### Build the filled YUDX folder in Step 6

**Where:** PC terminal, repository folder, when you reach Step 6. Do not run the
build helper during the conversion commands above.

In Step 6 you run the Python build helper from your PC terminal in the
repository folder to build the finished folder from
`Printer Config Converter/inspection/machine.json` (or the generator bundle's
`manifest.json`). The exact copyable build command, including your board IDs
and pin flags, is in [Step 6](getting-started-step-06.md). It writes all eight
hotend files `tool_0.cfg` through `tool_7.cfg` by default with their `_VARS_Tn`
and `Tn` macro variables. Step 6 then installs the converted copy and the built
folder into `~/printer_data/config/` on the printer host; the exact upload
commands are in [Step 6](getting-started-step-06.md) and
[Add Your Printer Config](bring-your-own-config.md).

---

## All the options and variables in one place

This section lists every choice `configure.py` offers, what it does, its shipped
default, and where you set it. Read it once before you run the build command,
then pass only the flags that differ from the defaults.

### A. Machine shape (describes your printer, not the changer)

| Flag | What it does | Default |
|------|-------------|---------|
| `--kinematics corexy|monolith` | The motion type. `corexy` = independent X/Y belts. `monolith` = one belt drives X and Y together. Your own `printer.cfg` keeps its Klipper kinematics; this label only appears on the build sheet. | `corexy` |
| `--xy-drive ab|awd` | `ab` = two XY motors. `awd` = four XY motors. Changes nothing in the copy; recorded on the build sheet. | `ab` |
| `--size XxY` | Build area in mm, e.g. `--size 350x350`. Sets the travel used to check the dock row fits. A third number for Z is accepted and ignored. | not set |
| `--travel-x MM`, `--travel-y MM` | X/Y travel in mm. Stock configs often comment out every `position_max`, so pass these if `--size` doesn't cover it. Without travel, the dock-row fit check is skipped. | not set |
| `--printer NAME` | A name for your machine, written on the build sheet only (default `custom`). Chooses nothing: motion, XY motors and build area come from `--kinematics`, `--xy-drive`, `--size`, `--from-config` or `--wizard`. | `custom` |

### B. Heater boards (what heats the eight hotends)

| Flag | What it does | Default |
|------|-------------|---------|
| `--heater-board hydra` | One Pulsar3D Hydra board heats all eight hotends over USB. Shipped layout. | `hydra` |
| `--heater-board micro4` | Four Mellow Fly Micro 4 boards, one per pair of hotends, all over USB. | |
| `--heater-board own` | Your own boards. Name them and their heater, thermistor and dock-fan pins in `--own-boards`. | |
| `--own-boards PATH` | JSON file naming your heater boards and pins (heater_pin, sensor_pin, dock fan pin per tool). `mcu/own-example.json` is a working example. | not set |

### C. Carriage wiring (where the extruder, fans and probe live)

| Flag | What it does | Default |
|------|-------------|---------|
| `--build a` | Build A: nothing on the carriage. The extruder, both fans and the probe wire straight to the mainboard. No CAN device. | chosen from `--toolhead-board` or detected |
| `--build b` | Build B: the Mellow Fly Tool-Lite CAN board on the carriage carries the extruder, both fans and the probe. Needs a USB-to-CAN adapter or the mainboard's CAN port. | |
| `--toolhead-board none|tool-lite` | Same choice as `--build`, given directly. `tool-lite` wins over `--build`. | from `--build` |
| `--toolhead UUID` | The Fly Tool-Lite's 12-character CAN UUID, from `canbus_query.py can0`. Only for build B. | `__TOOLHEAD_CAN_UUID__` |

### D. Dock row (where the tools dock)

| Flag | What it does | Default |
|------|-------------|---------|
| `--dock-x MM` | X of the T0 dock centre. | `10.0` |
| `--dock-y MM` | Y of the T0 dock centre. | `0.0` |
| `--pitch MM` | Dock spacing along X, e.g. `--pitch 40`. Eight docks at 40 mm need 280 mm past T0; check it fits your travel. | `40.0` |
| `--pitch-y MM` | Dock spacing along Y. | `0.0` |
| `--dock-direction X+|X-|Y+|Y-` | The direction the toolhead moves to enter a dock (the push into the dock), saved as `variable_dock_direction`. It is the push into the dock, not the way the docks are laid out; set the row with `--dock-x`, `--dock-y`, `--pitch` and `--pitch-y`. | leaves shipped `Y+` |
| `--dock-style gantry|fixed` | `gantry` = docks ride the Z gantry. `fixed` = fixed gantry, bed moves in Z. `--dock-mount` wins when both are given. | not set |
| `--dock-mount flying_gantry|fixed_gantry|frame_front_top` | Where docks are bolted: `flying_gantry` rides the moving gantry; `fixed_gantry` is a fixed-gantry printer; `frame_front_top` hangs them on the front of the frame. | from `--dock-style`, else `frame_front_top` |
| `--dock-z MM` | Dock height (Z), one value for the row. Ignored for `flying_gantry`. Needed for frame-mounted docks; without it tool changes are refused until `SET_DOCK_ROW Z=...` is run. | not set |

### E. Heater fan (the heatsink fan on every tool)

| Flag | Variable | File | What it does | Default |
|------|----------|------|-------------|---------|
| `--hotend-fan-on-temp VALUE` | `variable_hotend_fan_on_temp` | `00_config.cfg` | °C: hotend_fan starts above this | `50` |
| `--hotend-fan-off-temp VALUE` | `variable_hotend_fan_off_temp` | `00_config.cfg` | °C: hotend_fan stops below this | `45` |
| `--hotend-fan-poll VALUE` | `variable_hotend_fan_poll` | `00_config.cfg` | Seconds between hotend_fan checks | `2` |

### F. Heating scheduler (how heaters ramp without tripping fuses)

| Flag | Variable | File | What it does | Default |
|------|----------|------|-------------|---------|
| `--ramp-band VALUE` | `variable_ramp_band` | `02_setup.cfg` | °C below target still counted as ramping | `5` |

### G. Park position (where `END_PRINT` goes)

| Flag | Variable | File | What it does | Default |
|------|----------|------|-------------|---------|
| `--park-x VALUE` | `variable_park_x` | `00_config.cfg` | END_PRINT final X in mm | `0` |
| `--park-y VALUE` | `variable_park_y` | `00_config.cfg` | END_PRINT final Y in mm | `0` |
| `--park-z VALUE` | `variable_park_z` | `00_config.cfg` | END_PRINT final Z in mm | `20` |

All other toolchanger variables (dock positions, nozzle offsets, pressure advance, LED colours, wipe points, PID, idle temperature, part fans, etc.) are set on the printer after installation with `SET_DOCK_ROW`, `SAVE_TOOL_OFFSET`, `SET_TOOL_PA`, `SET_TOOL_LED`, `PID_CALIBRATE`, etc. — see Step 7 through Step 10.

### H. Heating limits carried from your own config

The converter reads your `printer.cfg` and keeps values that describe *your*
machine, not the old toolhead:

| Setting | What it is | Where carried | Shipped default |
|---------|-----------|---------------|-----------------|
| `nozzle_diameter` | Nozzle size | every tool file | `0.400` |
| `filament_diameter` | Filament size | every tool file | `1.75` |
| `microsteps` | Extruder microsteps | `tool_0.cfg` only | `32` |
| `min_temp` | Minimum temperature | tools | `0` (kept at 0 so cold latch E-moves work) |
| `max_temp` | Maximum temperature | tools | `270` (kept only when stricter than your config's) |
| `max_extrude_only_distance` | Max extrude-only distance | tools | `101` |
| `max_extrude_cross_section` | Max extrude cross-section | tools | `5.0` |

To override any carried setting, add one --set NAME=VALUE pair per value to
the build command, for example:

```ini
--set max_temp=300
--set nozzle_diameter=0.6
```

A looser limit is not carried automatically; the build sheet says so. Pins are
set with --pin NAME=VALUE, not --set.

### I. The seven pins

On direct wiring (build A), these seven pins go on the mainboard **without** an
MCU prefix. On build B (Tool-Lite), they get the `toolhead:` prefix
automatically. Give the bare pin to --pin NAME=VALUE:

| Pin | Signal | Example on build A | Example on build B |
|-----|--------|-------------------|-------------------|
| `__E_STEP_PIN__` | Extruder step | `--pin E_STEP_PIN=PE2` | `--pin E_STEP_PIN=gpio24` |
| `__E_DIR_PIN__` | Extruder direction | `--pin E_DIR_PIN=!PE3` | `--pin E_DIR_PIN=gpio23` |
| `__E_ENABLE_PIN__` | Extruder enable | `--pin E_ENABLE_PIN=!PD4` | `--pin E_ENABLE_PIN=gpio29` |
| `__E_UART_PIN__` | Extruder driver UART | `--pin E_UART_PIN=PE1` | `--pin E_UART_PIN=gpio25` |
| `__PART_FAN_PIN__` | Part-cooling fan | `--pin PART_FAN_PIN=PA8` | `--pin PART_FAN_PIN=gpio13` |
| `__HOTEND_FAN_PIN__` | Hotend/heatbreak fan | `--pin HOTEND_FAN_PIN=PE5` | `--pin HOTEND_FAN_PIN=gpio14` |
| `__PROBE_PIN__` | Z probe (Omron D2F-01) | `--pin PROBE_PIN=PB7` | `--pin PROBE_PIN=gpio22` |

--mainboard with `btt_octopus`, `btt_manta_m8p_v1_1`,
`btt_manta_m8p_v2_0` or `spider_v2_2` fills these seven pins from a verified
table instead of --pin. Any mainboard name is accepted; one without a table
fills nothing and says so.

### J. Miscellaneous flags

| Flag | What it does | Default |
|------|-------------|---------|
| `--out DIR` | Where the finished copy is written (required). | required |
| `--folder NAME` | The install folder name and the name in the single include line. Use the same NAME with `inspect_config.py`, `convert_config.py` and `check_conflicts.py`. | `toolchanger` |
| `--tools N` | Number of tools, 1-8. Tool files above the count are not copied. | `8` |
| `--part-fans 1|2` | One part-cooling output (both blowers in parallel) or two outputs driven at the same speed. | `1` |
| `--force` | Overwrite `--out` if it already exists. | not set |
| `--from-config PATH` | Read `machine.json` (or the folder holding it) from `inspect_config.py`. Fills kinematics, dock style and carriage wiring from your printer's own config. Explicit flags win. | not set |

### K. Printer configs, manifests and macro files

- **Machine `printer.cfg`** (Path 1): your working machine config — mainboard,
  XY/Z steppers, endstops, bed heater, probe. It must load in Klipper on its
  own and hold no extruder, hotend fan, part fan or toolchanger sections (YUDX
  supplies those). Put it plus every file it includes into
  `Printer Config Converter/my_printer/`.
- **Manifest `manifest.json`** (Path 1 Option B or Step 6): written by
  `yudx-klipper-config-gen`. Records every selection, the board, bed size,
  carriage wiring and placeholders to fill. `configure.py --from-config` can
  read it directly.
- **Macro package `.cfg` files** (optional): copy each package `.cfg` into
  `my_printer/`, add a live include line such as [include demon.cfg] to
  `printer.cfg` for each, then convert. The converter comments out macro names
  that clash with YUDX
  (`START_PRINT`, `PRINT_START`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`,
  `LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `PAUSE`, `RESUME`).

---

If you install under another folder name, the helpers accept the same
folder-name setting. Use the name consistently so their include lines match:

| Helper | Folder-name setting |
|---|---|
| `inspect_config.py` | `--folder NAME` |
| `convert_config.py` | `--folder NAME` |
| `check_conflicts.py` | `--folder NAME` |
| `configure.py` | `--folder NAME` |

On Windows Command Prompt, replace the home-folder shortcut in each command
with your user-profile folder path.

The conversion guide [Add Your Printer Config](bring-your-own-config.md) has
every command and more detail on macro packages. It covers Steps 4-6 for an
existing printer, then rejoins this checklist at Step 7.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

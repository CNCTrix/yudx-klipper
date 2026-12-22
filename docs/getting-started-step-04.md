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

- **Path 1 — New build:** you are building a printer from scratch. First write
  a working `printer.cfg` (mechanics from the upstream YUDX build docs, plus
  your mainboard/machine config for steppers, endstops and bed), then copy the
  `toolchanger/` folder next to it, then run the same conversion steps as Path 2.
- **Path 2 — Have a printer already?:** you are converting an existing Klipper
  printer. Follow the conversion guide, which runs the Python helper scripts on
  your PC.

# Path 1 — New build

Follow these steps on your PC, one at a time.

**1. Generate a machine printer.cfg with YUDX Klipper Config Gen.**

Before anything else, you need a complete, working Klipper printer.cfg for
your printer. Instead of writing it by hand, use
[CNCTrix/yudx-klipper-config-gen](https://github.com/CNCTrix/yudx-klipper-config-gen),
a companion config generator that produces a complete machine config bundle
(tested on PC, macOS and Linux):

`ash
git clone https://github.com/CNCTrix/yudx-klipper-config-gen.git
cd yudx-klipper-config-gen
python generate.py --printer yudx_corexy --bed 300 --board octopus_v1_1 --out out/my-machine
`

Choose your heater board (--heater-board hydra, micro4, or own), carriage
(--carriage none for direct wiring or 	ool-lite for Fly Tool-Lite CAN),
mainboard (--board octopus_v1_1, octopus_pro_v1_0, spider_v2_2,
manta_m8p_v1_1, etc.) and bed size (--bed 250, 300 or 350). The
generated bundle includes:

- printer.cfg — machine config (MCU, steppers, heater bed, fans, probe,
  leveling, G32/PARK macros) — no extruder or toolchanger sections
- essential_macros.cfg — PRINT_START, PRINT_END, bed mesh, input shaper
- FIRMWARE.md — MCU, bootloader, clock, flash commands per board
- WIRING_AND_BOM.md — wiring, power budget, fuse sizing
- VERIFY.md — commissioning checklist
- FRAME_FIT.md — optional frame fit check
- manifest.json — every selection and placeholder to fill

Copy printer.cfg (and essential_macros.cfg) to ~/printer_data/config/ on
the printer host:

**Repository folder on the printer host** (you cloned or extracted it directly
on the Pi/CB/CM5/Linux host):

`ash
cp ~/yudx-klipper-config-gen/out/my-machine/printer.cfg ~/printer_data/config/
cp ~/yudx-klipper-config-gen/out/my-machine/essential_macros.cfg ~/printer_data/config/
`

**Repository folder on your PC** (you cloned it on your PC):

Open a terminal on your PC inside the repository folder, then copy the files
over SSH:

`ash
scp out/my-machine/printer.cfg out/my-machine/essential_macros.cfg <user>@<printer-host>:~/printer_data/config/
`

Replace <user> and <printer-host> and remove the < >.

**3. Continue with Path 2's conversion steps.**

Now that your machine printer.cfg and essential_macros.cfg are both in place
on the printer host, follow **Step 4 Path 2 below** (Steps A–F) to read,
convert and build the YUDX config from your printer.cfg. Your new printer's
printer.cfg is the input to inspect_config.py, just like an existing
printer's config.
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
If your config already includes a YUDX toolchanger, stop here and do not convert
twice.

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
> jschuh/klipper-macros, Ellis Print Tuning Guide or similar, read the
> conversion guide's macro compatibility notes before converting.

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

That conversion guide has every command and the macro compatibility notes. It
covers Steps 4-6 for an existing printer, then rejoins this checklist at Step 7.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

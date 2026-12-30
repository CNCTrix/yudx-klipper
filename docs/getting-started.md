# Start here

This is the path from a finished machine to a first tool change, in build order:
assemble, wire, flash, install and test. The mechanical build, STLs, bill of materials
and assembly guide live upstream in
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer); see
[Where this package fits](upstream.md) for how the machine and these settings fit together.

Nothing in this package has run on a physical printer yet. Your build is the first real test.

**Omron warning:** never home Z, run QGL / Z tilt, or run bed mesh with a hotend
mounted. The Omron button sits above the nozzle tip, so a loaded nozzle would
hit the bed first. Park the tool with `PARK_TOOL` and confirm
`TOOLCHANGER_STATUS` shows no tool (`current=T-1`) before Z homing or probing;
`START_PRINT` refuses to start if a tool is mounted, and `PROBE`,
`PROBE_CALIBRATE` and `PROBE_ACCURACY` also refuse while a tool is mounted.

> **🔧 Stuck?** Having trouble with conversion, wiring, calibration, or printing?
> See [troubleshooting](troubleshooting.md) for common issues and fixes across
> calibration, conversion, Z homing, tool changes, heating, and more.

## Get the repository folder

These are plain files; nothing is installed. Before Step 1, get this repository
onto the computer where you will run the Python helpers:

- **Download the ZIP:**
  [yudx-klipper main ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip)
  (or on [GitHub](https://github.com/CNCTrix/yudx-klipper) choose **Code →
  Download ZIP**), then extract it. The extracted folder is usually
  `yudx-klipper-main`. GitHub generates this ZIP on demand; there is no `.zip`
  file stored in the file list.
- **Or clone it:**

  ```bash
  git clone https://github.com/CNCTrix/yudx-klipper.git
  ```

  which creates `yudx-klipper/`.

Open a terminal in that folder — the one containing `configure.py`. The steps
below call it the **repository folder**; if a Python command says it cannot
open a file, the terminal is in the wrong folder.

## What you need

- The repository folder on your computer ([above](#get-the-repository-folder))
- The YUDX changer built and moving freely by hand
- A web browser on the same network as the printer (Mainsail or Fluidd)
- A clamp meter rated for at least 10 A (step 10 — optional but suggested: it lets you test the real heater amps against your fuse rating instead of trusting the scheduler estimate)
- Your printer already working under Klipper
- Any macro package files you want to keep (for example, from your previous
  printer config). Add them in Step 4 with `[include ...]` lines in
  `printer.cfg`; the converter disables only macro names that clash with YUDX.

## Where commands run

Each step page starts by naming the kind of command or edit it uses:

- **PC terminal, in the repository folder:** Python 3 helper scripts
  (`configure.py`, `inspect_config.py`, `convert_config.py`,
  `check_conflicts.py`) run on your computer (Windows PowerShell/`cmd`, macOS
  or Linux) from the folder containing `configure.py`. Nothing is installed.
- **Printer host (Linux, usually over SSH):** the Linux shell commands (`ls`,
  `cp`, `make`, `sudo systemctl ...`) and the host's own Python tools
  (`~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py` and
  `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py`) run in a terminal
  on the Linux computer that runs Klipper, not in PowerShell on your PC.
  `scp` copies files between that host and a PC terminal opened in the
  repository folder.
- **Mainsail/Fluidd console:** Klipper G-code commands and macros (`G28`,
  `TOOLCHANGER_STATUS`, `SET_DOCK_ROW`, `TEST_DOCK`, `CHANGE_TOOL`,
  `SET_HEATER_TEMPERATURE`, `SCHEDULE_HEAT`, ...) are sent one at a time from
  the web interface's Console; wait for the command or motion to finish before
  sending the next one.
- **Configuration files:** `printer.cfg` and `toolchanger/*.cfg` are text files
  edited in Mainsail/Fluidd's **Configuration files** editor (or in a local
  copy uploaded afterwards), not commands to run.

Each command box below holds one command. Wait for the terminal prompt or the
console reply before running the next box. A box whose line ends with `\` is one
command continued on the next line: copy all its lines together.

## The ten steps

| Step | What you do | Time | Page |
|------|-------------|------|------|
| 1 | Build and fit the changer | upstream | [Step 1 — Build and fit the changer](getting-started-step-01-build-and-fit.md) |
| 2 | Wire the boards (power off) | ~30 min | [Step 2 — Wire the boards](getting-started-step-02-wire-the-boards.md) |
| 3 | Flash the boards and write down their IDs | ~20 min | [Step 3 — Flash the boards](getting-started-step-03-flash-the-boards.md) |
| 4 | Prepare and upload the config | 5 min | [Step 4 — Prepare and upload the config](getting-started-step-04.md) |
| 5 | Add the include line to `printer.cfg` | 2 min | [Step 5 — Add the include line](getting-started-step-05.md) |
| 6 | Fill the placeholders, or let `configure.py` fill them | 10 min | [Step 6 — Fill the placeholders](getting-started-step-06.md) |
| 7 | Find where the docks are | 30 min | [Step 7 — Find where the docks are](getting-started-step-07.md) |
| 8 | Check the values that differ between machines | 10 min | [Step 8 — Check the values](getting-started-step-08.md) |
| 9 | First tool change (cold) | 10 min | [Step 9 — First tool change](getting-started-step-09.md) |
| 10 | Heating measurement with a clamp meter (optional but suggested) | 30 min | [Step 10 — Heating measurement](getting-started-step-10.md) |

Steps 2 and 3 (wiring and flashing) take most of a day the first time.

## Choose your path

- **New build or kit:** follow the ten steps below. On any CoreXY/Monolith
  printer, your own Klipper config for that model, mainboard and size can be the
  donor in `Printer Config Converter/my_printer/`: copy your working
  `printer.cfg` and every included `.cfg` file there; the converter reads your
  config and writes the YUDX toolchanger files. Closed-source printers need a
  standard Klipper conversion (root, reflash, community firmware or board swap)
  before they can be used. If you have a working Klipper config for that
  printer, use the existing-printer branch below; with no working config yet,
  start at Step 1.
- **Existing Klipper printer:** get the
  [repository folder](#get-the-repository-folder) first, then start at
  [Step 4](getting-started-step-04.md). Back up the original configs to a
  folder outside the repository, for example `~/Desktop/yudx-printer-backup` or
  any folder you choose. Copy `printer.cfg` and every included `.cfg` file into
  `Printer Config Converter/my_printer/`. Run `inspect_config.py`, then
  `convert_config.py ... --out ~/yudx-converted`. The converter comments out the
  stock toolhead MCU, stock extruder, probe, fans and clashing macros in a
  **separate copy**; it does not rewrite the running config. Review
  `CONVERSION_REPORT.txt`: remove `# ` from every line only for a needed block,
  and do not restore the stock toolhead sections. Plugin sections stay
  unchanged. Then run `configure.py --from-config ... --out ~/yudx-build ...`.
  It writes all eight hotend files `tool_0.cfg` through `tool_7.cfg` by default,
  with their `_VARS_Tn` and `Tn` macro variables. Install the converted copy and
  keep the backup. Full commands and the eight-hotend rules are in
  [Add Your Printer Config](bring-your-own-config.md).

> **⚠️ Macro packages:** If your existing printer uses a macro package (Demon
> Klipper Essentials, jschuh/klipper-macros, Ellis Print Tuning Guide, etc.),
> [Step 4](getting-started-step-04.md#macro-packages-optional) shows how to add
> its files to `Printer Config Converter/my_printer/` and what the converter
> disables. YUDX defines its own `START_PRINT`, `END_PRINT`, `PARK_TOOL`,
> `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT` and `UNLOAD_FILAMENT`. Macros with
> the same names in your config will be commented out by the converter — you may
> not want them back. Per-package notes are in
> [the macro compatibility notes](bring-your-own-config.md#macro-packages-from-other-printers).

> **🔧 Stuck?** If you hit an error during conversion or installation, see
> [troubleshooting](troubleshooting.md) for common issues and fixes.

## Back up first

Do this while the printer is idle, before editing anything:

Choose a backup folder **outside this repository**. Use any folder you choose;
for example `~/Desktop/yudx-printer-backup` on the printer host (on Windows,
`%USERPROFILE%\Desktop\yudx-printer-backup`). Do not save the backup in
`Printer Config Converter/my_printer/` or in the repo. Keep it until your first
successful print.

On the printer host, make the backup folder with this Linux shell command:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
```

Still on the printer host, archive the config, variables and firmware outputs
with this one command (the `\` continues it on the next line; copy both lines):

```bash
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data ~/klipper/.config ~/klipper/out
```

Then pull the archive to your PC with this `scp` command, run from your PC's
terminal in the repository folder (replace `<user>` and `<host>` and remove the
`< >`):

```bash
scp <user>@<host>:~/Desktop/yudx-printer-backup/printer-backup-*.tar.gz .
```

`~/printer_data` holds `printer.cfg`, `moonraker.conf`, `variables.cfg` (dock
positions, offsets, Z trims, pressure advance, current tool) and the Moonraker
databases; leave out `printer_data/gcodes` if it is large. For an SD-card or eMMC
host, also make a full image copy. Back up the OrcaSlicer profiles too, since the
`START_PRINT` line and post-processor change them.

## New build, or a printer you already have

- **New hardware** → write the host image ([Host and firmware](#host-and-firmware)), then follow the ten steps starting at step 1.
- **Existing working printer** → back up the originals to a folder you choose
  outside the repo, then run the
  [conversion branch](#choose-your-path): copy the config
  and every included `.cfg` file to `Printer Config Converter/my_printer/`, run
  `inspect_config.py`, `convert_config.py --out ~/yudx-converted`, then
  `configure.py --from-config`. Review `CONVERSION_REPORT.txt`; remove `# ` from
  every line only for a needed block, and do not restore stock toolhead sections.
  Plugin sections stay unchanged. Install the converted copy and keep your
  motion, bed, endstop and probe settings. **Preserve `variables.cfg`** — it
  holds every saved position. [Add Your Printer Config](bring-your-own-config.md)
  has the full procedure.

## Host and firmware

| Host | Image |
|------|-------|
| Raspberry Pi 4/5 | [MainsailOS 64-bit](https://docs.mainsail.xyz/mainsailos/getting-started/raspberry-pi/) — easiest |
| BTT CB1 / CB2 | [BTT's own image](https://github.com/bigtreetech/CB1/releases) (Pi images will not boot); `nand-sata-install` moves it to eMMC |
| CM4 / CM5 | [MainsailOS / Raspberry Pi OS](https://www.raspberrypi.com/documentation/computers/compute-module.html#flashing-the-compute-module-emmc); eMMC needs the `nRPI_BOOT` jumper and `rpiboot` |
| Linux PC | Ubuntu/Debian, then [KIAUH](https://github.com/dw-0/kiauh) |
| Orange Pi 4 Pro | [Armbian](https://www.armbian.com/orange-pi-4-pro/) Ubuntu Server (6.6.98 kernel) on NVMe or eMMC, then [KIAUH](https://github.com/dw-0/kiauh); run the [host checks](host-setup.md#6-host-checks-storage-and-can-modules) first |
| Stock Sovol SV08 / SV08 Max | The built-in H616 host (BTT CB1) is for the stock printer. For a full YUDX build use a host from the list above. See [stock printers](host-setup.md#8-stock-printers-sovol-sv08-and-sv08-max) |

Every heater board is built with `make menuconfig && make` for **USB**, so it
appears as one `/dev/serial/by-id/` path. The Tool-Lite is built for **CAN**: it
needs Katapult first, then Klipper, and it talks to the host through a USB-to-CAN
adapter or the mainboard's CAN port at 1,000,000 baud. Count the boards you will
flash: one mainboard and one or four heater boards, plus a Tool-Lite only if one
is fitted. [Step 3](getting-started-step-03-flash-the-boards.md) lists every
`make menuconfig` selection and flash command for each board;
[MCU interfaces](interfaces.md#firmware-reminder) has the summary table and
[MCU options](../mcu/README.md#firmware-reminders) the detailed firmware
reminders.

---

**Next:** [Step 1 — Build and fit the changer](getting-started-step-01-build-and-fit.md)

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
`START_PRINT` refuses to start if a tool is mounted.

> **🔧 Stuck?** Having trouble with conversion, wiring, calibration, or printing?
> See [troubleshooting](troubleshooting.md) for common issues and fixes across
> calibration, conversion, Z homing, tool changes, heating, and more.

## What you need

- The YUDX changer built and moving freely by hand
- A web browser on the same network as the printer (Mainsail or Fluidd)
- A clamp meter rated for at least 10 A (step 11)
- Your printer already working under Klipper

## The twelve steps

| Step | What you do | Time | Page |
|------|-------------|------|------|
| 1 | Build and fit the changer | upstream | [Step 1 — Build and fit the changer](getting-started-step-01-build-and-fit.md) |
| 2 | Wire the boards (power off) | ~30 min | [Step 2 — Wire the boards](getting-started-step-02-wire-the-boards.md) |
| 3 | Flash the boards and write down their IDs | ~20 min | [Step 3 — Flash the boards](getting-started-step-03-flash-the-boards.md) |
| 4 | Download the release zip | 5 min | [Step 4 — Download the release zip](getting-started-step-04-download-the-release-zip.md) |
| 5 | Upload the `toolchanger` folder | 5 min | [Step 5 — Upload the toolchanger folder](getting-started-step-05-upload-the-toolchanger-folder.md) |
| 6 | Add the include line to `printer.cfg` | 2 min | [Step 6 — Add the include line](getting-started-step-06-add-the-include-line.md) |
| 7 | Fill the blanks, or let `configure.py` fill them | 10 min | [Step 7 — Fill the blanks](getting-started-step-07-fill-the-blanks.md) |
| 8 | Find where the docks are | 30 min | [Step 8 — Find where the docks are](getting-started-step-08-find-where-the-docks-are.md) |
| 9 | Check the values that differ between machines | 10 min | [Step 9 — Check the values](getting-started-step-09-check-the-values.md) |
| 10 | First tool change (cold) | 10 min | [Step 10 — First tool change](getting-started-step-10-first-tool-change.md) |
| 11 | Heating measurement with a clamp meter | 30 min | [Step 11 — Heating measurement](getting-started-step-11-heating-measurement.md) |
| 12 | Report what happened | 10 min | [Step 12 — Report what happened](getting-started-step-12-report-what-happened.md) |

Steps 2 and 3 (wiring and flashing) take most of a day the first time.

## Choose your path

- **New build or kit:** follow the twelve steps below. On any CoreXY/Monolith
  printer, your own Klipper config for that model, mainboard and size can be
  the donor in `Printer Config Converter/my_printer/`. Copy your working
  `printer.cfg` and every included `.cfg` file there; the converter reads your
  config and writes the YUDX toolchanger files. Closed-source printers need a
  standard Klipper conversion (root, reflash, community firmware or board swap)
  before they can be used. Select the size and board, set the serial, then
  follow the conversion branch below.
- **Existing Klipper printer:** do the conversion branch before step 5 and
  before you add the include line in step 6. Back up the original configs to a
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
> check [the macro compatibility notes](bring-your-own-config.md#macro-packages-from-other-printers)
> before converting. YUDX defines its own `START_PRINT`, `END_PRINT`, `PARK_TOOL`,
> `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT` and `UNLOAD_FILAMENT`. Macros with the
> same names in your config will be commented out by the converter — you may not
> want them back.

> **🔧 Stuck?** If you hit an error during conversion or installation, see
> [troubleshooting](troubleshooting.md) for common issues and fixes.

## Back up first

Do this while the printer is idle, before editing anything:

Choose a backup folder **outside this repository**. Use any folder you choose;
for example `~/Desktop/yudx-printer-backup` on the printer host (on Windows,
`%USERPROFILE%\Desktop\yudx-printer-backup`). Do not save the backup in
`Printer Config Converter/my_printer/` or in the repo. Keep it until your first
successful print.

```bash
mkdir -p ~/Desktop/yudx-printer-backup
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data ~/klipper/.config ~/klipper/out
scp <user>@<host>:~/Desktop/yudx-printer-backup/printer-backup-*.tar.gz .
```

`~/printer_data` holds `printer.cfg`, `moonraker.conf`, `variables.cfg` (dock
positions, offsets, Z trims, pressure advance, current tool) and the Moonraker
databases; leave out `printer_data/gcodes` if it is large. For an SD-card or eMMC
host, also make a full image copy. Back up the OrcaSlicer profiles too, since the
`START_PRINT` line and post-processor change them.

## New build, or a printer you already have

- **New hardware** → write the host image ([Host and firmware](#host-and-firmware)), then follow the twelve steps starting at step 1.
- **Existing working printer** → back up the originals to a folder you choose
  outside the repo, then run the
  [conversion branch](#choose-your-path): copy the config
  and every included `.cfg` file to `Printer Config Converter/my_printer/`, run
  `inspect_config.py`, `convert_config.py --out ~/yudx-converted`, and

> 🤖 AI help at this step: Want an AI assistant to help interpret your
> config? See [`docs/ai-implementation.md`](ai-implementation.md) for a
> step-by-step guide, or copy the [AI prompt template](ai-prompt-template.md)
> and paste your `printer.cfg` into it. The AI can explain what each section does
> and what to expect after conversion.
>
> ⚠️ Before converting: Run `Printer Config Converter/preflight_check.py` on
> your `printer.cfg` first. It catches missing sections, invalid G-code syntax,
> and other common mistakes before they cause conversion failures.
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
| Linux PC | Ubuntu/Debian, then [KIAUH](https://github.com/th33xius/kiauh) |

Every heater board is built with `make menuconfig && make` for **USB**, so it
appears as one `/dev/serial/by-id/` path. The Tool-Lite is built for **CAN**: it
needs Katapult first, then Klipper, and it talks to the host through a USB-to-CAN
adapter or the mainboard's CAN port at 1,000,000 baud. Count the boards you will
flash: one mainboard and one or four heater boards, plus a Tool-Lite only if one
is fitted. [MCU interfaces](interfaces.md#firmware-reminder) has the
per-board settings.

---

**Next:** [Step 1 — Build and fit the changer](getting-started-step-01-build-and-fit.md)

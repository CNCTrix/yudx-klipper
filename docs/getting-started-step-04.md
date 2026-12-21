# Step 4 — Prepare and upload the config

## Where these commands run

- **New build:** these are file-copy commands. Run `cp` on the printer host
  (over SSH) if the repository folder is there, or `scp` from your PC's
  terminal in the repository folder to send the folder to the printer. Pick
  the one that matches where the repository folder is; do not run both.
- **Have a printer already?** The Python scripts run **on your PC**, in a
  terminal opened in the repository folder (the folder containing
  `configure.py`). They are not Klipper console commands, and they do not run
  on the printer.
- One box is one command. Wait for the prompt before running the next box.

## New build

Copy the **`toolchanger/`** folder from the
[repository folder](getting-started.md#get-the-repository-folder) into the
printer's Klipper config folder, next to `printer.cfg`.

### Repository folder is on the printer host

Run this Linux shell command on the printer host from the repository folder:

```bash
cp -r toolchanger/ ~/printer_data/config/
```

### Repository folder is on your PC

Open a terminal on your PC in the repository folder and copy the folder over
SSH. `scp` is a file-copy command; replace `<user>` and `<printer-host>` and
remove the `< >`:

```bash
scp -r toolchanger/ <user>@<printer-host>:~/printer_data/config/
```

That folder *is* the package — all eight tool configs, macros and settings live
in it. The copied files still contain `__...__` placeholders for board IDs and
pins; they are invalid on purpose, and Klipper will not start with them. Step 6
fills them, either by editing those files by hand or by replacing the folder
with a finished copy built by `configure.py`.

## Have a printer already?

Do **not** upload the raw `toolchanger/` folder over a working config and do not
edit the only copy of your existing files. Start with
[Add Your Printer Config](bring-your-own-config.md). The scripts below are
**Python 3 scripts run on your PC** from the repository-folder terminal, one at
a time. Nothing is installed, and none of them edits the running printer.

1. Back up the original config folder, including `variables.cfg`, to a folder
   outside this repository.
2. Copy `printer.cfg` and every included `.cfg` file (including macro packs) to
   `Printer Config Converter/my_printer/`. No script runs in this step; download
   the files in Mainsail/Fluidd or use the `scp` command in the guide.
3. Read the config with the read-only Python script:

   ```bash
   python "Printer Config Converter/inspect_config.py" "Printer Config Converter/my_printer"
   ```

   It writes `Printer Config Converter/inspection/MACHINE_INVENTORY.txt` and
   `machine.json`. Fix anything it reports as `stop` before continuing.
4. Convert a **separate copy** with the Python script:

   ```bash
   python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" --out "$HOME/yudx-converted"
   ```

   The converter never changes your original files or the running config. It
   writes the converted copy and `CONVERSION_REPORT.txt`. Review the report:
   the stock toolhead, extruder, probe, fans and clashing macros are commented
   out, plugin sections stay unchanged, and the include line is added to the
   copy.
5. Check the converted copy with the advisory Python script:

   ```bash
   python "Printer Config Converter/check_conflicts.py" "$HOME/yudx-converted"
   ```

   It changes nothing. The sections and macros headings should read `none`; the
   expected include line is `[include toolchanger/*.cfg]`.
6. In Step 6, build the filled folder from the inventory with the Python script:

   ```bash
   python configure.py --from-config "Printer Config Converter/inspection/machine.json" --out "$HOME/yudx-build" --build b --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 --toolhead 0a1b2c3d4e5f
   ```

   That example is for one Hydra plus Fly Tool-Lite; replace the example board
   IDs and choose the flags for your hardware. Step 5 of the guide lists every
   flag and ID. It builds all eight hotend files (`tool_0.cfg` through
   `tool_7.cfg`) from the inventory, then install the converted copy and the
   built `toolchanger/` folder as described in the guide.

If you install under another folder name, pass the same `--folder NAME` to
`inspect_config.py`, `convert_config.py`, `check_conflicts.py` and
`configure.py`. On Windows `cmd.exe`, replace `$HOME` with `%USERPROFILE%`.

That guide has every command and the macro compatibility notes. It covers
Steps 4-6 for an existing printer, then rejoins this checklist at Step 7.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

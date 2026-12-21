# Step 4 — Prepare and upload the config

This step puts the configuration files on the printer, or converts your current
config if the printer already runs Klipper.

## New build

On the printer host, from the repository folder
([get it here](getting-started.md#get-the-repository-folder), the folder
containing `configure.py`), copy the **`toolchanger/`** folder into the
printer's Klipper config folder, next to `printer.cfg`:

```bash
cp -r toolchanger/ ~/printer_data/config/
```

That folder *is* the package — all eight tool configs, macros and settings live
in it. If the repository is on another computer, copy it from that computer
over SSH instead:

```bash
scp -r toolchanger/ <user>@<printer-host>:~/printer_data/config/
```

The copied files still contain `__...__` placeholders for board IDs and pins.
Step 6 fills them, either by editing those files by hand or by replacing the
folder with a finished copy built by `configure.py`.

## Have a printer already?

Do **not** upload the raw `toolchanger/` folder over a working config and do not
edit the only copy of your existing files. Start with
[Add Your Printer Config](bring-your-own-config.md):

1. Back up the original config folder, including `variables.cfg`, to a folder
   outside this repository.
2. Copy `printer.cfg` and every included `.cfg` file (including macro packs) to
   `Printer Config Converter/my_printer/`.
3. Run `inspect_config.py`, then
   `convert_config.py ... --out ~/yudx-converted` (add `--folder NAME` to both
   commands if you will install the files under another name). The converter
   writes a **separate** converted copy; it never changes the running config.
   Review `CONVERSION_REPORT.txt`: the stock toolhead, extruder, probe, fans
   and clashing macros are commented out, plugin sections stay unchanged, and
   the include line is added to the copy.
4. In Step 6, run `configure.py --from-config` to build all eight hotend files
   (`tool_0.cfg` through `tool_7.cfg`) from the inventory, then install the
   converted copy and the built `toolchanger/` folder as described in the guide.

That guide has every command and the macro compatibility notes. It covers
Steps 4-6 for an existing printer, then rejoins this checklist at Step 7.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

# Bring your own printer config

This folder is a **working area for your own files**. Copy in the Klipper
configuration from the printer you want to convert, then use it with
`check_conflicts.py` and Test 3.

The contents of this folder are ignored by Git (except this README), so your
personal config, Wi-Fi names and device IDs will not be committed.

## Step 1 — Copy the files from your Klipper host

You need `printer.cfg` **and every file it includes**. Which files matter:

| File | Why |
|---|---|
| `printer.cfg` | Always needed — motion, steppers, bed, endstops, includes |
| Any `[include ...]` file | Macros often define `START_PRINT`, `PAUSE`, `T0`, fans, probe |
| MCU/config include files | Pin definitions for your boards |
| `moonraker.conf` | Only if you are checking `[spoolman]`; keep it in a separate subfolder |

### From Mainsail or Fluidd

1. Open **Machine → Configuration files**.
2. Open `printer.cfg` and use **Download**.
3. Read the top of the file for lines like `[include macros.cfg]` and download
   each included file.
4. Save them all into this folder, keeping any subfolder names used by the
   includes.

### From a Linux shell / SSH

```bash
mkdir -p tests/virtual/my_printer/config
scp -r <user>@<printer-host>:~/printer_data/config/* tests/virtual/my_printer/config/
```

If you only want the relevant files:

```bash
grep -n '^\[include' tests/virtual/my_printer/config/printer.cfg
```

That list tells you which other files to copy.

## Step 2 — Run the conflict report

From the repo root:

```bash
python tests/virtual/check_conflicts.py tests/virtual/my_printer/config
```

The report lists:

- section names both your config and `toolchanger/` define — typically
  `[extruder]`, `[fan]`, `[probe]`, `[save_variables]`, `[verify_heater ...]`
- macro names both define — typically `START_PRINT`, `END_PRINT`, `T0`–`T7`,
  `PAUSE`, `RESUME`, `CANCEL_PRINT`, `CLEAN_NOZZLE`, `LOAD_FILAMENT`,
  `UNLOAD_FILAMENT`
- include lines found in your config

It never edits anything. "None" for a category means nothing to resolve there.

## Step 3 — Work on a copy, not on these originals

Copy this folder into the Test 3 workspace:

```
tests/virtual/real_host/
```

Make all edits there. Your copy in `my_printer/` stays as the untouched
"before" snapshot, so you can always compare or start over.

## Step 4 — What to do with the results

For each reported clash, follow the conversion guide:

- [Generic conversion procedure](../../conversion/README.md)
- [SV08 worked example](../../conversion/sv08.md)
- [Voron worked example](../../conversion/voron.md)

The usual pattern is: delete the stock extruder/fan/probe/macros and the stock
toolhead MCU, keep the motion config, then add `[mcu Hydra]` and optionally
`[mcu toolhead]`. For `[save_variables]`, keep exactly one copy.

## Step 5 — Run Test 3

Once your edited copy is in `real_host/`, follow
[REAL_PRINTER.md](../REAL_PRINTER.md). A pass means our package loads cleanly
on top of your machine's configuration. It does not mean the machine will work
without the hardware commissioning steps in the main README.

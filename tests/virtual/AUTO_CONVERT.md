# Automatic first-pass conversion of your config

This is a helper script. It reads a copy of your printer's config files and
makes a **new converted copy**. It never changes your original files.

It does the boring mechanical work:

- finds sections that our package also defines, such as `[extruder]`, `[fan]`,
  `[probe]`, `[save_variables]`, `START_PRINT`, `PAUSE`, `T0`
- finds the stock toolhead MCU and anything that uses it (`extra_mcu:` pins)
- **comments those lines out** instead of deleting them, so you can restore
  them by deleting the `#` at the start
- adds the include line that loads our generated config
- writes a report of everything it changed

It cannot do the thinking for you. It does **not** know:

- which physical pins your extruder stepper is on
- your dock coordinates, nozzle offsets, wiper or park positions
- which interface you chose (CAN, USB or Fly Lite)
- whether a custom macro with the same name was doing something important

You still need to review the result and set those values.

## Step 1 — Have your files ready

Put your downloaded config files into
`tests/virtual/my_printer/` as described in
[my_printer/README.md](my_printer/README.md).

## Step 2 — Run the converter

Open the terminal, then type these two commands one at a time (copy, paste,
Enter, wait):

```bash
cd ~/yudx-klipper
python tests/virtual/convert_config.py tests/virtual/my_printer
```

You will see a list of changes, for example:

```text
Converted 4 file(s) into .../tests/virtual/converted
printer.cfg: [extruder] disabled (defined by YUDX, references stock toolhead MCU)
printer.cfg: [mcu extra_mcu] disabled (references stock toolhead MCU)
printer.cfg: added [include ../generated/*.cfg]
```

## Step 3 — Read the report

Open this file in Notepad:

```text
tests/virtual/converted/CONVERSION_REPORT.txt
```

It lists every block that was commented out and why. Check it carefully. If a
block was disabled but you actually needed it, open the converted file, find
that block, and remove the `# ` prefix from each line to bring it back.

## Step 4 — Look at the converted files

The converted files are here:

```text
tests/virtual/converted/
```

Open `printer.cfg`. You will see blocks like:

```ini
# YUDX converter: disabled [extruder]
# [extruder]
# step_pin: extra_mcu:PA8
# heater_pin: extra_mcu:PB9
```

That is the original setting, kept for reference but switched off.

At the bottom you will see the new line:

```ini
[include ../generated/*.cfg]
```

## Step 5 — Check that nothing is left clashing

Type:

```bash
python tests/virtual/check_conflicts.py tests/virtual/converted
```

It should say "none" under both sections. If it still lists something, open
that file and comment out the named block manually.

## Step 6 — Finish by hand

The converter did **not** do these. You must:

1. Choose direct wiring or the Fly Lite, and make sure only the right `[mcu]`
   sections exist. The converter comments out the stock toolhead MCU for you.
2. Replace every placeholder in `toolchanger/00_config.cfg` and `tool_0.cfg`.
3. Set dock positions, nozzle offsets, wiper positions and park coordinates.
4. Run the `prepare.py` script from Test 1 so the generated config is up to date.
5. Follow [Test 3](REAL_PRINTER.md), replacing `real_host/` with
   `converted/` in the commands where appropriate.

## What this script will not do

It will not make the printer work by itself. It does not wire anything, flash
anything, set any pin, or calibrate anything. It only prepares a config file
for the later steps.

If the report shows something you do not understand, open a GitHub issue using
[Getting help](GETTING_HELP.md) and paste the report.

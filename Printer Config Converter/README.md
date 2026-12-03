# Printer Config Converter

This folder turns a copy of an existing Klipper printer configuration into a
**YUDX-ready draft**. It does not touch your real printer, and it does not
delete anything from your original files.

It is separate from `Virtual Testing` because this is a **preparation tool**,
not a test. You run it before the virtual tests.

## What is in this folder

| File | Purpose |
|---|---|
| `README.md` | This guide |
| `check_conflicts.py` | Reads config files and reports names that clash with YUDX. Changes nothing. |
| `convert_config.py` | Makes a converted copy: comments out clashing blocks, adds the YUDX include line, writes a report. |
| `my_printer/` | Your private workspace. Put copies of your own config files here. Git ignores the contents. |
| `converted/` | Generated output. Git ignores it. |

The stock example configs used for practice are in
[`../Virtual Testing/examples/`](../Virtual%20Testing/examples/SOURCES.md).
They stay there because they are test fixtures, not your own files.

## The three-step process

1. **Download** your printer's config files into `my_printer/`.
2. **Check** them with `check_conflicts.py` to see what would clash.
3. **Convert** them with `convert_config.py` to make a reversible draft.

Then continue with the conversion guide in [`../conversion/`](../conversion/README.md)
and validate the result with Test 3 in
[`../Virtual Testing/REAL_PRINTER.md`](../Virtual%20Testing/REAL_PRINTER.md).

---

## Step 1 — Download your files into `my_printer/`

### From Mainsail or Fluidd

1. Open your printer's web page.
2. Mainsail: **Machine → Configuration files**. Fluidd: the configuration icon.
3. Open `printer.cfg` and click **Download**.
4. Save it in this folder:

   ```text
   G:\Projects\yudx-klipper\Printer Config Converter\my_printer\
   ```

5. Open `printer.cfg` in Notepad. Find lines like:

   ```ini
   [include macros.cfg]
   ```

   Download each included file too. Keep any subfolder names.

### From a terminal with SSH

Copy this line, paste it, press Enter, and type your printer password if asked:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

Replace `<user>` and `<printer-host>` with your printer's details.

### Which files matter

You need `printer.cfg` plus every file it includes. Macro packs such as Demon
are included from `printer.cfg`; you need those files too so the conflict
report can name them.

You do not need G-code files, slicer profiles or webcam settings.

---

## Step 2 — Run the conflict report

Open a terminal in the repo root. Copy these lines one at a time, pasting and
pressing Enter after each:

```bash
cd ~/yudx-klipper
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

You will see a report like:

```text
Sections defined by both your config and this package:
  [extruder]  yours: printer.cfg  package: tool_0.cfg
  [fan]       yours: printer.cfg  package: 00_config.cfg
  [probe]     yours: printer.cfg  package: 00_config.cfg

Macros defined by both:
  gcode_macro START_PRINT  yours: Macro.cfg  package: 03_print.cfg
```

Nothing was changed. Each listed item is something that must be resolved
before our files are added. Write the list down or leave the window open.

---

## Step 3 — Run the converter

Copy this line, paste it, press Enter:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
```

It creates this folder:

```text
Printer Config Converter/converted/
```

### What it does

- Copies every `.cfg` file from your input folder into `converted/`.
- Finds sections and macros that our `toolchanger/` folder also defines.
- **Comments them out** instead of deleting them, so the original text is
  still there. Remove the leading `# ` to restore anything.
- Finds the stock toolhead MCU (`extra_mcu`) and comments out its section and
  all sections that reference its pins.
- Adds `[include ../generated/*.cfg]` at the bottom of `printer.cfg`.
- Writes `CONVERSION_REPORT.txt` with every change.

### What it does not do

It cannot set real pins, dock positions, nozzle offsets, wiper positions or
park coordinates. It cannot choose CAN/USB/Fly Lite. It cannot wire or flash
anything. Those remain manual steps in [`../conversion/`](../conversion/README.md).

---

## Step 4 — Read the report

Open this file in Notepad:

```text
Printer Config Converter/converted/CONVERSION_REPORT.txt
```

Check every line. If a block was disabled but you needed it, open the
converted file, find that block, and remove the `# ` prefix from each line.

## Step 5 — Confirm nothing still clashes

```bash
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/converted"
```

It should say "none" under both headings. If it still lists something, comment
out that block manually.

## Step 6 — Continue

1. Follow [`../conversion/README.md`](../conversion/README.md) for the manual
   values and hardware work.
2. Run `prepare.py` from
   [`../Virtual Testing/README.md`](../Virtual%20Testing/README.md#part-b--test-1-step-by-step)
   so the generated config is current.
3. Follow Test 3 in
   [`../Virtual Testing/REAL_PRINTER.md`](../Virtual%20Testing/REAL_PRINTER.md),
   using `Printer Config Converter/converted/` as your starting folder.

## Privacy

The contents of `my_printer/` and `converted/` are ignored by Git. Your device
IDs, UUIDs and Wi-Fi names will not be committed.

If a command fails, use
[`../Virtual Testing/GETTING_HELP.md`](../Virtual%20Testing/GETTING_HELP.md)
to open a GitHub issue.

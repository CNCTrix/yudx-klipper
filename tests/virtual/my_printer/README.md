# Your own printer's files go here

This folder is for **you**. Copy the configuration from the printer you want to
convert into here. Nothing in this folder is saved to GitHub, so your device
IDs and Wi-Fi names stay private.

Think of it as a tray labelled "before I changed anything".

## Step 1 — Download from Mainsail or Fluidd

1. Open the web page you normally use to control your printer.
2. Find **Machine → Configuration files** (Mainsail) or the configuration icon
   (Fluidd).
3. Click `printer.cfg`, then click the **Download** button.
4. Save it in this folder:

   ```text
   G:\Projects\yudx-klipper\tests\virtual\my_printer\
   ```

5. Now look at the top of `printer.cfg`. You will see lines like:

   ```ini
   [include macros.cfg]
   [include options/lcd.cfg]
   ```

   Every one of those is a separate file. Download each one too, and put it in
   the same folder. If it lives in a subfolder on the printer, make the same
   subfolder here.

## Step 2 — Download from a computer instead (alternative)

If you can use SSH, open a terminal and type this, replacing the user and host
with your printer's details:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* tests/virtual/my_printer/
```

This copies the whole configuration folder into this folder. If you only want
the main file, use:

```bash
scp <user>@<printer-host>:~/printer_data/config/printer.cfg tests/virtual/my_printer/
```

## Step 3 — Check which files you need

Open `printer.cfg` in Notepad and search for the word `include`. Every line
that starts with `[include` names another file you need. Without those files
the test cannot read the whole configuration.

Files you usually need:

| File | Why |
|---|---|
| `printer.cfg` | Main configuration: motion, bed, endstops |
| Macro files | Often contain `START_PRINT`, `PAUSE`, `T0`, fans and probe settings |
| MCU / pin files | Define which pins belong to which board |

You do **not** need G-code files, slicer profiles or webcam settings for this
test.

## Step 4 — Run the clash report

From the repo root, type:

```bash
python tests/virtual/check_conflicts.py tests/virtual/my_printer
```

This reads your files and prints a list of things both your config and our
package define. It does not change anything. Write the list down or leave the
window open.

Typical results are `[extruder]`, `[fan]`, `[probe]`, `[save_variables]` and
macros like `START_PRINT`, `END_PRINT`, `T0`, `PAUSE`, `RESUME`, `CANCEL_PRINT`.

## Step 5 — Work on a copy

Do **not** edit the files in this folder. Copy them into:

```text
tests/virtual/real_host/
```

Make all changes there, following:

- [Test 3 instructions](../REAL_PRINTER.md)
- [SV08 worked example](../../conversion/sv08.md)
- [Voron worked example](../../conversion/voron.md)
- [Generic conversion guide](../../conversion/README.md)

Then Test 3 checks the result. Your originals stay in this folder so you can
always start again.

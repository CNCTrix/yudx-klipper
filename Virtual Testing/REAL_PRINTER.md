# Test 3 — adding our files to a real printer config, step by step

Read [Part 0 of Test 1](README.md#part-0--how-to-use-this-guide) first. It explains
copying, pasting and pressing Enter. Use the same rules here.

This test answers one question: **"Will our files load when they are added to
an existing printer configuration?"** No hardware is involved.

---

## Step 1 — Choose a starting configuration

Pick one of these:

- a ready-made snapshot in `Virtual Testing/examples/`
- your own files in `Printer Config Converter/my_printer/`

We will work on a **copy**. The original stays untouched.

Open the Linux terminal and type these commands **one at a time** (copy, paste,
Enter, wait):

```bash
cd ~/yudx-klipper
mkdir -p "Virtual Testing/real_host"
cp -r "Virtual Testing/examples/voron2_octopus/"* "Virtual Testing/real_host/"
```

The last command copies the Voron 2.4 example. If you want a different one,
replace `voron2_octopus` with `trident_octopus` or `sv08`.

To use your own files instead, the last command becomes:

```bash
cp -r "Printer Config Converter/my_printer/"* "Virtual Testing/real_host/"
```

No text appears after `cp` — that means success.

---

## Step 2 — See which parts clash

Copy this line, paste it, press Enter:

```bash
python "Printer Config Converter/check_conflicts.py" "Virtual Testing/real_host"
```

You will see a report like:

```text
Sections defined by both your config and this package:
  [extruder]  yours: printer.cfg  package: tool_0.cfg
  [fan]       yours: printer.cfg  package: 00_config.cfg
  [probe]     yours: printer.cfg  package: 00_config.cfg
```

Nothing is changed by this report. It is only a list.

Write down or remember every name it prints.

---

## Step 3 — Open the copied config in Notepad

The file we edit is:

```text
Virtual Testing/real_host/printer.cfg
```

### On Windows

Open File Explorer and paste this into the address bar:

```text
\\wsl$\Ubuntu\home\<your-name>\yudx-klipper\Virtual Testing\real_host
```

Replace `<your-name>` with your Linux username. Right-click `printer.cfg` →
**Open with** → **Notepad**.

### On Linux

You can use a text editor such as `nano`, or open the file from
your file manager. If you need exact key presses for your editor, use
[Getting help](GETTING_HELP.md) and say which editor you have.

---

## Step 4 — Delete the clashing blocks

A "block" starts with a line in square brackets, like `[extruder]`, and ends
just before the next line that also starts with `[`.

For **every** section name the report printed in Step 2:

1. Scroll to that `[name]` line in Notepad.
2. Click at the start of that line.
3. Hold down **Shift** and click at the start of the next `[name]` line.
4. Press **Delete**.

That removes the whole block. Do this one block at a time, then save with
**Ctrl + S**.

Also remove these even if the report did not list them, because they do the
same job as our files:

- old `START_PRINT` and `END_PRINT` macros
- `T0`, `T1`, `T2` … up to the number of tools the stock printer had
- `PAUSE`, `RESUME`, `CANCEL_PRINT`
- `CLEAN_NOZZLE`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`
- the stock toolhead MCU section and any `extra_mcu:` pin lines (SV08 has this)
- the old `[probe]` section

**Keep** all motion settings: `[printer]`, steppers, bed heater, endstops,
`QUAD_GANTRY_LEVEL` or `Z_TILT_ADJUST`, `BED_MESH_CALIBRATE`,
`[virtual_sdcard]`, `[pause_resume]`, display and electronics fans.

For `[save_variables]`, keep only one: either yours or ours. If you keep yours,
delete the block from our `00_config.cfg`.

More detail for specific printers:

- [SV08 example](../../conversion/sv08.md)
- [Voron example](../../conversion/voron.md)
- [Generic conversion guide](../../conversion/README.md)

---

## Step 5 — Add the include line

Scroll to the **very bottom** of the copied `printer.cfg`, click at the end,
press Enter to make a new line, and type exactly:

```ini
[include ../generated/*.cfg]
```

Press **Ctrl + S** to save.

This line makes Klipper read the test copies of our files that Test 1 created.
If you changed anything in `toolchanger/`, run `prepare.py` again (Test 1,
Step B8) before continuing.

---

## Step 6 — Create the test script

In the same folder, make a new text file called `yudx.test`.

### On Windows

Right-click in the folder → **New** → **Text Document** → name
it `yudx.test`. Open it in Notepad and paste:

```text
DICTIONARY stm32f103.dict Hydra=stm32f446.dict toolhead=rp2040.dict
CONFIG printer.cfg
TEST_DOCK TOOL=0 DRY=1
CHANGE_TOOL TOOL=1
PAUSE
RESUME
CANCEL_PRINT
```

Save with **Ctrl + S**.

The first line says which pretend boards to use. Change the first name if your
mainboard is not STM32F103:

- BTT Octopus or Hydra-style board → `stm32f446.dict`
- SV08 mainboard → `stm32f103.dict`

If testing **direct wiring** without a Fly Lite board, remove
`toolhead=rp2040.dict` from that first line.

---

## Step 7 — Run Test 3

Copy this whole line, paste it into the terminal, press Enter, and wait:

```bash
~/klippy-env/bin/python scripts/test_klippy.py -d "$HOME/yudx-klipper/Virtual Testing/dict" "$HOME/yudx-klipper/Virtual Testing/real_host/yudx.test" -v
```

### Success

The last lines include:

```text
All 1 test cases passed
```

### Failure

You will see the exact line that still needs fixing. Copy all the text and
follow [Getting help](GETTING_HELP.md) to report it on GitHub.

## What this proves

It proves the configuration files work together. It does not prove the printer
will heat, move or dock correctly. Those checks need the real machine.

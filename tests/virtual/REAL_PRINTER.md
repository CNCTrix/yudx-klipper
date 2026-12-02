# Test 3 — Add our files to a real printer setup

This is the test that most resembles what a real person does: take a working
printer configuration, remove the stock single-tool parts, and add our YUDX
files.

You need the same Linux setup as Test 1. If Test 1 worked, you are ready.

## Step 1 — Pick a starting config

Choose one:

- one of the ready-made snapshots in `tests/virtual/examples/`
- or your own files from `tests/virtual/my_printer/`

Make a **copy** into this folder:

```text
tests/virtual/real_host/
```

If the folder does not exist, create it. Everything you edit in `real_host/` is
a copy — the original stock snapshot or your own downloaded files stay safe.

Example using Linux commands:

```bash
cd ~/yudx-klipper
mkdir -p tests/virtual/real_host
cp -r tests/virtual/examples/voron2_octopus/* tests/virtual/real_host/
```

Replace `voron2_octopus` with `trident_octopus` or `sv08`, or copy from
`my_printer/config/` instead.

## Step 2 — See what clashes

Type:

```bash
python tests/virtual/check_conflicts.py tests/virtual/real_host
```

You will see a list like this:

```text
Sections defined by both your config and this package:
  [extruder]  yours: printer.cfg  package: tool_0.cfg
  [fan]       yours: printer.cfg  package: 00_config.cfg
  [probe]     yours: printer.cfg  package: 00_config.cfg
```

This is just reporting. It changes nothing. Each listed item is something that
must be dealt with in your copied `printer.cfg`.

## Step 3 — Edit the copy

Open `tests/virtual/real_host/printer.cfg` in a text editor (Notepad is fine).

For **each** section the report listed, delete that whole block from the copy.
A block starts with a line like `[extruder]` and ends when the next `[section]`
starts. Be careful not to delete neighbouring sections.

Also delete or change these common items:

- the old extruder macro and its TMC driver section
- the old `START_PRINT` and `END_PRINT` macros — ours replace them
- `T0`, `T1`, … up to the number of tools the stock printer had
- `PAUSE`, `RESUME`, `CANCEL_PRINT` if your stock macros define them
- `CLEAN_NOZZLE`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`
- the stock toolhead MCU section and its `extra_mcu:` pins, if your printer has
  one (the SV08 does)
- `[probe]` — our package supplies its own Omron probe

**Keep** the printer's motion setup: `[printer]`, X/Y/Z steppers, bed heater,
endstops, `QUAD_GANTRY_LEVEL` or `Z_TILT_ADJUST`, `BED_MESH_CALIBRATE`,
`[virtual_sdcard]`, `[pause_resume]`, display and fan sections that are not
toolhead parts.

For `[save_variables]`, keep exactly one copy. Either keep yours and delete the
one in our `00_config.cfg`, or delete yours and keep ours.

Detailed, printer-specific lists are in:

- [SV08 conversion example](../../conversion/sv08.md)
- [Voron conversion example](../../conversion/voron.md)
- [Generic conversion procedure](../../conversion/README.md)

## Step 4 — Add our files to the copy

At the **bottom** of the copied `printer.cfg`, add exactly this line:

```ini
[include ../generated/*.cfg]
```

This tells Klipper to read the generated copy of our `toolchanger/` files.
Those were made in Test 1 by `prepare.py`. If you changed anything in
`toolchanger/`, run `prepare.py` again before doing this test.

## Step 5 — Make the test script

In `tests/virtual/real_host/`, make a new text file called `yudx.test` with
these two lines:

```text
DICTIONARY stm32f103.dict Hydra=stm32f446.dict toolhead=rp2040.dict
CONFIG printer.cfg
```

The first line says which pretend boards to use. Change the first name if your
printer's mainboard is not STM32F103:

- BTT Octopus / Hydra-style boards → `stm32f446.dict`
- SV08 mainboard → `stm32f103.dict`

If you are testing **direct wiring** with no Fly Lite board, remove
`toolhead=rp2040.dict` from that line.

Below those two lines you can add the same commands as the normal Test 1 script
(`TEST_DOCK TOOL=0 DRY=1`, `CHANGE_TOOL TOOL=1`, `PAUSE`, `RESUME`,
`CANCEL_PRINT`). If you leave them out, the test only checks that the config
loads.

## Step 6 — Run it

```bash
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py -d ~/yudx-klipper/tests/virtual/dict ~/yudx-klipper/tests/virtual/real_host/yudx.test -v
```

`All 1 test cases passed` means our files loaded cleanly on top of that printer
config. An error message points to the exact line that still needs fixing.

## Step 7 — What this proves

It proves the **configuration** works together. It does not prove the printer
will heat, move or dock correctly. Those checks need the real machine and are
covered by the commissioning steps in the main README.

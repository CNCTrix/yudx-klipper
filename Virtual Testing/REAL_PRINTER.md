# Test 3 — adding the package to a real printer config

Answers one question: **will our files load when they are added to an existing
printer configuration?** No hardware is involved.

Work on a copy. Use the same paste-and-Enter conventions as [Test 1](README.md).

## 1 — Start from an example, or your own files

```bash
cd ~/yudx-klipper
mkdir -p "Virtual Testing/real_host"
ls "Virtual Testing/examples"
cp -r "Virtual Testing/examples/<sample>/"* "Virtual Testing/real_host/"
```

Each folder under `examples/` is one stock config, kept as a sample. Use your
own files when you have them:

```bash
cp -r "Printer Config Converter/my_printer/"* "Virtual Testing/real_host/"
```

## 2 — List the clashing sections

```bash
python "Printer Config Converter/check_conflicts.py" "Virtual Testing/real_host"
```

It only reports; nothing is changed. It prints the sections that both your
config and the package define, for example:

```text
Sections defined by both your config and this package:
  [extruder]  yours: printer.cfg  package: tool_0.cfg
  [fan]       yours: printer.cfg  package: 00_config.cfg
  [probe]     yours: printer.cfg  package: 00_config.cfg
```

## 3 — Remove those sections from `printer.cfg`

Open `Virtual Testing/real_host/printer.cfg` in an editor (Notepad is fine:
`\\wsl$\Ubuntu\home\<your-name>\yudx-klipper\Virtual Testing\real_host`).

A block starts at a line like `[extruder]` and ends just before the next line
that starts with `[`. Delete each block the report listed, saving as you go.

Also remove these, because the package does the same job:

- old `START_PRINT` / `END_PRINT` macros, and `T0`, `T1`, `T2` … macros
- `PAUSE`, `RESUME`, `CANCEL_PRINT`, `CLEAN_NOZZLE`, `LOAD_FILAMENT`,
  `UNLOAD_FILAMENT`
- the old `[probe]` section
- the stock toolhead MCU section, whatever it is called (`extra_mcu`, `EBBCan`
  or another name), and every pin line that names it

**Keep** `[printer]`, the steppers, bed heater, endstops, `QUAD_GANTRY_LEVEL` /
`Z_TILT_ADJUST`, bed mesh, `[virtual_sdcard]`, `[pause_resume]`, the display and
the electronics fans. Keep only one `[save_variables]` block — if you keep
yours, delete ours from `00_config.cfg`.

Then read the worked example that matches your printer: [prebuilt with a
toolhead board](../conversion/prebuilt-printer.md) or [one mainboard](../conversion/single-board-printer.md),
plus the [general conversion guide](../conversion/README.md).

## 4 — Point Klipper at the test copies

At the very bottom of the copied `printer.cfg`, add:

```ini
[include ../generated/*.cfg]
```

That is the folder `prepare.py` built in Test 1. If you changed anything under
`toolchanger/`, run `python "Virtual Testing/prepare.py"` again first.

## 5 — Add the test script

Create `Virtual Testing/real_host/yudx.test` containing:

```text
DICTIONARY stm32f103.dict Hydra=stm32f446.dict toolhead=rp2040.dict
CONFIG printer.cfg
TEST_DOCK TOOL=0 DRY=1
CHANGE_TOOL TOOL=1
PAUSE
RESUME
CANCEL_PRINT
```

The first line names the pretend boards: `stm32f446.dict` for an STM32F446
mainboard, `stm32f103.dict` for an STM32F103. The chip is what matters, not the
brand: read it from the firmware you built. Drop `toolhead=rp2040.dict` if the
machine is wired directly, without a toolhead board.

`CHANGE_TOOL` is refused until the dock row is saved, so add
`SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40` (your real numbers) above it if the
test stops with "dock is not calibrated". A frame-mounted row also needs the Z;
leave it out only with `variable_dock_mount: 'flying_gantry'`, where the docks
move with the gantry. Without a height a frame-mounted row stops with "dock
height is not set", and that is the safety catch working.

## 6 — Run it

```bash
~/klippy-env/bin/python ~/klipper/scripts/test_klippy.py -d "$HOME/yudx-klipper/Virtual Testing/dict" "$HOME/yudx-klipper/Virtual Testing/real_host/yudx.test" -v
```

Success is `All 1 test cases passed`. On failure, copy the full output and see
[Troubleshooting](../docs/troubleshooting.md).

## What this proves

That the files load together with a real printer configuration. It does not
prove the machine heats, moves or docks correctly — that needs the hardware.

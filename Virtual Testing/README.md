# Test 1 — the virtual Klipper check

Builds three pretend board descriptions and runs the toolchanger macros against
them. No heat, no motors, no wiring, no USB path, no CAN link and no fuse limits
are tested — it proves the config loads and the macros run.

It loads eight machine shapes, not one: AB (two XY motors) and AWD (four), on a
flying gantry (`[quad_gantry_level]`) or a fixed gantry leveling by `[z_tilt]`,
`[bed_mesh]`, `[screws_tilt_adjust]` or nothing at all. `variants.py` derives them
from `printer.cfg`, and CI runs the same test against each; a failure names the
shape it belongs to. The package itself is identical in all eight.

Every case runs two scripts: `run.test`, a copy of `yudx.test`, for the macros
(dock row, tool change, pause and resume, the LED call and its saved colour, the
power report) and `heat.test` for the heating scheduler (its queue, each layout's ramp cap: two on
Hydra and two boards (four heaters) on Micro 4, and the release of a waiting tool). The runs cover the heater layouts, the carriage
wiring, the tool count, the part fans, the board table, the dock mounting, the
build area, the motion and eight machine shapes.

There are three tests in this folder: this one, [Test 2](DOCKER_UI.md) (the
Mainsail web page) and [Test 3](REAL_PRINTER.md) (your own printer config). If
something fails, see [Troubleshooting](../docs/troubleshooting.md).

## What this proves, and what it does not

Klipper is the only program that reads the toolchanger files. Moonraker starts
Klipper, and Mainsail and Fluidd read what Moonraker reports, so a clean load
here is what all three need from this package; none of them parses these
files. The web page itself is [Test 2](DOCKER_UI.md), which needs Docker.

A green run proves that every section, pin name, macro and Jinja expression
loads and that the macro commands run in the simulator. It does **not** prove:

- that a heater heats, a thermistor reads, a motor moves or a dock latches;
- that a USB path, the Fly Tool-Lite's CAN ID, a 120 ohm terminator or a wire
  is right on your machine;
- that an LED lights, or that its colour is the one you see;
- that a power budget is safe, because the simulator draws no current.

Those are the stages in [docs/validation.md](../docs/validation.md). A green
run makes them safe to start; it never replaces them.

## Before you start

You need a Linux terminal. On Windows 11, run
`wsl --install -d Ubuntu-24.04` in PowerShell as administrator, restart, then
open **Ubuntu** from the Start menu.

Paste in the terminal with **Ctrl + Shift + V** (Ubuntu) or right-click →
**Paste** (PowerShell, WSL). Press **Enter** after every command and wait for
the prompt to come back before pasting the next one. `sudo` may ask for your
password; nothing appears while you type it.

On Debian/Ubuntu, install the build tools once:

```bash
sudo apt update
sudo apt install -y git python3 python3-virtualenv python3-serial make gcc gcc-arm-none-eabi libncurses-dev
```

## Set up (once)

```bash
git clone https://github.com/Klipper3d/klipper.git ~/klipper
virtualenv -p python3 ~/klippy-env
~/klippy-env/bin/pip install -r ~/klipper/scripts/klippy-requirements.txt
git clone https://github.com/CNCTrix/yudx-klipper.git ~/yudx-klipper
```

## Build the three pretend boards

Each row is one `make menuconfig` run: select **Enable extra low-level
configuration options**, then the three settings on that row.

| File | Architecture | Processor | Bootloader | Clock | Interface |
|---|---|---|---|---|---|
| `stm32f103.dict` | STM32 | STM32F103 | No bootloader | 8 MHz crystal | USB (PA11/PA12) |
| `stm32f446.dict` | STM32 | STM32F446 | No bootloader | 8 MHz crystal | USB (PA11/PA12) |
| `rp2040.dict` | Raspberry Pi RP2040/RP235x | rp2040 | 16KiB bootloader | — | USB (CAN on the Tool-Lite) |

In the menu: arrows move, **Enter** opens a list, **Space** ticks a box, **Q**
then **Y** saves and quits.

For each board, after setting the menu:

```bash
cd ~/klipper
make clean
make
cp out/klipper.dict "$HOME/yudx-klipper/Virtual Testing/dict/stm32f103.dict"
```

Replace the file name in the last line with `stm32f446.dict` or `rp2040.dict`
for the other two. `make` prints a lot of text for about a minute.

## Run the test

```bash
cd ~/yudx-klipper
python "Virtual Testing/prepare.py"
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py -d "$HOME/yudx-klipper/Virtual Testing/dict" "$HOME/yudx-klipper/Virtual Testing/yudx.test" -v
```

`prepare.py` makes test copies of the config in `generated/` and never edits the
real files. Run it again after changing anything in `toolchanger/`.

## Check every answer, not one printer

The package has to fit any CoreXY or Monolith the builder starts from, so the
virtual check does not pick one machine. `prepare_layouts.py` writes one ready
test copy for every case of `scenarios.py`:

```bash
python "Virtual Testing/prepare_layouts.py" --scenarios --out /tmp/yudx-cases
cd ~/klipper
for t in /tmp/yudx-cases/*/*.test; do
  echo "$t"
  ~/klippy-env/bin/python scripts/test_klippy.py     -d "$HOME/yudx-klipper/Virtual Testing/dict" "$t" -v || echo "FAILED: $t"
done
```

Each case has two scripts. `run.test` (a copy of `yudx.test`) runs the macros:
dock row, tool change, pause and resume, the LED call and the power report. `heat.test` runs the
heating scheduler: its queue, each layout's ramp cap, and the release of a
waiting tool on the Hydra copy. A case only passes when both load and run.

`--scenarios` (40 cases) covers the nine answers `configure.py` asks for: the
heater layout, the carriage answer, the tool count, the part-fan count, the
mainboard table, the dock mounting, the build area, the motion, and the
machine shape (`variants.py`). A full cross product is 15,360 copies, more
than anyone can load, so the list keeps every PAIR of answers instead: each
answer meets every other answer in at least one case. A fault that needs two
answers at once is still found. Every case loads the machine shape it names,
so AB and AWD and all four leveling sections are in the run.

`--tools N` and `--toolhead-board tool-lite|none` write one case. `--matrix`
writes the layout cases: two layouts, two carriage answers and five tool counts,
20 today. Every heater board is on USB; the carriage answer adds the Fly
Tool-Lite's CAN block or drops the carriage MCU entirely.
On direct wiring the carriage has no board, so the copy puts its pins on the
test mainboard. `own` needs a file that names your boards and pins, like
`mcu/own-example.json`, passed as `--own-boards`; without it `configure.py`
stops and points at `mcu/`. The copies go to a folder you name, so the
repository stays clean.

Success is the last line reading:

```text
All 1 test cases passed
```

Anything else is a real failure of the config: copy the full output and see
[Troubleshooting](../docs/troubleshooting.md).

## Next

- [Test 2 — the Mainsail web page](DOCKER_UI.md)
- [Test 3 — your own printer config](REAL_PRINTER.md)
- [Where to put your own files](../Printer%20Config%20Converter/my_printer/README.md)

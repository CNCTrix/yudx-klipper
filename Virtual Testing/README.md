# Test 1 — the virtual Klipper check

Builds three pretend board descriptions and runs the toolchanger macros against
them. No heat, no motors, no wiring, no CAN bus and no fuse limits are tested —
it proves the config loads and the macros run.

It loads eight machine shapes, not one: AB (two XY motors) and AWD (four), on a
flying gantry (`[quad_gantry_level]`) or a fixed gantry leveling by `[z_tilt]`,
`[bed_mesh]`, `[screws_tilt_adjust]` or nothing at all. `variants.py` derives them
from `printer.cfg`, and CI runs the same test against each; a failure names the
shape it belongs to. The package itself is identical in all eight.

There are three tests in this folder: this one, [Test 2](DOCKER_UI.md) (the
Mainsail web page) and [Test 3](REAL_PRINTER.md) (your own printer config). If
something fails, follow [Getting help](GETTING_HELP.md).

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
| `stm32f446.dict` | STM32 | STM32F446 | No bootloader | 8 MHz crystal | CAN bus |
| `rp2040.dict` | Raspberry Pi RP2040/RP235x | rp2040 | 16KiB bootloader | — | CAN bus |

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
~/klippy-env/bin/python scripts/test_klippy.py -d "$HOME/yudx-klipper/Virtual Testing/dict" "$HOME/yudx-klipper/Virtual Testing/yudx.test" -v
```

`prepare.py` makes test copies of the config in `generated/` and never edits the
real files. Run it again after changing anything in `toolchanger/`.

## Check every heater layout

`prepare_layouts.py` runs `configure.py` once per `--heater-board` answer and
leaves a ready test copy for each layout:

```bash
python "Virtual Testing/prepare_layouts.py"
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py     -d "$HOME/yudx-klipper/Virtual Testing/dict" /tmp/yudx-layouts/micro4/run.test -v
```

`--tools N` and `--interface MODE` write one case. `--matrix` writes all 60:
three layouts, four carriage wiring modes (CAN, USB, mixed and direct) and five
tool counts (4 to 8). On direct wiring the carriage has no board, so the copy
puts its pins on the test mainboard (STM32F103). `own` has no copy:
`configure.py` stops and points at `mcu/`. The copies go to the system temp
folder, so the repository stays clean.

To run a whole matrix:

```bash
for t in /tmp/yudx-cases/*/run.test; do
  ~/klippy-env/bin/python scripts/test_klippy.py       -d "$HOME/yudx-klipper/Virtual Testing/dict" "$t" -v || echo "FAILED: $t"
done
```

Success is the last line reading:

```text
All 1 test cases passed
```

Anything else is a real failure of the config: copy the full output and follow
[Getting help](GETTING_HELP.md).

## Next

- [Test 2 — the Mainsail web page](DOCKER_UI.md)
- [Test 3 — your own printer config](REAL_PRINTER.md)
- [Where to put your own files](../Printer%20Config%20Converter/my_printer/README.md)

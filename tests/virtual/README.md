# Virtual Klipper test harness

This folder lets you check that the YUDX config **loads** and that the main
macros **run without errors**, without a printer or a YUDX changer attached.

It uses Klipper's own `test_klippy.py` harness. Klippy runs against three
simulated MCUs described by "data dictionaries" instead of real hardware.

There are three virtual tests in this folder:

1. **`README.md`** (this file) — load our config and run the macros.
2. **`DOCKER_UI.md`** — run Moonraker + Mainsail to check the web UI side.
3. **`REAL_PRINTER.md`** — add the package on top of a copy of an existing
   printer config, to check integration and conflicts. `check_conflicts.py`
   reports section/macro clashes before you run that test.

**This test runs on a separate Linux machine — an old laptop is ideal.** It
does **not** touch any real printer, host or hardware. No Moonraker, Mainsail
or Klipper service is needed, and nothing is flashed. Only the Klipper host
source, a Python virtual environment and three generated data dictionaries are
required.

The three simulated MCUs are generic examples used by the test config: a
motion mainboard (`[mcu]`), a Hydra (`[mcu Hydra]`) and a toolhead board
(`[mcu toolhead]`). The specific board types below are just the ones chosen
for the example dictionaries; they are not requirements for this test.

## What about Mainsail, Fluidd and Moonraker?

This harness tests **Klippy only**. It does not start Moonraker or a web UI,
so it cannot show you web-interface errors directly.

- Most of the errors you would see in Mainsail/Fluidd come from Klippy failing
  to load a config — duplicate sections, bad pins, broken macros. That is
  exactly what this harness checks. If it passes here, Klippy will load on a
  real host with the same config, provided the real pins and MCUs match.
- Moonraker-specific errors come from `moonraker.conf`. This package only
  supplies `optional/spoolman_moonraker.conf.example` (the `[spoolman]`
  section). Nothing else here changes Moonraker, so there is very little to
  conflict with.
- If you also want to click around a web UI, that is a **separate** tool: the
  `mainsail-crew/virtual-klipper-printer` Docker container runs a fake Klipper
  + Moonraker + Mainsail. It uses its own simulated AVR MCU and its own base
  config, so it will not validate these config files unless you copy them in
  and adapt them. It is useful for UI/console behaviour, not for our config.

## What this tests, and what it does not

| Tested | Not tested |
|---|---|
| Config file parsing and section conflicts | Real temperature readings or heater power |
| Jinja/gcode macro expansion and syntax | 120 W fuse behaviour |
| `TEST_DOCK`, `CHANGE_TOOL`, `PAUSE`, `RESUME`, `CANCEL_PRINT` | Gear mechanics, docking, one-way bearing |
| Spoolman macro calls (structure only) | Moonraker/Spoolman actually running |
| Per-tool save_variables paths | CAN bus, UUIDs, wiring |
| `HEAT_STATUS` / `_TCH_POWER_STATUS` formatting | Real timing of preheat and scheduler ticks |

`START_PRINT` is deliberately **not** in the test sequence: it calls
`TEMPERATURE_WAIT`, which never completes against simulated heaters.

## 1. Set up the laptop (or a Linux VM / WSL2)

Use Ubuntu or Debian on the laptop. No printer, USB cable or MCU is needed.

```bash
sudo apt update
sudo apt install -y git python3 python3-virtualenv python3-serial make gcc \
                    libncurses-dev

# Klipper host source only - no service, no firmware flashing
git clone https://github.com/Klipper3d/klipper.git ~/klipper

# Python environment for klippy
virtualenv -p python3 ~/klippy-env
~/klippy-env/bin/pip install -r ~/klipper/scripts/klippy-requirements.txt
```

Copy this repository to the laptop as well (USB stick, `scp`, or clone it):

```bash
git clone https://github.com/CNCTrix/yudx-klipper.git ~/yudx-klipper
```

### On a Windows 11 PC (WSL2)

Klipper's test harness is Linux software, so on Windows 11 run it inside
**Windows Subsystem for Linux 2**. No physical printer or Klipper host is
involved.

In **PowerShell as Administrator** on the Windows PC:

```powershell
wsl --install -d Ubuntu-24.04
```

Reboot if prompted. Launch **Ubuntu** from the Start menu and create a Linux
username/password when asked. Then, inside that Ubuntu terminal, run the same
setup commands as above:

```bash
sudo apt update
sudo apt install -y git python3 python3-virtualenv python3-serial make gcc libncurses-dev

git clone https://github.com/Klipper3d/klipper.git ~/klipper
virtualenv -p python3 ~/klippy-env
~/klippy-env/bin/pip install -r ~/klipper/scripts/klippy-requirements.txt

git clone https://github.com/CNCTrix/yudx-klipper.git ~/yudx-klipper
```

Then follow sections 2–4 unchanged (dictionary generation, `prepare.py`,
`test_klippy.py`).

**Important:** keep both repositories inside the WSL Linux home directory
(`~/klipper`, `~/yudx-klipper`). Do not clone them under `/mnt/c/...` —
Windows filesystems are case-insensitive and much slower for this work. You
can still open the files from Windows via `\\wsl$\Ubuntu\home\<your-user>\yudx-klipper`
in File Explorer or VS Code's Remote-WSL extension.

## 2. Generate the three MCU data dictionaries

Run these on the **laptop**, from the Klipper source directory:

```bash
cd ~/klipper
mkdir -p ~/yudx-klipper/tests/virtual/dict

# 1) Example motion mainboard: STM32F103  (becomes the default [mcu])
make menuconfig
#   [*] Enable extra low-level configuration options
#   Micro-controller Architecture: STMicroelectronics STM32
#   Processor model: STM32F103
#   Bootloader offset: No bootloader
#   Clock Reference: 8 MHz crystal
#   Communication interface: USB (on PA11/PA12)
make clean && make
cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/stm32f103.dict
make clean

# 2) Hydra: STM32F446  (becomes [mcu Hydra])
make menuconfig
#   Architecture: STMicroelectronics STM32
#   Processor model: STM32F446
#   Bootloader offset: No bootloader (fine for a dictionary)
#   Clock Reference: 8 MHz crystal
#   Communication interface: CAN bus (or USB - either is fine here)
make clean && make
cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/stm32f446.dict
make clean

# 3) Fly Lite toolhead board: RP2040  (becomes [mcu toolhead])
make menuconfig
#   Architecture: Raspberry Pi RP2040/RP235x
#   Processor model: rp2040
#   Bootloader offset: 16KiB bootloader
#   Communication interface: CAN bus
make clean && make
cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/rp2040.dict
make clean
```

The exact bootloader/communication choices do not matter for a dictionary —
they only affect the generated pin list. Do **not** flash anything.

## 3. Prepare the toolchanger config

`prepare.py` copies `toolchanger/*.cfg` into `generated/` and substitutes test
values so Klipper never sees an invalid placeholder:

- CAN UUIDs → `serial: /dev/null`
- `toolhead:__E_STEP_PIN__` etc. → real Fly Lite pins (`gpio24`, `gpio23`,
  `gpio29`, `gpio25`)
- fans and probe → `gpio13`, `gpio14`, `gpio22`
- `min_extrude_temp: 170` → `0`, so `CHANGE_TOOL` never waits for a hotend

Your real config files are never modified. Re-run this after any change in
`toolchanger/`.

```bash
cd ~/yudx-klipper
python tests/virtual/prepare.py
```

## 4. Run the test

```bash
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d ~/yudx-klipper/tests/virtual/dict \
    ~/yudx-klipper/tests/virtual/yudx.test -v
```

`All 1 test cases passed` means the config loaded and every macro in the
sequence ran without raising an error. If it fails, the `-v` flag prints the
Klipper log with the exact line that broke.

To keep the generated files for inspection, add `-k`; output lands in the
Klipper source directory as `_test_.gcode`, `_test_.log` and `_test_output`.

## Why the base config is minimal

`printer.cfg` here is an example CoreXY machine: X/Y/Z plus three extra Z
steppers, a bed, QGL, and plain endstops, using STM32F103-style pin names so
the example dictionary can satisfy them. It deliberately leaves out everything
our package owns (`[extruder]`, the seven other extruders, `[fan]`,
`hotend_fan`, `[probe]`, `[save_variables]`) to avoid duplicate-section errors.

If you want the test to use a specific machine's motion settings, copy that
machine's `printer.cfg` into this folder, remove those conflicting sections and
any extra macros, then keep the `[include generated/*.cfg]` line at the end.
No particular printer is assumed.

## Multiple MCU dictionaries

Klipper names an extra MCU from its section header:

| Section | MCU name | Dictionary argument |
|---|---|---|
| `[mcu]` | `mcu` | first path on `DICTIONARY` line |
| `[mcu Hydra]` | `Hydra` | `Hydra=stm32f446.dict` |
| `[mcu toolhead]` | `toolhead` | `toolhead=rp2040.dict` |

The machine running the test is the host, not an MCU, so it needs no
dictionary. No physical printer or host is part of this test.

## The USB-to-CAN adapters (BTT U2C / Mellow FLY-UTOC-1)

These **do contain a microcontroller** — the FLY-UTOC-1 uses an
STM32F072/APM32F072, and the U2C is a similar dedicated bridge chip — but it
runs **bridge firmware, not Klipper**. From Klipper's point of view the
adapter is not an MCU:

- There is **no `[mcu ...]` section** for it in `printer.cfg`.
- It needs **no data dictionary** in this test.
- On a real machine it appears to Linux as a CAN interface (`can0`), and the
  Klipper MCUs on the bus (`Hydra`, `toolhead`) carry the `[mcu]` sections.

The virtual harness does not simulate a CAN bus at all. It bypasses the bus by
giving the Hydra and toolhead MCUs `serial: /dev/null` plus dictionaries, so
the U2C/UTOC is invisible to this test. Nothing needs to be added to
`printer.cfg`, `yudx.test` or the dictionary list for it.

What also cannot be tested virtually: `canbus_query.py can0`, UUID discovery,
bus termination (the 60 Ω check) and the UTOC's 12–24 V power distribution.
Those need the real adapter, a real CAN bus and the real boards. See
[`wiring/README.md`](../../wiring/README.md) for that side of the setup.

## Adding more checks

Edit `yudx.test` and add any command that does not block on a real sensor or
temperature. Good candidates: `TOOLCHANGER_STATUS`, `SET_WIPE_POS TOOL=0
X=20 Y=10`, `SET_TOOL_SPOOL TOOL=0 ID=1`, `RESET_TOOL_STATE`, `COOL_ALL`.

Avoid `G28`, `PROBE_CALIBRATE`, `PRIME_LINES`, `M109`/`M190`, and anything that
waits for a heater or endstop — those need real hardware.

# Virtual tests — start here

This folder has **three tests**. They run without a printer and without any
YUDX hardware. Work through them in order.

| # | Guide | What it checks | What it needs |
|---|---|---|---|
| **Test 1** | [README.md](README.md) (this file) | Do our config files load, and do the macros run without errors? | A Linux shell (native Linux, VM, or Windows WSL2) |
| **Test 2** | [DOCKER_UI.md](DOCKER_UI.md) | Do Moonraker and Mainsail start, connect and accept console commands? | Docker Desktop (Windows) or Docker (Linux) |
| **Test 3** | [REAL_PRINTER.md](REAL_PRINTER.md) | Can our package be added on top of an existing printer config? | Test 1 setup, plus a copy of a real printer config |

If you are converting an existing printer, the loop is:

```
stock config (before)  ->  conversion/ guide (how)  ->  Test 3 (verify)
```

Stock config snapshots for three printers are in [examples/](examples/SOURCES.md).

---

## Step 1 — Get a Linux environment

Klipper's test harness is Linux software. Choose **one** of these options.

### Option A — Linux computer or VM

Use Ubuntu or Debian. Install the prerequisites:

```bash
sudo apt update
sudo apt install -y git python3 python3-virtualenv python3-serial make gcc libncurses-dev
```

### Option B — Windows 11 with WSL2

In **PowerShell as Administrator**:

```powershell
wsl --install -d Ubuntu-24.04
```

Reboot if asked, open **Ubuntu** from the Start menu and create a Linux
username/password. Inside that Ubuntu terminal, run the same command as
Option A:

```bash
sudo apt update
sudo apt install -y git python3 python3-virtualenv python3-serial make gcc libncurses-dev
```

### Steps common to both options

Clone Klipper and this repository **inside the Linux home directory**, not
under `/mnt/c/...` on Windows (that filesystem is case-insensitive and slow):

```bash
git clone https://github.com/Klipper3d/klipper.git ~/klipper
virtualenv -p python3 ~/klippy-env
~/klippy-env/bin/pip install -r ~/klipper/scripts/klippy-requirements.txt

git clone https://github.com/CNCTrix/yudx-klipper.git ~/yudx-klipper
```

You can open these files from Windows at
`\\wsl$\Ubuntu\home\<your-user>\yudx-klipper`, or with VS Code's Remote-WSL
extension.

No printer, USB cable, Moonraker service or firmware flashing is needed for
Test 1.

---

## Test 1 — Klippy config and macro check

### 1. Generate three MCU data dictionaries

A "dictionary" describes a simulated microcontroller. Compile one for each
board type; nothing is flashed.

```bash
cd ~/klipper
mkdir -p ~/yudx-klipper/tests/virtual/dict

# Mainboard example: STM32F103
make menuconfig
#   [*] Enable extra low-level configuration options
#   Architecture: STMicroelectronics STM32
#   Processor: STM32F103
#   Bootloader: No bootloader
#   Clock: 8 MHz crystal
#   Communication: USB (on PA11/PA12)
make clean && make
cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/stm32f103.dict
make clean

# Hydra: STM32F446
make menuconfig
#   Architecture: STMicroelectronics STM32
#   Processor: STM32F446
#   Bootloader: No bootloader (fine for a dictionary)
#   Clock: 8 MHz crystal
#   Communication: CAN bus or USB
make clean && make
cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/stm32f446.dict
make clean

# Toolhead board: RP2040
make menuconfig
#   Architecture: Raspberry Pi RP2040/RP235x
#   Processor: rp2040
#   Bootloader: 16KiB bootloader
#   Communication: CAN bus
make clean && make
cp out/klipper.dict ~/yudx-klipper/tests/virtual/dict/rp2040.dict
make clean
```

The exact communication/bootloader choices do not matter for a dictionary;
they only affect which pins are listed.

### 2. Prepare the toolchanger config

`prepare.py` copies `toolchanger/*.cfg` into `generated/` and substitutes test
values: CAN MCUs become `serial: /dev/null`, toolhead placeholders become real
Fly Lite pin names, and `min_extrude_temp` becomes 0 so no macro waits for a
hotend. Your real config files are never modified.

```bash
cd ~/yudx-klipper
python tests/virtual/prepare.py
```

Re-run this after any change under `toolchanger/`.

### 3. Run the test

```bash
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d ~/yudx-klipper/tests/virtual/dict \
    ~/yudx-klipper/tests/virtual/yudx.test -v
```

`All 1 test cases passed` means the config loaded and every macro in the
sequence ran without an error. A failure prints the exact offending line.
Add `-k` to keep `_test_.log` and the other generated files for inspection.

### What Test 1 does not cover

Real temperatures, heaters, motors, endstops, CAN bus, fuse limits, gear and
dock mechanics, or timing. It does not start Moonraker or a web UI.

---

## Using your own printer's config

This is the most useful check if you are converting a machine. Put your real
config files into [`my_printer/`](my_printer/README.md) — that folder has its
own step-by-step instructions for downloading them from your host and running
the conflict report. Then continue with Test 3.

---

## Test 2 — Moonraker and Mainsail UI

See [DOCKER_UI.md](DOCKER_UI.md). It runs a simulated Klipper + Moonraker in
Docker, adds Mainsail, and gives you a browser console at
`http://localhost:8081`. It validates the web UI stack, not our config files.

## Test 3 — Integration with an existing printer config

See [REAL_PRINTER.md](REAL_PRINTER.md). It takes a stock config (your own, or
one of the bundled examples), removes the conflicting sections, adds the
toolchanger include, and runs `test_klippy.py` against the result.

---

## Summary of limitations

Together the three tests cover the software sides: Klippy config/macros,
Moonraker/Mainsail, and integration with a real-world config. None of them
tests physical hardware: wiring, power, heaters, thermistors, probe, docking,
nozzle offsets, extrusion calibration or tool-change speed. Those remain the
commissioning steps in the main README.

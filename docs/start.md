# Pick your build

Two choices decide what you build:

| Choice | Options | What it changes |
|--------|---------|-----------------|
| **Heater board** | Hydra, four Fly Micro 4 boards, or your own outputs | Heater power distribution, fuse size |
| **Carriage board** | Nothing (direct wiring), or Fly Tool-Lite CAN | Wiring, CAN adapter |

Find your row below, then follow the steps:

| # | Heater board | Carriage board | Command |
|---|-----------|---------------|---------|
| 1 | Your own outputs | Nothing | `--heater-board own --toolhead-board none` |
| 2 | Your own outputs | Fly Tool-Lite CAN | `--heater-board own --toolhead-board tool-lite` |
| 3 | Hydra | Nothing | `--build a` |
| 4 | Hydra | Fly Tool-Lite CAN | `--build b` |
| 5 | Four Fly Micro 4 boards | Nothing | `--heater-board micro4 --toolhead-board none` |
| 6 | Four Fly Micro 4 boards | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite` |

---

## Before you run configure.py

**Fuse each board.** Every heater board gets its own fused 24V branch:

| Board type | Fuse per board |
|------------|----------------|
| Micro-4 | 7.5A or 10A |
| Hydra | 5A (factory, shared by all 8 heaters) |

**Check your PSU.** Add up the heater watts (8 × 48W = 384W max) plus bed, motors, fans. Size your PSU accordingly — see [wiring/README.md](../wiring/README.md#psu-sizing-retrofit-vs-new-build) for full power calculations including AC vs DC bed heater.

## One command

```bash
# Examples - pick your row from the table above:
python configure.py --out ~/yudx-build --build a      # Hydra, direct wiring
python configure.py --out ~/yudx-build --build b \      # Hydra + Tool-Lite CAN
  --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_AAAAAAAA-if00 \
  --toolhead 0123456789ab

python configure.py --out ~/yudx-build --heater-board micro4 \   # Four Micro-4 boards
  --toolhead-board none

python configure.py --out ~/yudx-build --heater-board micro4 \   # Four Micro-4 + Tool-Lite
  --toolhead-board tool-lite --toolhead 0123456789ab

python configure.py --out ~/yudx-build --heater-board own \      # Your own outputs
  --own-boards my-boards.json --toolhead-board tool-lite
```

Add `--kinematics monolith`, `--dock-style fixed`, `--dock-x 10 --dock-y 200 --pitch 40` as needed for your machine.

## The seven pins

`configure.py` will tell you which pins are still missing (blanks like `__PROBE_PIN__`). Fill them in:

```bash
make flash FLASH_DEVICE=/dev/serial/by-id/usb-katapult_rp2040_AAAAAAAA-if00
```

For the four-board set:

```bash
pip install pyserial
```

- **First board:** plug in only that board, read its `/dev/serial/by-id/...` path, write it down next to its board name (HOTEND_1_2, HOTEND_3_4, HOTEND_5_6, HOTEND_7_8)
- **Repeat** for each board, one at a time
- **Check:** plug all four in at once — `ls /dev/serial/by-id/` should show exactly four paths. Unplug one board — exactly one line should disappear. That confirms no two paths are the same.
- **The Fly Tool-Lite:** connect the CAN bridge, run `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` — one UUID appears.

### Step 3 — Write down all IDs

Write down every serial ID and CAN UUID. You'll need them in Step 4.

---

## Step 4 — Download and install the settings

Download the release zip:

https://github.com/CNCTrix/yudx-klipper/releases/latest

Extract it. Inside is `toolchanger/` — that's the settings.

In Mainsail/Fluidd, go to Machine → Configuration, click **Create folder**, name it `toolchanger`, upload everything from the `toolchanger` folder.

Click your own `printer.cfg`, click **Edit**, add this line at the bottom:

```ini
[include toolchanger/*.cfg]
```

Click **Save & Restart**. Klipper will not start yet — that's expected, you have blanks to fill next.

---

## Step 4 — Fill in the blanks

In every file in `toolchanger/`, press **Ctrl+F** and search for `__`. Replace every `__NAME__` placeholder:

| What | Where to find it |
|------|------------------|
| `__HYDRA_USB_ID__` | `ls /dev/serial/by-id/` (Hydra only) |
| `__HOTEND_1_2_USB_ID__` | `ls /dev/serial/by-id/` (Micro-4 #1) |
| `__HOTEND_3_4_USB_ID__` | `ls /dev/serial/by-id/` (Micro-4 #2) |
| `__HOTEND_5_6_USB_ID__` | `ls /dev/serial/by-id/` (Micro-4 #3) |
| `__HOTEND_7_8_USB_ID__` | `ls /dev/serial/by-id/` (Micro-4 #4) |
| `__TOOLHEAD_CAN_UUID__` | `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` |
| `__PROBE_PIN__` | Your probe GPIO pin |
| `__PART_FAN_PIN__` | Your part cooling fan GPIO pin |
| `__HOTEND_FAN_PIN__` | Your hotend fan GPIO pin |
| `__E_STEP_PIN__` | Extruder stepper step pin |
| `__E_DIR_PIN__` | Extruder stepper dir pin |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin |
| `__E_UART_PIN__` | Extruder stepper UART pin |

Click **Restart Klipper** when done. It should say `Config Check [OK]`.

---

## Step 5 — Find where the docks are

Home the printer (`G28`). Fit tool T0 into dock 1 by hand. Use the **Move** panel in Mainsail/Fluidd to move X, Y, Z until the tool sits exactly in the dock.

Type in the console:

```
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

Replace the numbers with your measured values. `X` and `Y` are the middle of dock 1. `Z` is the height (skip if your docks ride the gantry). `PITCH` is the distance from dock 1 to dock 2.

You'll get eight lines back, one per tool. Repeat `SET_DOCK TOOL=n X=.. Y=..` for any dock that's slightly off.

---

## Step 6 — Check per-printer values

See [verify.md](verify.md) — check pins, stop positions, temperatures before flashing heaters.

---

## Step 7 — First tool change (cold)

See [first-change.md](first-change.md). Work through it one dock at a time with your hand near the stop button.

---

## Step 8 — Measure heating

See [validation.md](validation.md). Start all eight hotends, clamp the feed wire, write down the highest current reading. Compare to your fuse ratings (7.5A or 10A per Micro-4 board).

---

## Step 9 — Report back

Report at https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml. Include your printer model, boards, heater ratings, Klipper version (`cd ~/klipper && git describe --tags --always`), build version, what steps you did, and what happened.

Stopping halfway is fine: "it got to the fourth tool and then did this" is a good report.

---

## Things that look like bugs (but aren't)

- **"Dock is not calibrated"** — run `SET_DOCK_ROW` first (step 8)
- **"Dock height is not set"** — re-run `SET_DOCK_ROW` with `Z=..`
- **"Dock row is off the bed"** — save your real row; the shipped values are placeholders
- **Klipper won't start** — you left `__` placeholders; search and replace them all
- **`_TCH_POWER_STATUS` says heaters queued** — only two heat at once by design

---

This page intentionally leaves advanced wiring details to [wiring/README.md](../wiring/README.md) and advanced options to [`configure.py --help`](#).
# Start here

This is the path from a finished machine to a first tool change.

**Prerequisite:** Build the YUDX changer first (mechanical build from [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer)). The changer must move freely by hand before you start.

Nothing in this package has run on a physical printer yet. Your build is the first real test.

---

## What you need

- The YUDX changer built and moving freely by hand
- A web browser on the same network as the printer (Mainsail or Fluidd)
- About two hours for steps 4–12
- A clamp meter rated for at least 10 A (step 11)
- Your printer already working under Klipper

## The twelve steps

| Step | What you do | Time |
|------|-------------|------|
| 1 | Wire the boards (power off) | ~30 min |
| 2 | Flash the boards, write down their IDs | ~20 min |
| 3 | Download and install the settings | 5 min |
| 4 | Fill in the blanks (device IDs, pin numbers) | 10 min |
| 5 | Find where the docks are | 30 min |
| 6 | Check per-printer values | 10 min |
| 7 | First tool change (cold) | 10 min |
| 8 | Measure heating | 30 min |
| 9 | Report back | 10 min |

Steps 2–3 (wiring and flashing) take most of a day the first time.

---

## Step 1 — Wire it (power off)

Wire everything **with power off**. See [wiring/README.md](../wiring/README.md) for full details.

Key points:
- Every heater board gets its **own fused 24V branch** from a bus bar
- Four Micro-4 boards → one USB 2.0 hub, one cable per board
- Fly Tool-Lite CAN → one CAN bus line (USB-to-CAN adapter or mainboard CAN port)
- One ground reference only — do not parallel +24V from two supplies

Measure CAN_H to CAN_L with everything off: **~60 Ω** means two terminators (correct); ~120 Ω means one is missing.

---

## Step 2 — Flash the boards and read their IDs

### Step 2a — Get Klipper tool `flash` and `canbus_query`

Install `pyserial` if you haven't:

```bash
pip install pyserial
```

### Step 2b — Flash each Fly Micro-4 board

Flash each Micro-4 with USB firmware (not CAN). Plug in one board at a time:

```bash
cd ~/klipper
make clean && rm -rf .config && make menuconfig
```

In menuconfig: **Raspberry Pi RP2040**, **16KiB bootloader**, **USB serial**, **GPIO pins → gpio8**. Save and exit (`Q`, then `Y`).

```bash
make -j4
```

Flash each board:

```bash
make flash FLASH_DEVICE=/dev/serial/by-id/usb-katapult_rp2040_xxxxxxxx-if00
```

Unplug, plug back in — it now shows as `usb-Klipper_rp2040_...-if00`. Repeat for each board, writing down each board's serial path.

### Step 2c — Flash the Fly Tool-Lite CAN (if using)

Flash with CAN firmware:

```bash
make -j4
make flash FLASH_DEVICE=can0
```

Find its UUID:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

### Step 2d — Write down all IDs

Write down every serial ID and CAN UUID. You'll need them in Step 4.

---

## Step 3 — Download and install the settings

Download the release zip:

https://github.com/CNCTrix/yudx-klipper/releases/latest

Extract it. Inside is `toolchanger/` — that's the settings.

In Mainsail/Fluidd, go to Machine → Configuration, click **Create folder**, name it `toolchanger`, upload everything from the `toolchanger` folder.

Click your own `printer.cfg`, click **Edit**, add this line at the bottom:

```ini
[include toolchanger/*.cfg]
```

Click **Save & Restart**. Klipper will refuse to start — that's expected, you have blanks to fill next.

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

Once docks are set, calibrate each nozzle's offset relative to tool 0. See [offset calibration](offset-calibration.md) for the full procedure using the Omron probe, bed touch, Axiscope camera, or YUDX sexball.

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

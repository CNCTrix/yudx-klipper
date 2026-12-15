# Start here

This is the path from a finished machine to a first tool change, in build order:
assemble, wire, flash, install and test. The mechanical build, STLs, bill of materials
and assembly guide live upstream in
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer); see
[Where this package fits](upstream.md) for how the machine and these settings fit together.

Nothing in this package has run on a physical printer yet. Your build is the first real test.

## What you need

- The YUDX changer built and moving freely by hand
- A web browser on the same network as the printer (Mainsail or Fluidd)
- A clamp meter rated for at least 10 A (step 11)
- Your printer already working under Klipper

## Choose your path

- **New build or kit:** follow the twelve steps below. On any open-source or
  adapted CoreXY/Monolith printer, a Klipper config for that model, mainboard
  and size can be the donor in `Printer Config Converter/my_printer/`; see
  [Printers that fit YUDX](printers.md) for the open-source and closed-source
  catalogue, and [Premade printer configs](references.md#open-printer-designs-and-configs)
  for upstream links and licences. No single brand is the default; the
  catalogue is alphabetical and covers 40 open-source and adapted families.
  The catalogue is examples, not an allow-list: any other CoreXY/Monolith config
  can be the donor too, with no profile needed.
  Closed-source printers need a standard Klipper conversion (root, reflash,
  community firmware or board swap) before their profile applies. Select the
  size and board, set the serial, then follow the conversion branch below.
- **Existing Klipper printer:** do the conversion branch before step 5 and
  before you add the include line in step 6. Back up the original configs to a
  folder outside the repository, for example `~/Desktop/yudx-printer-backup` or
  any folder you choose. Copy `printer.cfg` and every included `.cfg` file into
  `Printer Config Converter/my_printer/`. Run `inspect_config.py`, then
  `convert_config.py ... --out ~/yudx-converted`. The converter comments out the
  stock toolhead MCU, stock extruder, probe, fans and clashing macros in a
  **separate copy**; it does not rewrite the running config. Review
  `CONVERSION_REPORT.txt`: remove `# ` from every line only for a needed block,
  and do not restore the stock toolhead sections. Plugin sections stay
  unchanged. Then run `configure.py --from-config ... --out ~/yudx-build ...`.
  It writes all eight hotend files `tool_0.cfg` through `tool_7.cfg` by default,
  with their `_VARS_Tn` and `Tn` macro variables. Install the converted copy and
  keep the backup. Full commands and the eight-hotend rules are in
  [Add Your Printer Config](bring-your-own-config.md).

## The twelve steps

| Step | What you do | Time |
|------|-------------|------|
| 1 | Build and fit the changer | upstream |
| 2 | Wire the boards (power off) | ~30 min |
| 3 | Flash the boards and write down their IDs | ~20 min |
| 4 | Download the release zip | 5 min |
| 5 | Upload the `toolchanger` folder | 5 min |
| 6 | Add the include line to `printer.cfg` | 2 min |
| 7 | Fill the blanks, or let `configure.py` fill them | 10 min |
| 8 | Find where the docks are | 30 min |
| 9 | Check the values that differ between machines | 10 min |
| 10 | First tool change (cold) | 10 min |
| 11 | Heating measurement with a clamp meter | 30 min |
| 12 | Report what happened | 10 min |

Steps 2 and 3 (wiring and flashing) take most of a day the first time.

---

### 1. Build and fit the changer

Build the changer from the upstream files or buy the kit. Stop when the changer moves
freely by hand and the printer still prints with its own settings. Do not wire or power
the changer until the mechanics are smooth.

### 2. Wire it with power off

See [Wiring and power](../wiring/README.md) for the full schemes, fusing, grounding and
the CAN link.

- Every heater board gets its **own fused 24 V branch** from a bus bar. Hydra: one 5 A
  time-delay fuse (factory, shared by all 8 heaters). Four Micro 4 boards: one 7.5 A or
  10 A fuse per board.
- The eight hotend heater, thermistor and dock-fan connections are the same for one
  Hydra and four Micro 4 boards; only which board pin they use changes.
- Four Micro 4 boards use one USB 2.0 hub, one cable per board. Every heater board is a
  USB device; the Fly Tool-Lite is the only CAN device.
- Fly Tool-Lite CAN uses one CAN link through a USB-to-CAN adapter (U2C or UTOC-1) or
  the mainboard's own CAN port. Keep 120 Ω at both ends of that one link.
- One ground reference only — do not bond the supplies at more than one point.
- Measure CAN_H to CAN_L with everything off: **~60 Ω** means two terminators (correct);
  ~120 Ω means one is missing.

### 3. Flash the boards and write down their IDs

Install the tools once: [Host setup](host-setup.md) covers Katapult and the CAN link.

#### 3a. Hydra (one-board build)

The Hydra is STM32F446, no bootloader, 8 MHz crystal, USB on PA11/PA12. In `make
menuconfig` select those options, run `make -j4`, put the board in DFU mode, and flash:

```bash
cd ~/klipper
make clean && rm -rf .config && make menuconfig
make -j4
make flash FLASH_DEVICE=0483:df11
```

See [MCU options](../mcu/README.md#firmware-reminders) for the exact menu entries. With
Katapult fitted, you can flash over USB with `flashtool.py` instead.

#### 3b. Four Mellow Fly Micro 4 boards

Build one USB firmware file for all four boards: RP2040, **16 KiB bootloader**, **USB
(serial)**, startup GPIO **Not set**. Plug in one board at a time, stop Klipper, and
flash with Katapult:

```bash
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -f ~/micro4-usb.bin -d /dev/serial/by-id/usb-katapult_rp2040_<serial>
```

Unplug and plug the board back in. Its path is now
`usb-Klipper_rp2040_...-if00`. Record each board's path next to `HOTEND_1_2`,
`HOTEND_3_4`, `HOTEND_5_6` and `HOTEND_7_8`. See
[the Micro 4 page](../board-sets/mellow-micro4-x4/README.md#flash-each-board-one-at-a-time)
for the full sequence and the no-Katapult method.

#### 3c. Fly Tool-Lite CAN (only if fitted)

Build a separate CAN firmware file: RP2040, **16 KiB bootloader**, **CAN bus**, CAN RX
`gpio1`, CAN TX `gpio0`, **1,000,000 baud**. With the board on `can0`, find its UUID
and flash over CAN:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -i can0 -u <UUID> -f ~/tool-lite-can.bin
```

The UUID does not change when Klipper replaces Katapult. See
[the Tool-Lite section](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite).

#### 3d. Write down all IDs

Record every USB path from `ls /dev/serial/by-id/` and the Tool-Lite UUID from
`canbus_query.py can0`. Plug in one board at a time so you know which path belongs to
which board. Never use `/dev/ttyACM0`.

### 4. Download the release zip

Download `yudx-klipper-0.1.8-test.zip` from the
[v0.1.8-test release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.8-test).
To try later settings first, use **Code → Download ZIP** on the repository; check the
banner at the top of [README.md](../README.md) for the build that applies.

### 5. Upload the `toolchanger` folder

Unzip the download. Inside it, `toolchanger/` is the package.

In Mainsail/Fluidd go to **Machine → Configuration**, create a folder named
`toolchanger`, and upload every file from the zip's `toolchanger/` folder. Keep the name
`toolchanger`; `[include toolchanger/*.cfg]` below expects it. To install under another
name, use `configure.py --folder NAME` in step 7. For an existing printer, do the
[conversion branch](bring-your-own-config.md) first and upload the converted
copy with the built `toolchanger/` folder.

### 6. Add the include line to `printer.cfg`

For a new build, edit your own `printer.cfg` and add this line at the bottom:

```ini
[include toolchanger/*.cfg]
```

For an existing printer, the converter already added this line to the converted
copy's file that holds `[printer]`; do not add it to the original running file.
Keep exactly one `[save_variables]`: for a converted copy, check that the
package block points at your `variables.cfg`. `printer_snippet.cfg` in the zip
shows the include and the `[stepper_z]` probe line.

### 7. Fill the blanks, or let `configure.py` fill them

The zebra crossing is `python configure.py`. It writes a filled-in copy of
`toolchanger/` and already covers the include line. Pick the row for your build:

| Heater board | Carriage board | Flags |
|---|---|---|
| Your own outputs | nothing (direct) | `--heater-board own --toolhead-board none` |
| Your own outputs | Fly Tool-Lite CAN | `--heater-board own --toolhead-board tool-lite` |
| One Hydra | nothing (direct) | `--build a` |
| One Hydra | Fly Tool-Lite CAN | `--build b` |
| Four Micro 4 boards | nothing (direct) | `--heater-board micro4 --toolhead-board none` |
| Four Micro 4 boards | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite` |

Add `--profile` for a verified public printer shape: for example `hevort-280`,
`sv08-350`, `snakeoil-250`, `ratrig-vcore3-400`, `monolith-v2-350` or
`saladfork-160`. `--list-profiles` prints every key, source and licence, and
[Open printers that fit YUDX](printers.md) explains which family fits your
gantry. For any other CoreXY or Monolith printer use `--from-config` or the
generic shape flags. On direct wiring, add
`--mainboard` to fill the seven pins: `btt_octopus`, `btt_manta_m8p_v1_1`,
`btt_manta_m8p_v2_0` or `spider_v2_2`. Build B fills the Fly Tool-Lite pins
automatically. For `--heater-board own`, also pass `--own-boards FILE` naming your
boards and pins (see [MCU options](../mcu/README.md#your-own-heater-boards)). Examples:

```bash
# Hydra, direct wiring: SnakeOil XY 250 is one example from the catalogue
python configure.py --out ~/yudx-install --build a \
    --profile snakeoil-250 --mainboard btt_octopus \
    --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00

# Four Micro 4 boards, one USB path each
python configure.py --out ~/yudx-install --heater-board micro4 \
    --toolhead-board none \
    --pin HOTEND_1_2_USB_ID=/dev/serial/by-id/usb-Klipper_rp2040_1A2B-if00
```

You can also fill the placeholders by hand. Search every file in `toolchanger/` for
`__` and replace each one:

| Placeholder | Where to find it |
|---|---|
| `__HYDRA_USB_ID__` | `ls /dev/serial/by-id/` (Hydra only) |
| `__HOTEND_1_2_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #1) |
| `__HOTEND_3_4_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #2) |
| `__HOTEND_5_6_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #3) |
| `__HOTEND_7_8_USB_ID__` | `ls /dev/serial/by-id/` (Micro 4 #4) |
| `__TOOLHEAD_CAN_UUID__` | `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` |
| `__PROBE_PIN__` | Your probe GPIO pin |
| `__PART_FAN_PIN__` | Your part cooling fan GPIO pin |
| `__HOTEND_FAN_PIN__` | Your hotend fan GPIO pin |
| `__E_STEP_PIN__` | Extruder stepper step pin |
| `__E_DIR_PIN__` | Extruder stepper dir pin |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin |
| `__E_UART_PIN__` | Extruder stepper UART pin |

Use `--from-config` if you already converted your printer with the converter:
[bring-your-own-config.md](bring-your-own-config.md). It writes all eight
hotend files `tool_0.cfg` through `tool_7.cfg` by default and carries compatible
values from your config into them; all YUDX macro variables are in the built
`toolchanger/` folder. `configure.py` lists any placeholder it could not fill
and writes `BUILD_SHEET.txt` with the machine, the remaining blanks and the
power/fusing notes for your board choice. Placeholders are invalid on purpose:
Klipper will not start until every one is real.

Restart Klipper. It should say `Config Check [OK]`.

### 8. Find where the docks are

Home the printer (`G28`). Fit tool T0 into dock 1 by hand. Use the **Move** panel in
Mainsail/Fluidd to move X, Y, Z until the tool sits exactly in the dock.

Type in the console:

```
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

Replace the numbers with your measured values. `X` and `Y` are the middle of dock 1. `Z`
is the dock height; skip it if your docks ride the gantry (`flying_gantry`). `PITCH` is
the distance from dock 1 to dock 2. You will get eight lines back, one per tool. Run
`SET_DOCK TOOL=n X=.. Y=..` for any dock that is slightly off.

Once the docks are set, calibrate each nozzle's offset relative to tool 0. See
[offset calibration](offset-calibration.md) for the full procedure using the Omron
probe, bed touch, Axiscope camera, or YUDX sexball.

### 9. Check the values that differ between machines

See [Per-printer verification](verify.md) — check pins, stop positions and temperatures
before starting heaters. Also confirm `endstop_pin: probe:z_virtual_endstop` in your
printer's own `[stepper_z]`.

### 10. First tool change (cold)

See [First tool change](first-change.md). Start with `TEST_DOCK TOOL=0 DRY=1`, then
`CHANGE_TOOL TOOL=1` while supervising, with your hand near the stop button.

### 11. Heating measurement with a clamp meter

See [Hardware validation](validation.md). Start the heaters, clamp the feed wire, and
write down the highest current reading. Compare it to your fuse rating: 5 A time-delay
shared by all eight heaters on the Hydra, or 7.5 A / 10 A per board on the four Micro 4
boards. The shipped Hydra copy ramps at most two heaters at a time (`max_ramping: 2`,
100 W soft / 115 W hard). The generated Micro 4 copy sets `max_ramping: 8`,
`max_watts: 400` and `hard_watts: 420`, so all four pairs can heat together within
the 400 W heater budget. Run `_TCH_POWER_STATUS` and check the estimate against the
budget.

### 12. Report what happened

Report at
https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml.
Include your printer model, boards, heater ratings, Klipper version
(`cd ~/klipper && git describe --tags --always`), build version, what steps you did, and
what happened. Copy console text rather than a photo.

Stopping halfway is fine: "it got to the fourth tool and then did this" is a good report.

---

## Things that look like bugs (but aren't)

- **"Dock is not calibrated"** — run `SET_DOCK_ROW` first (step 8)
- **"Dock height is not set"** — re-run `SET_DOCK_ROW` with `Z=..`
- **"Dock row is off the bed"** — save your real row; the shipped values are placeholders
- **Klipper won't start** — you left `__` placeholders; search and replace them all
- **`_TCH_POWER_STATUS` says heaters queued** — the Hydra copy allows two ramps at once; a queue on the Micro 4 copy means the 400 W budget or another limit is stopping it

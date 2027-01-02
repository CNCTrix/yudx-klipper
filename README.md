# YUDX 8-tool changer — Klipper configuration

The Klipper version of the YUDX tool changer. Upstream ships G-code for
RepRapFirmware; this repository does the same job in Klipper, for the same eight
tools, the same latch and the same docks ([how the two fit
together](docs/upstream.md)).

Two choices decide what you build, and the macros work with every combination:
what heats the eight hotends, and what sits on the carriage. Every heater board
is on **USB**. The Mellow Fly Tool-Lite CAN is the **only CAN device** in this
package, so CAN appears once: on the moving carriage.

> **New here? [Start here](docs/getting-started.md)** — the ten steps from a
> built machine to a first tool change.
>
> Nothing in this package has run on a printer yet. Your build is the first real test.

**🔧 Stuck?** Having trouble with conversion, calibration, wiring, or printing? See [docs/troubleshooting.md](docs/troubleshooting.md) for common issues and fixes.

## Get the repository folder

These are plain files: nothing is installed. Get this repository onto the
computer where you will run the Python helpers, before Step 1:

- **[Download ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip)**
  — or on [GitHub](https://github.com/CNCTrix/yudx-klipper) choose **Code →
  Download ZIP** — then extract it. The extracted folder is usually
  `yudx-klipper-main`. GitHub generates this ZIP on demand; there is no `.zip`
  file stored in the file list.
- **Or clone it:** `git clone https://github.com/CNCTrix/yudx-klipper.git`,
  which creates `yudx-klipper/`.

Open a terminal in that folder (the one containing `configure.py`). The steps
below call it the **repository folder**; the same section appears in
[Start here](docs/getting-started.md#get-the-repository-folder).

Two example configs live in `Printer Config Converter/examples/`.

## The two choices

| Choice | Options | Detail |
|---|---|---|
| **What heats the eight hotends** | your own outputs, one Pulsar3D Hydra, four Mellow Fly Micro 4 boards — all on USB | [below](#1-what-heats-the-eight-hotends) |
| **What sits on the carriage** | nothing (direct wiring), or a Fly Tool-Lite CAN board | [below](#2-what-sits-on-the-carriage) |

Your mainboard, adapter and host are never picked from a list. Whatever you own
is described by those two answers, and a `--printer` name is only a label on the
build sheet.

## 1. What heats the eight hotends

You need eight heater outputs, eight thermistors and eight dock fans. All three
ways use the same eight heater, thermistor and dock-fan connections, and all
talk to the host over USB.

| Way | Choose it if | What it costs |
|---|---|---|
| **One Pulsar3D Hydra** (shipped example) | you want one board, one USB path and the printed default; two heaters heating at a time is enough | one 5 A fuse feeds all eight heaters (about 120 W), so the scheduler limits heat-ups to two at a time; one board failure stops all eight |
| **Four Mellow Fly Micro 4 boards** | you want all eight hotends hot together, two boards (four heaters) heating at a time, one 7.5 A or 10 A fuse per pair of heaters (about 96 W per pair), and a failed board to cost one pair only; four small boards may fit your frame better | one USB 2.0 hub for four paths; one USB firmware file flashed to four boards; 24 V dock fans; two dock LEDs chained on each board; four brackets |
| **Your own outputs** | your printer already has the heater, thermistor and fan outputs to spare | no dock LEDs unless you add them; you write the pins |

The eight heater, thermistor and dock-fan connections are the same for one
Hydra and four Micro 4 boards. Only the board pin changes: eight connections on
the Hydra, or two on each Micro 4 board.

## Power and heater scheduling

The heater choice changes how much power is available at once, not whether the
tool changer works:

- **One Hydra:** one shared 5 A fuse feeds all eight heaters (~120 W at 24 V).
  The heater scheduler limits heat-ups to **two hotends at a time**, so rapid
  tool changes can wait for an earlier heater to drop back to idle before the
  next one ramps to print temperature.
- **Four Micro 4 boards:** each pair of heaters has its own 7.5 A or 10 A fuse
  (~96 W per pair). The generated copy ramps two boards at a time (four heaters,
  ~192 W) until all are running; a waiting heater starts as soon as one
  finishes.
- **Your own outputs:** you supply the boards, fuses and wiring. You are
  responsible for making sure the supply can feed all eight heaters and the
  shared extruder at the same time; if it cannot, you will see the same
  scheduling delays as the Hydra.

The macros ask for `[extruderN]` and `[dock_fan_tN]`, never for a board, so
nothing else depends on this choice. On the command line it is
`--heater-board hydra` (the default), `micro4`, or `own` with
`--own-boards FILE`.

Each way has its own page for pins, fuses and firmware:

- [Pulsar3D Hydra](board-sets/pulsar3d-hydra/README.md) — one USB board, 5 A
  heater fuse, dock LEDs.
- [Four Mellow Fly Micro 4 boards](board-sets/mellow-micro4-x4/README.md) — two
  hotends per USB board, pin map, power budget, one hub, firmware.
- [Your own heater boards](mcu/README.md#your-own-heater-boards) — the small JSON
  file that names your boards and their pins.

## 2. What sits on the carriage

Follow the YUDX extruder's stepper wires. They either run down the umbilical to
the printer mainboard, or end at a small board on the carriage.

| Way | Choose it if | What it costs |
|---|---|---|
| **Direct wiring — nothing on the carriage** | you want the stock YUDX wiring, the fewest parts, and spare fan outputs on your mainboard | seven signals run down the umbilical and take seven mainboard pins; more wires in the drag chain; no CAN at all |
| **Mellow Fly Tool-Lite CAN** | you want one four-wire harness instead of seven wires, the probe and fans on the carriage, and mainboard pins left free | one more board to buy and flash, plus one CAN link to the host: a USB-to-CAN adapter (BTT U2C or Mellow FLY-UTOC-1/UTOC-3), or the CAN port your mainboard already has |

The Tool-Lite owns the shared extruder stepper, the two toolhead fans and the Z
probe. With no board, those sit on the printer mainboard. The package calls the
Tool-Lite `[mcu toolhead]` and writes its pins with a `toolhead:` prefix.
Details: [the toolhead board](wiring/README.md#the-toolhead-board-fly-tool-lite-or-none).

The Tool-Lite is the only CAN node. One adapter serves it, or the mainboard's own
CAN port does, at 1,000,000 baud with 120 Ω at the two ends of that one link.
Nothing else in this package uses CAN.

## The six combinations

Find your pair, then read [Pick your build](docs/start.md) for the machine
questions: motion, XY motors, build area and dock placement.

| # | Heater board | Carriage board | What you type |
|---|---|---|---|
| 1 | your own outputs | nothing, direct umbilical | `--heater-board own --own-boards FILE --toolhead-board none` |
| 2 | your own outputs | Fly Tool-Lite CAN | the same, with `--toolhead-board tool-lite` |
| 3 | one Hydra | nothing, direct umbilical | `--build a` |
| 4 | one Hydra | Fly Tool-Lite CAN | `--build b` |
| 5 | four Micro 4 | nothing, direct umbilical | `--heater-board micro4 --toolhead-board none` |
| 6 | four Micro 4 | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite` |

## What changes with each choice

These are the parts the two answers move:

| | One Hydra | Four Micro 4 | Your own outputs |
|---|---|---|---|
| Heater, thermistor, dock fan | the same eight connections on the Hydra | the same eight connections, two per board | the same eight on your boards |
| Heater fuse | one 5 A fuse for all eight, about 120 W; at most two heat at a time | one 7.5 A or 10 A fuse per board, about 96 W per pair | yours |
| Concurrent heating | two heaters at a time | two boards (four heaters) at a time | depends on your outputs and scheduler |
| Dock LEDs | eight outputs on the Hydra | chained pixels, two per board | none until you add them |
| Firmware image | one Hydra image | one USB image for all four boards | your board's image |
| Shipped pins | written for the Hydra | written by `configure.py` | from your JSON file |
| Connection | one USB path | four USB paths through one hub | one USB path per board |

Nothing else changes: the same `toolchanger/` files, macros, dock row and offsets
apply to all six combinations.

## Components

| Part | Connection | What it owns |
|---|---|---|
| **Klipper host** — Pi, CB1/CB2, CM4/CM5 or Linux PC | USB; plus one CAN link if you fit a Tool-Lite | runs Klipper and Moonraker, holds the config |
| **Printer mainboard** (motion MCU) | USB to the host, own 24 V supply | X/Y/Z, endstops, bed heater, frame fans |
| **Heater board(s)** — one Hydra, four Micro 4, or your own | USB to the host | the eight hotend heaters, thermistors and dock fans |
| **Carriage board — optional** (Mellow Fly Tool-Lite CAN) | CAN, through an adapter or the mainboard's CAN port; 24 V from the printer supply | shared YUDX extruder stepper, hotend fan, part fan, Omron D2F-01 probe |
| **USB-to-CAN adapter — only with a Tool-Lite** (BTT U2C or Mellow FLY-UTOC-1/UTOC-3) | USB to the host, CAN to that board | the one CAN link |

The **host** is the computer running Klipper, not a printer mainboard and not an
MCU. Every revision is recorded in [CHANGELOG.md](CHANGELOG.md).

## Status

**This package has not been run on a physical printer yet.**

Verified today: the config loads and every macro body compiles in a virtual
Klipper harness ([Virtual Testing/](Virtual%20Testing/README.md)) on eight machine
shapes — AB or AWD XY, gantry or fixed, each leveling section Klipper offers. All
six heater-and-carriage combinations build, the setup and post-processing
scripts have unit tests, and CI runs the harness on every push.

Not verified on a physical printer: heating and PID, the heater budget, the USB
hub carrying four boards, the Tool-Lite's CAN link, dock alignment, the latch,
nozzle offsets, tool-change timing and the print flow.

**Scope:** the changer fits any CoreXY or Monolith gantry when the carriage
and dock row fit, open-source or closed-source. Set shape with `--kinematics`,
`--xy-drive`, `--size`, `--dock-style` and `--dock-mount`, or use
`--from-config` with your own converted printer config. The Klipper side runs
a CoreXY with two XY motors (AB) or four (AWD); `--kinematics monolith` labels
the Monolith Gantry family. Closed-source printers apply only after standard
Klipper is reached. Cartesian, CoreXZ, delta, cross-gantry, hybrid and IDEX
configs are not adapted — the intake refuses one and says why; some Hybrid/IDEX
kit frames fit the changer mechanically but need a single-carriage CoreXY config
for this package.

Klipper version: developed against Klipper master. The harness used commit
`e6c3e65` (2026-11-27); CI pins that commit, and a weekly job runs the gate
against master to catch upstream breakage. No minimum version has been
established, so if a macro fails in a way this package does not explain, note
the output of `cd ~/klipper && git describe --tags --always`.

## Order of operations

Do these in order. Each step links to the page that explains it, and these are
the same ten steps as [Start here](docs/getting-started.md), which writes each one out
with what to type and what to expect.

Before step 1, three things:

- **Check the boxes.** [What arrives](docs/parts.md) lists what each way holds,
  what to look at on every board, and what no box contains.
- **Back up the host and your slicer settings.** [Back up first](#back-up-first)
  has the commands. This takes five minutes and it is the only way back.
- **Fresh host only:** write the host image from [Host and
  firmware](#host-and-firmware). If you are installing over a working printer,
  skip that, and do not reflash a board that already matches.

| Step | What you do | Read |
|---|---|---|
| 1 | Build and fit the changer: print it from the upstream files, or buy the all-inclusive kit | [dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer), [kit](https://a.aliexpress.com/_mOCdVkR) |
| 2 | Wire it with the power off: fuses, one ground, USB paths | [Wiring and power](wiring/README.md) |
| 3 | Flash the boards and write down their IDs | [Host setup](docs/host-setup.md), [MCU options](mcu/README.md), [Firmware reminder](docs/interfaces.md#firmware-reminder) |
| 4 | Prepare and upload the config | [Step 4](docs/getting-started-step-04.md), [below](#install) |
| 5 | Add the include line to `printer.cfg` | [Step 5](docs/getting-started-step-05.md), [below](#install) |
| 6 | Fill the placeholders, or let `configure.py` fill them | [Step 6](docs/getting-started-step-06.md), [below](#install), [Pick your build](docs/start.md) |
| 7 | Measure the dock row and save it | [step 7](docs/getting-started-step-07.md) |
| 8 | Check the values that differ between machines | [Per-printer verification](docs/verify.md) |
| 9 | First tool change, cold | [First tool change](docs/first-change.md) |
| 10 | Heating measurement with a clamp meter (optional but suggested) | [Validation runbook](docs/validation.md) |

Optional, after step 10: [KAMP, exclude object and filament
sensors](integrations/README.md), and [Virtual Testing](Virtual%20Testing/README.md)
to load the config on a computer before touching the printer.

The two preparation folders are separate on purpose: **Printer Config
Converter** drafts a config from a printer that already works, and **Virtual
Testing** proves the draft loads before you touch hardware.

### Back up first

Do this while the printer is idle, before editing anything:

Choose a backup folder **outside this repository**. Use any folder you choose;
for example `~/Desktop/yudx-printer-backup` on the printer host (on Windows,
`%USERPROFILE%\Desktop\yudx-printer-backup`). Do not save the backup in
`Printer Config Converter/my_printer/` or in the repo. Keep it until your first
successful print.

On the printer host, make the backup folder with this Linux shell command:

```bash
mkdir -p ~/Desktop/yudx-printer-backup
```

Still on the printer host, archive the config, variables and firmware outputs
with this one command (the `\` continues it on the next line; copy both lines):

```bash
tar -czf ~/Desktop/yudx-printer-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data ~/klipper/.config ~/klipper/out
```

Then pull the archive to your PC with this `scp` command, run from your PC's
terminal (replace `<user>` and `<host>` and remove the `< >`):

```bash
scp <user>@<host>:~/Desktop/yudx-printer-backup/printer-backup-*.tar.gz .
```

`~/printer_data` holds `printer.cfg`, `moonraker.conf`, `variables.cfg` (dock
positions, offsets, Z trims, pressure advance, current tool) and the Moonraker
databases; leave out `printer_data/gcodes` if it is large. For an SD-card or eMMC
host, also make a full image copy. Back up the OrcaSlicer profiles too, since the
`START_PRINT` line and post-processor change them.

### New build, or a printer you already have

- **New hardware:** write the host image ([Host and firmware](#host-and-firmware)),
  then follow the ten steps starting at step 1.
- **Existing working printer:** do not replace its config with the raw package.
  [Step 4](docs/getting-started-step-04.md) explains how to back up and convert
  a copy first with [Add Your Printer Config](docs/bring-your-own-config.md).

## Host and firmware

| Host | Image |
|---|---|
| Raspberry Pi 4/5 | [MainsailOS 64-bit](https://docs.mainsail.xyz/mainsailos/getting-started/raspberry-pi/) — easiest |
| BTT CB1 / CB2 | [BTT's own image](https://github.com/bigtreetech/CB1/releases) (Pi images will not boot); `nand-sata-install` moves it to eMMC |
| CM4 / CM5 | [MainsailOS / Raspberry Pi OS](https://www.raspberrypi.com/documentation/computers/compute-module.html#flashing-the-compute-module-emmc); eMMC needs the `nRPI_BOOT` jumper and `rpiboot` |
| Linux PC | Ubuntu/Debian, then [KIAUH](https://github.com/dw-0/kiauh) |
| Orange Pi 4 Pro | [Armbian](https://www.armbian.com/orange-pi-4-pro/) Ubuntu Server (6.6.98 kernel) on NVMe or eMMC, then [KIAUH](https://github.com/dw-0/kiauh); run the [host checks](docs/host-setup.md#6-host-checks-storage-and-can-modules) first |

Every heater board is built with `make menuconfig && make` for **USB**, so it
appears as one `/dev/serial/by-id/` path. The Tool-Lite is built for **CAN**: it
needs Katapult first, then Klipper, and it talks to the host through a USB-to-CAN
adapter or the mainboard's CAN port at 1,000,000 baud. Count the boards you will
flash: one mainboard and one or four heater boards, plus a Tool-Lite only if one
is fitted. [Step 3](docs/getting-started-step-03-flash-the-boards.md) lists
every `make menuconfig` selection and flash command for each board; [MCU
interfaces](docs/interfaces.md#firmware-reminder) has the summary table and
[MCU options](mcu/README.md#firmware-reminders) the detailed reminders.

## Install

Steps 4 to 8 of the ten, with the exact files and commands.

1. **Get the files.** If you have not already, get the
   [repository folder](#get-the-repository-folder) at the top of this page:
   [Download ZIP](https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip),
   extract it, or clone it. The folder you need is **`toolchanger/`** — that
   folder *is* the package.

2. **Choose the MCU blocks** with [mcu/README.md](mcu/README.md). Copy the
   matching `[mcu]` blocks into `00_config.cfg`, or delete `[mcu toolhead]` for a
   direct umbilical. Wiring: [wiring/README.md](wiring/README.md).

3. **Record the MCU IDs** before editing any config:

   ```bash
   ls /dev/serial/by-id/                                            # Hydra and Micro 4
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0   # Tool-Lite only
   ```

   Run the list with one USB board plugged in, then again with the next, so you
   know which path belongs to which board. Copy the **full** path — never
   `/dev/ttyUSB0` or `/dev/ttyACM0`, which move between reboots. The Tool-Lite is
   the only board that answers `canbus_query.py`.

4. **Prepare the config folder.** Copy `toolchanger/` into
   `~/printer_data/config/`, next to `printer.cfg`; step 6 fills its
   placeholders. Or let `configure.py` write a finished copy now — it also does
   step 6:

   ```bash
   python configure.py --out ~/yudx-install \
       --kinematics corexy --dock-style gantry \
       --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 \
       --toolhead 0a1b2c3d4e5f \
       --dock-x 10 --dock-y 200 --pitch 40 \
       --pin PROBE_PIN=gpio22
   ```

   The same command with nothing on the carriage, and for the four-board set:

   ```bash
   python configure.py --out ~/yudx-install --toolhead-board none \
       --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00
   python configure.py --out ~/yudx-install --heater-board micro4 \
       --pin HOTEND_1_2_USB_ID=/dev/serial/by-id/usb-Klipper_rp2040_1A2B-if00
   ```

   The shape comes from `--kinematics`, `--xy-drive`, `--size` and
   `--dock-style`; `--printer "Name"` only labels the sheet. It lists any
   placeholder you have not supplied and exits non-zero while one remains. It
   writes `BUILD_SHEET.txt` next to the configs: machine, open placeholders and
   install order.

   **Existing printer:** do not overwrite the running config with raw files.
   [Step 4](docs/getting-started-step-04.md) converts a separate copy first;
   in step 6, build that copy with `configure.py --from-config`.

5. **Add the include line to `printer.cfg`** from `printer_snippet.cfg`. The
   only active line is:

   ```ini
   [include toolchanger/*.cfg]
   ```

   Keep exactly one `[save_variables]`: yours (delete the block in
   `00_config.cfg`) or ours (delete yours). For an existing printer, the
   converter already added this line to the converted copy.

6. **Fill the placeholders, or let `configure.py` fill them.** Search
   `toolchanger/` for `__` and fill each `__...__` token from step 3 (skip this
   if `configure.py` reported none left). They are invalid on purpose, so
   Klipper will not boot until they are all real.

7. **Set the machine-specific numbers.** Jog the carriage into dock 1 by hand,
   then save the dock row once with `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…]`.
   Docks on the flying gantry need no Z (`variable_dock_mount: 'flying_gantry'`);
   frame-mounted docks do — see [where the docks can
   go](docs/hardware.md#where-the-docks-can-go). Then calibrate the
   Omron-to-T0 `[probe] z_offset` with the paper method (the value is negative)
   and set nozzle offsets per tool with `SAVE_TOOL_OFFSET`
   ([procedure](docs/offset-calibration.md)), tune PID, calibrate the shared
   extruder's `rotation_distance`
   ([procedure](docs/hardware.md#extruder-calibration--rotation_distance)), and
   set wipers with `SET_WIPE_POS TOOL=n X=… Y=…`. In the printer's own
   `[stepper_z]`, set `endstop_pin: probe:z_virtual_endstop` and a negative
   `position_min` at least as low as `z_offset` (see `printer_snippet.cfg`).

   **Never home Z, run QGL / Z tilt, or run bed mesh with a hotend mounted.**
   The Omron button sits above the nozzle tip; park the tool with `PARK_TOOL`
   first and confirm `TOOLCHANGER_STATUS` shows no tool (`current=T-1`).
   `START_PRINT`, `PROBE`, `PROBE_CALIBRATE` and `PROBE_ACCURACY` also refuse
   while a tool is mounted.

8. **Configure OrcaSlicer**: the post-processing script and `START_PRINT` line
   from [docs/printing.md](docs/printing.md#orcaslicer-automatic-tools_order).
   Skip only if you pass `TOOLS_ORDER` by hand.

9. **First power-on.** Restart Klipper, confirm `Config Check [OK]`, and fix
   every `Toolchanger: Error:` line before moving anything.

10. **Commission at low speed.** Dock alignment, `TEST_DOCK`, `TOOL_ALIGN_*`,
    nozzle offsets and Z trims work with a cold hotend. Run
    `TEST_DOCK TOOL=0 DRY=1`, then `CHANGE_TOOL TOOL=1` while supervising, then a
    short print. Run `_TCH_POWER_STATUS` with the used tools at target and check
    the total against the budget: 120 W on the shipped Hydra, one fuse per pair on
    the four-board set.

Files in `mcu/` and `optional/` are examples and are not installed as-is — see
[docs/files.md](docs/files.md) for what each one is.

## Every choice on the command line

`python configure.py --help` prints the same list with the full text. The
installer is optional: the package also works by hand.

| Flag | Default | What it does |
|---|---|---|
| `--out DIR` | required | where the finished copy is written |
| `--heater-board` | `hydra` | `hydra`, `micro4` or `own`: what heats the eight hotends, always on USB |
| `--own-boards FILE` | none | with `--heater-board own`, the JSON file that names your boards and their heater, thermistor and dock fan pins |
| `--build` | unset | `a` (direct wiring) or `b` (Fly Tool-Lite CAN): the carriage answer in one flag |
| `--toolhead-board` | from `--build` | `none` or `tool-lite`: what sits on the carriage. `tool-lite` is the only CAN board |
| `--hydra ID` | placeholder | the Hydra's `/dev/serial/by-id/` path |
| `--toolhead ID` | placeholder | the Fly Tool-Lite's CAN UUID |
| `--kinematics` | `corexy` | `corexy` or `monolith` (Monolith Gantry family label; your own config keeps its Klipper kinematics) |
| `--xy-drive` | `ab` | `ab` (two XY motors) or `awd` (four) |
| `--size XxY` | unset | build area in mm; checks the dock row fits |
| `--travel-x MM`, `--travel-y MM` | from the copy | travel to check the dock row against, when the config has no `position_max` |
| `--dock-style` | unset | `gantry` (docks ride the Z-moving gantry) or `fixed` (bed moves in Z) |
| `--dock-mount` | from `--dock-style`, else `frame_front_top` | `flying_gantry`, `fixed_gantry` or `frame_front_top`; wins over `--dock-style` |
| `--dock-x MM` | 10 | X of the T0 dock centre |
| `--dock-y MM` | 0 | Y of the T0 dock centre |
| `--dock-z MM` | unset | dock height for the row; ignored for `flying_gantry`, required for the two frame mounts |
| `--pitch MM` | 40 | dock spacing along X |
| `--pitch-y MM` | 0 | dock spacing along Y |
| `--dock-direction DIR` | `Y+` | the direction the toolhead moves to enter a dock: `X+`, `X-`, `Y+` or `Y-`; sets `variable_dock_direction`. The row itself comes from `--dock-x`, `--dock-y`, `--pitch` and `--pitch-y` |
| `--hotend-fan-on-temp C` | `50` | deg C: `hotend_fan` starts above this; sets `variable_hotend_fan_on_temp` |
| `--hotend-fan-off-temp C` | `45` | deg C: `hotend_fan` stops below this; sets `variable_hotend_fan_off_temp` |
| `--hotend-fan-poll S` | `2` | seconds between hotend fan checks; sets `variable_hotend_fan_poll` |
| `--park-x MM`, `--park-y MM`, `--park-z MM` | `0`, `0`, `20` | default `END_PRINT` position; sets `variable_park_x`, `variable_park_y` and `variable_park_z` |
| `--ramp-band C` | `5` | deg C below target counted as still ramping; sets `variable_ramp_band` |
| `--tools N` | 8 | tools, from 1 up to the eight shipped tool files |
| `--part-fans` | `1` | `1` for two blowers on one output, `2` for two outputs driven together |
| `--mainboard NAME` | none | direct wiring: fills the seven changer pins from `machines/boards.json` when the table knows that board. Build B fills the Tool-Lite pins automatically |
| `--list-mainboards` | off | print the board pin tables and where they come from, then exit |
| `--from-config PATH` | none | read the machine facts from a conversion `machine.json`. A `yudx-klipper-config-gen` bundle (`manifest.json` or the bundle folder) also fills the carriage wiring and brings its `WIRING_AND_BOM.md` |
| `--wiring-and-bom PATH` | none | `WIRING_AND_BOM.md` from a `yudx-klipper-config-gen` bundle (or its folder or `manifest.json`): writes one combined `WIRING_AND_BOM.md` into `--out` with the printer side and the toolchanger side. A bundle passed to `--from-config` is found automatically |
| `--folder NAME` | `toolchanger` | the folder the copy is installed in, and the name in the include line |
| `--printer NAME` | `custom` | a label for the sheet only; it selects nothing |
| `--pin NAME=VALUE` | none | fill one `__NAME__`; repeatable, and what you re-run with |
| `--set NAME=VALUE` | none | change one shipped setting, such as `max_temp`, or a toolchanger variable such as `hotend_fan_on_temp` |
| `--list-builds` | off | print the two builds and what each one needs, then exit |
| `--wizard` | off | asks the same questions on the terminal, then writes the copy |
| `--force` | off | replace `--out` only when it is empty or an earlier build (one with `BUILD_SHEET.txt`) |

## Reference guides

**Start**

- [Pick your build](docs/start.md) — the machine questions, the two build letters and every flag.
- [Where this package fits](docs/upstream.md) — the machine upstream and the Klipper side here, the two ways to get the hardware, the mechanism in five numbers, and the map from upstream's example names to these settings.
- [Glossary of names](docs/glossary.md) — every board, section, file, command and setting this package names.

**Boards, wiring and firmware**

- [Pulsar3D Hydra](board-sets/pulsar3d-hydra/README.md) — one USB board for eight hotends: pins, 5 A fuse, firmware.
- [Four Mellow Fly Micro 4 boards](board-sets/mellow-micro4-x4/README.md) — four USB boards, two hotends each: pin map, power budget, one hub, firmware.
- [MCU interfaces and firmware](docs/interfaces.md) — the two `[mcu]` arrangements, firmware reminders, safety notes.
- [MCU options](mcu/README.md) — the `[mcu]` blocks, your own heater boards, how to find the IDs.
- [Wiring and power](wiring/README.md) — the schemes, the Tool-Lite, the adapter, fusing and grounding.
- [Host setup](docs/host-setup.md) — install Katapult, bring `can0` up at 1 Mbit/s for the Tool-Lite, set up the adapter.
- [Cartographer V4 eddy probe (optional)](docs/cartographer-v4.md) — replace the Omron with a V4 on the Tool-Lite CAN bus: wiring, USB-to-CAN flash, plugin and Klipper setup.
- [What arrives](docs/parts.md) — the boards each way needs, what to inspect, and the table to fill with IDs.
- [Recovery](docs/recovery.md) — a board that stops answering, a board with no Katapult, a replaced board, a lost config.

**Install and convert**

- [Files and installation](docs/files.md) — file tree, where files go, disabling features.
- [Start from your own config](docs/bring-your-own-config.md) — read any `printer.cfg`, see what the changer adds or replaces, and build from that.
- [Converting an existing printer](conversion/README.md) — the generic procedure and two worked examples.
- [The converter](Printer%20Config%20Converter/README.md) — prepare a converted copy of an existing config.

**Test, calibrate and print**

- [Start here](docs/getting-started.md) — wiring, firmware, install and first test in build order, click by click.
- [Per-printer verification](docs/verify.md) — values to check before first power-on.
- [First tool change](docs/first-change.md) — the cold, one-dock-at-a-time checklist.
- [Hardware validation runbook](docs/validation.md) — the power-on-to-endurance sequence.
- [Hardware, wiring and calibration](docs/hardware.md) — fans, power distribution, Z probe, nozzle offsets, extruder calibration.
- [Macro reference](docs/macros.md) — setup, commissioning and daily-use macros.
- [Print flow, slicer and Spoolman](docs/printing.md) — `START_PRINT`, OrcaSlicer `TOOLS_ORDER`, Spoolman.
- [Virtual Testing](Virtual%20Testing/README.md) — prove the config loads without hardware.
- [Integrations](integrations/README.md) — optional KAMP, mesh and filament sensors.
- [References and acknowledgements](docs/references.md) — upstream projects and licences.

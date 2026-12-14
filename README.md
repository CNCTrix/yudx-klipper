# YUDX 8-tool changer — Klipper configuration

The Klipper version of the YUDX tool changer. Upstream ships G-code for
RepRapFirmware; this repository does the same job in Klipper, for the same eight
tools, the same latch and the same docks ([how the two fit
together](docs/upstream.md)).

Three choices decide what you build, and the macros work with every combination:
what heats the eight hotends, what sits on the carriage, and how each board
reaches the host. This page explains each choice, then gives the install order.

> **Testers: the build under test is `v0.1.5-test`, not this `main` branch.**
> Start at [For testers](docs/testers.md); the download is attached to the
> [release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.5-test),
> and nothing in it has run on a printer yet. `v0.1.4-test` back to
> `v0.1.0-test` stay where they are for anyone already testing them.

## The three choices

| Choice | Options | Detail |
|---|---|---|
| **What heats the eight hotends** | your own outputs, one Pulsar3D Hydra, four Mellow Fly Micro 4 boards | [below](#1-what-heats-the-eight-hotends) |
| **What sits on the carriage** | nothing (direct wiring), a Fly Tool-Lite CAN board, a USB board | [below](#2-what-sits-on-the-carriage) |
| **How each board reaches the host** | CAN, USB, or one of each | [below](#3-how-each-board-reaches-the-host) |

Your mainboard, adapter and host are never picked from a list. Whatever you own
is described by those three answers, and a `--printer` name is only a label on
the build sheet.

## 1. What heats the eight hotends

You need eight heater outputs, eight thermistors and eight dock fans. There are
three ways to get them.

| Way | Choose it if | What it costs |
|---|---|---|
| **One Pulsar3D Hydra** (shipped example) | you want the fewest boards: one firmware build, one ID, eight dock LEDs, one bracket | one 5 A fuse feeds all eight heaters (about 120 W), so at most two heat at a time; one board failure stops all eight |
| **Four Mellow Fly Micro 4 boards** | you want a 5 A fuse per pair of heaters (about 96 W per pair), a failed board to cost one pair, or four small boards fit your frame better | four boards to build, flash and record an ID for; 24 V dock fans; two dock LEDs chained on each board; four brackets |
| **Your own outputs** | your printer already has the heater, thermistor and fan outputs to spare | no dock LEDs unless you add them; you write the pins |

The macros ask for `[extruderN]` and `[dock_fan_tN]`, never for a board, so
nothing else depends on this choice. On the command line it is
`--heater-board hydra` (the default), `micro4`, or `own` with
`--own-boards FILE`.

Each way has its own page for pins, fuses and firmware:

- [Pulsar3D Hydra](board-sets/pulsar3d-hydra/README.md) — one board, CAN header,
  5 A heater fuse, dock LEDs.
- [Four Mellow Fly Micro 4 boards](board-sets/mellow-micro4-x4/README.md) — two
  hotends per board, pin map, power budget, CAN chain or USB hub, firmware.
- [Your own heater boards](mcu/README.md#your-own-heater-boards) — the small JSON
  file that names your boards and their pins.

## 2. What sits on the carriage

Follow the YUDX extruder's stepper wires. They either run down the umbilical to
the printer mainboard, or end at a small board on the carriage.

| Way | Choose it if | What it costs |
|---|---|---|
| **Direct wiring — nothing on the carriage** | you want the stock YUDX wiring, the fewest parts, and spare fan outputs on your mainboard | seven signals run down the umbilical and take seven mainboard pins; more wires in the drag chain |
| **Mellow Fly Tool-Lite CAN** | you want one four-wire harness instead of seven wires, the probe and fans on the carriage, and mainboard pins left free | one more board to buy and flash, and a CAN adapter for the host |
| **A USB board** | you want a carriage board without CAN, and the board's vendor ships USB firmware | one more board and one more USB cable in the drag chain; the Tool-Lite is not one of these, because it has CAN firmware only |

The carriage board owns the shared extruder stepper, the two toolhead fans and
the Z probe. With no board, those sit on the printer mainboard. The package calls
a carriage board `[mcu toolhead]` and writes its pins with a `toolhead:` prefix.
Details: [the toolhead board](wiring/README.md#the-toolhead-board-fly-tool-lite-or-none).

## 3. How each board reaches the host

The two boards choose their bus separately. An adapter is needed only where
something uses CAN, and one adapter serves the whole chain.

| Board | CAN | USB |
|---|---|---|
| **One Hydra** | one daisy chain and one adapter, default | `--hydra-bus usb`; the Hydra plugs into the host like any serial board |
| **Four Micro 4** | one daisy chain and one adapter, default | `--heater-bus usb`: four `/dev/serial/by-id/` paths through one USB hub |
| **Your own heater boards** | `canbus_uuid:` in each `[mcu]` block | `serial:` in each `[mcu]` block |
| **Carriage board** | `--toolhead-board can` or `tool-lite` | `--toolhead-board usb` |
| **Nothing on the carriage** | `--toolhead-board none` | the same |

A USB-to-CAN adapter (BTT U2C or Mellow FLY-UTOC-1) is needed only when
something on the bus uses CAN. On the four-board USB build, any USB 2.0 hub will
do: each board runs from its 24 V input, so the port carries data only.

## The nine combinations

Find your pair, then read [Pick your build](docs/start.md) for the machine
questions: motion, XY motors, build area and dock placement.

| # | Heater board | Carriage board | What you type |
|---|---|---|---|
| 1 | your own outputs | nothing, direct umbilical | `--heater-board own --own-boards FILE --toolhead-board none` |
| 2 | your own outputs | a CAN board | the same, with `--toolhead-board can` |
| 3 | your own outputs | a USB board | the same, with `--toolhead-board usb` |
| 4 | one Hydra | nothing, direct umbilical | `--build a` |
| 5 | one Hydra | a CAN board | `--build b` (Hydra on CAN) or `--build c` (Hydra on USB) |
| 6 | one Hydra | a USB board | `--build d` |
| 7 | four Micro 4 | nothing, direct umbilical | `--heater-board micro4 --toolhead-board none` |
| 8 | four Micro 4 | a CAN board | `--heater-board micro4 --toolhead-board can` |
| 9 | four Micro 4 | a USB board | `--heater-board micro4 --toolhead-board usb` |

The four Micro 4 boards may also reach the host on USB instead of a CAN chain:
add `--heater-bus usb`. That changes no row above, only the four `[mcu]` blocks.

## What changes with each choice

These are the parts the three answers move:

| | One Hydra | Four Micro 4 | Your own outputs |
|---|---|---|---|
| Heater, thermistor, dock fan | all on the Hydra | two tools on each board | on your boards |
| Heater fuse | one 5 A fuse for all eight, about 120 W, so heat-ups stagger | one 5 A fuse per board, about 96 W per pair | yours |
| Dock LEDs | eight outputs on the Hydra | chained pixels, two per board | none until you add them |
| Firmware builds | one | four | yours |
| Shipped pins | written for the Hydra | written by `configure.py` | from your JSON file |

Nothing else changes: the same `toolchanger/` files, macros, dock row and offsets
apply to all nine combinations.

## Components

| Part | Connection | What it owns |
|---|---|---|
| **Klipper host** — Pi, CB1/CB2, CM4/CM5 or Linux PC | USB, CAN, or both | runs Klipper and Moonraker, holds the config |
| **Printer mainboard** (motion MCU) | USB to the host, own 24 V supply | X/Y/Z, endstops, bed heater, frame fans |
| **Heater board(s)** — one Hydra, four Micro 4, or your own | CAN or USB to the host | the eight hotend heaters, thermistors and dock fans |
| **Carriage board — optional** (Mellow Fly Tool-Lite CAN, or a USB board) | CAN through an adapter, or USB; 24 V from the printer supply | shared YUDX extruder stepper, hotend fan, part fan, Omron D2F-01 probe |
| **USB-to-CAN adapter — only if you use CAN** (BTT U2C or Mellow FLY-UTOC-1) | USB to the host, CAN to the boards | the bus itself |

The **host** is the computer running Klipper, not a printer mainboard and not an
MCU. Every revision is recorded in [CHANGELOG.md](CHANGELOG.md).

## Status

**This package has not been run on a physical printer yet.** It is published for
testing, and real machine results are what it needs most.

Verified today: the config loads and every macro body compiles in a virtual
Klipper harness ([Virtual Testing/](Virtual%20Testing/README.md)) on eight machine
shapes — AB or AWD XY, gantry or fixed, each leveling section Klipper offers. All
nine heater-and-carriage combinations build, the setup and post-processing
scripts have unit tests, and CI runs the harness on every push.

Not verified: heating and PID, the heater budget, CAN discovery and wiring, a USB
hub carrying four boards, dock alignment, the latch, nozzle offsets, tool-change
timing and the print flow. Those are tracked in
[issues #4-#7](https://github.com/CNCTrix/yudx-klipper/issues).

**Scope:** the changer is a conversion for a **Voron 2.4** and a **Voron
Trident** (see [where this package fits](docs/upstream.md)). The Klipper side also
runs a CoreXY with two XY motors (AB) or four (AWD), and Monolith is the CoreXY
variant of the same job. Cartesian, CoreXZ and delta machines are not adapted —
the intake refuses one and says why.

Klipper version: developed against Klipper master. The harness used commit
`e6c3e65` (2026-11-27); CI pins that commit, and a weekly job runs the gate
against master to catch upstream breakage. No minimum version has been
established, so if a macro fails in a way this package does not explain, include
the output of `cd ~/klipper && git describe --tags --always` in the report.

## Order of operations

Do these in order. Each step links to the page that explains it, and these are
the same twelve steps as [For testers](docs/testers.md), which writes each one out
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
| 2 | Wire it with the power off: fuses, one ground, CAN check | [Wiring and power](wiring/README.md) |
| 3 | Flash the boards and write down their IDs | [Host setup](docs/host-setup.md), [MCU options](mcu/README.md), [Firmware reminder](docs/interfaces.md#firmware-reminder) |
| 4 | Download the release zip | [release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.5-test) |
| 5 | Upload the `toolchanger` folder to the printer | [below](#install) |
| 6 | Add the include line to your own `printer.cfg` | [below](#install) |
| 7 | Fill the blanks, or let `configure.py` fill them | [Pick your build](docs/start.md), [your own config](docs/bring-your-own-config.md) |
| 8 | Measure the dock row and save it | [step 8](docs/testers.md#8-find-where-the-docks-are) |
| 9 | Check the values that differ between machines | [Per-printer verification](docs/verify.md) |
| 10 | First tool change, cold | [First tool change](docs/first-change.md) |
| 11 | Heating measurement with a clamp meter | [Validation runbook](docs/validation.md) |
| 12 | Report what happened | [hardware validation form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml) |

Optional, after step 12: [KAMP, exclude object and filament
sensors](integrations/README.md), and [Virtual Testing](Virtual%20Testing/README.md)
to load the config on a computer before touching the printer.

The two preparation folders are separate on purpose: **Printer Config
Converter** drafts a config from a printer that already works, and **Virtual
Testing** proves the draft loads before you touch hardware.

### Back up first

Do this while the printer is idle, before editing anything:

```bash
mkdir -p ~/yudx-backup
tar -czf ~/yudx-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
    ~/printer_data ~/klipper/.config ~/klipper/out
scp <user>@<host>:~/yudx-backup/printer-backup-*.tar.gz .
```

`~/printer_data` holds `printer.cfg`, `moonraker.conf`, `variables.cfg` (dock
positions, offsets, Z trims, pressure advance, current tool) and the Moonraker
databases; leave out `printer_data/gcodes` if it is large. For an SD-card or eMMC
host, also make a full image copy. Back up the OrcaSlicer profiles too, since the
`START_PRINT` line and post-processor change them.

### New build, or a printer you already have

- **New hardware** → write the host image ([Host and firmware](#host-and-firmware)), then do steps 9-12.
- **Existing working printer** → merge rather than replace: add the include line,
  delete the conflicting sections (`check_conflicts.py` lists them), and keep your
  motion, bed, endstop and probe settings. **Preserve `variables.cfg`** — it holds
  every saved position. [Converting an existing
  printer](conversion/README.md) has the procedure.

## Host and firmware

| Host | Image |
|---|---|
| Raspberry Pi 4/5 | [MainsailOS 64-bit](https://docs.mainsail.xyz/mainsailos/getting-started/raspberry-pi/) — easiest |
| BTT CB1 / CB2 | [BTT's own image](https://github.com/bigtreetech/CB1/releases) (Pi images will not boot); `nand-sata-install` moves it to eMMC |
| CM4 / CM5 | [MainsailOS / Raspberry Pi OS](https://www.raspberrypi.com/documentation/computers/compute-module.html#flashing-the-compute-module-emmc); eMMC needs the `nRPI_BOOT` jumper and `rpiboot` |
| Linux PC | Ubuntu/Debian, then [KIAUH](https://github.com/th33xitus/kiauh) |

Each MCU is built on the host with `make menuconfig && make` for one interface
only — changing CAN to USB later means reflashing. USB/DFU boards use
`make flash FLASH_DEVICE=/dev/serial/by-id/...`; SD-card boards take
`out/klipper.bin` as `firmware.bin`; CAN boards get
[Katapult](https://github.com/Arksine/katapult) first. Count the boards you will
flash: one mainboard, one or four heater boards, and a carriage board only if one
is fitted. [MCU interfaces](docs/interfaces.md#firmware-reminder) has the
per-board settings.

## Install

Steps 4 to 8 of the twelve, with the exact files and commands.

1. **Get the files.** Download `yudx-klipper-0.1.5-test.zip` from the
   [release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.5-test),
   the build under test. To follow the settings ahead of it, use
   `https://github.com/CNCTrix/yudx-klipper` (**Code → Download ZIP**; the GitHub
   app does not show that button) and read the banner at the top. The folder you
   need is **`toolchanger/`** — that folder *is* the package.

2. **Choose the MCU interface** with [mcu/README.md](mcu/README.md). Copy the
   matching `[mcu]` blocks into `00_config.cfg`, or delete `[mcu toolhead]` for a
   direct umbilical. Wiring: [wiring/README.md](wiring/README.md).

3. **Record the MCU IDs** before editing any config:

   ```bash
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0   # CAN
   ls /dev/serial/by-id/                                            # USB
   ```

   Run each command with one board plugged in, then again with the next, so you
   know which ID belongs to which board. Copy the **full** USB path — never
   `/dev/ttyUSB0`, which moves between reboots.

4. **Build the folder.** Either copy `toolchanger/` into
   `~/printer_data/config/`, next to `printer.cfg`, or let the installer write a
   filled-in copy — it also does step 6:

   ```bash
   python configure.py --out ~/yudx-install \
       --kinematics corexy --dock-style gantry \
       --interface can --hydra <uuid> --toolhead <uuid> \
       --dock-x 10 --dock-y 200 --pitch 40 \
       --pin PROBE_PIN=toolhead:gpio22
   ```

   The same command for the four-board set, on a CAN chain:

   ```bash
   python configure.py --out ~/yudx-install --heater-board micro4 \
       --toolhead-board can --hydra <micro4-1-uuid>
   ```

   The shape comes from `--kinematics`, `--xy-drive`, `--size` and
   `--dock-style`; `--printer "Name"` only labels the sheet. It lists any
   placeholder you have not supplied and exits non-zero while one remains. It
   writes `BUILD_SHEET.txt` next to the configs: machine, open placeholders and
   install order.

5. **Add the include** from `printer_snippet.cfg` to `printer.cfg`. The only
   active line is:

   ```ini
   [include toolchanger/*.cfg]
   ```

   Keep exactly one `[save_variables]`: yours (delete the block in
   `00_config.cfg`) or ours (delete yours).

6. **Replace every placeholder.** Search `toolchanger/` for `__` and fill each
   `__...__` token from step 3 (skip this if `configure.py` reported none left).
   They are invalid on purpose, so Klipper will not boot until they are all real.

7. **Set the machine-specific numbers.** Jog the carriage into dock 1 by hand,
   then save the dock row once with `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…]`.
   Docks on the flying gantry need no Z (`variable_dock_mount: 'flying_gantry'`);
   frame-mounted docks do — see [where the docks can
   go](docs/hardware.md#where-the-docks-can-go). Then set nozzle offsets per tool
   with `SAVE_TOOL_OFFSET`, tune PID, calibrate the shared extruder's
   `rotation_distance`
   ([procedure](docs/hardware.md#extruder-calibration--rotation_distance)), and
   set wipers with `SET_WIPE_POS TOOL=n X=… Y=…`. In the printer's own
   `[stepper_z]`, set `endstop_pin: probe:z_virtual_endstop` (see
   `printer_snippet.cfg`).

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
| `--heater-board` | `hydra` | `hydra`, `micro4` or `own`: what heats the eight hotends |
| `--heater-bus` | `can` | `can` or `usb`: how four Micro 4 boards reach the host. Refused for Hydra and own |
| `--own-boards FILE` | none | with `--heater-board own`, the JSON file that names your boards and their heater, thermistor and dock fan pins |
| `--build` | unset | `a`, `b`, `c` or `d`: the wiring table in one flag |
| `--toolhead-board` | from `--build` or `--interface` | `none`, `can`, `tool-lite` or `usb`: what sits on the carriage |
| `--hydra-bus` | from `--build` or `--interface` | `can` or `usb`: which bus the Hydra uses |
| `--interface` | `can` | `can`, `usb`, `mixed` or `direct`: which `[mcu]` blocks are written |
| `--hydra ID` | placeholder | Hydra CAN UUID, or its `/dev/serial/by-id/` path |
| `--toolhead ID` | placeholder | carriage board CAN UUID or USB path |
| `--kinematics` | `corexy` | `corexy` or `monolith` |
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
| `--tools N` | 8 | tools, from 1 up to the eight shipped tool files |
| `--part-fans` | `1` | `1` for two blowers on one output, `2` for two outputs driven together |
| `--mainboard NAME` | none | fills the seven changer pins from `machines/boards.json` when the table knows that board |
| `--list-mainboards` | off | print the board pin tables and where they come from, then exit |
| `--from-config PATH` | none | read the machine facts from a conversion `machine.json` |
| `--folder NAME` | `toolchanger` | the folder the copy is installed in, and the name in the include line |
| `--printer NAME` | `custom` | a label for the sheet only; it selects nothing |
| `--pin NAME=VALUE` | none | fill one `__NAME__`; repeatable, and what you re-run with |
| `--set NAME=VALUE` | none | change one shipped setting, such as `max_temp` |
| `--list-builds` | off | print the four builds and what they leave out, then exit |
| `--wizard` | off | asks the same questions on the terminal, then writes the copy |
| `--force` | off | replace `--out` if it already exists |

## Reference guides

**Start**

- [Pick your build](docs/start.md) — the machine questions, the four build letters and every flag.
- [Where this package fits](docs/upstream.md) — the machine upstream and the Klipper side here, the two ways to get the hardware, the mechanism in five numbers, and the map from upstream's example names to these settings.
- [Glossary of names](docs/glossary.md) — every board, section, file, command and setting this package names.

**Boards, wiring and firmware**

- [Pulsar3D Hydra](board-sets/pulsar3d-hydra/README.md) — one board for eight hotends: pins, CAN header, 5 A fuse, firmware.
- [Four Mellow Fly Micro 4 boards](board-sets/mellow-micro4-x4/README.md) — four boards, two hotends each: pin map, power budget, USB option, firmware.
- [MCU interfaces and firmware](docs/interfaces.md) — CAN, USB, mixed and direct, firmware reminders, safety notes.
- [MCU options](mcu/README.md) — the `[mcu]` blocks, your own heater boards, how to find IDs.
- [Wiring and power](wiring/README.md) — the three schemes, the toolhead board, adapters, fusing, grounding and termination.
- [Host setup](docs/host-setup.md) — install Katapult, bring `can0` up at 1 Mbit/s, set up the adapter.
- [What arrives](docs/parts.md) — the boards each way needs, what to inspect, and the table to fill with IDs.
- [Recovery](docs/recovery.md) — a board that stops answering, a board with no Katapult, a replaced board, a lost config.

**Install and convert**

- [Files and installation](docs/files.md) — file tree, where files go, disabling features.
- [Start from your own config](docs/bring-your-own-config.md) — read any `printer.cfg`, see what the changer adds or replaces, and build from that.
- [Converting an existing printer](conversion/README.md) — the generic procedure and two worked examples.
- [The converter](Printer%20Config%20Converter/README.md) — prepare a converted copy of an existing config.

**Test, calibrate and print**

- [For testers](docs/testers.md) — wiring, firmware, install and first test in build order, click by click.
- [Per-printer verification](docs/verify.md) — values to check before first power-on.
- [First tool change](docs/first-change.md) — the cold, one-dock-at-a-time checklist.
- [Hardware validation runbook](docs/validation.md) — the power-on-to-endurance sequence for issue #7.
- [Hardware, wiring and calibration](docs/hardware.md) — fans, power distribution, Z probe, nozzle offsets, extruder calibration.
- [Macro reference](docs/macros.md) — setup, commissioning and daily-use macros.
- [Print flow, slicer and Spoolman](docs/printing.md) — `START_PRINT`, OrcaSlicer `TOOLS_ORDER`, Spoolman.
- [Virtual Testing](Virtual%20Testing/README.md) — prove the config loads without hardware.
- [Integrations](integrations/README.md) — optional KAMP, mesh and filament sensors.
- [References and acknowledgements](docs/references.md) — upstream projects and licences.

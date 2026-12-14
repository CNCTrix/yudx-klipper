# YUDX 8-Tool Changer — Klipper configuration

Example configuration for an 8-hotend YUDX changer with a Pulsar3D Hydra and an
optional toolhead board. Tool count and board types are open choices: the
included files use this hardware as the worked example, and every per-printer
value is left in the files for you to change.

> **Testers: the build under test is `v0.1.0-test`, not this `main` branch.**
> Start at [For testers](docs/testers.md); the download is attached to the
> [release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.0-test),
> and nothing in it has run on a printer yet.

| Component | Connection | What it owns |
|---|---|---|
| **Pulsar3D Hydra** | CAN (`can0`, via BTT U2C or Mellow FLY-UTOC-1) or USB | 8 hotend heaters, 8 thermistors, 8 dock fans, controller fan |
| **Toolhead board — optional** (Mellow Fly Tool-Lite CAN; it fits the YUDX rear cavity, or wire the toolhead direct and use no board) | CAN via a UTOC-1/U2C adapter, 24 V from the printer PSU | shared YUDX extruder stepper, gantry hotend fan, part fan, Omron D2F-01 probe |
| **Klipper host** — Pi, CB1/CB2, CM4/CM5 or Linux PC | USB to the mainboard, CAN/USB to Hydra, CAN to the toolhead board | runs Klipper and Moonraker, holds the config |
| **Printer mainboard** (motion MCU) | USB to the host, own 24 V PSU | X/Y/Z, endstops, bed heater, frame fans, LEDs |

The **host** is the computer running Klipper — not a printer mainboard and not an
MCU. The **toolhead board is optional**: the stock YUDX wires the toolhead
directly to the mainboard pins, and adding a CAN board replaces those wires with
a bus connection; the package refers to it generically as `[mcu toolhead]` with
`toolhead:`-prefixed pins. See [mcu/](mcu/README.md) for the direct-umbilical
option. Every revision is recorded in [CHANGELOG.md](CHANGELOG.md).

## The layouts you can build

Two questions, independent of each other. Every page works for all eight
combinations; only the `[mcu]` blocks, the heater and fan pins, the dock fan
voltage and the dock LEDs change.

**What heats the eight hotends.** There are four ways, and the macros do not
care which: they ask for `[extruderN]` and `[dock_fan_tN]`, not for a board. The
shipped files use the Hydra as the worked example, nothing more.

| Way | Boards to flash | Heater power | Read |
|---|---|---|---|
| **Your own design** — your own heater outputs, wired and configured by you | whatever you already use | yours | [mcu/README.md](mcu/README.md) |
| **One Pulsar3D Hydra** — 8 heaters, 8 thermistors, 8 dock fans and 8 LEDs on one board, on CAN or USB | one | one 5 A heater fuse for all eight, about 120 W, so heat-ups stagger | [wiring/README.md](wiring/README.md) |
| **Four Mellow Fly Micro 4 boards** — two hotends each, 24 V dock fans, 5 A heater fuse per board | four | about 100 W per pair, so each pair can heat together | [board-sets/mellow-micro4-x4](board-sets/mellow-micro4-x4/README.md) |
| **Nine Mellow Fly Tool-Lite CAN boards** — one at each dock, three FLY-CANBUS expanders split CAN and 24 V | nine | one 5 A branch per hotend, no shared limit; no addressable LED output on this board | [board-sets/mellow-tool-lite-x9](board-sets/mellow-tool-lite-x9/README.md) |

**What sits on the carriage.**

| Option | Detail |
|---|---|
| Mellow Fly Tool-Lite CAN — the board the shipped pins are written for. The KF version is the same board with screw terminals | [the pin map](wiring/README.md#the-toolhead-board-fly-tool-lite-or-none) |
| nothing — direct umbilical to the printer mainboard | [direct.cfg.example](mcu/direct.cfg.example) |

The macros, the dock row, the nozzle offsets and the twelve steps below are the
same in every combination. The four-board set does not use `configure.py`; read
its page first.

## Status

**This package has not been run on a physical printer yet.** It is published for
testing, and real machine results are what it needs most.

What is verified today: the config loads and every macro body compiles in a
virtual Klipper harness ([Virtual Testing/](Virtual%20Testing/README.md)) on
eight machine shapes - AB or AWD XY, gantry or fixed, each leveling section
Klipper offers - the setup and post-processing scripts have unit tests, and CI
runs the harness on every push. What is **not** verified: heating and PID, the
heater budget (5 A / ~120 W on the shipped Hydra, one fuse per board on the
micro-board sets), CAN discovery and wiring, dock alignment, the latch, nozzle
offsets, tool-change timing and the print flow. Those are tracked in
[issues #4-#7](https://github.com/CNCTrix/yudx-klipper/issues).

**Scope:** CoreXY only, with two XY motors (AB) or four (AWD); Monolith is the
CoreXY variant of the same job. Cartesian, CoreXZ and delta machines are not
adapted - the intake refuses one and says why.

Klipper version: developed against Klipper master. The harness here used commit
`e6c3e65` (2026-11-27); CI pins that same commit, so a Klipper master push
cannot change what the gate tests, and a weekly job runs the gate against master
to catch upstream breakage; it opens an issue when a run fails and closes it when
a green run follows. No minimum version has been established, so
if a macro fails in a way this package does not explain, include the output of
`cd ~/klipper && git describe --tags --always` in the report.

Testing on a machine? Work through [docs/first-change.md](docs/first-change.md)
and then [docs/validation.md](docs/validation.md) in order, and report what
happened with the [hardware validation
form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml).
Never used a terminal? [For testers](docs/testers.md) walks the whole job in the order you do
it - assemble, wire, flash, install, set the docks, check the values that vary,
first tool change, measure - click by click.

## Order of operations

Do these in order. Each step links to the page that explains it, and these are
the same twelve steps as [For testers](docs/testers.md), which writes each one
out with what to type and what to expect.

Before step 1, two things:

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
| 4 | Download the release zip | [release](https://github.com/CNCTrix/yudx-klipper/releases/tag/v0.1.0-test) |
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

## Before you start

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
host, also make a full image copy — it is the only way back from a corrupted
filesystem or a bad flash. Back up the OrcaSlicer profiles too, since the
`START_PRINT` line and post-processor change them.

### Which starting point you are in

[Pick your build](docs/start.md) starts from your machine, not from a list of
products. Four questions, each answerable off the hardware in front of you:
what sits on the carriage (nothing, a CAN board, a USB board), which bus the
Hydra is on, where the docks park, and the motion. Your mainboard, adapter and
host are never picked from a list - whatever you own is described by those
answers, and a `--printer` name is only a label on the sheet. It
ends in one command, and that command writes a `BUILD_SHEET.txt` beside the
configs with the machine it settled on, the placeholders still open and the
order to install them.

The two installation paths are:

- **Fresh hardware** → write the host image (below), then do steps 9–12.
- **Existing working printer** → skip the host image and step 5 unless you are
  changing the CAN/USB interface. Do **not** reflash MCUs that already match.

When installing over a working printer, merge rather than replace: add the
include line, delete the conflicting sections (`check_conflicts.py` lists them),
and keep your motion, bed, endstop and probe settings. **Preserve
`variables.cfg`** — it holds every saved position.

## Host and firmware

| Host | Image |
|---|---|
| Raspberry Pi 4/5 | [MainsailOS 64-bit](https://docs.mainsail.xyz/mainsailos/getting-started/raspberry-pi/) — easiest |
| BTT CB1 / CB2 | [BTT's own image](https://github.com/bigtreetech/CB1/releases) (Pi images will not boot); `nand-sata-install` moves it to eMMC |
| CM4 / CM5 | [MainsailOS / Raspberry Pi OS](https://www.raspberrypi.com/documentation/computers/compute-module.html#flashing-the-compute-module-emmc); eMMC needs the `nRPI_BOOT` jumper and `rpiboot` |
| Linux PC | Ubuntu/Debian, then [KIAUH](https://github.com/th33xitus/kiauh) |

Each MCU is built on the host with `make menuconfig && make` for one interface
only — changing CAN/USB later means reflashing. USB/DFU boards use
`make flash FLASH_DEVICE=/dev/serial/by-id/...`; SD-card boards take
`out/klipper.bin` as `firmware.bin`; CAN boards get
[Katapult](https://github.com/Arksine/katapult) first. A stock direct-wired
printer needs two builds (mainboard and Hydra), plus a third only if a toolhead
board is fitted. Full detail in
[docs/interfaces.md](docs/interfaces.md#firmware-reminder).

## Install

Steps 4 to 8 of the twelve, with the exact clicks, files and commands.

1. **Get the files.** Download the ZIP from
   `https://github.com/CNCTrix/yudx-klipper` (**Code → Download ZIP**; the
   GitHub app does not show that button). The folder you need is
   **`toolchanger/`** — that folder *is* the package.

2. **Choose the MCU interface** with [mcu/README.md](mcu/README.md). Copy the
   matching `[mcu]` blocks into `00_config.cfg` (they replace the CAN blocks
   shipped there), or delete `[mcu toolhead]` for a direct umbilical. Wiring:
   [wiring/README.md](wiring/README.md).

3. **Record the MCU IDs** before editing any config:

   ```bash
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0   # CAN
   ls /dev/serial/by-id/                                            # USB
   ```

   Run each command with one board plugged in, then again with the other, so you
   know which ID belongs to which board. Copy the **full** USB path — never
   `/dev/ttyUSB0`, which moves between reboots.

   ```text
   Hydra      CAN UUID: ____________________   USB path: ____________________
   Toolhead   CAN UUID: ____________________   USB path: ____________________
   Mainboard  USB path: ____________________
   ```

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

   The shape comes from `--kinematics`, `--xy-drive`, `--size` and
   `--dock-style`; `--printer "Name"` only labels the sheet.
   It lists any placeholder you have not supplied and exits
   non-zero while one remains, so it can run in a script, and it writes
   `BUILD_SHEET.txt` next to the configs - machine, open placeholders, install
   order - for the steps below.

5. **Add the include** from `printer_snippet.cfg` to `printer.cfg`. The only
   active line is:

   ```ini
   [include toolchanger/*.cfg]
   ```

   Keep exactly one `[save_variables]`: yours (delete the block in
   `00_config.cfg`) or ours (delete yours). Converting an existing printer?
   Follow [`conversion/`](conversion/README.md).

6. **Replace every placeholder.** Search `toolchanger/` for `__` and fill each
   `__...__` token from step 3 (skip this if `configure.py` reported none left).
   They are invalid on purpose, so Klipper will not boot until they are all real.

7. **Set the machine-specific numbers.** Jog the carriage into dock 1 by hand,
   then save the dock row once with `SET_DOCK_ROW X=… Y=… [Z=…] [PITCH=…]` (T0's
   dock centre, the dock height, and the measured spacing). Docks on the flying
   gantry need no Z (`variable_dock_mount: 'flying_gantry'`); frame-mounted
   docks do - see
   [where the docks can go](docs/hardware.md#where-the-docks-can-go). Then set
   nozzle offsets per tool with `SAVE_TOOL_OFFSET`, tune PID, calibrate the
   shared extruder's `rotation_distance`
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
    nozzle offsets and Z trims all work with a cold hotend — the latch E-moves
    are mechanical. Run `TEST_DOCK TOOL=0 DRY=1`, then `CHANGE_TOOL TOOL=1` while
    supervising, then a short print. Run `_TCH_POWER_STATUS` with the used tools
    at target and check the total against the 120 W limit.

Files in `mcu/` and `optional/` are examples and are not installed as-is — see
[docs/files.md](docs/files.md) for what each one is.

## Reference guides

- [Glossary of names](docs/glossary.md) — every board, section, file, command and setting this package names, what the real item is and what it does.
- [What arrives](docs/parts.md) — the boards each way needs, what to inspect before you build, what no box contains, and the table to fill with UUIDs.
- [Host setup](docs/host-setup.md) — install Katapult, bring `can0` up at 1 Mbit/s, set up the U2C or UTOC-1, and count the nodes before you flash.
- [Recovery](docs/recovery.md) — a board that stops answering, a board with no Katapult, a replaced board, and a lost config.
- [MCU interfaces and firmware](docs/interfaces.md) — CAN, USB, mixed and direct, firmware reminders, safety notes.
- [Files and installation](docs/files.md) — file tree, where files go, disabling features.
- [Start from your own config](docs/bring-your-own-config.md) — read any `printer.cfg` (prebuilt, kit or custom), see what the changer adds or replaces, and build from that.
- [Macro reference](docs/macros.md) — setup, commissioning and daily-use macros.
- [Print flow, slicer and Spoolman](docs/printing.md) — `START_PRINT`, OrcaSlicer `TOOLS_ORDER`, Spoolman.
- [Hardware, wiring and calibration](docs/hardware.md) — fans, power distribution, Z probe, nozzle offsets, extruder calibration.
- [Per-printer verification](docs/verify.md) — values to check before first power-on.
- [First tool change](docs/first-change.md) — the cold, one-dock-at-a-time checklist for a new machine.
- [For testers](docs/testers.md) — wiring, firmware, install and first test in build order, click by click, for someone who has never used a terminal.
- [Hardware validation runbook](docs/validation.md) — the power-on-to-endurance sequence for issue #7, with the expected reading at every step.
- [Alternative rear board set: 4 × Mellow Fly Micro 4](board-sets/mellow-micro4-x4/README.md) — an optional build that swaps the one Hydra for four boards, two hotends each, with its own pin map, power budget and firmware build.
- [References and acknowledgements](docs/references.md) — upstream projects and licences.

# YUDX 8-Tool Changer — Klipper configuration

Example configuration: an 8-hotend YUDX changer with a Hydra and a generic
toolhead board. Tool count and board types are open choices — the included
files use that hardware as the worked example, and all per-printer values
are left in the files for the end user to modify.

| Component | Connection | What it owns |
|---|---|---|
| **Pulsar3D Hydra** | CAN (`can0`, via BTT U2C or Mellow FLY-UTOC) or USB to the host | 8 hotend heaters, 8 thermistors, 8 frame/dock fans, controller fan |
| **Toolhead board — OPTIONAL** (e.g. Mellow Fly Lite CAN, which fits the YUDX rear cavity under the rear cap) | CAN to the host via a UTOC/U2C USB-to-CAN adapter. 24 V power from the printer mainboard PSU | Shared YUDX extruder stepper, gantry hotend fan, part cooling fan, Omron D2F-01 Z probe |
| **Klipper host** — Raspberry Pi, CB1, CB2, CM4, CM5 or Linux PC | USB to the printer mainboard; CAN/USB to Hydra; CAN to the toolhead board | Runs Klipper (klippy) and Moonraker; holds the configuration files |
| **Printer mainboard** (motion MCU) | USB to the host; its own 24 V PSU | X/Y/Z motion, endstops, bed heater, frame fans, LEDs |

The **host** is the computer running Klipper — a Raspberry Pi, CB1, CB2, CM4,
CM5 or a Linux PC. It is not a printer mainboard and not an MCU; it talks to
the printer mainboard over USB, to Hydra over CAN or USB, and to the toolhead
board over CAN. The printer mainboard is the separate motion-controller MCU
that drives X/Y/Z and the bed.

**The toolhead board is optional.** The stock YUDX is wired directly from the
toolhead to the printer mainboard pins — there is no toolhead MCU. Adding a
CAN toolhead board is an upgrade that replaces those individual wires
with a bus connection; the Mellow Fly Lite is the board we researched as
fitting in the rear cavity under the rear cap. When fitted, the toolhead
board is referred to generically as `[mcu toolhead]` with `toolhead:`-prefixed
pins — enable the matching firmware and replace the pin names with the
board's actual pins. The direct-umbilical option (no toolhead MCU, pins on
the mainboard) is described in [mcu/](mcu/README.md).

Every revision of this package is documented in
[CHANGELOG.md](CHANGELOG.md).

## Full order of operations — read this first

This is the whole journey in plain language. Each link goes to a folder with
its own step-by-step instructions.

| Step | What you do | Where the instructions are |
|---|---|---|
| 1 | **Back up** your current printer host and slicer settings | [Back up below](#️-back-up-the-existing-printer-first) |
| 2 | **Choose your starting point**: fresh host, or existing working printer | [Start here](#-start-here--install-in-this-order) |
| 3 | **Set up the host** (fresh installs only) and install Klipper/Moonraker/Mainsail | [Step 0 below](#step-0--set-up-the-host-fresh-installs-only) |
| 4 | **Choose the interface**: direct wiring, CAN, or USB for the Hydra, with or without a Fly Lite | [mcu/](mcu/README.md) |
| 5 | **Flash firmware** for the mainboard, Hydra and optional toolhead board | [wiring/](wiring/README.md) and [Firmware reminder](docs/interfaces.md#firmware-reminder) |
| 6 | **Existing printer only:** download your config into the converter, check it, and make a converted copy | [Printer Config Converter/](Printer%20Config%20Converter/README.md) |
| 7 | **Convert** the stock config using the worked examples and manual values | [conversion/](conversion/README.md) |
| 8 | **Install** `toolchanger/`, add the include line, replace placeholders, set dock/offset/wiper values | [Steps 5–7 below](#-start-here--install-in-this-order) |
| 9 | **Optional features**: KAMP adaptive mesh, exclude object, inline filament sensors | [integrations/](integrations/README.md) |
| 10 | **Validate virtually** with Test 1 (config/macros), Test 2 (UI), Test 3 (your config) | [Virtual Testing/](Virtual%20Testing/README.md) |
| 11 | **Power on and commission** on the real machine: Config Check, dock tests, offsets, extrusion calibration, short print | [First power-on below](#-start-here--install-in-this-order) |

The two preparation folders are separate on purpose:

- **Printer Config Converter** prepares a draft from a printer that already works.
- **Virtual Testing** proves the draft loads before you touch hardware.

## ⭐ Start here — install in this order

Follow these steps first, then use the reference guides linked at the end
of this page to look things up.

### Which starting point are you in?

- **Fresh hardware / no OS on the host** → do the backup below if there is
  anything on the storage worth keeping, then Step 0, then steps 1–10.
- **Existing working printer** (host already runs Klipper/Moonraker/Mainsail
  and the printer moves and heats) → do the backup below, then **skip Step 0**
  and go straight to steps 1–10. Only reflash MCU firmware if you are
  changing the CAN/USB interface.

### ⚠️ Back up the existing printer first

Do this before editing a single file, even if you think nothing can break.
Take the backup **while the printer is idle and not printing**.

1. SSH into the host and make a dated archive of the config, saved state,
   firmware configuration and any built firmware:

   ```bash
   mkdir -p ~/yudx-backup
   tar -czf ~/yudx-backup/printer-backup-$(date +%Y%m%d-%H%M).tar.gz \
       ~/printer_data ~/klipper/.config ~/klipper/out
   ```

   `~/printer_data` contains `printer.cfg`, `moonraker.conf`, `variables.cfg`
   (saved dock positions, tool offsets, pressure advance, current tool) and
   the Moonraker databases. Exclude `printer_data/gcodes` from the archive if
   it is large.

2. Copy the archive to your PC and keep it somewhere safe:

   ```bash
   scp <user>@<host>:~/yudx-backup/printer-backup-*.tar.gz .
   ```

   You can also download it from the Mainsail/Fluidd file manager, or use
   WinSCP. Verify the copied file exists on the PC before continuing.

3. **Belt-and-braces:** for a Raspberry Pi or other SD/eMMC host, power the
   host down, remove the SD card (or use `rpiboot` for a Compute Module) and
   make a full image copy with Raspberry Pi Imager's SD-copy tool or `dd`.
   Store it next to the archive.

4. On the PC, also back up the **OrcaSlicer configuration folder** — printer,
   process and filament profiles, plus any custom G-code you are about to
   replace. The new `START_PRINT` line and post-processing script change
   those settings.

If something goes wrong, restore the archive rather than trying to unpick
half-finished edits. A full image is the only way back from a corrupted
filesystem or a bad firmware flash.

### If the printer is already running

- **Do not reflash the MCUs just because you are installing this package.**
  If the existing firmware already matches the interface you want (CAN or
  USB), leave it alone. Reflash only when changing the interface, and keep
  the old `out/klipper.bin` from your backup.
- **Merge, don't replace, `printer.cfg`.** Add the include line from
  `printer_snippet.cfg` and remove the conflicting sections listed in the
  "Conflicts to remove from each base `printer.cfg`" section below. Keep your
  existing motion, bed, endstop and probe settings.
- **Preserve `variables.cfg`.** Saved dock positions, nozzle offsets, Z trims
  and pressure advance live there. Do not let a fresh install overwrite it.
- Check that the installed Klipper version is reasonably current, then run
  `FIRMWARE_RESTART` and confirm `Config Check [OK]` before moving anything.

### Step 0 — Set up the host (fresh installs only)

Before building the MCU firmware below, decide which interface you want using
step 2 of this checklist — the firmware is built for one interface only and
cannot be changed later without reflashing.

The **host** is a Linux computer; it is not flashed with Klipper firmware.
You write an OS image to its storage, then install Klipper, Moonraker and
Mainsail as software. The printer mainboard and Hydra are **separate MCUs**
and do get firmware flashed — see "MCU firmware" below. A toolhead board is
optional; only flash one if you have fitted it.

| Host | What to write/install | Difficulty |
|---|---|---|
| Raspberry Pi 4/5 | MainsailOS 64-bit on a quality 32 GB microSD | Easiest — recommended |
| BTT CB1 / CB2 | BTT's own image (standard Pi images will not boot) | Moderate |
| CM4 / CM5 | MainsailOS / Raspberry Pi OS to microSD or onboard eMMC | Moderate |
| Linux PC | Ubuntu/Debian, then Klipper + Moonraker + Mainsail via KIAUH | Easy if you already run Linux |

#### Raspberry Pi 4/5

1. Install [Raspberry Pi Imager](https://www.raspberrypi.com/software/).
2. Choose **Other specific-purpose OS → 3D printing → MainsailOS (64-bit)**;
   see the [MainsailOS installation guide](https://docs.mainsail.xyz/mainsailos/getting-started/raspberry-pi/).
3. In the Imager's advanced settings, set hostname, Wi-Fi, username/password
   and enable SSH. Write the image to a good 32 GB microSD card.
4. Boot the Pi, open `http://mainsailos.local` in a browser and SSH in to
   configure it.

#### BTT CB1 / CB2

These are Allwinner-based boards and need BTT's custom image:

1. Download the image from
   [CB1 releases](https://github.com/bigtreetech/CB1/releases) or
   [CB2 releases](https://github.com/bigtreetech/CB2/releases).
2. Write it to microSD with balenaEtcher, or with Raspberry Pi Imager using
   **Use Custom**. Before booting, edit `system.cfg` in the `BOOT` partition
   to add Wi-Fi credentials, or use Ethernet.
3. Boot, SSH in as `biqu` / `biqu` and change the password immediately.
4. To move the OS to onboard eMMC, run `sudo nand-sata-install` and choose
   **Boot From eMMC**. Direct PC flashing (sunxi-fel for CB1, RKDevTool for
   CB2) is documented in the
   [BTT CB1/CB2 firmware guides](https://global.bttwiki.com/Software%20Installation.html).

#### CM4 / CM5 (Compute Modules)

A Compute Module needs a carrier/IO board:

- **Lite variants** have no eMMC — write the image to a microSD card on the
  carrier and boot as with a normal Pi.
- **eMMC variants** — follow the
  [official Raspberry Pi flashing guide](https://www.raspberrypi.com/documentation/computers/compute-module.html#flashing-the-compute-module-emmc):
  seat the module on its IO board, fit the `nRPI_BOOT` ("disable eMMC boot")
  jumper **before powering on**, connect the USB-slave port to a PC, run
  [`rpiboot`](https://github.com/raspberrypi/usbboot) so the eMMC appears as
  a USB drive, flash it with Raspberry Pi Imager (or `dd`), then remove the
  jumper and power-cycle.

#### Linux PC

Install Ubuntu/Debian normally, then use
[KIAUH](https://github.com/th33xitus/kiauh) (or the manual steps in the
[Klipper installation docs](https://www.klipper3d.org/Installation.html)) to
install Klipper, Moonraker and Mainsail. There is no image to flash.

#### MCU firmware (the actual flashing)

Each MCU is built and flashed separately on the host. See the
[Klipper firmware instructions](https://www.klipper3d.org/Installation.html#building-and-flashing-the-micro-controller).

```bash
cd ~/klipper
make menuconfig   # architecture, processor, clock, CAN or USB
make
```

- **USB/DFU boards:** `make flash FLASH_DEVICE=/dev/serial/by-id/...`
- **SD-card boards:** copy `out/klipper.bin` to a FAT32 card as `firmware.bin`,
  insert it in the *board's* slot and power-cycle (it becomes `FIRMWARE.CUR`).
- **CAN boards** (Hydra, and the toolhead board if fitted): flash
  [Katapult](https://github.com/Arksine/katapult) first, then use `flashtool.py`
  as described in the "Firmware reminder" section below.

For the stock direct-wired printer that means **two** firmware builds: the
printer mainboard and the Hydra. Add a third for the toolhead board only if
you have installed one.

Once the host is running, continue with the install:

1. **Get the files.** Open the repository in a normal web browser — the
   GitHub mobile app does not show the desktop download controls:
   `https://github.com/CNCTrix/yudx-klipper`
   Tap **Code → Download ZIP**, or open this direct link on the phone:
   `https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip`
   Unzip it. The folder you need is **`toolchanger/`** — that folder *is*
   the macros. There is no separate macro download.

2. **Choose the MCU interface.** Decide CAN, USB, mixed, or direct using
   [mcu/README.md](mcu/README.md). On a fresh install, flash the matching
   firmware as described in Step 0 before continuing. Copy the `[mcu]` blocks
   from the matching example in `mcu/` into `toolchanger/00_config.cfg`,
   replacing the CAN blocks already there. For a direct umbilical, delete the
   `[mcu toolhead]` block instead. For actual 24 V and CAN wiring — including
   the optional Fly Lite, UTOC-1/U2C and Hydra — see
   [wiring/README.md](wiring/README.md).

3. **Collect and record the MCU IDs.** Write every identifier down in a note
   on your PC before editing any config. Do not rely on remembering them.

   | ID | Where it comes from | Where it goes |
   |---|---|---|
   | **Hydra** CAN UUID or USB path | commands below | `[mcu Hydra]` in `00_config.cfg` |
   | **Toolhead** CAN UUID — only if fitted | commands below | `[mcu toolhead]` in `00_config.cfg` |
   | **Printer mainboard** USB path | `ls /dev/serial/by-id/` | `[mcu]` in your own `printer.cfg` |

   **CAN** — with both boards flashed for CAN, `can0` up and 120 Ω termination
   at each physical end of the bus:

   ```bash
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
   ```

   Run it once with both boards powered, then again with one board unplugged,
   so you know which UUID belongs to which board. If it prints nothing, check
   `sudo ip link show can0`, the termination, the 1,000,000 baud setting and
   the wiring.

   **USB** — with the Hydra flashed for USB and plugged in:

   ```bash
   ls /dev/serial/by-id/
   ```

   Run it, plug in one board, run it again — the new line is that board's
   path. Copy the **full** path; never use `/dev/ttyUSB0`, which can change
   after a reboot.

   **Mixed:** use the CAN command for the CAN board and `ls` for the USB
   board. **Direct umbilical:** you only need the mainboard USB path.

   Keep the results with your backup, in a note like this:

   ```text
   Hydra      CAN UUID: ____________________   USB path: ____________________
   Toolhead   CAN UUID: ____________________   USB path: ____________________
   Mainboard  USB path: ____________________
   ```

   More detail is in [mcu/README.md](mcu/README.md).

4. **Put the files on the Klipper host.** Copy the whole `toolchanger/`
   folder into `~/printer_data/config/` next to `printer.cfg` on the
   Raspberry Pi / CB1 / CM4 / PC running Klipper. That is the install —
   nothing else from this repo goes on the host yet.

5. **Wire up `printer.cfg`.** Add the contents of `printer_snippet.cfg`
   into `printer.cfg`. The only active line is:

   ```ini
   [include toolchanger/*.cfg]
   ```

   Keep exactly one `[save_variables]`: either your existing one (delete the
   block in `00_config.cfg`) or ours (remove the stock one). If you are
   converting an existing printer rather than starting fresh, follow the
   worked procedures in [`conversion/`](conversion/README.md).

6. **Replace every placeholder.** Search `toolchanger/` for `__` and
   replace each `__...__` token with a real pin, CAN UUID or USB ID from the
   note you made in step 3. They are intentionally invalid so Klipper refuses
   to boot until all of them are filled in.

7. **Set the machine-specific numbers.** In each `tool_N.cfg`: real dock
   X/Y and nozzle offsets, and tune PID values. Calibrate the shared
   extruder's `rotation_distance` as described in "Extruder calibration"
   below. Then set the wiper positions with `SET_WIPE_POS TOOL=n X=… Y=…`.
   In the printer's own
   `[stepper_z]`, set `endstop_pin: probe:z_virtual_endstop` (see
   `printer_snippet.cfg`).

8. **Configure OrcaSlicer.** Add the post-processing script and the
   `START_PRINT` line from the "OrcaSlicer 2.5.3: automatic TOOLS_ORDER"
   section below. Skip this only if you supply `TOOLS_ORDER` by hand.

9. **First power-on.** Restart Klipper and confirm `Config Check [OK]` in
   the console. Fix any `Toolchanger: Error:` line before moving the
   machine.

10. **Commission at low speed.** For cold setup work — dock alignment,
    `TEST_DOCK`, `TOOL_ALIGN_*`, nozzle-offset and Z-trim calibration —
    enable the optional dummy extruder first (see below) so the gear
    E-moves are legal without heating a hotend. Then run
    `TEST_DOCK TOOL=0 DRY=1`, then `CHANGE_TOOL TOOL=1` while supervising,
    and finally a short print. Run
    `_TCH_POWER_STATUS` once the used tools are at target to check the
    real heater wattage against the 120 W limit.

Files in `mcu/` and `optional/` are examples and are not installed as-is —
see the "Files" section below for what each one is for.

**During commissioning, enable the dummy extruder.** The YUDX opens and
closes its gears with E-moves, and Klipper blocks E-moves while the active
extruder is below `min_extrude_temp`. Without the dummy, every cold gear move
first heats a hotend to 170 °C — slow, and awkward while measuring dock
positions or nozzle offsets. To enable it:

1. Copy `optional/dummy_extruder.cfg.example` into `toolchanger/` as
   `dummy_extruder.cfg` (the wildcard include picks it up).
2. Set `variable_use_dummy_extruder: True` in `00_config.cfg`.
3. Replace `__DUMMY_HEATER_PIN__` with an unused GPIO on the toolhead board
   or mainboard. Connect **nothing** to that pin and do not PID-tune it.

It defines a ninth logical extruder with `min_extrude_temp: 0`, so gear moves
stay legal with everything cold. You can disable it again for normal printing
once docking and offsets are dialed in — the 170 °C idle staging covers gear
moves during prints.

## Reference guides

The install steps above are the only required reading. These pages hold the
reference material that used to live in this file:

- [MCU interfaces and firmware](docs/interfaces.md) — CAN, USB, mixed and direct, firmware reminders, safety notes.
- [Files and installation](docs/files.md) — file tree, where files go, installation, disabling features.
- [Macro reference](docs/macros.md) — setup and commissioning macros, daily-use and tier-2/3 suites.
- [Print flow, slicer and Spoolman](docs/printing.md) — `START_PRINT`, OrcaSlicer `TOOLS_ORDER`, Spoolman.
- [Hardware, wiring and calibration](docs/hardware.md) — fans, power distribution, Z probe, nozzle offsets, extruder calibration.
- [Per-printer verification](docs/verify.md) — values to check before first power-on.
- [References and acknowledgements](docs/references.md) — upstream projects and licences.

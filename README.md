# YUDX 8-Tool Changer — Klipper configuration

Example configuration: an 8-hotend YUDX changer with a Hydra and a generic
toolhead board. Tool count and board types are open choices — the included
files use that hardware as the worked example, and all per-printer values
are left in the files for the end user to modify.

| Component | Connection | What it owns |
|---|---|---|
| Pulsar3D **Hydra** | CAN (`can0`, via BTT U2C or Mellow FLY-UTOC) or USB to the host | 8 hotend heaters, 8 thermistors, 8 frame/dock fans, controller fan |
| **Toolhead board — OPTIONAL** (e.g. Mellow Fly Lite CAN, which fits the YUDX rear cavity under the rear cap) | CAN to the host via UTOC/U2C. USB only with a board that supports USB Klipper firmware — the Fly Lite is CAN/RS232, its Type-C is for flashing. **24 V power from the printer mainboard PSU** | Shared YUDX extruder stepper, gantry hotend fan, part cooling fan, **Omron D2F-01 Z probe** |
| **Klipper host** — Raspberry Pi, CB1, CB2, CM4, CM5 or Linux PC | USB to the printer mainboard; CAN/USB to Hydra; CAN to the Fly Lite toolhead board (USB needs a different board) | Runs Klipper (klippy) and Moonraker; holds the configuration files |
| **Printer mainboard** (motion MCU) | USB to the host; its own 24 V PSU | X/Y/Z motion, endstops, bed heater, frame fans, LEDs |

The **host** is the computer running Klipper — a Raspberry Pi, CB1, CB2, CM4,
CM5 or a Linux PC. It is not a printer mainboard and not an MCU; it talks to
the printer mainboard over USB, to Hydra over CAN or USB, and to the toolhead
board over CAN (the Mellow Fly Lite is CAN/RS232 only — its Type-C port is for
flashing, not runtime USB). A toolhead board in USB mode must be a different,
USB-capable board. The printer mainboard is the separate motion-controller MCU
that drives X/Y/Z and the bed.

**The toolhead board is optional.** The stock YUDX is wired directly from the
toolhead to the printer mainboard pins — there is no toolhead MCU. Adding a
CAN toolhead board is an upgrade that replaces those individual wires
with a bus connection; the Mellow Fly Lite is the board we researched as
fitting in the rear cavity under the rear cap. When fitted, the toolhead
board is referred to generically as `[mcu toolhead]` with `toolhead:`-prefixed
pins — enable the matching firmware (CAN for the Fly Lite; USB only if you
fitted a different, USB-capable board) and replace the pin names with the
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
| 4 | **Choose the interface**: direct wiring, CAN, or USB for the Hydra (the Fly Lite toolhead board is CAN-only), with or without a Fly Lite | [mcu/](mcu/README.md) |
| 5 | **Flash firmware** for the mainboard, Hydra and optional toolhead board | [wiring/](wiring/README.md) and [Firmware reminder](#firmware-reminder) |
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

Everything after this section is reference material. Follow these steps
first, then use the later sections to look things up.

**Which starting point are you in?**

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

**Raspberry Pi 4/5**

1. Install [Raspberry Pi Imager](https://www.raspberrypi.com/software/).
2. Choose **Other specific-purpose OS → 3D printing → MainsailOS (64-bit)**;
   see the [MainsailOS installation guide](https://docs.mainsail.xyz/mainsailos/getting-started/raspberry-pi/).
3. In the Imager's advanced settings, set hostname, Wi-Fi, username/password
   and enable SSH. Write the image to a good 32 GB microSD card.
4. Boot the Pi, open `http://mainsailos.local` in a browser and SSH in to
   configure it.

**BTT CB1 / CB2**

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

**CM4 / CM5 (Compute Modules)**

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

**Linux PC**

Install Ubuntu/Debian normally, then use
[KIAUH](https://github.com/th33xitus/kiauh) (or the manual steps in the
[Klipper installation docs](https://www.klipper3d.org/Installation.html)) to
install Klipper, Moonraker and Mainsail. There is no image to flash.

**MCU firmware (the actual flashing)**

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
   | Hydra CAN UUID or USB path | commands below | `[mcu Hydra]` in `00_config.cfg` |
   | Toolhead CAN UUID — **only if fitted** (USB path only for a different, USB-capable board) | commands below | `[mcu toolhead]` in `00_config.cfg` |
   | Printer mainboard USB path | `ls /dev/serial/by-id/` | `[mcu]` in your own `printer.cfg` |

   **CAN** — with both boards flashed for CAN, `can0` up and 120 Ω termination
   at each physical end of the bus:

   ```bash
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
   ```

   Run it once with both boards powered, then again with one board unplugged,
   so you know which UUID belongs to which board. If it prints nothing, check
   `sudo ip link show can0`, the termination, the 1,000,000 baud setting and
   the wiring.

   **USB** — with the Hydra (or a USB-capable toolhead board) flashed for USB
   and plugged in. The Mellow Fly Lite is **not** a USB device at runtime — its
   Type-C port is for flashing only; keep it on CAN:

   ```bash
   ls /dev/serial/by-id/
   ```

   Run it, plug in one board, run it again — the new line is that board's
   path. Copy the **full** path; never use `/dev/ttyUSB0`, which can change
   after a reboot.

   **Mixed:** use the CAN command for the CAN board and `ls` for the USB
   board. With a Fly Lite fitted, the toolhead board stays on CAN and only the
   Hydra can be the USB board. **Direct umbilical:** you only need the mainboard
   USB path.

   Keep the results with your backup, in a note like this:

   ```text
   Hydra      CAN UUID: ____________________   USB path: ____________________
   Toolhead   CAN UUID: ____________________   USB path: ________ (non-Fly board only)
   Mainboard  USB path: ____________________
   ```

   The Fly Lite has no USB path — leave that field blank unless you fitted a
   different, USB-capable toolhead board.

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

## CAN, USB, mixed, or direct — choose one

Klipper's MCU firmware decides the interface at build time; changing only the
config is not enough. Pick one option and copy its `[mcu]` blocks into
`toolchanger/00_config.cfg`, replacing the CAN blocks that ship there
(for the direct umbilical, delete the `[mcu toolhead]` block instead):

- **[CAN only](mcu/canbus.cfg.example)** — both boards on `can0` via BTT U2C or Mellow FLY-UTOC; thin moving harness.
- **[USB only](mcu/usb.cfg.example)** — both boards on `/dev/serial/by-id/`; simplest wiring. **Not with the Mellow Fly Lite** — it has no USB runtime mode; this needs a different, USB-capable toolhead board.
- **[Mixed CAN + USB](mcu/mixed.cfg.example)** — e.g. frame-mounted Hydra on USB and the moving toolhead board on CAN. With the Fly Lite, only this arrangement works; the inverse (Fly Lite on USB) does not.
- **[Direct umbilical](mcu/direct.cfg.example)** — no toolhead board: the shared extruder stepper, both toolhead fans and the Z probe are wired to the printer mainboard through the umbilical.

See [mcu/README.md](mcu/README.md) for UUID/device-path lookup, firmware notes,
and exactly which blocks to copy. For how the 24 V power and CAN wiring is
routed between the supplies, mainboard, Hydra, UTOC/U2C and optional toolhead
board, see [wiring/README.md](wiring/README.md).

| | CAN | USB |
|---|---|---|
| Host hardware | BTT U2C or Mellow FLY-UTOC, `can0`, 120 Ω termination at bus ends | Plain USB cable, no bus or termination |
| Board firmware | CAN at 1 Mbps, UUID lookup | USB firmware, `/dev/serial/by-id/` path |
| `[mcu ...]` setting | `canbus_uuid: __..._CAN_UUID__` | `serial: /dev/serial/by-id/__..._USB_ID__` |
| Moving harness | Thin — preferred for a moving toolhead board | Adds a USB cable to the drag chain |

**The Mellow Fly Lite is CAN-only at runtime** (CAN/RS232; its Type-C port is
for flashing). The USB column above applies to the Hydra or to a different,
USB-capable toolhead board — never to the Fly Lite.

`00_config.cfg` ships with the CAN blocks active. If USB or mixed is chosen,
replace the `[mcu Hydra]` block — and the `[mcu toolhead]` block too **only if
you fitted a USB-capable toolhead board**. The Fly Lite must keep its CAN
block. Do not leave a CAN and a USB block for the same board active at once.
All other files are communication-agnostic.

Mixed setups are fully supported: only the `[mcu]` block for the board being
moved changes. Everything else — pin names, heaters, fans, macros — stays
the same.

> The YUDX itself has no firmware — the tool heads are passive. The only
> "conversion" from RepRapFirmware is replacing the RRF `tfree/tpost` files
> with these Klipper macros. The Hydra is a **native Klipper** board.

## ⚠️ Read before starting Klipper

1. **Replace every `__PLACEHOLDER__` token** with a real pin, UUID or USB ID.
   The placeholders are intentionally invalid so Klipper refuses to boot
   until they have all been edited — that is a safety feature.
2. `Hydra:...` pins are filled in from Pulsar3D's `Hydra_example.cfg` and are
   a known-good starting point. Verify against the actual board revision and
   wiring before energising anything.
3. **All hotends on the Hydra share one 5 A heater fuse (~120 W aggregate).**
   Pulsar3D's hardware reference notes that the board survived roughly
   **700 W (29.2 A at 24 V)** during development, but explicitly states that
   this was a test of the PCB's power-handling capability, **not a published
   continuous operating rating**. The 5 A fuse remains the governing
   protection: it is a time-delay overcurrent device, so brief overloads may
   pass before it opens, and sustained overload will still blow it. The
   700 W test also exceeds the board's published 20.5 A aggregate input limit.

   With the example's 48 W heaters this limit is a hard constraint: two
   heaters at full PWM draw 96 W (4 A) — inside the limit — while three
   would draw 144 W (6 A) and eventually blow the fuse. Klipper's
   `max_power` is a static per-heater PWM cap and cannot enforce a shared
   budget, so the package ships `max_power: 1.0` per heater (a 48 W heater
   needs full power to reach printing temperature) plus a **power-aware
   heating scheduler** (`_TCH_HEAT_TICK` in `02_setup.cfg`). It estimates
   the live draw from each heater's PWM and only starts a queued heater
   while the total stays under `variable_max_watts` (100 W by default),
   with a hard cap of two simultaneous ramps. Tools used by a print are
   held at `idle_temp` (170 °C) between passes; only the mounted tool and
   the next tool in `TOOLS_ORDER` run at slicer temperature. Do not raise
   `variable_max_watts` or heat tools outside the scheduler without
   confirming the 120 W aggregate interpretation with Pulsar3D. Never
   bypass or replace the factory fuse.
4. The YUDX gear open/close is done by **E-moves** on the shared stepper.
   Klipper blocks E-moves below `min_extrude_temp`; the JIT preheater keeps
   the incoming tool hot before a swap, and the optional dummy extruder
   covers cold manual operations.
5. Hall sensors / dock switches are **not implemented** by the YUDX macros.
   The placeholders are commented out in `02_setup.cfg` / `optional/`, and
   the design prefers Omron D2F switches over hall sensors for any future
   tool-presence detection.

## Files

```
yudx-klipper/
├── README.md                 this file
├── CHANGELOG.md              revision reference chart — every change, in order
├── printer_snippet.cfg       add these lines to printer.cfg
├── toolchanger/              ← include with: [include toolchanger/*.cfg]
│   ├── 00_config.cfg         MCUs, save_variables, shared config, all 8 extruders' shared settings
│   ├── 01_core.cfg           config check, CHANGE_TOOL, PARK_TOOL, SET_CURRENT_TOOL (upstream YUDX)
│   ├── 02_setup.cfg          setup/calibration/status + Spoolman macros
│   ├── 03_print.cfg          START_PRINT / END_PRINT
│   ├── 04_nozzle.cfg          Tier 1: CLEAN_NOZZLE / PRIME_LINES
│   ├── 05_test.cfg            Tier 1: TOOLCHANGE_DEMO / TEST_ALL_TOOLS / TOOL_ALIGN_*
│   ├── 06_maintenance.cfg     Tier 2: per-tool PA / Z trim / LEDs / filament handling
│   ├── 07_recovery.cfg        Tier 1: PAUSE / RESUME / CLEAR_PAUSE with state capture
│   ├── tool_0.cfg            T0 + [extruder] (owns the shared toolhead stepper)
│   ├── tool_1.cfg … tool_7.cfg
├── mcu/                      ← pick CAN, USB, mixed, or direct here
│   ├── README.md             decision guide, firmware notes, how to find IDs
│   ├── canbus.cfg.example    CAN only
│   ├── usb.cfg.example       USB only
│   ├── mixed.cfg.example     one board on CAN, the other on USB
│   └── direct.cfg.example    umbilical: no toolhead board, mainboard pins
├── wiring/                   ← 24 V distribution and CAN wiring diagrams
│   └── README.md             PSU/UTOC/U2C/Hydra/Fly Lite routing, grounding, termination
├── conversion/               ← converting an existing Klipper printer to YUDX
│   ├── README.md             generic conversion procedure
│   ├── sv08.md               worked example from the stock config snapshot
│   └── voron.md              Voron 2.4 / Trident worked example
├── Printer Config Converter/ ← prepare a converted copy of an existing config
│   ├── README.md             full beginner guide
│   ├── check_conflicts.py    report clashing sections/macros
│   ├── convert_config.py     make a reversible converted copy
│   └── my_printer/           your private downloaded files (Git-ignored)
├── Virtual Testing/          ← prove the config loads without hardware
│   ├── README.md             Test 1 — Klippy config and macros
│   ├── DOCKER_UI.md          Test 2 — Moonraker and Mainsail
│   ├── REAL_PRINTER.md       Test 3 — integration with a real config
│   ├── GETTING_HELP.md       how to report a failed test
│   └── examples/             stock config snapshots
├── integrations/             ← optional KAMP / mesh / sensor features
│   └── README.md             adaptive mesh, exclude_object, per-tool PA, filament sensors
└── optional/
    ├── pause_resume.cfg.example        basic PAUSE/RESUME (alternative to 07_recovery)
    ├── hall_sensors.cfg.example        dock/toolhead sensor stubs
    ├── filament_motion.cfg.example     one inline motion sensor per tool (opt-in)
    ├── dummy_extruder.cfg.example      no-tool extruder (recommended for cold commissioning; needs a spare GPIO)
    ├── tool_X.cfg.example              template for a 9th tool
    ├── spoolman_moonraker.conf.example [spoolman] section for moonraker.conf
    ├── calibration.cfg.example         Tier 3: external alignment hooks
    ├── m104_m109_override.cfg.example  Tier 3: M104/M109 T overrides
    └── orca_tools_order.py             Orca post-processor: writes TOOLS_ORDER into START_PRINT
```

Files in `optional/` end in `.example` so Klipper's wildcard include ignores
them. To enable one, copy it into the active config folder as `.cfg` —
`cp optional/pause_resume.cfg.example ~/printer_data/config/toolchanger/pause_resume.cfg`
— and the wildcard include picks it up. Alternatively, leave it where it is
and add one explicit `[include path/to/file.cfg]` line to printer.cfg. Do not
do both; that would define the same sections twice.
`spoolman_moonraker.conf.example` goes in **moonraker.conf**, not printer.cfg.

Files in `mcu/` are also `.example`: open the one for the chosen interface and copy
its `[mcu]` blocks into `toolchanger/00_config.cfg`. Do not rename them to
`.cfg` inside `toolchanger/` — that would create duplicate `[mcu]` sections.

`07_recovery.cfg` and `pause_resume.cfg.example` both define PAUSE/RESUME —
enable **only one**.

## Where the files go

- The **`toolchanger/` directory** goes next to `printer.cfg` in Klipper's
  config folder — normally `~/printer_data/config/toolchanger/` on any of the
  hosts listed above. Klipper resolves relative include paths from the folder
  containing `printer.cfg`, so keep them together unless an absolute path is
  used.
- The **include directive** goes **inside `printer.cfg`**, as a single line:
  `[include toolchanger/*.cfg]`. It is not a section of its own and does not
  need a separate file. Adding it to a different file is only useful if that
  file is itself included from `printer.cfg`.
- Files in **`mcu/`** are never included directly. Copy the `[mcu]` blocks
  from the chosen example into `toolchanger/00_config.cfg`.
- Files in **`optional/`** are not picked up by the wildcard. Enable one by
  copying it into `toolchanger/` with a `.cfg` extension, or by adding one
  explicit `[include ...]` line to `printer.cfg` pointing at its location.
- The Spoolman section goes in **`moonraker.conf`**, which is a different
  configuration file on the same host.

## Installation

See **"Start here — install in this order"** at the top of this file for
the full step-by-step install, including how to download the files. The
short version:

1. Copy `toolchanger/` into `~/printer_data/config/` next to `printer.cfg`.
2. Add `[include toolchanger/*.cfg]` to `printer.cfg` (from
   `printer_snippet.cfg`).
3. Copy the `[mcu]` blocks from the chosen example in `mcu/` into
   `toolchanger/00_config.cfg`, then replace every `__...__` placeholder.
4. Set real dock coordinates and nozzle offsets, then restart Klipper and
   confirm `Config Check [OK]` before moving the machine.

## Disabling features (commenting out sections)

Any section, option or macro in these files can be taken out of service by
commenting it out. Prefix **every line of the block** with `#`, including the
section header, its options, and each line of a `gcode:` body. Leave the
indentation in place. Commenting only the header leaves orphaned options and
causes a Klipper config error.

To disable a whole optional file, comment out its `[include ...]` line in
`printer.cfg`:

```ini
# [include toolchanger/pause_resume.cfg]
```

To disable a single section inside an included file, comment the entire
block:

```ini
# [fan_generic hotend_fan]
# pin: toolhead:__HOTEND_FAN_PIN__
# max_power: 1.0
```

The same applies to a macro — comment the header, its `description:`, and
every indented gcode line:

```ini
# [gcode_macro STAGGER_HEAT]
# description: Heat all tools with a delay between each.
# gcode:
#   {% set cfg = printer['gcode_macro _TOOLHEAD_CFG'] %}
#   {% set temp = params.TEMP|default(180)|float %}
#   SET_HEATER_TEMPERATURE HEATER=extruder TARGET={temp}
```

Files inside `toolchanger/` are loaded by the wildcard include
`[include toolchanger/*.cfg]`. To disable one of those files entirely,
rename it so it no longer ends in `.cfg`, for example `05_test.cfg.disabled`.
Klipper's wildcard will skip it. Renaming `tool_X.cfg.example` already uses
this mechanism.

**Check references before commenting.** Other sections may call the macro
being disabled. Common dependencies in this package:

- `cmd_after_docking: _APPLY_TOOL_SETTINGS` in `00_config.cfg` — if
  `_APPLY_TOOL_SETTINGS` is disabled, remove or replace that setting.
- `START_PRINT` calls `PRIME_LINES`, `CLEAN_NOZZLE` and `START_STANDBY`.
- `PRIME_LINES` reads `_TCH_PRINT_STATE`.
- `Tn` macros call `SET_ACTIVE_SPOOL` when a `spool_id` is assigned.
- `01_core.cfg`'s startup check expects one `[extruder]`, `_VARS_Tn`,
  `dock_fan_tn` and `Tn` per tool; reduce `variable_tool_count` when
  removing a tool, and remove references to that tool from the `heater:`
  lists and macros.

After commenting anything out, run `FIRMWARE_RESTART` and confirm
`Config Check [OK]` before moving the printer.

## Useful setup macros (in `02_setup.cfg`)

| Command | Purpose |
|---|---|
| `_TCH_HELP` | Print the command list |
| `TOOLCHANGER_STATUS` | Show dock positions, offsets and current tool |
| `SET_DOCK TOOL=n X=… Y=…` | Set/save a tool's dock coordinates |
| `SAVE_TOOL_OFFSET TOOL=n X=… Y=… Z=…` | Save nozzle offsets after calibration |
| `TEST_DOCK TOOL=n [DRY=1]` | Exercise a single dock move |
| `OPEN_GEARS` / `CLOSE_GEARS` | Manually open/close the extruder gears |
| `SCHEDULE_HEAT TOOLS=1,2 [TARGETS=…\|TEMP=…] [PRIORITY=1]` | Queue tools for power-aware heating; `PRIORITY=1` puts them at the front (used by JIT preheat) |
| `START_STANDBY TOOLS=1,2 [TARGETS=…\|TEMP=180]` | Queue tools for heating; the scheduler enforces the watt budget |
| `STOP_STANDBY` | Cancel the heating queue (started heaters keep their targets) |
| `HEAT_STATUS` | Show estimated watts, ramping/holding/queued heaters and scheduler state |
| `_TCH_POWER_STATUS` | Read-only: per-heater PWM, estimated watts and total — use to verify the real draw |
| `PREHEAT_TOOL TOOL=n [TEMP=…]` | Just-in-time preheat of one tool (used by the JIT scheduler and by slicer gcode lines) |
| `STAGGER_HEAT [TEMP=180] [DELAY=120]` | Blocking staggered heating — commissioning only |
| `COOL_ALL` | Turn all tool heaters off |
| `RESET_TOOL_STATE` | Declare "no tool mounted" without moving |
| `SET_WIPE_POS TOOL=n X=… Y=…` | Set/save a tool's dock wiper position (used after every pickup and on RESUME) |
| `SET_TOOL_SPOOL TOOL=n ID=ID` | Assign a Spoolman spool to a hotend |
| `CLEAR_TOOL_SPOOL TOOL=n` | Remove a spool assignment |
| `SET_ACTIVE_SPOOL ID=ID` / `CLEAR_ACTIVE_SPOOL` | Set / clear Spoolman tracking |

Dock positions and offsets saved with `SET_DOCK` / `SAVE_TOOL_OFFSET` are
persisted in `save_variables` and restored automatically on startup.

## START_PRINT: idle staging and just-in-time preheat

`START_PRINT` works out which tools the print actually uses:

1. Per-tool slicer temperatures — `EXTRUDER_TEMP`, `EXTRUDER1_TEMP` … and
   `T0_TEMP`, `T1_TEMP` … — a tool counts as used when its value is > 0.
   These are recorded and reused for priming and JIT preheat, so every
   tool is heated to *its own* slicer temperature.
2. If none are supplied, `TOOLS=n`, `FILAMENTS=n` or `COLORS=n` is used
   (those tools then fall back to `STANDBY_TEMP`).
3. `TOOLS_ORDER=0,2,1,…` gives the real sequence so the next tool can be
   preheated ahead of its `T` command. The included OrcaSlicer script
   generates this automatically — see the next section.

**Heater state during a print:**

| Hotend state | Target |
|---|---|
| Not used in this print | Off |
| Used, waiting between passes | `idle_temp` (170 °C) |
| Next in `TOOLS_ORDER` | Its slicer print temperature |
| Currently mounted | Its slicer print temperature |

`START_PRINT` queues every used tool up to 170 °C, staggered by the power
scheduler, then brings the initial tool to its slicer temperature. 170 °C
is also `min_extrude_temp`, so the gear E-moves on pickup stay legal even
though the tool has been idle in its dock.

After **every** tool change, `_TCH_PREHEAT_NEXT` promotes the next tool in
`TOOLS_ORDER` to its slicer temperature at the **front** of the heating
queue. It starts as soon as the previous change finishes, so the incoming
tool is ready when its `T` command arrives — no waiting at the swap. The
just-docked tool drops back to 170 °C (unless it is itself the next tool).
Unused tools remain off.

The scheduler (`_TCH_HEAT_TICK`) estimates live draw from each heater's
reported PWM and caps it at `max_watts` (100 W by default), with a hard
`max_ramping` cap of two. With all tools cold, two can ramp at once; once
several are holding at idle, typically only one ramps at a time. Check
`_TCH_POWER_STATUS` to see the actual figures on your machine.

`STANDBY_ALL=1` is an opt-in override that heats every used tool to print
temperature from the start. WARNING: holding many hotends at print temp
can exceed the Hydra's 120 W aggregate limit — check with
`_TCH_POWER_STATUS` before using it.

Example machine start G-code (the post-processor appends `TOOLS_ORDER` and
per-tool temperatures):

```text
START_PRINT BED_TEMP={bed_temperature_initial_layer_single} INITIAL_TOOL={initial_extruder} EXTRUDER_TEMP={first_layer_temperature[initial_extruder]}
```

`END_PRINT` parks the mounted tool **first** — the gear E-moves need a
hot extruder — then cancels the heating queue and only then turns the
heaters and fans off.

## OrcaSlicer 2.5.3: automatic `TOOLS_ORDER`

OrcaSlicer has no placeholder for "the tool used N layers from now", and
`next_extruder` is only available in Change Filament G-code — at the swap
itself, too late to start heating. `optional/orca_tools_order.py` solves
this by reading the exported G-code:

1. It scans the `T` commands to recover the real tool sequence.
2. It reads the `M104`/`M109` lines around each change to recover that
   tool's slicer temperature.
3. It rewrites the `START_PRINT` line to add `TOOLS_ORDER=…` and
   `T<n>_TEMP=…`. Nothing else in the file is touched.

Setup:

1. In OrcaSlicer, go to **Print settings → Others → Post-processing scripts**
   (Advanced mode) and add one entry with both quoted paths:

   ```text
   "C:\Path\To\python.exe" "G:\Projects\yudx-klipper\optional\orca_tools_order.py"
   ```

2. Put the `START_PRINT` line above in **Printer settings → Machine start
   G-code**. Do not type `TOOLS_ORDER` yourself — the script adds it.
3. Export the G-code. For non-Bambu printers the script runs on export, so
   the preview/3MF shows the unprocessed file but the exported `.gcode`
   contains the added parameters. Check the `START_PRINT` line near the
   top; it should end with `TOOLS_ORDER=0,2,1,… T0_TEMP=… …`.

Without the script you can pass `TOOLS_ORDER` by hand. If it is missing,
`_TCH_PREHEAT_NEXT` falls back to the first used tool that is not mounted,
which may preheat the wrong tool on prints with more than two tools.

## Spoolman: material and colour per hotend

Every `Tn` macro has a `variable_spool_id` and a `variable_color`. With
Spoolman enabled in `moonraker.conf` (see
`optional/spoolman_moonraker.conf.example`), Mainsail and Fluidd detect those
variables and offer a spool picker **per hotend**. The spool's filament name
(material) and colour are then shown on that tool's button — no hard-coded
colours needed.

- Selecting `Tn` calls `SET_ACTIVE_SPOOL ID=<spool_id>` so filament usage is
  tracked against the correct spool.
- Spool assignments are saved as `Tn__SPOOL_ID` and restored on startup.
- Spools can also be assigned from gcode or the slicer with
  `SET_TOOL_SPOOL TOOL=n ID=<spool_id>`.

When Spoolman is not used, leave `spool_id` as `None` — the tool-change
macros simply skip the Spoolman call. Set `variable_color` manually if
coloured tool buttons are desired.

## Spoolman and touch-screen choices

Spoolman is a small server that holds your spool inventory — material, colour,
brand and remaining weight. It runs on the Klipper host or another computer on
your network (default port **7912**). Moonraker is the bridge between Spoolman
and Klipper; enable it with the three lines in
[optional/spoolman_moonraker.conf.example](optional/spoolman_moonraker.conf.example)
and restart Moonraker. Links to the Spoolman install docs are at the end.

### Using the Klipper console

**Mainsail and Fluidd both have a Console tab.** Commands typed there run
inside Klipper, so they call our macros. This works no matter which touch
screen you use — and you don't need a touch screen at all.

```text
SET_TOOL_SPOOL TOOL=2 ID=15     ; assign Spoolman spool 15 to T2
CLEAR_TOOL_SPOOL TOOL=2         ; remove the assignment
SET_ACTIVE_SPOOL ID=15          ; make spool 15 the active spool
CLEAR_ACTIVE_SPOOL              ; clear the active spool
_TCH_HELP                       ; list the available macros
```

Assignments are saved in `variables.cfg` and restored on startup. Every `Tn`
macro calls `SET_ACTIVE_SPOOL`, so the active spool changes with every tool
change and Spoolman charges the filament to the right spool.

### Touch-screen options (optional)

A browser-based Mainsail or Fluidd already gives you the console and spool
assignment. A local touch screen is a convenience, not a requirement.

| Screen | Spoolman support | Per-tool spool assignment in the screen UI | Notes |
|---|---|---|---|
| **HelixScreen** | Yes — deep integration. Connects from Settings → Devices → Spoolman and configures Moonraker for you. Inventory, weights, active spool, labels. | Its per-tool "filament mapping" panel only appears for toolchanger systems it recognises (the viesturz `[toolchanger]` object or MedusaHC). This package uses plain `T0`–`T7` macros, so that panel may not appear — use `SET_TOOL_SPOOL` from a console. Helix leaves active-spool switching to macros like ours, so there is no conflict. | Installer turns off other screen programs, e.g. KlipperScreen |
| **GuppyScreen** | Yes — Spoolman panel with inventory, set active, archive and reload. | No per-tool spool mapping (still an open feature request). Use `SET_TOOL_SPOOL`. | Installer changes init scripts and `printer.cfg` — back up first |
| **KlipperScreen** | Yes — dedicated Spoolman panel. | No per-tool spool support. Use `SET_TOOL_SPOOL`. | Install from KIAUH or the KlipperScreen docs |

**Install commands** (run on the host that drives the display):

```bash
# HelixScreen
curl -sSL https://releases.helixscreen.org/install.sh | sh
# update later: ... | sh -s -- --update

# GuppyScreen on a Raspberry Pi / Debian host
wget -O - https://raw.githubusercontent.com/ballaswag/guppyscreen/main/installer-deb.sh | bash

# KlipperScreen — install from KIAUH (Extensions / Screen), not a shell command here
```

Only one of these screen programs should drive a given display at a time. They
all talk to the same Moonraker, and Mainsail/Fluidd in a browser keep working
alongside them.

**What still works if Helix's per-tool panel doesn't appear:** the actual
tracking. Spoolman/Moonraker is the ledger; the touch screen is only a window
onto it. Our `Tn` macros still call `SET_ACTIVE_SPOOL`, so filament is charged
to the assigned spool at every tool change, and Helix's own docs say they leave
active-spool switching alone on printers whose macros do it. You lose a
convenience screen, not the function.

Links: [Spoolman](https://github.com/Donkie/Spoolman) ·
[HelixScreen](https://helixscreen.org/guide/filament-tracking/) ·
[GuppyScreen](https://github.com/ballaswag/guppyscreen) ·
[KlipperScreen docs](https://klipperscreen.readthedocs.io/)

## Fans and the Hydra 5 V rail

| Fan | Trigger | Notes |
|---|---|---|
| `dock_fan_t0..t7` (Hydra outputs) | its own tool's heater > 50 °C | Cools parked hotends — one fan per dock, each triggered only by its own tool. 2-wire 5 V fans: set each Hydra output's voltage selector to 5 V; JST-XH 3-pos housings with two contacts populated. No tachometer. |
| `hotend_fan` (toolhead board) | the **mounted** tool's heater > 50 °C | Driven by the `_TCH_HOTEND_FAN_TICK` watcher (45 °C hysteresis, 2 s poll). Follows the active tool only — parked hotends are covered by their dock fans. The 2510/5020 toolhead fans are 24 V, powered from the toolhead board's supply. |
| `hydra_fan` (9th Hydra output) | any heater active (`controller_fan`) | Provisional — confirm with Pulsar3D whether the Hydra needs forced board cooling. Tach lines are commented out pending confirmation of that fan's wiring. |

The Hydra's shared 5 V rail is rated 5 A continuous. Eight 5 V dock
fans (~0.12 A each) total ~1 A, and the dock LEDs are dark except the
active one (`SET_TOOL_LED`), adding ~60 mA; even with all eight LEDs
lit the total stays ~1.4 A, leaving ~3.5 A for the Hydra electronics.
Verify actual fan and LED currents against Pulsar3D's documentation,
mind startup inrush, and **never backfeed the 5 V rail from another
supply**.

## Electrical power distribution

Machine-build guidance — the package itself defines no power wiring:

- Two separate 24 V supplies remain the preferred architecture
  (motion mainboard vs Hydra/heaters). Final ratings must come from
  the actual motor, heater, controller, fan and accessory loads.
- The Klipper host (Raspberry Pi 5 or similar) runs on its own USB-C
  supply.
- The Omron D2F-01 bed switch is wired **normally closed** (fail-safe):
  common + NC terminals, pull-up on the probe pin, no inversion.
- Each hotend umbilical carries only 4 conductors (2 heater + 2
  thermistor) plus the PTFE tube. A 4-wire connector at the tool end
  (USB-C style or Micro-Fit 3.0) keeps hotend swaps serviceable; the
  heater pair should be 20 AWG high-temp silicone, the thermistor pair
  twisted 24 AWG.
- The moving-toolhead fans (2510 heatsink, 5020 part cooling) are 24 V,
  powered from the toolhead board's supply.
- The 120 V AC bed circuit is fully independent of the 24 V DC system
  and requires its own protection and safety control.
- Never parallel the positive outputs of separate DC supplies.
- Fuse each distribution branch individually; size branch fuses to the
  wire, not the load.
- Establish deliberate DC return, protective-earth, USB and CAN
  grounding arrangements; ground cable shields at one end only.
- The Hydra's 20.5 A board-input limit is separate from its 5 A
  aggregate heater limit — budget for both.

## Additional macro suites

### Tier 1 — daily use

| Command | Purpose |
|---|---|
| `CLEAN_NOZZLE` | Wipe the mounted nozzle on its dock wiper strip. No heating logic — wiping hot or cold is the operator's call. |
| `PRIME_LINES [TOOLS=0,2] [INITIAL_TOOL=0] [TEMP=…]` | Mount, wipe at the dock wiper, and prime each tool at its own slicer temperature; the initial tool is primed last. |
| `TOOLCHANGE_DEMO [SAMPLES=20]` | Random tool-change stress test. |
| `TEST_ALL_TOOLS [PAUSE_MS=500]` | Pick up every tool in order, then park. |
| `TOOL_ALIGN_START TOOL=n` | Park and travel to a dock for manual jogging. |
| `TOOL_ALIGN_DONE TOOL=n` | Save the current X/Y as that dock's position. |
| `TOOL_ALIGN_TEST TOOL=n` | Dry-run the dock path after alignment. |
| `PAUSE` / `RESUME` | PAUSE lifts Z, moves aside and **docks the still-hot tool** (the dock's silicone leakage blocker catches ooze; the nozzle never hovers over the part). RESUME re-mounts it, wipes and purges at the dock wiper, restores heater targets through the scheduler and restarts the JIT preheat, then returns to the exact paused position. Defined in `07_recovery.cfg`. |
| `CANCEL_PRINT` | Stop the heating queue, park the tool (cold tools are heated to the gear minimum first), cool every heater and reset the print/crash state. Defined in `07_recovery.cfg`. |

Wiping is automatic: **every pickup is followed by a wipe at that dock's
wiper strip** (per-tool positions, `SET_WIPE_POS TOOL=n X=… Y=…`; wiper Z
in `04_nozzle.cfg`). Disable it with `wipe_on_pickup: False` in
`_TOOLHEAD_CFG` if the dock approach is not clear on a given machine.
`PRIME_LINES` is opt-in from `START_PRINT` with `PRIME=1`, and primes at
the shared prime tower — a start-of-print device at bed height.
Mid-print purges (e.g. after RESUME) happen at the dock wiper instead,
never over the part. All coordinates need printer-specific values.

### Tier 2 — after calibration

| Command | Purpose |
|---|---|
| `SET_TOOL_Z_ADJUST TOOL=n DELTA=0.05` | Add a Z trim to one tool and persist it. |
| `SET_TOOL_PA TOOL=n ADVANCE=0.04` | Set per-tool pressure advance; applied after every tool change. |
| `SET_TOOL_LED TOOL=n [R= G= B=]` | Light only the active tool's Hydra dock LED. |
| `LOAD_FILAMENT [TOOL=n] [TEMP=220] [AMOUNT=50]` | Heat and load filament. If TOOL=n is not mounted, a real tool change is performed first. |
| `UNLOAD_FILAMENT [TOOL=n] [TEMP=220] [DISTANCE=50]` | Heat and unload filament; 40-59 mm. Staged retract (default) keeps the gear clamp engaged; `STAGED=0` does one continuous pull. |
| `FILAMENT_REMOVE [TOOL=n] [TEMP=220] [DISTANCE=150]` | Explicit full-filament removal for spool replacement/hotend service - a different operation from a normal unload. |

`cmd_after_docking` calls `_APPLY_TOOL_SETTINGS`, which applies the stored
pressure advance and dock LED on every tool change. PA values are saved and
restored on startup. **Note:** retracting more than ~5 mm opens the YUDX
gears — intentional when unloading.

See [`integrations/README.md`](integrations/README.md) for optional KAMP
adaptive bed mesh (`ADAPTIVE_MESH=1` on `START_PRINT`), `[exclude_object]`,
and per-tool inline filament motion sensors. Per-tool pressure advance above
is already built in and needs no extra files.

### Tier 3 — hardware-dependent (optional examples)

`optional/calibration.cfg.example` provides guarded hooks for external
tool-offset alignment systems. They report "not installed" unless the
corresponding external macro exists.
`optional/m104_m109_override.cfg.example` adds `M104/M109 T=<tool>` wrappers —
enable only if the Klipper/slicer combination requires them. Rounded dock
paths require `rounded_path.py` from the toolchanger projects and are not
used here; the active macros use plain `G0`.

## Z zero, leveling and bed mesh

The YUDX **Omron D2F-01 microswitch** is the Z probe. It is mounted under the
model-cooling-fan part (`#404`) on the moving carriage, and the nozzle
triggers it by contact. It provides:

- **Z homing / Z zero**
- **QGL or Z_TILT_ADJUST** (gantry leveling)
- **BED_MESH_CALIBRATE** (bed mesh)

No Beacon, Cartographer, Eddy, Klicky, BL Touch, CR Touch or similar bed
probe is needed or mounted. The `[probe]` section in `00_config.cfg` defines
the switch (`^toolhead:__PROBE_PIN__`, NC with pull-up), and the printer's own
`[stepper_z]` section must set `endstop_pin: probe:z_virtual_endstop` —
`printer_snippet.cfg` shows the exact lines. Calibrate the switch height with
`PROBE_CALIBRATE`. The switch wiring runs in the moving harness to the
toolhead board. Per-tool nozzle offsets are applied by the `Tn` macros, so
the single switch serves all eight tools.

Note: the optional `#226` hall sensor detects tool-change failure — it is not
a bed probe.

## Nozzle offset calibration — XY (and Z)

The YUDX docking mechanism is self-aligning, so nozzle-to-nozzle offsets are
usually small, but they are never assumed to be zero. T0 is the reference
tool; every other tool carries `variable_nozzle_offset_x/y/z` in its
`_VARS_Tn` block, applied with `SET_GCODE_OFFSET` on each tool change. XY
offsets align the nozzles laterally; Z offsets align them vertically.

Three alignment aids are documented here: **Axiscope**, **Nudge** and the
**Sexball probe**. Z zero and bed mesh are handled by the Omron bed switch
above, not by these tools.

None of these systems is wired into the active config. A given printer adds
the one matching its hardware; `optional/calibration.cfg.example` provides
guarded hooks, and manual calibration uses `SET_DOCK`, `SAVE_TOOL_OFFSET`,
`SET_TOOL_Z_ADJUST` and `TOOL_ALIGN_*` from the active files. Only **one**
offset-calibration system should be active at a time.

### Camera-assisted XY

**Axiscope** — [github.com/nic335/Axiscope](https://github.com/nic335/Axiscope)
A web-based alignment interface for printers running the Klipper Tool
Changer plugin. A camera pointing up at the nozzle shows a live crosshair;
T0 is captured as the reference, then each Tn is aligned over the crosshair
and Axiscope computes the XY offset automatically, with no manual math.
Optional automatic Z alignment uses a fixed or portable endstop switch.
It also supports PWM control of the Ember Prototypes CXC V2 camera LED.
Requirements: Klipper Tool Changer, Moonraker, a camera in Crowsnest and
Mainsail. Reference: [StealthChanger calibration tools](https://stealthchanger.com/hardware/calibration_tools).
**Compatibility note:** Axiscope and the Toolchanger `calibrate_offsets.cfg`
both register the `probe_multi_axis` chip name; only one may be enabled.

### Contact / nozzle-touch probes (XY and Z)

**Nudge** — [github.com/zruncho3d/nudge](https://github.com/zruncho3d/nudge)
A low-cost (~US$10), printable, multi-axis contact probe. A metal shaft is
held in a "wobbler" by magnets and screws; nudging the nozzle against the
tip in Z, then X and Y, breaks an electrical path and registers a hit.
Repeated nudges let a contact-probe calibration plugin compute offsets
between any number of toolheads. XY repeatability is at the single-microstep
level; Z is less precise, so the Omron bed switch remains the Z reference.
No electronics near the bed, so it can stay mounted in a hot chamber.

**Sexball probe** — [StealthChanger calibration tools](https://stealthchanger.com/hardware/calibration_tools)
A derivative of hartk's Sexbolt Z endstop: the shaft is replaced with an
M5 threaded shaft and a 12 mm threaded ball, giving XYZ contact probing.
Only Z endstops with a bushing are recommended; the deflanged-pulley style
is unsuitable. Normally-open wiring, so the signal pin needs inversion
(`!PG11` style). Hardware is included in LDO's Base StealthChanger Kit.
A dedicated reference is pending.

## Extruder calibration — `rotation_distance`

Klipper does not use a separate "E-steps/mm" setting. Filament feed is set by
`gear_ratio` plus `rotation_distance` (and the stepper microsteps). The
gear ratio is a hardware fact; `rotation_distance` is the number you must
measure on your own assembled extruder.

The upstream YUDX Klipper example (`Gcode/Klipper/tool_0.cfg`) gives:

```ini
rotation_distance: 10.0           # calibrate rotation_distance
gear_ratio: 46:10, 21:24
microsteps: 32
```

The CAD parts confirm those tooth counts — a 10-tooth pinion driving a
46-tooth gear, and a 24-tooth gear driving a 21-tooth one, on an HGX Lite-style
drive wheel. **Keep `gear_ratio` as shipped.** The `rotation_distance: 10.0`
is only a starting value the author explicitly marks for calibration.

All eight tools share the **one** physical extruder stepper (T1–T7 borrow it
via `SYNC_EXTRUDER_MOTION`), so you calibrate it **once** — the value lives in
`[extruder]` in `tool_0.cfg`.

Do **not** copy the Flashforge AD5X stock `rotation_distance` values you may
find online (e.g. 21.9). Those belong to the stock printer's own extruder and
gear train, not the YUDX double-reduction mechanism.

Procedure:

1. Mount a tool and heat its hotend to normal printing temperature. The dummy
   extruder lets you do gear work cold, but filament will not move through a
   cold nozzle — this test must be hot.
2. Disable pressure advance for the test (`SET_PRESSURE_ADVANCE
   EXTRUDER=<extruder> ADVANCE=0`) and put a mark on the filament 100–150 mm
   above the extruder inlet.
3. Put the extruder in relative mode (`M83`) and command a known move, e.g.
   `G1 E100 F300`.
4. Measure the distance the filament actually travelled (`measured` mm).
5. Compute `new_rotation_distance = old_rotation_distance × (100 / measured)`.
6. Try the new value live with `SET_ROTATION_DISTANCE EXTRUDER=extruder
   DISTANCE=<new>`, repeat the test, then save the final number in
   `tool_0.cfg` and restore your pressure advance value.

Full background and alternative methods are in the
[Ellis 3D Print Tuning Guide](https://ellis3dp.com/Print-Tuning-Guide/articles/extruder_calibration.html).

## What to verify for a specific printer

The package defines **no printer motion configuration**: there is no
`[printer]`, no kinematics, no X/Y/Z steppers, no bed heater, no endstops and
no probing setup. Those stay in each machine's own `printer.cfg`. The add-on
only owns the toolchanger hardware. The example files assume 8 hotends with
a Hydra, and show a CAN toolhead board as an optional upgrade — the stock
YUDX wires the toolhead directly to the mainboard (`direct.cfg.example`).
Adapt the quantity and board types as needed.

Verify and edit these values for each machine:

- The MCU placeholders for the chosen interface in
  [mcu/](mcu/README.md): `__HYDRA_CAN_UUID__` / `__TOOLHEAD_CAN_UUID__` for CAN,
  or `__HYDRA_USB_ID__` for USB (plus `__TOOLHEAD_USB_ID__` only with a
  different, USB-capable toolhead board — the Fly Lite has no USB path). A
  mixed setup uses one of each. If you have no toolhead board, delete the
  `[mcu toolhead]` block and re-pin the `toolhead:` references to mainboard
  pins — see
  [direct.cfg.example](mcu/direct.cfg.example). Otherwise verify the
  toolhead board pin names. For the Mellow Fly Lite CAN, the pin map and the
  UTOC-to-Fly-Lite wiring order are in [wiring/README.md](wiring/README.md) —
  note that the two 4-pin connectors have different pin orders.
- Dock X/Y coordinates, nozzle offsets, `dock_direction`,
  `dock_fixed_to_gantry`, clearance/push distances and travel speeds
  (speeds must be within the machine's `max_velocity` / `max_accel`).
- The Omron probe pin (`toolhead:__PROBE_PIN__`) and its `z_offset`
  (`PROBE_CALIBRATE`), plus `[stepper_z] endstop_pin: probe:z_virtual_endstop`
  in `printer.cfg`.
- Safe park/cancel coordinates for `END_PRINT`, `PAUSE` and
  `CANCEL_PRINT` (they default to `X0 Y0`).
- Dock wiper positions for every tool (`SET_WIPE_POS TOOL=n X=… Y=…`),
  the wiper Z (`variable_wipe_z` in `04_nozzle.cfg`) and the prime-tower
  coordinates (`prime_x/y/z`).
- `variable_max_watts` and `variable_heater_watts` in `_TCH_HEAT_STATE`
  (`02_setup.cfg`) — the scheduler's estimate of the Hydra's 120 W
  aggregate heater budget. Run `_TCH_POWER_STATUS` with all used tools at
  target and confirm the measured total before changing these.
- `variable_idle_temp` in `_TOOLHEAD_CFG` (`00_config.cfg`) — 170 °C by
  default. Keep it at or above `min_extrude_temp` so docked tools can
  still perform the gear E-moves on pickup.
- The OrcaSlicer post-processing script in
  [`optional/orca_tools_order.py`](optional/orca_tools_order.py) — confirm
  the exported `.gcode` has a `TOOLS_ORDER=…` parameter on its
  `START_PRINT` line and that per-tool `Tn_TEMP` values look right.
- **Unload retract test (pending):** with a tool mounted, retract
  5/10/20/40 mm manually and confirm the gear clamp does not release.
  Until then `UNLOAD_FILAMENT` uses the staged retract by default, and
  `FILAMENT_REMOVE` is the explicit full-pull operation.
- The Mellow Fly Lite pin map for `toolhead:__E_STEP_PIN__`,
  `__E_DIR_PIN__`, `__E_ENABLE_PIN__`, `__E_UART_PIN__`,
  `__PART_FAN_PIN__`, `__HOTEND_FAN_PIN__` and `__PROBE_PIN__`.
- Safe park coordinates in `START_PRINT` / `END_PRINT` (default `X0 Y0`) and
  in `optional/pause_resume.cfg.example`.
- The bed-leveling macro names: `QUAD_GANTRY_LEVEL`, `Z_TILT_ADJUST` and
  `BED_CALIBRATION` are auto-detected, so a machine without one of them
  simply skips that step. Where present, they use the Omron D2F-01 bed
  switch, with no separate bed probe.
- Calibrate `rotation_distance` once for the shared extruder — see
  "Extruder calibration — `rotation_distance`" above. Then tune PID values
  and verify `sensor_type` per tool/hotend.

**Conflicts to remove from each base `printer.cfg`** (Klipper rejects
duplicate section names):

- Any existing `[extruder]` and its TMC section — this set supplies all
  eight, with the stepper on the toolhead board if fitted, otherwise on the
  printer mainboard.
- `[fan]` and `[fan_generic hotend_fan]` — supplied by `00_config.cfg`.
- `[save_variables]` — keep only one copy.
- Existing `START_PRINT`, `END_PRINT`, and `T0`–`T7` macros.
- `PAUSE`, `RESUME`, `CANCEL_PRINT` if the optional file is enabled.

## Firmware reminder

See [mcu/README.md](mcu/README.md) for the interface decision guide and which
MCU blocks to copy into `00_config.cfg`.

**CAN firmware**
- **Hydra:** STM32F446, 32 KiB bootloader offset, 8 MHz crystal,
  CAN bus (PB8/PB9), 1,000,000 baud. Flash Katapult first, then Klipper with
  `flashtool.py`.
- **Toolhead board:** use the board vendor's recommended Klipper settings,
  with CAN at the same 1,000,000 baud (for the Mellow Fly Lite, Mellow's
  documented CAN firmware and settings).
- Terminate the CAN bus with 120 Ω at the two **physical ends** only.
- Get UUIDs with `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.

**USB firmware**
- **Hydra:** STM32F446, **no bootloader**, 8 MHz crystal,
  **Communication interface: USB (on PA11/PA12)**. Flash with
  `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB).
- **Toolhead board:** the Mellow Fly Lite **cannot** run in USB mode — it is
  CAN/RS232, and its Type-C port is for flashing only. Use Mellow's CAN
  firmware for it (see above). USB mode requires a different toolhead board
  that supports USB Klipper firmware; use that board vendor's USB firmware.
- Find the stable device names with `ls /dev/serial/by-id/` after plugging in.

## References and acknowledgements

This configuration is a synthesis of work from many projects and companies.
Recognition is due to all of them; the licences of the original works remain
with their respective authors.

### Core toolchanger and macros

- **dumplinglab** — YUDX tool changer and the upstream Klipper macros that
  `01_core.cfg` is derived from. GPL-3.0.
  https://github.com/dumplinglab/YUDX-tool-changer
- **Mellow** — Mellow Fly Lite CAN toolhead board, the example toolhead
  board for this package and the only one that fits the YUDX rear access
  under the cover.
  https://mellow.knotlogic.com/
- **Irbis3D** — MedusaHC configuration layout that inspired the setup,
  calibration and per-tool variable macros. GPL-3.0.
  https://github.com/Irbis3D/MedusaHC
- **viesturz** — klipper-toolchanger plugin (`tool_probe`, rounded paths)
  used as a general reference for toolchanger concepts. GPL-3.0.
  https://github.com/viesturz/klipper-toolchanger
- **DraftShift / StealthChanger** — calibration-tool documentation and
  toolchanger macro patterns (clean, prime, alignment, crash recovery).
  https://stealthchanger.com/ and https://github.com/DraftShift/klipper-toolchanger
- **PrintStructor** — klipper-toolchanger-extended safety and recovery
  concepts. GPL-3.0.
  https://github.com/PrintStructor/klipper-toolchanger-extended
- **TypQxQ** — Klipper_ToolChanger macro ecosystem.
  https://github.com/TypQxQ/Klipper_ToolChanger
- **Klipper3D / OpenNept4une** — firmware, config reference and G-code
  command definitions. GPL-3.0.
  https://www.klipper3d.org/ and https://github.com/Klipper3d/klipper

### Calibration tools and probes

- **nic335 and N3MI-DG** — Axiscope camera-assisted tool alignment. MIT.
  https://github.com/nic335/Axiscope
- **zruncho3d / jkutianski** — Nudge multi-axis contact probe.
  https://github.com/zruncho3d/nudge
- **hartk** — Sexbolt Z endstop, from which the Sexball probe is derived.
  https://github.com/hartk096/sexbolt
- **LDO Motors** — Sexball probe hardware in the Base StealthChanger Kit and
  thermistor guidance. https://docs.ldomotors.com/
- **Ember Prototypes** — CXC V2 alignment camera with PWM LED.
  https://emberprototypes.com/

### Software and services

- **Donkie** — Spoolman filament inventory and Moonraker integration. MIT.
  https://github.com/Donkie/Spoolman
- **Mainsail Crew** — Mainsail UI, including per-tool Spoolman support.
  https://github.com/mainsail-crew/mainsail
- **Fluidd Core** — Fluidd UI, including per-tool Spoolman support.
  https://github.com/fluidd-core/fluidd
- **Arksine** — Katapult bootloader for CAN/USB flashing. GPL-3.0.
  https://github.com/Arksine/katapult
- **Pulsar3D** — Hydra multi-hotend controller and its example config.
  https://github.com/Pulsar3D-Official/Hydra
- **Moonraker** — host API and Spoolman bridge.
  https://moonraker.readthedocs.io/

**License:** `01_core.cfg` is derived from dumplinglab's GPL-3.0 YUDX
macros, so this package is licensed **GPL-3.0** — see `LICENSE`.

**Work in progress — test at low speed and supervise initial tool changes.**

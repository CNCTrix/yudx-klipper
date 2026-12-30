# Host setup: Katapult and the Tool-Lite's CAN link

Do this once, before step 3 of [Start here](getting-started.md); every board page
assumes it is done. Every heater board in this package is USB, so a copy with
nothing on the carriage needs no CAN setup at all: it only needs Katapult if you
flash a board through it. Parts 2 to 4 below are for the **Fly Tool-Lite CAN**,
the one CAN device in the package. Parts 7 and 8 cover a mainboard CAN link and
the stock Sovol SV08 and SV08 Max.

## 1. Katapult, the small program that takes a new firmware

Katapult is the bootloader that takes a new `klipper.bin` over USB or CAN.
`flashtool.py` uploads it and is not part of Klipper, so get it once:

```bash
git clone https://github.com/Arksine/katapult ~/katapult
sudo apt update && sudo apt install python3-serial
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -h
```

If it stops with `No module named 'can'`, install that module and run it again:

```bash
~/klippy-env/bin/pip install python-can
```

Every flash command on the board pages starts with
`~/klippy-env/bin/python ~/katapult/scripts/flashtool.py`, so keep the folder at
`~/katapult`.

Do not build Katapult here. Your boards arrive with it. You build and flash
Katapult only to recover a board that lost it — see [Recovery](recovery.md).

## 2. `can0`, the name Linux gives the adapter

The Tool-Lite is the only board that uses CAN, so this makes one link, from the
adapter (or the mainboard's own CAN port) to that board. Klipper reaches it
through a network interface called `can0`. Make it once:

```bash
sudo nano /etc/network/interfaces.d/can0
```

Put Klipper's own three settings in it:

```text
allow-hotplug can0
iface can0 can static
    bitrate 1000000
    up ip link set $IFACE txqueuelen 128
```

Save, `sudo reboot`, then check with `ip -details link show can0`: expect
`state UP` and `bitrate 1000000`. If it says `state DOWN`, run `sudo ifup can0`
and read the error.

Three things to know:

- **`allow-hotplug` is the line that matters.** A board reset can drop the
  interface; with this line it returns by itself, so `FIRMWARE_RESTART` needs no
  manual `ifup`.
- **Klipper ignores the Linux bitrate.** The board firmware sets the bus speed;
  keep both at 1 000 000 so the scripts and the board agree.
- **A mainboard CAN port needs its own setup.** If your mainboard carries the
  Tool-Lite, the interface name may differ; use whatever `ip link` shows in every
  command on this page. Section 7 covers the mainboard cases, and section 8 the
  stock SV08 and SV08 Max.

## 3. The adapter: U2C, UTOC-1 or UTOC-3

An adapter is needed only when a Tool-Lite is fitted, and one adapter serves that
one board. A mainboard with its own CAN port takes its place, and then you need
no adapter at all. An adapter is not an MCU: it has no UUID, no `[mcu]` block and
no firmware from Klipper.

- **Mellow FLY-UTOC-1.** The 120 Ω terminator is built in and fixed, so leave it
  on and keep the Tool-Lite's terminator at the far end. It has two XH2.54-4P
  sockets for the bus (CAN_H, CAN_L, 5 V, GND) and two KF128 screw terminals for
  powering devices (12–24 V, GND, CAN_H, CAN_L). Its power terminal is what feeds
  the Tool-Lite over the four-wire harness.
- **BTT U2C.** The 120 Ω is a jumper, so fit it at this end. A U2C v2.1 needs
  current firmware; the binary is in
  [BTT's U2C repository](https://github.com/bigtreetech/U2C/tree/master/firmware).
  It carries the bus only, so the Tool-Lite takes its 24 V from a fused branch.
- **Mellow FLY-UTOC-3.** The newer Mellow adapter, with the same `can0` link on
  the host side as the others. From Mellow's [general
  notes](https://mellow-3d.github.io/fly-utoc_general.html), [pin
  diagram](https://mellow-3d.github.io/fly-utoc_pins.html) and [termination
  page](https://mellow-3d.github.io/fly-utoc_120r.html):
  - **Ports:** USB-C to the host, a 12–24 V and GND power input, and a CANBUS
    connector for boards that have an onboard CAN transceiver, like the
    Tool-Lite.
  - **Terminator:** the 120 Ω resistor on the main CAN bus is fixed and always
    on, the same as the UTOC-1. Keep it and keep the Tool-Lite's terminator at
    the far end.
  - **USB-A ports (CANBUS\*):** two extra ports for STM32 boards that can do CAN
    but have no CAN transceiver, wired to the USB data pins (PA11/PA12). The
    Tool-Lite has its own transceiver, so it does not use them. Each port has a
    120 Ω jumper and a +5 V jumper. The ports are not a USB hub: the UTOC-3
    supports up to two such boards. The UTOC-1 has no such ports.
  - **Cable:** Mellow asks for four wires: two signal wires at 26 AWG or thicker
    and two power wires at 18 AWG or thicker.
  - **Firmware:** the UTOC ships with its firmware installed. Restoring it is a
    recovery step with the DFU jumper and `dfu-util`, shown on Mellow's
    [firmware page](https://mellow-3d.github.io/fly-utoc_firmware.html). Mellow's
    [host page](https://mellow-3d.github.io/fly-utoc_klipper.html) says the
    UTOC-1 and UTOC-3 need only the `can0` file in section 2, with the same
    bitrate as the boards.
  - **Power:** the UTOC-3's 12–24 V input feeds the adapter. Check Mellow's pin
    diagram for your board before you use any other socket to power the
    Tool-Lite.
- **Never run a board in bridge mode, except a stock SV08 Max.** In this package
  the adapter is always separate, so no board does the adapter's job. A stock
  Sovol SV08 Max is the one exception: its mainboard already runs as a
  USB-to-CAN bridge (section 8). Leave it in that mode.

With the adapter plugged in and the interface up, check the link is live:

```bash
sudo apt install can-utils
candump can0
```

Frames mean the Tool-Lite is talking. Silence with the board powered is normal
until it is asked something; then it is a fault: check 24 V at the board, the CAN
plug and the 60 Ω reading across CAN_H and CAN_L.

## 4. Count the nodes before you flash anything

A missing board is easier to find now than after a flash. With Klipper stopped,
list the USB paths and scan the one CAN link:

```bash
sudo systemctl stop klipper
ls /dev/serial/by-id/
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Every USB board prints one path; every CAN board prints one line with its UUID
and what it runs. Count them against your build:

| Build | MCUs on `can0` | MCUs on USB |
|---|---|---|
| One Hydra, direct wiring | none | the Hydra and the printer mainboard |
| One Hydra, Tool-Lite on the carriage | 1 — the Tool-Lite | the Hydra and the mainboard |
| Four Micro 4, Tool-Lite on the carriage | 1 — the Tool-Lite | four rear boards and the mainboard |
| Four Micro 4, direct wiring | none | four rear boards and the mainboard |

A line that is missing is one board not answering. Do not flash until the count
matches, because a board that is only half wired will take a firmware and then
fail later in a way that looks like a config fault. With no Tool-Lite fitted, the
`canbus_query.py` command prints nothing at all and you can skip it.

Two rules from the tools themselves:

- **`canbus_query.py` lists only boards Klipper has not configured.** A board
  with a UUID in `printer.cfg` drops off the list; Mainsail's **Machine** panel
  shows the running set.
- **`flashtool.py -q` must see one node only.** With many nodes it can push one
  into `bus off`, which then needs a reset: use it with one board connected.

The UUID of a board never changes when Klipper replaces Katapult: it comes from the
chip. A **new** board has a new UUID, which is why every UUID, and every USB
path, goes on the paper table in [What arrives](parts.md#write-it-down-once).

## 5. Write the microSD card and first login

These steps follow Armbian's [Getting Started guide](https://docs.armbian.com/getting-started/).
This section uses the Orange Pi 4 Pro (4 GB) as its example; it is one host
option among those in the [host list](getting-started.md#host-and-firmware). Use
a fixed 5 V 4 A or 5 V 5 A USB-C supply (reported not to negotiate USB-C PD) and the Ubuntu Server image
from the [Orange Pi 4 Pro page](https://www.armbian.com/orange-pi-4-pro/) (vendor
6.6.98 kernel). Use the card once; after the move in section 6 it stays out.

1. **Get the image.** Download the Ubuntu Server image offered on that page.
2. **Write the card.** Use [Armbian Imager](https://docs.armbian.com/getting-started/writing-the-image/),
   Armbian's flashing tool: install and open it, pick your board or the image
   file, pick the microSD card, then flash and wait for the check to finish. The
   guide does not recommend balenaEtcher. It expects a Class 10, A1 card or better.
3. **First boot.** Put the card in the board, connect the Ethernet cable and the
   power supply. On a slow card, the first boot can take up to two minutes.
4. **First login.** Log in as `root` with the password `1234`, on the screen, a
   serial console or SSH. The first-run setup asks for the network (skip it when
   the cable is in), a new user name, one password for that user and for root,
   and optional settings. Then log in as your new user.
5. **Basic settings.** `armbian-config` is the tool for language, keyboard, time
   zone, network and system settings.

## 6. Host checks: storage and CAN modules

Do section 5 first: the checks below run on the microSD card. Pick one storage
option:

- **NVMe:** one Silicon Power P34A60 128 GB SSD in the rear M.2 2280 slot.
  Fast, with space for timelapse videos. Check that it is detected before you
  move the system (check 1 below).
- **eMMC:** a 32 GB eMMC module ([AliExpress listing](https://www.aliexpress.com/item/3256812613981354.html)).
  The listing fits several Orange Pi models; pick the Orange Pi 4 Pro option. The
  module sits on the eMMC header and skips the M.2 slot, so check 1 does not
  apply. A new module is blank, so the microSD boot is still needed once. 32 GB
  is enough for Klipper; pick NVMe if you store videos on the host.

Boot a temporary microSD card first and run two checks:

1. **NVMe** (skip with eMMC). `lsblk` must list `/dev/nvme0n1` (about 119.2 G).
   If it is missing, force PCIe Gen1 with `max-link-speed = <1>;` in the PCIe
   device tree node.
2. **CAN adapter and kernel modules.** Plug in the USB-to-CAN adapter (BTT U2C,
   Mellow FLY-UTOC-1 or UTOC-3). Then check that the kernel has the three CAN
   modules:

   ```bash
   modinfo gs_usb can_raw can_dev
   ```

   All three must print details. This applies to a USB-to-CAN adapter and to a
   mainboard in USB-to-CAN bridge mode (section 7): both look like a candleLight
   adapter to Linux. If `gs_usb` is missing, install the matching 6.6.98 kernel
   headers through `armbian-config` and compile only that one module.

   Then check that the adapter made the link:

   ```bash
   lsmod | grep -E 'gs_usb|can_raw|can_dev'
   ip -details link show can0
   dmesg | tail -n 20
   ```

   `lsmod` must list the three modules and `ip link` must list `can0`. No `can0`
   means the adapter is not recognised: read `dmesg` for the USB error, and
   check the adapter firmware and the 120 Ω terminator (section 3). The Tool-Lite
   uses CAN only, so a serial connection cannot replace this link.

When both checks pass, install Klipper with [KIAUH](https://github.com/dw-0/kiauh)
and copy the system to the NVMe or eMMC with `sudo armbian-install`, run from the
microSD card. Some older guides name `nand-sata-install`; the current Armbian
guide uses `armbian-install`. The installer shows only the modes the board
supports. Pick the target disk, then the boot mode:

- **NVMe:** the Armbian guide recommends `mtd` or `spi` for a board with SPI
  flash and an NVMe disk. `mtd` writes the boot loader to the SPI flash; `spi`
  keeps the boot loader already in the SPI flash. From the command line:
  `sudo armbian-install clone --target /dev/nvme0n1 --yes`.
- **eMMC:** the `emmc` mode puts the boot loader and the system on the eMMC.

Reboot, then remove the microSD card before the next start.

If you fit both eMMC and NVMe, the board boots from eMMC and the NVMe drive is
extra storage (reported, not checked here). Do not keep the system on the
microSD card: users report that the vendor SD driver can freeze the host under
load.

## 7. Mainboard CAN: node or USB-to-CAN bridge

A mainboard joins a CAN link in one of two ways. Klipper's
[CANBUS page](https://www.klipper3d.org/CANBUS.html) gives the rules for both.

- **Mainboard as a CAN node.** The mainboard has a CAN transceiver and its own
  CAN port. Flash it with **Communication interface: CAN bus**, wire it to the
  bus, and give it a `[mcu]` block with `canbus_uuid` like any other CAN board.
  It still needs an adapter (U2C or UTOC) to reach the host, unless the host has
  its own CAN interface.
- **Mainboard as the USB-to-CAN bridge.** In `make menuconfig` pick
  **Communication interface: USB to CAN bus bridge** for the mainboard. The
  board then does the adapter's job: the host sees `can0`. The bridge board is
  also a CAN node itself, so it gets a `[mcu]` block with `canbus_uuid`, not
  `serial:`. It does not appear in `/dev/serial/by-id/`.

Klipper's rules for bridge mode:

- **It needs another node.** Use bridge mode only when a working CAN bus with at
  least one other node is on it. Do not use it for one USB board alone.
- **Use 1,000,000 bit/s.** Linux ignores the bitrate in
  `/etc/network/interfaces.d/can0`; the firmware sets the bus speed. Set both to
  1,000,000.
- **Keep `allow-hotplug can0`** (section 2). A bridge reset drops `can0`, and
  this line brings it back for `FIRMWARE_RESTART`.
- **The bridge shares the bus.** Its own traffic counts against the CAN
  bandwidth of all nodes.

A mainboard set as a plain CAN node uses the same `can0` file and the same
1,000,000 bit/s. Section 8 gives the two stock Sovol cases.

## 8. Stock printers: Sovol SV08 and SV08 Max

Both printers ship with Klipper on a built-in host that Sovol lists with 1 GB RAM
and 8 GB of eMMC: the
[SV08](https://www.sovol3d.com/products/sovol-sv08-3d-printer) page lists a H616
CPU, and the
[SV08 Max](https://www.sovol3d.com/products/sovol-sv08-max-3d-printer) page lists
1 GB (512 MB + 512 MB) and no CPU line. The SV08 host is a BTT CB1 (H616). A
community guide names the SV08 Max host as a BTT CB1 (H616) too.

**The stock host is sized for the stock printer.** That means one mainboard and
one toolhead (SV08), or the mainboard, toolhead and filament buffer (SV08 Max),
and one extruder. A full YUDX build asks the same host for more: up to six MCUs
(mainboard, one Hydra or four Micro 4 boards, and the Tool-Lite on a USB-to-CAN
adapter), a USB hub, eight hotends (each a heater and thermistor in `[extruderN]`,
with a dock fan and dock LED), the `toolchanger/` macro files and the heat
scheduler. There is still one extruder stepper; the toolheads share it. No one
has measured the stock CB1 host with that load, and this package does not
document it. **For a full YUDX build, pick a host from the list in
[Start here](getting-started.md#host-and-firmware):** Raspberry Pi 4/5, BTT
CB1/CB2, CM4/CM5, Orange Pi 4 Pro or a Linux PC. Section 5 shows the Orange Pi 4
Pro steps as one option.

The MCU lines below come from Sovol's own configuration files.

| | Sovol SV08 | Sovol SV08 Max |
|---|---|---|
| Host | stock H616 (BTT CB1), 1 GB RAM, 8 GB eMMC; for the stock printer only | stock BTT CB1 (H616), 1 GB RAM, 8 GB eMMC; for the stock printer only |
| Stock mainboard | `[mcu]` `serial: /dev/ttyACM1` | `[mcu]` `canbus_uuid: 0d1445047cdd` |
| Stock toolhead | `[mcu extra_mcu]` `serial: /dev/ttyACM0` | `[mcu extra_mcu]` `canbus_uuid: 61755fe321ac` |
| CAN link | none in the stock config | `can0`, through the mainboard as a USB-to-CAN bridge |
| No Tool-Lite (direct wiring) | keep both USB boards; no adapter, no CAN | keep the mainboard `[mcu]`; delete `[mcu extra_mcu]` |
| With a Tool-Lite | add a USB-to-CAN adapter (section 3) to the host | put the Tool-Lite on the stock CAN bus; replace `[mcu extra_mcu]` with `[mcu toolhead]` |

Sources: stock [SV08
printer.cfg](https://github.com/Sovol3d/SV08/blob/main/home/sovol/printer_data/config/printer.cfg)
and [SV08 Max
printer.cfg](https://github.com/Sovol3d/SV08MAX/blob/main/home/sovol/printer_data/config/printer.cfg).

### Mainboard MCU load

- **Mainboard types:** the SV08 mainboard is an STM32F103xE (the stock config
  path is `usb-Klipper_stm32f103xe`). The SV08 Max mainboard is an STM32H750
  (Sovol's flash script passes `usb-katapult_stm32h750xx`).
- **With a Tool-Lite:** the mainboard takes no new axis, heater, fan or probe.
  The Tool-Lite carries the extruder, thermistor, fans and probe, so the
  mainboard's work stays close to stock.
- **Direct wiring:** the seven carriage signals and the shared extruder, fan and
  probe pins move to mainboard pins. That needs pin space and a new Klipper
  firmware on the mainboard, not more motion. Take the pins from the donor
  config with `configure.py --from-config` or pass `--pin`, then check them
  against the board pinout.
- **Not measured:** no one has measured host or mainboard MCU load with this
  package on either printer. The repository tests check the config only.

### Sovol SV08

- **No CAN in the stock printer.** The mainboard and the stock toolhead board
  are two USB serial boards. The stock config uses `restart_method: command`.
- **With a Tool-Lite:** the printer has no CAN port, so add a USB-to-CAN adapter
  to a free USB port on the host. The adapter serves the Tool-Lite only, as in
  section 3.
- **Direct wiring:** no adapter is needed. Both stock USB boards stay, and the
  seven changer signals go to mainboard pins.
- **The stock toolhead board** is replaced by the YUDX carriage wiring. The
  stock `[mcu extra_mcu]` block is not kept; with a Tool-Lite, `[mcu toolhead]`
  takes its place.

### Sovol SV08 Max

- **CAN is already there.** Sovol's product page lists CAN bus as the
  communication link, with USB, Wi-Fi, HDMI and Ethernet ports. The host is a
  BTT CB1 module (H616) on the mainboard.
- **The mainboard is the bridge.** Its STM32H750 main MCU is both the main
  Klipper node and the USB-to-CAN bridge. A community recovery guide describes
  it that way ([Moffy97, SV08 Max toolhead
  recovery](https://github.com/Moffy97/sovol-sv08max-toolhead-recovery)), and
  Sovol's own [flash
  script](https://github.com/Sovol3d/SV08MAX/blob/main/home/sovol/printer_data/build/mcu_update_fw.sh)
  asks the main MCU over `can0` and then flashes it over USB as
  `usb-katapult_stm32h750xx`.
- **Three boards on the bus in stock form.** The mainboard, the stock toolhead
  (STM32F103C8) and the filament-buffer board are CAN nodes. The stock config
  names the first two.
- **With a Tool-Lite:** keep the mainboard `[mcu]` block and its UUID, remove
  the stock toolhead board and its `[mcu extra_mcu]` block, and add the Tool-Lite
  to the same CAN bus with `[mcu toolhead]` and its UUID. The adapter is the
  mainboard itself; do not add a U2C or UTOC.
- **Terminators:** a CAN bus needs one 120 Ω terminator at each end. When you
  swap the toolhead board for a Tool-Lite, keep exactly two 120 Ω terminators on
  the bus; with the power off, the meter must read about 60 Ω across CAN_H and
  CAN_L.
- **Node count:** `can0` carries the mainboard bridge node as well as the
  Tool-Lite, so this bus never has only the Tool-Lite on it. Do not expect the
  one-node count of section 4.
- **Direct wiring:** keep the mainboard on CAN and delete `[mcu extra_mcu]`.
  No Tool-Lite and no adapter are needed.


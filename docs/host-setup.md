# Host setup: Katapult and the Tool-Lite's CAN link

Do this once, before step 3 of [Start here](getting-started.md); every board page
assumes it is done. Every heater board in this package is USB, so a copy with
nothing on the carriage needs no CAN setup at all: it only needs Katapult if you
flash a board through it. Parts 2 to 4 below are for the **Fly Tool-Lite CAN**,
the one CAN device in the package.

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
  command on this page.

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
- **Mellow UTOC-3.** A newer Mellow adapter. Use Mellow's own wiring and
  terminator notes; on the host side it is the same `can0` link as the others.
- **Never run a board in bridge mode.** In this package the adapter is always
  separate, so no board does the adapter's job.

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
The reference host is the Orange Pi 4 Pro (4 GB) with a fixed 5 V 4 A or 5 V 5 A
USB-C supply (reported not to negotiate USB-C PD) and the Ubuntu Server image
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
2. **CAN adapter and modules.** Plug in the USB-to-CAN adapter (BTT U2C,
   Mellow FLY-UTOC-1 or UTOC-3) and run `modinfo gs_usb can_raw can_dev`. All
   three must print details. This applies to a USB-to-CAN adapter and to a
   mainboard in USB-to-CAN bridge mode: both look like a candleLight adapter to
   Linux. If `gs_usb` is missing, install the matching 6.6.98 kernel headers
   through `armbian-config` and compile only that one module. Then run
   `ip link`: it must list `can0`. No `can0` means the adapter is not recognised:
   check its firmware and the 120 Ω terminator (section 3). The Tool-Lite uses
   CAN only, so a serial connection cannot replace this link.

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

# What arrives, and what to check

This page covers the boxes of electronics. The changer itself — printed parts,
CAD, bill of materials, assembly guide — is upstream in
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer).
[Where this package fits](upstream.md) lists what comes from there and what comes
from here. Check the electronics before you build, while the seller still owns the
problem.

## What each way arrives as

The counts and the connectors come from that way's page, which has the pin map
and the fusing.

| Way | Boards in the box | Connectors that matter | Fuses on the boards |
|---|---|---|---|
| **One Hydra** | 1 Pulsar3D Hydra | one USB socket | one 5 A heater fuse, fitted on the board |
| **Four Micro 4** | 4 Mellow Fly Micro 4 | one USB socket per board, and a two-pin `L`/`H` CAN terminal each (unused here) | one 7.5 A or 10 A heater fuse per board |
| **Your own outputs** | none: your printer's own boards drive the heaters | their USB sockets | yours |
| **Carriage board** | 1 Mellow Fly Tool-Lite CAN (the KF version is the same board) | XT30 CAN, or the KF terminals, plus USB-C for flashing | none |
| **Adapter — only with a Tool-Lite** | 1 Mellow FLY-UTOC-1 or UTOC-3, or 1 BTT U2C | UTOC-1: two XH2.54-4P sockets and two KF128 terminals; UTOC-3: USB-C, 12–24 V input, CANBUS and two USB-A ports; U2C: one screw terminal pair | 1 A on the adapter's 24 V lead |

Every heater board is a USB device. The Tool-Lite is the only board that uses
CAN, so it is the only board that needs an adapter — unless your mainboard has a
CAN port of its own, which needs none. [Host
setup](host-setup.md#3-the-adapter-u2c-utoc-1-or-utoc-3) covers the adapters.

## Look at each board before you build

1. **Count them.** One Hydra, four Micro 4 boards, plus a Tool-Lite and an
   adapter if you chose them. A short box is a conversation with the seller, not
   a config problem.
2. **Look at the connectors.** No bent pin, no pushed-in housing, no loose
   terminal block, no cracked XT30, no crushed USB socket.
3. **Find the 120 Ω jumper.** Only the Tool-Lite's CAN link uses it, and that
   link needs exactly two terminators: the adapter's or the mainboard's, and the
   Tool-Lite's own. A Micro 4 carries a jumper marked `120Ω` as well; on a USB
   build it is not on a CAN link, so leave it alone.
4. **Read the fuse.** The rating is printed on the board. It must match the page
   for your way.
5. **Report a fault before you flash.** A flash writes the chip, and some sellers
   refuse a written board. Photograph the damage and ask first.

## What no box holds

Yours to supply; no page can measure them for you:

- **A bracket for the four Micro 4 boards.** The upstream STLs are drawn for the
  stock electronics, so this is a part you design or print.
- **Wire, crimps, ferrules, connectors, fuses and the 24 V supply.** [The Hydra
  page](../board-sets/pulsar3d-hydra/README.md) and [the Micro 4
  page](../board-sets/mellow-micro4-x4/README.md) give the gauge, the fuse rating
  and the current for each branch.
- **A USB hub for four Micro 4 boards.** Any 4-port USB 2.0 hub works, with or
  without its own 5 V supply: each board runs from its 24 V input and makes its
  own 5 V, so the port carries data only. Plus one USB-A to USB-C data cable per
  board, 0.5-1.5 m, and one short cable from the hub to the host. A powered hub
  (own 5 V 2 A supply) is needed only when the same hub serves a USB-powered
  device, such as a Mellow FLY-HDMI 5 touchscreen (5 V 2 A through USB-C).
- **Power leads cut to your frame.** [The board
  set](../board-sets/mellow-micro4-x4/README.md) gives the connector, gauge and
  fuse for each branch. With a Tool-Lite, add one four-wire CAN and power harness
  to the carriage. Measure before you cut, and label both ends.
- **A label for each board.** Write its name and ID on the board and on the
  paper table below, as you read the ID.

If a bracket or a harness is not made yet, stop there. A half-mounted board or a
loose USB cable is the most common way a board stops answering.

## Write it down once

Copy this table into a text file or onto paper and fill it as the IDs are read.
Write the whole `/dev/serial/by-id/` path for a USB board: it holds the chip's
serial number, so a reflash keeps it, but a **replaced** board has a new one. The
Tool-Lite uses a CAN UUID instead of a path. An optional Cartographer V4 eddy
probe ([Cartographer V4](cartographer-v4.md)) has its own, different CAN UUID.
This table is what tells you which ID belongs to which board and hotend.

```text
Board            Where it sits          ID (USB path or UUID)  Filled into
HOTEND_1_2       rear, T0 and T1        ________________       00_config.cfg
HOTEND_3_4       rear, T2 and T3        ________________       00_config.cfg
HOTEND_5_6       rear, T4 and T5        ________________       00_config.cfg
HOTEND_7_8       rear, T6 and T7        ________________       00_config.cfg
toolhead         carriage (Tool-Lite)   ________________       00_config.cfg
cartographer     carriage (V4, optional) ________________      printer.cfg
mainboard        frame                  ________________       00_config.cfg
Hydra            frame (one-Hydra way)  ________________       00_config.cfg
```

The Micro 4 set names its blocks `HOTEND_1_2` … `HOTEND_7_8`, one board per pair
of hotends. Use the names in the copy you install, and this table stays the
record of what changed. See [Recovery](recovery.md).

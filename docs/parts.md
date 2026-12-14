# What arrives, and what to check

This page covers the boxes of electronics. The changer itself — printed parts,
CAD, bill of materials, assembly guide — is upstream in
[dumplinglab/YUDX-tool-changer](https://github.com/dumplinglab/YUDX-tool-changer),
and the kit that ships it ready to assemble is linked in
[For testers](testers.md#1-start-from-an-assembled-machine).

Check the electronics before you build, while the seller still owns the problem.

## What each way arrives as

Read the row for your way. The counts and the connectors come from that way's
page, which has the pin map and the fusing.

| Way | Boards in the box | Connectors that matter | Fuses on the boards |
|---|---|---|---|
| **One Hydra** | 1 Pulsar3D Hydra | CAN on XH2.54, or USB | one 5 A heater fuse, fitted on the board |
| **Four Micro 4** | 4 Mellow Fly Micro 4 | CAN is a two-pin `L`/`H` screw terminal | one 5 A heater fuse per board |
| **Carriage board** | 1 Mellow Fly Tool-Lite CAN (the KF version is the same board with screw terminals) | XT30, or the KF terminals | none |
| **Adapter** | 1 Mellow FLY-UTOC-1 or 1 BTT U2C | UTOC-1: two XH2.54-4P sockets and two KF128 terminals; U2C: one screw terminal pair | 1 A on the adapter's 24 V lead |

Neither way needs an adapter if your mainboard already has a CAN port. The
adapter in the table is the choice for a board that has none; [Host setup](host-setup.md#3-the-adapter-u2c-or-utoc-1)
covers the two.

## Look at each board before you build

1. **Count them.** Nine where the table says nine, four where it says four. A
   short box is a conversation with the seller, not a config problem.
2. **Look at the connectors.** No bent pin, no pushed-in housing, no loose
   terminal block, no cracked XT30.
3. **Find the terminator jumper.** Every board has one, marked `120Ω` or `120R`.
   You need to know where it is before the wiring step, because the bus has
   exactly two.
4. **Read the fuse.** The rating is printed on the board or in its silkscreen
   legend. It must match the page for your way.
5. **Report a fault before you flash.** A flash writes the chip, and some sellers
   refuse a board that has been written. Photograph the damage and ask first.

## What no box holds

These are yours to supply, and none of the pages can measure them for you:

- **A bracket for the four Micro 4 boards.** The upstream STLs are drawn for the
  stock electronics, so this is a part you design or print. It is not in this
  package.
- **Wire, crimps, ferrules, connectors, fuses and the 24 V supply.** The
  board pages give the gauge, the fuse rating and the current for each branch.
- **A USB hub, only for four Micro 4 boards on USB instead of CAN.** One
  4-port USB 2.0 hub, with or without its own 5 V supply. Each board runs from
  its 24 V input, and its onboard regulators make the 5 V and 3.3 V for the MCU,
  so the USB port carries data only and the hub has almost no load. Plus one
  normal USB-A to USB-C data cable per board. A CAN build needs no hub and no
  cables.
- **CAN and power leads cut to your frame.**
  [The board set](../board-sets/mellow-micro4-x4/README.md) gives the connector,
  the gauge and the fuse for each branch. Measure your own frame before you cut,
  and label both ends of every lead.
- **A label for each board.** Write its name and its UUID on the board and on
  the paper table below, at the moment you read the UUID.

If a bracket or a harness is not made yet, stop there. A half-mounted board is
the most common way a CAN bus "loses" a node.

## Write it down once

Copy this table into a text file or onto paper and fill it as the IDs are read.
A UUID comes from the chip, so it never changes when Klipper replaces Katapult —
but a **replaced** board has a new one, and this table is what tells you which
UUID belongs to which hotend.

```text
Board            Where it sits          UUID or USB path      Filled into
HOTEND_1_2       rear, T0 and T1        ________________     00_config.cfg
HOTEND_3_4       rear, T2 and T3        ________________     00_config.cfg
HOTEND_5_6       rear, T4 and T5        ________________     00_config.cfg
HOTEND_7_8       rear, T6 and T7        ________________     00_config.cfg
toolhead         carriage               ________________     00_config.cfg
mainboard        frame                  ________________     00_config.cfg
Hydra            frame (one-Hydra way)  ________________     00_config.cfg
```

The Micro 4 set names its blocks `HOTEND_1_2` … `HOTEND_7_8`, one board per pair
of hotends, and those are the names in the table above. Use the names in the copy
you install.

When a board is replaced later, this table is also the record of what changed.
See [Recovery](recovery.md).

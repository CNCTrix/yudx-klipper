# Host setup: Katapult and the CAN bus

Do this once, before step 3 of [For testers](testers.md); every board page
assumes it is done. A build with no CAN bus needs none of it, and a USB-only
build needs only part 1, and only if a board has Katapult.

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

Klipper reaches the bus through a network interface called `can0`. Make it once:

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
  keep both at 1 000 000 so the scripts and the boards agree.
- **Two adapters get two names.** The first is `can0`, the second `can1`; if
  yours is `can1`, use that name in every command.

## 3. The adapter: U2C or UTOC-1

One USB-to-CAN adapter is the CAN source for the whole machine. It is not an
MCU: it has no UUID, no `[mcu]` block and no firmware from Klipper.

- **Mellow FLY-UTOC-1.** The 120 Ω terminator is built in and fixed, so leave it
  on and put the second terminator at the far end of the bus. It has two
  XH2.54-4P sockets for the bus (CAN_H, CAN_L, 5 V, GND) and two KF128 screw
  terminals for powering devices (12–24 V, GND, CAN_H, CAN_L).
- **BTT U2C.** The 120 Ω is a jumper, so fit it at this end. A U2C v2.1 needs
  current firmware; the binary is in
  [BTT's U2C repository](https://github.com/bigtreetech/U2C/tree/master/firmware).
- **Never run a board in bridge mode.** In this package the adapter is always
  separate, so no board does the adapter's job.

With the adapter plugged in and the interface up, check the bus is live:

```bash
sudo apt install can-utils
candump can0
```

Frames mean a board is talking. Silence with boards powered is normal until one
is asked something; then it is a fault: check 24 V at the board, the CAN plug and
the 60 Ω reading.

## 4. Count the nodes before you flash anything

A missing board is easier to find now than after a flash. With Klipper stopped,
scan:

```bash
sudo systemctl stop klipper
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Each answering board prints one line with its UUID and what it runs. Count the
lines against your build:

| Build | MCUs on `can0` | MCUs on USB |
|---|---|---|
| One Hydra, Tool-Lite on the carriage | 2 — Hydra, Tool-Lite | the printer mainboard |
| Four Micro 4, Tool-Lite on the carriage | 5 — four rear boards, Tool-Lite | the printer mainboard |
| Tool-Lite, Hydra on USB | 1 — Tool-Lite | Hydra and the mainboard |

A line that is missing is one board not answering. Do not flash until the count
matches, because a board that is only half wired will take a firmware and then
fail later in a way that looks like a config fault.

Two rules from the tools themselves:

- **`canbus_query.py` lists only boards Klipper has not configured.** Boards
  with a UUID in `printer.cfg` drop off the list; Mainsail's **Machine** panel
  shows the running set.
- **`flashtool.py -q` must see one node only.** With many nodes it can push one
  into `bus off`, which then needs a reset: use it with one board connected.

The UUID of a board never changes when Klipper replaces Katapult: it comes from
the chip. A **new** board has a new UUID, which is why every UUID goes on the
paper table in [What arrives](parts.md#write-it-down-once).

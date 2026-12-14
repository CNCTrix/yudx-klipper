# Recovery: a board that stops answering, or a board you replace

Three different things look the same from Klipper: `mcu 'HOTEND_3_4': Unable to
connect`, or a scan that returns one line fewer than yesterday. Work down this
page in order. The first two checks find most of them.

## 1. The five checks, in this order

1. **Power at that board.** 24 V on its own pair, measured at the board, not at
   the supply. A dark LED on a board that has an LED is a power fault until
   proven otherwise.
2. **The CAN plug.** Seated, and in the socket it was in. Each board taps the
   same CAN H and CAN L pair, so one loose plug loses one node.
3. **The 60 Ω reading.** Power off, meter across CAN H and CAN L with every node
   still connected. About 60 Ω is correct; 120 Ω means one terminator is off;
   40 Ω means a third is on. A short or open reading is a wiring fault.
4. **The count.** Stop Klipper and scan, then compare with the table in
   [Host setup](host-setup.md#4-count-the-nodes-before-you-flash-anything).
   `sudo systemctl stop klipper` then
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
5. **The config line.** The UUID in `toolchanger/00_config.cfg` (or in the
   board-set file you installed) must be that board's UUID. One wrong character
   looks exactly like a dead board.

## 2. The board answers, but runs no Klipper

The scan shows the board with `Application: CanBoot`. Katapult is alive and
Klipper is not, so flash Klipper with that board's list:

- **Four Micro 4** — [Flashing a Micro 4](../board-sets/mellow-micro4-x4/README.md#flashing-a-micro-4).
- **Nine Tool-Lite** — [Flashing a Tool-Lite](../board-sets/mellow-tool-lite-x9/README.md#flashing-a-tool-lite).

The UUID does not change, so the config needs no edit.

## 3. The board does not answer at all, and it has no Katapult

Then it needs its bootloader back. Both boards enter the RP2040 flash mode the
same way: hold `BOOT`, plug in a Type-C **data** cable, and a drive called
`RPI-RP2` appears. Copy a `.uf2` onto that drive.

- **Micro 4:** [Mellow's bootloader recovery page](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl)
  — erase with `nuke_universal.uf2`, then write `Mico_Katapult_USB.uf2`.
- **Tool-Lite:** [Mellow's bootloader recovery page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
  — the CAN Katapult for this board.

The Micro 4's Katapult is the USB one, so a recovered Micro 4 flashes over USB
again. The Tool-Lite's is a CAN build, so it comes back on the bus.

## 4. Replace a dead board

A new board arrives with Katapult and no Klipper. Four steps:

1. **Flash Klipper** onto the new board with its page's list.
2. **Read its new UUID.** It is a new chip, so the UUID is new:
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
3. **Put the new UUID where the old one was.** In `toolchanger/00_config.cfg`
   replace the UUID inside that board's `[mcu ...]` block — `[mcu HOTEND_1_2]`
   on the four-board way, `[mcu HOTEND_3]` on the nine-board way.
4. **Restart and check.** `FIRMWARE_RESTART`, then `TOOLCHANGER_STATUS`. The
   heaters, thermistors and fans of that board keep the same pins, so nothing
   else changes.

Update the table in [What arrives](parts.md#write-it-down-once) with the new
UUID. If you skip that, the next session has no record of which board is which.

## 5. The config is lost, the printer still works

The settings live in two places, and only one of them is in this repository:

- **The package files** — `toolchanger/` — come back from the release zip or the
  `--out` folder `configure.py` wrote.
- **The measured values** are in `~/printer_data/config/variables.cfg` and
  nowhere else: the dock row, per-dock positions, nozzle offsets, Z trims,
  pressure advance, standby temperatures and the current tool.

So restore `toolchanger/` first, then put `variables.cfg` back. Do not copy a
`variables.cfg` from another printer: every value in it was measured on a
machine.

If the host itself is lost, use the full image copy from
[Back up first](../README.md#back-up-first). That copy is the only way back from
a corrupted SD card.

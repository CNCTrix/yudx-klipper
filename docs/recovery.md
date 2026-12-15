# Recovery: a board that stops answering, or a board you replace

Three different things look the same from Klipper: `mcu 'HOTEND_3_4': Unable to
connect`, or a list that shows one line fewer than yesterday. Work down this
page in order. The first two checks find most of them.

The heater boards and the mainboard reach the host over **USB**, so they appear
in `ls /dev/serial/by-id/`. The **Fly Tool-Lite** is the only CAN board: it
answers `canbus_query.py can0` and nothing else. Use the right list for the board
you are chasing.

## 1. The five checks, in this order

1. **Power at that board.** 24 V on its own pair, measured at the board, not at
   the supply. A dark LED on a board that has an LED is a power fault until
   proven otherwise.
2. **The cable.** A USB board needs its own data cable, seated at both ends, in
   the hub or host port it was in. A Tool-Lite needs its CAN plug seated in the
   adapter or mainboard socket. One loose cable loses one board.
3. **The 60 Ω reading — Tool-Lite only.** Power off, meter across CAN H and CAN L
   of that one link. About 60 Ω is correct; 120 Ω means one terminator is off;
   40 Ω means a third is on. A short or open reading is a wiring fault. The USB
   boards have no CAN link, so this check does not apply to them.
4. **The list.** Stop Klipper and read it, then compare with the table in
   [Host setup](host-setup.md#4-count-the-nodes-before-you-flash-anything).
   `sudo systemctl stop klipper`, then `ls /dev/serial/by-id/` for a USB board, or
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` for the
   Tool-Lite. Unplug one cable and check that exactly one line goes away: that is
   how you prove which path belongs to which board.
5. **The config line.** The ID in `toolchanger/00_config.cfg` (or in the
   board-set file you installed) must be that board's ID: its full
   `/dev/serial/by-id/` path for a USB board, its CAN UUID for the Tool-Lite. One
   wrong character looks exactly like a dead board.

## 2. The board answers, but runs no Klipper

- **A USB board:** the list shows a `usb-katapult_...` or `RPI-RP2` entry instead
  of `usb-Klipper_...`. Katapult is alive, Klipper is not. Flash Klipper with that
  board's list — [Micro 4](../board-sets/mellow-micro4-x4/README.md#flashing-a-micro-4)
  or [Hydra](../board-sets/pulsar3d-hydra/README.md).
- **The Tool-Lite:** the scan shows `Application: CanBoot`. Flash Klipper over the
  same CAN link — [Tool-Lite](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite).

A reflash keeps the ID, so the config needs no edit.

## 3. The board does not answer at all, and it has no Katapult

Then it needs its bootloader. Every board here enters RP2040 or STM32 flash mode
over USB: hold `BOOT` (or fit the boot jumper), plug in a Type-C **data** cable,
and a drive `RPI-RP2` or a DFU device appears. Copy the `.uf2`, or flash the
`.bin` with `make flash`.

- **Micro 4:** [Mellow's recovery page](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl)
  — `nuke_universal.uf2`, then `Mico_Katapult_USB.uf2`. Its Katapult is the USB
  one, so it comes back on USB.
- **Tool-Lite:** [Mellow's recovery page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
  — the CAN Katapult for this board, so it comes back on the bus.
- **Hydra:** [Pulsar3D's Hydra reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
  — DFU over USB, then its USB firmware.

## 4. Replace a dead board

A new board arrives with Katapult and no Klipper. Four steps:

1. **Flash Klipper** onto the new board with its page's list.
2. **Read its new ID** (a new chip): `ls /dev/serial/by-id/` for a USB board,
   `canbus_query.py can0` for the Tool-Lite.
3. **Put it where the old one was**, inside that board's `[mcu ...]` block in
   `toolchanger/00_config.cfg` (`[mcu HOTEND_1_2]` for T0 and T1).
4. **`FIRMWARE_RESTART`, then `TOOLCHANGER_STATUS`.** That board's pins are
   unchanged, so nothing else moves.

Update the table in [What arrives](parts.md#write-it-down-once) with the new ID.
If you skip that, the next session has no record of which board is which.

## 5. The config is lost, the printer still works

The settings live in two places:

- **The package files** (`toolchanger/`) come back from the release zip or the
  `--out` folder `configure.py` wrote.
- **The measured values** are only in `~/printer_data/config/variables.cfg`: the
  dock row, nozzle offsets, Z trims, pressure advance, standby temperatures and
  the current tool.

Restore `toolchanger/` first, then `variables.cfg`. Never copy a
`variables.cfg` from another printer: every value in it was measured.

If the host itself is lost, use the full image copy from
[Back up first](../README.md#back-up-first). That copy is the only way back from
a corrupted SD card.

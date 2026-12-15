# Step 3 — Flash the boards and write down their IDs

Install the tools once: [Host setup](host-setup.md) covers Katapult and the CAN link.

## 3a. Hydra (one-board build)

The Hydra is STM32F446, no bootloader, 8 MHz crystal, USB on PA11/PA12. In `make
menuconfig` select those options, run `make -j4`, put the board in DFU mode, and flash:

```bash
cd ~/klipper
make clean && rm -rf .config && make menuconfig
make -j4
make flash FLASH_DEVICE=0483:df11
```

See [MCU options](../mcu/README.md#firmware-reminders) for the exact menu entries. With
Katapult fitted, you can flash over USB with `flashtool.py` instead.

## 3b. Four Mellow Fly Micro 4 boards

Build one USB firmware file for all four boards: RP2040, **16 KiB bootloader**, **USB
(serial)**, startup GPIO **Not set**. Plug in one board at a time, stop Klipper, and
flash with Katapult:

```bash
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -f ~/micro4-usb.bin -d /dev/serial/by-id/usb-katapult_rp2040_<serial>
```

Unplug and plug the board back in. Its path is now
`usb-Klipper_rp2040_...-if00`. Record each board's path next to `HOTEND_1_2`,
`HOTEND_3_4`, `HOTEND_5_6` and `HOTEND_7_8`. See
[the Micro 4 page](../board-sets/mellow-micro4-x4/README.md#flash-each-board-one-at-a-time)
for the full sequence and the no-Katapult method.

## 3c. Fly Tool-Lite CAN (only if fitted)

Build a separate CAN firmware file: RP2040, **16 KiB bootloader**, **CAN bus**, CAN RX
`gpio1`, CAN TX `gpio0`, **1,000,000 baud**. With the board on `can0`, find its UUID
and flash over CAN:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -i can0 -u <UUID> -f ~/tool-lite-can.bin
```

The UUID does not change when Klipper replaces Katapult. See
[the Tool-Lite section](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite).

## 3d. Write down all IDs

Record every USB path from `ls /dev/serial/by-id/` and the Tool-Lite UUID from
`canbus_query.py can0`. Plug in one board at a time so you know which path belongs to
which board. Never use `/dev/ttyACM0`.

---

**Continue to next step:** [Step 4 — Download the release zip](getting-started-step-04-download-the-release-zip.md)
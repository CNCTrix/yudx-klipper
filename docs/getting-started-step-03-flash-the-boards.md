# Step 3 — Flash the boards and write down their IDs

## Where these commands run

All commands in Step 3 run in a **terminal on the printer's Linux host** (the
Raspberry Pi, CB1/CB2, CM4/CM5 or Linux PC that runs Klipper). They are not
run in Windows PowerShell on your PC, and they are not Klipper G-code for the
Mainsail/Fluidd console.

If you are at a Windows/macOS/Linux PC, open a terminal on the PC and connect
to the printer host first:

```bash
ssh <user>@<printer-host>
```

This is one Linux shell command; replace `<user>` and `<printer-host>` and
remove the `< >`. Then run the boxes below in that SSH terminal.

| Command in this step | What it is | Where it runs |
|---|---|---|
| `make ...`, `cd`, `rm`, `cp`, `ls`, `sudo` | Linux shell and Klipper build commands | Printer host |
| `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` | Python script supplied by Klipper, using Klipper's virtual-environment Python | Printer host |
| `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py ...` | Python script supplied by Katapult, using Klipper's virtual-environment Python | Printer host |

**Run one box at a time.** Wait for the command to finish and the terminal
prompt to return before running the next box. A box that ends a line with `\`
is one command continued on the next line: copy all lines of that box together.
`make menuconfig` opens an interactive text menu: choose the settings, press
`Q`, then `Y` to save and exit, and wait for the prompt before continuing.

Install the host tools once before this step: [Host setup](host-setup.md) covers
Katapult, `can0` and the CAN adapter. Skip the CAN parts if no Tool-Lite is
fitted.

## 3a. Hydra (one-board build)

The Hydra is STM32F446, no bootloader, 8 MHz crystal, USB on PA11/PA12. In
`make menuconfig` select those options; exact entries are in
[MCU options](../mcu/README.md#firmware-reminders).

Run these **on the printer host, one box at a time**, from the Klipper source
folder:

```bash
cd ~/klipper
```

```bash
make clean
```

```bash
rm -rf .config
```

```bash
make menuconfig
```

```bash
make -j4
```

`make -j4` builds the firmware; it ends with `Creating bin file out/klipper.bin`.
Put the Hydra in DFU mode, then flash it:

```bash
make flash FLASH_DEVICE=0483:df11
```

Wait for the flash to finish before unplugging. With Katapult fitted, you can
flash over USB with Katapult's Python tool (`~/katapult/scripts/flashtool.py`,
on the printer host) instead. Use either `make flash` or the Katapult route,
not both. See [MCU options](../mcu/README.md#firmware-reminders) for the exact
menu entries and [the Hydra page](../board-sets/pulsar3d-hydra/README.md) for
the board details.

## 3b. Four Mellow Fly Micro 4 boards

Build one USB firmware file for all four boards: RP2040, **16 KiB bootloader**,
**USB (serial)**, startup GPIO **Not set**, and optimize stepper code for
stepping on both edges. Build it on the printer host, one box at a time:

```bash
cd ~/klipper
```

```bash
make clean
```

```bash
rm -rf .config
```

```bash
make menuconfig
```

```bash
make -j4
```

The build ends with `Creating bin file out/klipper.bin`. Give that file the
short name used below:

```bash
cp ~/klipper/out/klipper.bin ~/micro4-usb.bin
```

`cp` is a Linux shell copy command on the printer host; it is not Python and
does not run on your PC. Stop Klipper before flashing (it holds the USB port of
a board it already knows):

```bash
sudo systemctl stop klipper
```

Flash the four boards **one board at a time**. For each board:

1. Plug its USB cable into the host (or the hub).
2. List the bootloader path on the printer host:

   ```bash
   ls /dev/serial/by-id/
   ```

   `ls` is a Linux shell command. Copy the `usb-katapult_rp2040_...` path.
3. Flash it with Katapult's Python tool, replacing `<serial>` with the rest of
   the path you read:

   ```bash
   ~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
     -f ~/micro4-usb.bin -d /dev/serial/by-id/usb-katapult_rp2040_<serial>
   ```

   This is **one Python command** split over two lines for readability. Copy
   both lines together, or type them as one line. Wait for it to finish.
4. Unplug the cable and plug it back in. Its path is now
   `usb-Klipper_rp2040_...-if00`. Record that full path next to `HOTEND_1_2`,
   `HOTEND_3_4`, `HOTEND_5_6` or `HOTEND_7_8`.
5. Repeat steps 1–4 for the next board. Do not flash two boards at once.

After all four are flashed, start Klipper again:

```bash
sudo systemctl start klipper
```

See [the Micro 4 page](../board-sets/mellow-micro4-x4/README.md#flash-each-board-one-at-a-time)
for the full sequence and the no-Katapult method.

## 3c. Fly Tool-Lite CAN (only if fitted)

Complete the CAN parts of [Host setup](host-setup.md) first. Build a separate
CAN firmware file: RP2040, **16 KiB bootloader**, **CAN bus**, CAN RX `gpio1`,
CAN TX `gpio0`, **1,000,000 baud**. Run these on the printer host, one box at a
time:

```bash
cd ~/klipper
```

```bash
make clean
```

```bash
rm -rf .config
```

```bash
make menuconfig
```

```bash
make -j4
```

```bash
cp ~/klipper/out/klipper.bin ~/tool-lite-can.bin
```

The `cp` command gives the build the short name used below. Stop Klipper, put
the Tool-Lite on `can0`, and find its UUID:

```bash
sudo systemctl stop klipper
```

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

`canbus_query.py` is Klipper's Python script run with the host's Klipper
environment. It should print one line with a 12-character UUID and
`Application: CanBoot`. Copy that UUID, then flash with Katapult's Python tool:

```bash
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -i can0 -u <tool-lite-uuid> -f ~/tool-lite-can.bin
```

This is **one Python command** split over two lines; copy both lines together.
Replace `<tool-lite-uuid>` with the UUID you just read, without the `< >`.
Wait for it to finish. Scan again:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

The same UUID should now say `Application: Klipper`. The UUID does not change
when Klipper replaces Katapult. Restart Klipper after the check:

```bash
sudo systemctl start klipper
```

See [the Tool-Lite section](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite).

## 3d. Write down all IDs

These run on the printer host, not on your PC and not in the Mainsail/Fluidd
console. Run them one at a time. Plug in one USB board at a time so you know
which path belongs to which board:

```bash
ls /dev/serial/by-id/
```

`ls` is a Linux shell command and lists every USB board (the Hydra and Micro 4
heater boards, and the mainboard). For the Tool-Lite UUID, run the Klipper
Python script:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Write down every full `/dev/serial/by-id/...` path and the Tool-Lite UUID. Copy
the full path; never use `/dev/ttyACM0` or `/dev/ttyUSB0`, which can move
between reboots.

---

**Continue to next step:** [Step 4 — Prepare and upload the config](getting-started-step-04.md)

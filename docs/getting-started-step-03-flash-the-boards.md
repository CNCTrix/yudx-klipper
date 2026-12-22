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

`make menuconfig` opens an interactive keyboard menu: arrow keys move, Enter
opens a `--->` entry, and Space toggles a `[ ]` checkbox. Press `Q`, then `Y`,
to save and exit, and wait for the prompt to return before continuing. Each
board section below lists every menu entry to select.

Install the host tools once before this step: [Host setup](host-setup.md) covers
Katapult, `can0` and the CAN adapter. Skip the CAN parts if no Tool-Lite is
fitted.

## 3a. Hydra (one-board build)

The Hydra is one STM32F446 board and uses **USB only**. Follow these steps on
the printer host, one at a time.

**1. Open the Klipper source folder.**

```bash
cd ~/klipper
```

**2. Start a clean build.**

```bash
make clean
```

```bash
rm -rf .config
```

**3. Configure the firmware.**

Run `make menuconfig`:

```bash
make menuconfig
```

In the menu, select every entry below. Arrow keys move, Enter opens an entry,
and Space toggles a checkbox. Press `Q`, then `Y`, to save and exit.

| Menu entry | Select |
|---|---|
| **Enable extra low-level configuration options** | enable |
| **Micro-controller Architecture** | **STMicroelectronics STM32** |
| **Processor model** | **STM32F446** |
| **Bootloader offset** | **No bootloader** |
| **Clock Reference** | **8 MHz crystal** |
| **Communication interface** | **USB (on PA11/PA12)** |
| **GPIO pins to set at micro-controller startup** | leave empty (**Not set**) |

**4. Build the firmware.**

```bash
make -j4
```

`make -j4` builds the firmware; it ends with `Creating bin file out/klipper.bin`.

**5. Put the Hydra in DFU mode.**

Hold **BOOT**, press and release **RESET**, then release **BOOT**.

**6. Check that the board appears.**

```bash
lsusb
```

Wait for `0483:df11` in the list.

**7. Flash the firmware.**

From the Klipper folder, flash over USB:

```bash
make flash FLASH_DEVICE=0483:df11
```

Wait for the flash to finish before unplugging.

**8. Alternative: flash with Katapult (use either this or Step 7, not both).**

If Katapult is already fitted to the Hydra, read its USB path:

```bash
ls /dev/serial/by-id/
```

Then flash with Katapult's Python tool, replacing `<hydra-id>` with the rest of
the `usb-katapult_...` name you just read, without the `< >`:

```bash
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -f ~/klipper/out/klipper.bin -d /dev/serial/by-id/usb-katapult_<hydra-id>
```

Pulsar3D's [flashing
guide](https://github.com/Pulsar3D-Official/Hydra/blob/main/Flashing/README.md)
and [hardware
reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
describe the board and DFU sequence; [the Hydra page](../board-sets/pulsar3d-hydra/README.md)
has the details used here.

**9. Record the Hydra's ID.**

```bash
ls /dev/serial/by-id/
```

Copy the full `usb-Klipper_stm32f446xx_...-if00` path. Never write
`/dev/ttyACM0`, whose number changes when a board is plugged in or reflashed.

## 3b. Four Mellow Fly Micro 4 boards

All four boards use the same USB firmware file. Follow these steps on the
printer host, one at a time.

**1. Open the Klipper source folder.**

```bash
cd ~/klipper
```

**2. Start a clean build.**

```bash
make clean
```

```bash
rm -rf .config
```

**3. Configure the firmware.**

Run `make menuconfig`:

```bash
make menuconfig
```

In the menu, select every entry below. Arrow keys move, Enter opens an entry,
and Space toggles a checkbox. Press `Q`, then `Y`, to save and exit.

| Menu entry | Select |
|---|---|
| **Enable extra low-level configuration options** | enable |
| **Micro-controller Architecture** | **Raspberry Pi RP2040/RP235x** |
| **Processor model** | **rp2040** |
| **Bootloader offset** | **16KiB bootloader** |
| **Communication interface** | **USB (serial)** (some Klipper menus show `USBSERIAL`) |
| **Optimize stepper code for 'step on both edges'** | enable |
| **GPIO pins to set at micro-controller startup** | leave empty (**Not set**) |

**4. Build the firmware.**

```bash
make -j4
```

The build ends with `Creating bin file out/klipper.bin`. Give that file the
short name used below:

```bash
cp ~/klipper/out/klipper.bin ~/micro4-usb.bin
```

`cp` is a Linux shell copy command on the printer host; it is not Python and
does not run on your PC.

**5. Stop Klipper before flashing.**

```bash
sudo systemctl stop klipper
```

Klipper holds the USB port of a board it already knows, so stop it first.

**6. Flash the four boards, one board at a time.**

For each board:

1. Plug its USB cable into the host (or the hub).
2. List the bootloader path:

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
   `usb-Klipper_rp2040_...-if00`. Record that full path next to
   `HOTEND_1_2`, `HOTEND_3_4`, `HOTEND_5_6` or `HOTEND_7_8`.
5. Repeat steps 1–4 for the next board. Do not flash two boards at once.

**7. Start Klipper again.**

```bash
sudo systemctl start klipper
```

See [the Micro 4 page](../board-sets/mellow-micro4-x4/README.md#flash-each-board-one-at-a-time)
for the full sequence and the no-Katapult `RPI-RP2` UF2 method. Mellow's [Fly
Micro4 docs](https://mellow.klipper.cn/en/docs/category/fly-micro4) and
[bootloader recovery
page](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl)
have the vendor files and recovery steps.

## 3c. Fly Tool-Lite CAN (only if fitted)

Complete the CAN parts of [Host setup](host-setup.md) first. Build a separate
CAN firmware file. Follow these steps on the printer host, one at a time.

**1. Open the Klipper source folder.**

```bash
cd ~/klipper
```

**2. Start a clean build.**

```bash
make clean
```

```bash
rm -rf .config
```

**3. Configure the firmware.**

Run `make menuconfig`:

```bash
make menuconfig
```

In the menu, select every entry below. Arrow keys move, Enter opens an entry,
and Space toggles a checkbox. Press `Q`, then `Y`, to save and exit.

| Menu entry | Select |
|---|---|
| **Enable extra low-level configuration options** | enable |
| **Micro-controller Architecture** | **Raspberry Pi RP2040/RP235x** |
| **Processor model** | **rp2040** |
| **Bootloader offset** | **16KiB bootloader** |
| **Communication interface** | **CAN bus** |
| **CAN RX gpio number** | **1** (default is 4) |
| **CAN TX gpio number** | **0** (default is 5) |
| **CAN bus speed** | **1000000** |
| **Optimize stepper code for 'step on both edges'** | enable |
| **GPIO pins to set at micro-controller startup** | leave empty (**Not set**) |

**4. Build the firmware.**

```bash
make -j4
```

```bash
cp ~/klipper/out/klipper.bin ~/tool-lite-can.bin
```

The `cp` command gives the build the short name used below.

**5. Stop Klipper.**

```bash
sudo systemctl stop klipper
```

**6. Find the Tool-Lite's UUID.**

Put the Tool-Lite on `can0`, then run Klipper's Python script:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

It should print one line with a 12-character UUID and
`Application: CanBoot`. Copy that UUID.

**7. Flash the firmware over CAN.**

Replace `<tool-lite-uuid>` with the UUID you just read, without the `< >`:

```bash
~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
  -i can0 -u <tool-lite-uuid> -f ~/tool-lite-can.bin
```

This is **one Python command** split over two lines; copy both lines together.
Wait for it to finish.

**8. Confirm Klipper is running on the Tool-Lite.**

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

The same UUID should now say `Application: Klipper`. The UUID does not change
when Klipper replaces Katapult.

**9. Restart Klipper.**

```bash
sudo systemctl start klipper
```

See [the Tool-Lite section](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite).
Mellow's [Tool-Lite CAN docs](https://mellow.klipper.cn/en/docs/category/tool-lite-can)
and [bootloader recovery
page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
have the vendor files and recovery steps.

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

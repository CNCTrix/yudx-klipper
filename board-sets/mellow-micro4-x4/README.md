# 4 × Mellow Fly Micro 4 — alternative rear board set

This folder is one of the **three ways** to heat the eight hotends; the others
are your own heater outputs and one Pulsar3D Hydra. This set replaces the Hydra
with four Mellow Fly Micro 4 V1.0 boards at the rear of the frame, two hotends
each. The wiring is the same either way: each hotend has one heater, one
thermistor and one dock fan, and the eight connections go to the board pins.

Why choose it: two boards (four heaters) heat together, then the next two until
all are running (one 7.5 A or 10 A heater fuse per board, about 96 W per pair),
a failed board costs only one pair, and four small boards may fit your frame
better. Each board needs its own USB path
through one USB 2.0 hub, uses 24 V dock fans, has two chained dock LEDs and
needs a small bracket.

Each Micro 4 is a **USB board**. It talks to the host through its own
`/dev/serial/by-id/` path, so four boards need one USB 2.0 hub and nothing else.
No board in this set is a CAN node, and no CAN adapter, chain, bitrate or
terminator belongs to the heater boards.

Nothing else changes: the same `toolchanger/` files, macros, dock rows and offsets
apply, and every section the macros look for (`[extruder]` … `[extruder7]`,
`[heater_fan dock_fan_t0]` … `[dock_fan_t7]`, `[fan_generic hotend_fan]`) stays.
Two `.example` files hold the parts to replace, and a table below lists the 24
edits in `tool_0.cfg` … `tool_7.cfg`.

**Status: the config loads in the virtual harness (CI builds the Micro 4 test),
and it has not run on hardware.** Treat it as a wiring plan until a real machine
confirms it, and check every pin here against your board's silkscreen.

Sources: Mellow's [FLY-Micro4 docs](https://mellow.klipper.cn/en/docs/category/fly-micro4),
[Tool-Lite CAN docs](https://mellow.klipper.cn/en/docs/category/tool-lite-can), and
[Klipper's CANBUS page](https://www.klipper3d.org/CANBUS.html).

## What changes

| Item | Shipped build (Hydra) | This board set |
|---|---|---|
| Rear board | 1 × Pulsar3D Hydra, STM32F446 | 4 × Mellow Fly Micro 4 V1.0, RP2040 |
| Heater, thermistor, dock fan wiring | the same eight connections | the same eight connections, 2 per board |
| Heaters | 8 outputs on one board | 2 per board (`HE0` = `GPIO20`, `BED_HE` = `GPIO21`) |
| Heater fuse | one 5 A fuse for all eight (~120 W) | one 7.5 A or 10 A fuse per board (~96 W) |
| Concurrent heating | at most 2 heaters at once | two boards (four heaters) at a time |
| Thermistors | 8 on the Hydra | 2 per board (`TH0` = `GPIO28`, `TH1` = `GPIO29`) |
| Dock fans | Hydra 5 V outputs | Micro 4 `FAN0`/`FAN1`, **24 V** fans |
| Firmware | one Hydra image | one USB image for all four boards |
| Dock LEDs | 8 outputs, one LED each | 4 outputs, 2 LEDs chained on each |
| Board cooling | `[controller_fan hydra_fan]` on `Hydra:PB10` | none; Micro 4 has an always-on fan header |
| Connection to the host | one USB path | four USB paths, through one USB 2.0 hub |
| Toolhead, part and hotend fan, probe, stepper, TMC | as shipped | unchanged |

## Power budget at 24 V (add-on hardware)

| Load | Power | Current |
|---|---|---|
| 8 hotend heaters, 48 W each | 384.0 W | 16.00 A |
| 8 dock axial fans, ~0.08 A each | 15.4 W | 0.64 A |
| 2–8 SK6812 RGBW LEDs (from board 5 V ports) | 0.8–3.2 W | 0.03–0.13 A |
| 4 Micro 4 boards, ~1.5 W each | 6.0 W | 0.25 A |
| Tool-Lite CAN, 19.2–36 W | 19.2–36.0 W | 0.80–1.50 A |
| **Per Micro 4 board, both heaters on** | **~96–100 W** | **~4.0–4.2 A** |
| **Per Micro 4 board, with fans and LEDs** | **~110–120 W** | **~4.6–5.0 A** |
| **Nameplate, all eight heaters at once (reference only)** | **427.8–444.6 W** | **17.8–18.5 A** |
| **Bounded concurrent, two boards (four heaters) ramping** | **~192 W heaters; ~244 W with fans and logic; ~280 W with Tool-Lite** | **~8 A heaters; ~10.2–11.7 A total** |

A 5 A fuse would be too close to the 4.0 A that two 48 W heaters draw once fans
and LEDs are added. Size each board's branch fuse at **7.5 A or 10 A**. Mellow
rates each heater output at 10 A at 24 V and each fan output at 1 A at 24 V, so a
10 A fuse is the top of the board's own heater rating. The
generated Micro 4 copy sets `_TCH_HEAT_STATE` to `max_ramping: 4`,
`max_watts: 200` and `hard_watts: 220`, so two boards (four heaters, 192 W) ramp
together within the 200 W heater budget until all are running; the next boards
wait their turn.

For choosing a PSU — whether adding YUDX to an existing printer or sizing a new
build — see [PSU sizing: retrofit vs new build](../../wiring/README.md#psu-sizing-retrofit-vs-new-build).
It covers the fuse- and scheduler-bounded draw, retrofit spare-capacity checks,
and the added PSU for new builds.

Size the added 24 V PSU from the fuse and scheduler ceiling, not the 445 W
nameplate: **360 W / 15 A** for these four boards (two boards at a time). One
shared 24 V PSU that also feeds motors and electronics needs about **400–480 W**
with an AC bed; add 200–300 W for a DC bed.

### Why four boards matter for tool changes

With one Hydra, the shared 5 A fuse means the heater scheduler runs at most two
heaters at a time. If you change tools faster than two hotends can heat in
succession, later swaps wait for an earlier heater to drop back to idle before
ramping to print temperature — you'll see brief pauses between tool changes.

With four Micro 4 boards, every pair has its own fuse, and the generated copy
ramps two boards (four heaters) at a time until all eight are running. Tools
heat twice as fast as the Hydra's two-heater limit, and a failed board costs only
one pair. If more than two boards need heat at once, the scheduler queues them
until a heater finishes, then releases the next.

With your own outputs, this is your responsibility: size the supply and fuses so
all eight heaters plus the shared extruder can run together, or you will see the
same Hydra-style scheduling delays.

## Fusing and wiring — see wiring/README.md

All fuse, bus bar, wire gauge, grounding, and USB hub details for the four
Micro 4 boards live in
[wiring/README.md](../../wiring/README.md#power-distribution-bus-bars-fusing-and-wiring-sizing).
That page covers:

- **+24 V / −24 V bus bars:** sizing, slots, feed wire gauge (12–10 AWG)
- **Per-board fuses:** 7.5 A or 10 A per Micro 4 branch (16 AWG)
- **Main PSU fuse:** 15 A before the bus bar (14 AWG); 10 A for a Hydra
- **Fly Tool-Lite CAN branch:** 3 A fuse (18–20 AWG)
- **USB-to-CAN adapter branch:** 1 A fuse (22 AWG)
- **USB hub branch:** 5 A fuse (18 AWG)
- **Ground jumper for retrofits:** original PSU −24 V to new PSU −24 V bus bar
- **USB hub for four boards:** powered hub, one port per board, no splitters

Per-board fuse draw: each Micro 4 with both heaters on draws ~4.0–4.2 A at the
heater level; with fans and LEDs ~4.6–5.0 A. Size each board's branch fuse at
**7.5 A or 10 A**.

## USB-only flashing guide for the Micro 4 boards

Every Micro 4 flashes over **USB** — never CAN. This board set has no CAN nodes,
no CAN adapter, no bitrate and no terminator for the heater boards. CAN exists in
this package only for the Fly Tool-Lite CAN on the carriage.

### Firmware build

Build one USB firmware file that serves all four boards:

```bash
cd ~/klipper
make clean && rm -rf .config && make menuconfig
```

Select in menuconfig:
- **Enable extra low-level configuration options** → enable (Space)
- **Micro-controller Architecture** → Raspberry Pi RP2040/RP235x
- **Processor model** → rp2040
- **Bootloader offset** → 16 KiB bootloader
- **Communication interface** → USB (serial)
- **Optimize stepper code for step on both edges** → enable
- **GPIO pins to set at micro-controller startup** → Not set (plain Klipper)
- Save and exit: `Q`, then `Y`

```bash
make -j4
```

The build ends with `Creating bin file out/klipper.bin`. One file runs on all
four boards; only the serial path differs.

### Flash each board, one at a time

Mellow's only Katapult file for the Micro 4 is the USB one
(`Mico_Katapult_USB.uf2`). A Micro 4 never answers as Katapult on a CAN bus.

The board ships with Katapult pre-flashed from the factory, over USB. To check
that Katapult is still active, press the reset button twice and look for a
blinking LED on the board. Flash Katapult again only to recover a board that
lost it.

```bash
sudo systemctl stop klipper
```

For each board:

1. Plug the Type-C data cable into the board, then into the host (or hub).
2. Run `ls /dev/serial/by-id/` and write down the `usb-katapult_rp2040_...` name.
3. Flash:
   ```bash
   ~/klippy-env/bin/python ~/katapult/scripts/flashtool.py \
     -f ~/micro4-usb.bin \
     -d /dev/serial/by-id/usb-katapult_rp2040_<serial>
   ```
4. Unplug the cable, plug it back in. The path is now
   `usb-Klipper_rp2040_...-if00`.

**Plug in one board at a time** — four boards look identical, so read each path
individually and write it next to the board name:
`HOTEND_1_2`, `HOTEND_3_4`, `HOTEND_5_6`, `HOTEND_7_8`.

After all four are flashed, plug them all into the hub and run
`ls /dev/serial/by-id/` again. You should see four lines. Unplug one board and
check that exactly one line goes away — that confirms no path was written twice.

If a board already runs Klipper, stop Klipper first (or restart the board into
Katapult with `flashtool.py -f ~/katapult/out/katapult.uf2 -d <its path>`) before
flashing.

### No Katapult on the board

The 16 KiB build makes `out/klipper.bin`, which needs Katapult. With no Katapult,
build again with **No bootloader** (offset `0`); that build makes
`out/klipper.uf2`:

1. Hold the board's `BOOT` button down.
2. Plug the Type-C data cable in.
3. Let go of `BOOT` when `RPI-RP2` appears on the host.
4. Copy `out/klipper.uf2` onto that drive.
5. The board restarts and the drive goes away.

Three things go wrong in practice: a charge-only Type-C cable gives no serial
line, Klipper on the host holds the port (stop it first), and a build with the
**CAN bus** interface flashes fine but then cannot connect. Use USB only for
these boards.

Stop Klipper before reading paths, because it holds the port of a board it
already knows.

## USB: one hub, four paths

Every Micro 4 in this set is a USB device, and that is the only bus it uses. Mellow
ships the USB firmware for this board, so it is the normal choice here: no CAN
adapter, no chain, no bitrate and no terminator. CAN remains in this package for
one thing only, the Fly Tool-Lite CAN on the carriage.

You still need 12-24 V on every board: that input runs the board, its four drivers
and its heaters. Onboard 5 V and 3.3 V regulators make the supply for the MCU and
its USB transceiver from the same 24 V, so the port is the data link only and no
board draws hub power.

- **Any USB 2.0 hub will do.** Four ports is enough, and it needs no 5 V supply
  of its own: a bus-powered hub carries almost no load, because each board runs
  from 24 V. A powered hub such as the BTT K-Hub V1.0 works the same way and adds
  headroom for a fifth device. Keep its supply on the same 24 V branch when it has
  one, so a single switch stops everything.
- **A normal USB data cable, not a charge-only one.** USB-A to USB-C, 0.5-1.5 m;
  a charge-only cable has no data pairs. Power off before you plug a board in:
  Mellow's own rules ask for it, and a board that is mid-flash is the one time a
  hot plug can cost the firmware.
- **One path per board**, from `ls /dev/serial/by-id/`:
  `/dev/serial/by-id/usb-Klipper_rp2040_<serial>-if00`. Write the whole path, never
  `/dev/ttyACM0`: that number changes when a board is plugged in, removed or
  reflashed.
- **One firmware file for all four:** build it with the USB interface
  (`micro4-usb.bin`) and flash each board as [Flashing a Micro
  4](#flashing-a-micro-4) says; only the path in the copy differs.
- **The copy:** four blocks, each naming its own path:

  ```ini
  [mcu HOTEND_1_2]
  serial: /dev/serial/by-id/usb-Klipper_rp2040_<serial>-if00
  ```

  `configure.py --heater-board micro4` writes them, and each one keeps its own
  blank (`__HOTEND_1_2_USB_ID__` …) until you fill it.
- **No terminator jumpers, no adapter, no bitrate, no bridge firmware** on this
  build. A USB-to-CAN adapter is only ever there for a Tool-Lite on the carriage.
- **Cable length: one metre is plenty.** USB 2.0 sets 5 m as the limit for one
  cable, and four 1 m cables plus one short cable to the host stay far inside it.
  Klipper talks to all four at once, and their traffic (two heaters, two
  thermistors, one fan and one dock LED each) is small.

## Pin map, per Micro 4 board

Each board runs two hotend positions: position 1 is the lower hotend number.

| Function | Position 1 | Position 2 |
|---|---|---|
| Hotend heater | `HE0` — `gpio20` | `BED_HE` — `gpio21` |
| Hotend thermistor | `TH0` — `gpio28` | `TH1` — `gpio29` |
| Dock axial fan (24 V) | `FAN0` — `gpio16` | `FAN1` — `gpio17` |
| Dock LED, chained | `RGB` — `gpio11`, first pixel | second pixel on the same output |
| Dock switch (optional) | `IO3` — `gpio12` + GND | `IO2` — `gpio13` + GND |

`configure.py` sets `_TOOLHEAD_CFG.led_layout` to `two_in_series`, so
`SET_TOOL_LED` picks the section (`dock_led_1_2` …) and the pixel; by hand it is
`SET_LED LED=dock_led_1_2 INDEX=1 RED=0.2 GREEN=0.8 BLUE=0.2`. One LED per dock
means one `[neopixel dock_led_tN]` each and `led_layout: per_dock`. Two SK6812 at
full white draw about 160 mA from the board's 5 V, so keep them dim (the shipped
files start them at 0).

Mellow prints these as `GPIO20`; Klipper wants lower case on this chip. The name
is case sensitive, and the upper-case form stops with `Unable to find pin name`.

The two dock-switch pins are also the `DIAG` pins of drivers 3 and 0. Leave the
`DIAG` jumpers **off** on every Micro 4, or the switch input is held by the
driver.

`FAN2` has no control pin. It is always on while the board has 24 V, so keep a
board-cooling fan on it.

Unused on each Micro 4: the four TMC2209 drivers and their motors, `LASER`
(`gpio10`), the `PROBE` and `SERVO` pins (`gpio18`, `gpio19`) and `BOOT`. The probe
and servo belong to the Tool-Lite, so do not configure them twice.

Board order in the copy, and the hotends each one owns:

| Board | Hotends | Tools |
|---|---|---|
| `HOTEND_1_2` | 1 and 2 | T0, T1 |
| `HOTEND_3_4` | 3 and 4 | T2, T3 |
| `HOTEND_5_6` | 5 and 6 | T4, T5 |
| `HOTEND_7_8` | 7 and 8 | T6, T7 |

### Firmware build for the Micro 4

Mellow's settings for the rear boards, in `make menuconfig`:

- **Enable extra low-level configuration options** → enable first
- **Micro-controller Architecture** → Raspberry Pi RP2040/RP235x
- **Processor model** → `rp2040`
- **Bootloader offset** → **16KiB bootloader**
- **Communication interface** → **USB (serial)**
- **Optimize stepper code for 'step on both edges'** → enable
- **USB ids**: leave the default; **GPIO pins to set at micro-controller
  startup** → leave empty (**Not set**) on plain Klipper. Mellow's `!gpio18`
  startup value is a FlyOS extension.

So this set needs **two files**: one USB file for the four Micro 4 boards and one
CAN file for the Tool-Lite (RX 1 / TX 0). All four Micro 4 boards take the same
USB file; only the path differs. Press `Q`, then `Y`, then `make -j4`; the build
ends with `out/klipper.bin`.

### Flashing a Micro 4

One file serves all four boards: `micro4-usb.bin`, built as above.

This board flashes over **USB**, first time and updates alike: Mellow's only
Katapult file for it is the USB one (`Mico_Katapult_USB.uf2`), so a Micro 4 never
answers as Katapult on a CAN bus. A board with no Klipper starts Katapult when you
plug the cable in, and its one button is `BOOT`. Do this for each board, one at a
time:

1. Stop Klipper on the host: `sudo systemctl stop klipper`.
2. Plug the Type-C data cable into the board, then into the host.
3. Run `ls /dev/serial/by-id/` and write down the `usb-katapult_rp2040_...` name.
4. Flash the file:
   `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -f ~/micro4-usb.bin -d /dev/serial/by-id/<the name from step 3>`
5. Unplug the cable, plug it back in, and let Klipper start. The path is now
   `usb-Klipper_rp2040_...-if00`.

That path is the first sign the flash worked, and it is the path the copy needs.
Mellow's page runs `~/klipper/lib/canboot/flash_can.py` instead, which is in
Mellow's Klipper, not mainline.

For a board that already runs Klipper, Klipper holds the port and the board shows
no serial line until it reboots into Katapult. Stop Klipper, or restart the board
into Katapult with `flashtool.py -f ~/katapult/out/katapult.uf2 -d <its path>`,
before step 2.

Three things go wrong in practice: a charge-only Type-C cable gives no serial
line, Klipper on the host holds the port (stop it first), and a build with the
**CAN bus** interface flashes fine and then cannot connect.

### No Katapult on the board

The **16 KiB** build makes `out/klipper.bin`, and that file needs Katapult. With no
Katapult, build again with the USB interface and **No bootloader** (offset `0`);
that build makes `out/klipper.uf2`.

1. Hold the board's `BOOT` button down.
2. Plug the Type-C data cable in.
3. Let go of `BOOT` when a drive named `RPI-RP2` appears on the host.
4. Copy `out/klipper.uf2` onto that drive.
5. Wait. The board restarts by itself and the drive goes away.

`BOOT` is the RP2040's own USB boot mode, not Katapult, so this writes the flash
directly and erases Katapult. If a board stays on `RPI-RP2`, let go of `BOOT` and
power-cycle it. Mellow's [recovery
page](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl)
has the files.

### Path order: four boards, one hub

Four boards look the same, so do not plug all four in and guess. Plug in one board
at a time, read its path, and write it next to the board's name.

1. Build **one** USB file (16 KiB, communication USB).
2. Flash it to each board with the list above, one board at a time. 24 V is not
   needed for this step.
3. Plug board 1 into the host, run `ls /dev/serial/by-id/`, and write the
   `usb-Klipper_rp2040_...-if00` path next to `HOTEND_1_2`. Unplug it.
4. Do the same for boards 2, 3 and 4, and write their paths next to
   `HOTEND_3_4`, `HOTEND_5_6` and `HOTEND_7_8`.
5. Now plug all four into the hub and run `ls /dev/serial/by-id/` again: four
   lines, the four you wrote down. Unplug one board and check that exactly one
   line goes away. That is the check that no path was written twice.
6. A Tool-Lite on the carriage is separate: it answers `canbus_query.py can0`
   with one UUID, and you flash it over that CAN link.

Stop Klipper before you read the paths, because it holds the port of a board it
already knows. Keep the list on paper, and add the four blocks to `printer.cfg`
after the last check.

## Toolhead: Fly Tool-Lite CAN

These are the vendor pins; `wiring/README.md` documents the same board.

| Function | Pin | Section |
|---|---|---|
| E-MOT `STEP` | `gpio24` | `step_pin` in `[extruder]` |
| E-MOT `DIR` | `gpio23` | `dir_pin` |
| E-MOT `EN` | `gpio29` | `enable_pin` |
| E-MOT `UART` | `gpio25` | `uart_pin` in `[tmc2209 extruder]` |
| `FAN0`, part cooling | `gpio13` | `[fan]` |
| `FAN1`, heat break | `gpio14` | `[fan_generic hotend_fan]` |
| Probe input, BLTouch header | `gpio22` | `[probe]`, NC switch, `^`, no `!` |

Two probe headers, and which one you use matters: **`Probe/servo/BLTOUCH`**
(`GND`, `5 V`, `io7` servo, `GND`, `io22` signal), the ordinary 3.3 V input a
BLTouch uses, and **`Probe`** (`24 V`, `io19`, `GND`) for a powered sensor such as
a PL08N. So `io22` is the right pin. Wire the Omron D2F-01 C + NC to `io22` and
`GND`, and set:

```ini
[probe]
pin: ^toolhead:gpio22
```

Keep the NC contact: the pin is low at rest, so the probe reads triggered only
when the nozzle touches the bed, and an open wire reads triggered too, which stops
the machine instead of driving the nozzle down. Press the switch by hand after the
first start and confirm with `QUERY_PROBE` before the first `G28`. The Tool-Lite's
own heater (`gpio6`) and thermistor (`gpio28`) stay unused.

### Firmware build for this board

Mellow's build settings, in `make menuconfig`:

- **Enable extra low-level configuration options** → enable first
- **Micro-controller Architecture** → Raspberry Pi RP2040/RP235x
- **Processor model** → `rp2040`
- **Bootloader offset** → **16KiB bootloader**
- **Communication interface** → **CAN bus**
- **CAN RX gpio number** → **1**, **CAN TX gpio number** → **0**
- **CAN bus speed** → **1000000**
- **Optimize stepper code for 'step on both edges'** → enable
- **GPIO pins to set at micro-controller startup** → leave empty (**Not set**)
  on plain Klipper, because Mellow's `!gpio18` is a FlyOS extension.

### Flashing a Tool-Lite

One file serves the carriage board: `tool-lite-can.bin`, built as above. Mellow
flashes this board over its XT30 **CAN** cable, with the board on the bus, so no
USB cable is needed at the carriage.

1. Stop Klipper on the host: `sudo systemctl stop klipper`.
2. Connect the board's XT30 cable to the adapter, and give the board its 24 V.
3. Run `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` and
   write down the UUID. The line says `Application: CanBoot`.
4. Flash the file:
   `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -i can0 -u <the UUID from step 3> -f ~/tool-lite-can.bin`
5. Scan again. The same UUID now says `Application: Klipper`, and the board LED
   lights.

The UUID does not change when Klipper replaces Katapult. If the board never
answers on the bus, it has no working Katapult: hold `BOOT`, plug in a Type-C
data cable and copy a `uf2` build onto the `RPI-RP2` drive. Mellow's [bootloader
recovery page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
has the files.

### Optional: input shaping

The board has an onboard LIS2DW. Nothing ships it set up; add this after the machine
moves:

```ini
[lis2dw]
cs_pin: toolhead:gpio9
spi_software_sclk_pin: toolhead:gpio10
spi_software_mosi_pin: toolhead:gpio11
spi_software_miso_pin: toolhead:gpio8

[resonance_tester]
accel_chip: lis2dw
probe_points: 100, 100, 20
```

## Install

1. Build one **USB** file for the four boards. Build a **CAN** file (RX `1` /
   TX `0`, 1,000,000 baud) only if you also fit the Tool-Lite.
2. Flash them with the lists above, then record the four paths, and the
   Tool-Lite's UUID if you have one.
3. Write the copy with the flag for this set: four `[mcu]` blocks with a path
   each, no `[controller_fan hydra_fan]`, four `[neopixel]` sections (two LEDs in
   series each), and every tool's heater, thermistor and dock fan moved:

   ```bash
   python configure.py --out ~/yudx-install --heater-board micro4 \
       --toolhead-board tool-lite --toolhead <the Tool-Lite UUID>
   ```

   Build B fills the Tool-Lite pins automatically. With nothing on the carriage,
   pass `--toolhead-board none` instead and leave `--toolhead` out; add
   `--mainboard <your board>` (for example `btt_octopus` or `spider_v2_2`) to
   fill the seven mainboard pins from the table.

   The two `.example` files here are what that copy contains; the table below has
   the per-tool pins for a hand edit.
4. In `tool_0.cfg`, uncomment `[tmc2209 extruder]` and set `uart_pin` to
   `toolhead:gpio25` with a Tool-Lite (`gpio25` bare on direct wiring), and set
   `run_current`. Then `FIRMWARE_RESTART` and fix every
   `Toolchanger: Error:` line until the check is `[OK]`. Continue at
   `docs/first-change.md`.

## The 24 edits in `tool_0.cfg` … `tool_7.cfg`

The heater, the thermistor and the dock fan move to the rear board; nothing else
changes. Line 1 of each file names the old Hydra pins in a comment; update it.

| File | `heater_pin` | `sensor_pin` | dock `pin:` |
|---|---|---|---|
| `tool_0.cfg` (`[extruder]`) | `HOTEND_1_2:gpio20` | `HOTEND_1_2:gpio28` | `HOTEND_1_2:gpio16` |
| `tool_1.cfg` (`[extruder1]`) | `HOTEND_1_2:gpio21` | `HOTEND_1_2:gpio29` | `HOTEND_1_2:gpio17` |
| `tool_2.cfg` (`[extruder2]`) | `HOTEND_3_4:gpio20` | `HOTEND_3_4:gpio28` | `HOTEND_3_4:gpio16` |
| `tool_3.cfg` (`[extruder3]`) | `HOTEND_3_4:gpio21` | `HOTEND_3_4:gpio29` | `HOTEND_3_4:gpio17` |
| `tool_4.cfg` (`[extruder4]`) | `HOTEND_5_6:gpio20` | `HOTEND_5_6:gpio28` | `HOTEND_5_6:gpio16` |
| `tool_5.cfg` (`[extruder5]`) | `HOTEND_5_6:gpio21` | `HOTEND_5_6:gpio29` | `HOTEND_5_6:gpio17` |
| `tool_6.cfg` (`[extruder6]`) | `HOTEND_7_8:gpio20` | `HOTEND_7_8:gpio28` | `HOTEND_7_8:gpio16` |
| `tool_7.cfg` (`[extruder7]`) | `HOTEND_7_8:gpio21` | `HOTEND_7_8:gpio29` | `HOTEND_7_8:gpio17` |

**Use 24 V dock fans.** The shipped tool files say "5 V fan, set the Hydra fan
selector to 5 V". That note does not apply here: the Micro 4 fan outputs switch
the 24 V rail.

## Virtual check, before any hardware

This layout loads in Klipper on a computer. That heats and moves nothing, but it
proves the pins exist, the sections are valid and the macros load with four rear
boards instead of one. Set up Klipper once as [Virtual Testing](../../Virtual%20Testing/README.md).

```bash
cd ~/yudx-klipper
python "board-sets/mellow-micro4-x4/prepare_virtual.py"
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d "$HOME/yudx-klipper/Virtual Testing/dict" \
    "$HOME/yudx-klipper/board-sets/mellow-micro4-x4/micro4.test" -v
```

`prepare_virtual.py` writes test copies into this folder's `generated/` and uses
both `.example` files as they stand, so a bad pin or option fails the check.
Success is the last line reading `All 1 test cases passed`.

It loads the mainboard and the boards: four USB rear boards, and the Tool-Lite
when one is in the copy. Each rear board opens `serial: /dev/null`, as the
harness does for every USB board.

What it does **not** prove: heating, PID, the per-board fuse, the USB hub or
the Tool-Lite's CAN link, dock alignment or the latch. Those need the machine.

**The same check inside a real prebuilt config.** This loads the set into a stock
prebuilt config from `Virtual Testing/examples/`, with the Micro 4 boards in place
of the Hydra.

```bash
python "board-sets/mellow-micro4-x4/prepare_virtual.py"
python "board-sets/mellow-micro4-x4/prebuilt_check.py"
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d "$HOME/yudx-klipper/Virtual Testing/dict" \
    "$HOME/yudx-klipper/board-sets/mellow-micro4-x4/generated/prebuilt/prebuilt_micro4.test" -v
```

It passes, and the copy is in `generated/prebuilt/`. The bundled file does not load
on mainline Klipper as it stands, and the script says what it changed: four
sections belong to that vendor's fork (`cycle_time: 5`, `max_accel_to_decel`, the
plugin `[z_offset_calibration]`, `[include get_ip.cfg]`). The stock `extra_mcu` is
removed too; the machine keeps its motion, bed and leveling.

## Mounting and the harness

Two mechanical things are yours, and neither is in the box:

- **The bracket.** The upstream YUDX STLs are drawn for the stock electronics, so
  a plate that holds a Micro 4 and keeps its always-on fan clear of the gantry is
  yours to design or print, with the USB socket and heater terminals reachable.
- **The harness.** Each board needs a fused 24 V pair, a USB data cable to the
  hub, and the heater, thermistor and dock fan leads for its hotends. Gauge, fuse
  and current are in
[Fusing and wiring](../../wiring/README.md#power-distribution-bus-bars-fusing-and-wiring-sizing).

Four boards look the same in a dark frame, and a swapped pair heats the wrong
hotend. Label both ends of every lead with the board name (`HOTEND_1_2` …), write
each USB path on the board as you read it — [What
arrives](../../docs/parts.md#write-it-down-once) has the table — and check before
power: right polarity at each board, one cable in each socket, and no shared USB
path in the copy.

## Before you power it on

1. Power off. No 120 Ω jumper is moved on a Micro 4 in this build: they are not
   CAN nodes. With a Tool-Lite fitted, its jumper and the adapter's are the two on
   that one link, and the meter reads about 60 Ω across its CAN H and CAN L.
2. One ground between the two supplies, if you run two. Every fuse on the +24 V
   side, 7.5 A or 10 A per Micro 4. Every dock fan is a 24 V fan. One USB cable per board,
   and the hub on the same 24 V branch when it has its own supply.
3. Nothing is wired to the Micro 4 `DIAG` jumpers.
4. `QUERY_PROBE` reads `open` with the nozzle in the air.
6. Config check `[OK]`, then `docs/first-change.md`, cold, one dock at a time.

# 4 × Mellow Fly Micro 4 — alternative rear board set

This folder is one of the **three ways** to heat the eight hotends; the others
are your own heater outputs and one Pulsar3D Hydra. This set replaces the Hydra
with four Mellow Fly Micro 4 V1.0 boards at the rear of the frame, two hotends
each.

Why choose it: one 5 A heater fuse per board, about 100 W per pair, so a pair can
heat together. Why not: four boards to build, flash and record an ID for, and 24 V
dock fans.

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
| Heaters | 8 outputs on one board | 2 per board (`HE0` = `GPIO20`, `BED_HE` = `GPIO21`) |
| Heater fuse | one 5 A fuse for all eight (~120 W) | one 5 A fuse per board (~100 W) |
| Thermistors | 8 on the Hydra | 2 per board (`TH0` = `GPIO28`, `TH1` = `GPIO29`) |
| Dock fans | Hydra 5 V outputs | Micro 4 `FAN0`/`FAN1`, **24 V** fans |
| Dock LEDs | 8 outputs, one LED each | 4 outputs, 2 LEDs chained on each |
| Board cooling | `[controller_fan hydra_fan]` on `Hydra:PB10` | none; Micro 4 has an always-on fan header |
| Toolhead, part and hotend fan, probe, stepper, TMC | as shipped | unchanged |

## Power budget at 24 V (add-on hardware)

| Load | Power | Current |
|---|---|---|
| 8 hotend heaters, 48 W each | 384.0 W | 16.00 A |
| 8 dock axial fans, ~0.08 A each | 15.4 W | 0.64 A |
| 8 SK6812 RGBW LEDs (from the boards' 5 V) | 3.2 W | 0.13 A |
| 4 Micro 4 boards, ~1.5 W each | 6.0 W | 0.25 A |
| Tool-Lite CAN, 19.2–36 W | 19.2–36.0 W | 0.80–1.50 A |
| **Peak, all eight heaters at once** | **427.8–444.6 W** | **17.8–18.5 A** |

`_TCH_POWER_STATUS` words the budget per board: one 5 A fuse holds two hotends.
`_TCH_HEAT_TICK` ramps at most two heaters at once (about 96 W), so the peak never
happens in normal use. All eight at once would be 16 A: a settings change in
`_TCH_HEAT_STATE` (`max_watts`, `hard_watts`, `max_ramping`) for its own revision.
A 500 W PSU is comfortable, but 445 W is 89 % of it: use **600 W (25 A)**.

## Fusing and cable

Put every fuse on the **+24 V** side, near the busbar, and fuse where the wire
gets thinner:

- **Before the busbar:** one 25 A fuse or breaker between the PSU and the +24 V
  busbar; it protects the 14–16 AWG feed and the busbar.
- **After the busbar:** one fuse per branch, close to the busbar; it protects the
  18 AWG branch and its board.

Do not rely on the main fuse for a branch fault: 25 A will not open for a 5 A
branch short, and 18 AWG melts first. With room for one layer, keep the branch
fuses; the exception is a supply with no protection of its own. Use a DC-rated
fuse and holder for at least 32 V: a glass fuse sold for AC only can arc at 24 V.

| Load | Cable | Fuse |
|---|---|---|
| Each Micro 4 pair board (2 heaters, 2 fans, logic, ≈4.3 A) | 18 AWG | 5 A |
| Tool-Lite CAN (≈1.5 A) | 18–20 AWG high-flex | 3 A |
| UTOC-1 or U2C adapter, if used (< 0.2 A) | 22 AWG | 1 A |
| PSU to the +24 V / −24 V busbars (18.5 A) | 14–16 AWG | one 25 A breaker or fuse |

Two supplies on a retrofit: tie the **−24 V** rails with one reference wire so
every CAN node shares a ground, and never tie the **+24 V** rails.

## CAN bus

Six nodes: the CAN source (the mainboard's own CAN port, or **one** USB-to-CAN
adapter: a BTT U2C or a Mellow FLY-UTOC-1), the four heater boards and the Tool-Lite.

- Bitrate: **1000000**. Every board, the adapter and the host must use it. On the
  host, in `/etc/network/interfaces.d/can0`:

  ```
  allow-hotplug can0
  iface can0 can static
      bitrate 1000000
      up ip link set $IFACE txqueuelen 128
  ```

- **One adapter**, U2C or UTOC-1: USB in, one CAN bus out. A U2C needs its 120 Ω
  jumper **on**, and its candleLight firmware left alone if the host already shows
  `can0`; a UTOC-1 has its 120 Ω fixed on, and its USB-A sockets are for STM32 CAN
  boards, not a second bus. Neither has a UUID: every UUID belongs to a board. No
  board runs bridge firmware, so all four take the same plain `CAN bus` file.
- The USB-C port gives no UUID either: you need the adapter, 24 V on the board and
  `canbus_query.py` on the host. A USB plug into a PC shows the `RPI-RP2` drive or
  a `katapult` entry, both for flashing only.
- A UUID that is already in `printer.cfg` does not appear in a search: use one
  board at a time, or comment its line out, restart Klipper, power-cycle and scan
  again. Katapult and Klipper share the **same** CAN ID, so one scan is enough.
- The search reports the state: `Application: Klipper` means ready,
  `Application: CanBoot` (or Katapult) means the board waits for firmware and its
  LED blinks, and `Total 0 uuids found` means no board answered — check the rate,
  the wiring, and whether Klipper holds the ID. Power each board from the busbar
  before you search, and scan and flash while the printer is **not** printing.
- One line, not a star: chain the four rear boards in order, then the umbilical
  to the Tool-Lite. Rear links can be short (75–150 mm) with service slack;
  high-flex twisted pair on the 1–1.2 m moving umbilical. Run 24 V to each board
  as a star from the busbar, not through the CAN connectors.
- 120 Ω **on** at the two physical ends only. With an adapter as the source, its
  own resistor is the source end, so all four Micro 4 jumpers stay **off**,
  including the one next to the adapter. The Tool-Lite's is a 2-pin **jumper cap**
  next to its CAN terminal at the top left; the Micro 4's is the header marked
  `120Ω` next to `BOOT`. Power off before you move either.
- Power-off check across CAN H and CAN L with everything connected: about
  **60 Ω**. One 120 Ω reads 120 Ω; three or more read below 60 Ω.
- The Micro 4 breaks CAN out on a two-pin terminal marked `L` and `H` on the
  board edge. Land the incoming and outgoing pair there, or use a small 2-way
  splice next to the board. Do not put three wires in one clamp.

Tool-Lite CAN terminal labels: `OUT/H` = CAN H, `IN/L` = CAN L, `VIN-` = GND,
`VIN+` = +24 V.

## USB instead of CAN: one hub

Each Micro 4 is also a plain USB board, and Mellow makes the USB firmware the
normal choice when no CAN board hangs off the heaters. You still need 12-24 V on
every board: that input runs the board, its four drivers and its heaters. Onboard
5 V and 3.3 V regulators make the supply for the MCU and its USB transceiver from
the same 24 V, so the port is the data link only and no board draws hub power.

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
- **The copy:** `[mcu HOTEND_1_2]` with `serial: <path>` instead of
  `canbus_uuid:`. `configure.py --heater-board micro4 --heater-bus usb` writes it.
- **No terminator jumpers, no adapter, no bitrate, no bridge firmware** on this
  build. Keep the USB-to-CAN adapter only for a Tool-Lite on the carriage, and
  leave every board on the plain USB file.
- **Cable length: one metre is plenty.** USB 2.0 sets 5 m as the limit for one
  cable, and four 1 m cables plus one short cable to the host stay far inside it.
  Only a board several metres from the host makes CAN the better choice. Klipper
  talks to all four at once, and their traffic (two heaters, two thermistors, one
  fan and one dock LED each) is small.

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

Board order on the chain, and the hotends it owns:

| Board | Hotends | Tools |
|---|---|---|
| `HOTEND_1_2` | 1 and 2 | T0, T1 |
| `HOTEND_3_4` | 3 and 4 | T2, T3 |
| `HOTEND_5_6` | 5 and 6 | T4, T5 |
| `HOTEND_7_8` | 7 and 8 | T6, T7 |

### Firmware build for the Micro 4

Mellow's settings for the rear boards, in `make menuconfig`:

- Architecture Raspberry Pi RP2040/RP235x, processor model `rp2040`
- Bootloader offset **16 KiB**
- Communication interface **CAN bus**
- CAN RX gpio **4**, CAN TX gpio **5**
- CAN bus speed **1000000**
- `Optimize stepper code for step on both edges`
- `USB ids`: the default; GPIO at startup **Not set** on plain Klipper. Mellow's
  `!gpio18` there is a FlyOS extension.

So you need **two files**: one for the four Micro 4 boards (RX 4 / TX 5) and one
for the Tool-Lite (RX 1 / TX 0). All four Micro 4 boards take the same plain
`CAN bus` file, because the adapter is the CAN source. Press `Q`, then `Y`, then
`make -j4`; the build ends with `out/klipper.bin`.

### Flashing a Micro 4

One file serves all four boards: `micro4-can.bin`, built as above.

This board flashes over **USB**, first time and updates alike: Mellow's only
Katapult file for it is the USB one (`Mico_Katapult_USB.uf2`), so a Micro 4 never
answers as Katapult on the CAN bus. The Tool-Lite flashes over the bus.

A board with no Klipper starts Katapult when you plug the cable in, and its one
button is `BOOT`. Do this for each board, one at a time:

1. Stop Klipper on the host: `sudo systemctl stop klipper`.
2. Plug the Type-C data cable into the board, then into the host.
3. Run `ls /dev/serial/by-id/` and write down the `usb-katapult_rp2040_...` name.
4. Flash the file:
   `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -f ~/micro4-can.bin -d /dev/serial/by-id/<the name from step 3>`
5. Unplug the cable. The LED stops blinking and stays on when Klipper starts.

That LED is the first sign the flash worked. Mellow's page runs
`~/klipper/lib/canboot/flash_can.py` instead, which is in Mellow's Klipper, not
mainline.

For a board that already runs Klipper, run this before step 2, because Klipper
holds the port and the board shows no serial line until it reboots into Katapult:
`~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -i can0 -u <that board's UUID> -r`.

Three things go wrong in practice: a charge-only Type-C cable gives no serial
line, Klipper on the host holds the port (stop it first), and a build with the
`USB` interface flashes fine and then cannot connect.

### No Katapult on the board

The **16 KiB** build makes `out/klipper.bin`, and that file needs Katapult. With no
Katapult, build again with the same CAN pins and **No bootloader** (offset `0`);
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

### UUID order: four boards and the toolhead

Do not wire all six boards and scan once: you get six UUIDs and no way to tell
which is which. Build the chain up, one UUID per scan.

1. Build **one** plain `CAN bus` file (RX `gpio4`, TX `gpio5`, 16 KiB).
2. Flash it to each board with the list above, one board at a time. No CAN bus
   and no 24 V are needed for this step.
3. Connect the adapter and bring up `can0` at 1 Mbps, with its 120 Ω jumper
   **on**. A U2C that already shows `can0` needs **no** flash.
4. Connect board 1 to the adapter and give board 1 its 24 V. Board 1 is now the
   far end of a two-node bus, so its 120 Ω jumper is **on**. Scan and write the
   UUID next to `HOTEND_1_2`.
5. Add board 2 past board 1: 120 Ω **off** on board 1, **on** on board 2. Scan;
   the extra UUID is `HOTEND_3_4`. Repeat for boards 3 and 4 the same way.
6. Add the Tool-Lite at the far end with its 120 Ω **on**, give it 24 V and
   scan. It answers as `Application: CanBoot` with one UUID: write it next to
   `toolhead`, then flash it over the bus.

At the end the jumpers are on in two places only: the adapter and the Tool-Lite.
Stop Klipper before each scan, keep the list on paper, and add the lines to
`printer.cfg` after the last scan: a UUID already in the config stops that board
from answering.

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

- Architecture Raspberry Pi RP2040/RP235x, processor model `rp2040`
- Bootloader offset **16 KiB**
- Communication interface **CAN bus**
- CAN RX gpio **1**, CAN TX gpio **0**
- CAN bus speed **1000000**
- `Optimize stepper code for step on both edges`; GPIO-at-startup unset on plain
  Klipper, because Mellow's `!gpio18` is a FlyOS extension.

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

1. Build the two files at **1000000** bit/s (Micro 4: RX `4` / TX `5`; Tool-Lite:
   RX `1` / TX `0`). With no CAN port on the mainboard, add one USB-to-CAN adapter.
3. Flash them with the lists above, then record the IDs.
4. Write the copy with the flag for this set: four `[mcu]` blocks, no
   `[controller_fan hydra_fan]`, four `[neopixel]` sections (two LEDs in series
   each), and every tool's heater, thermistor and dock fan moved:

   ```bash
   python configure.py --out ~/yudx-install --heater-board micro4 \
       --interface can --mainboard <your board> \
       --hydra 0123456789ab --toolhead <the Tool-Lite UUID>
   ```

   The two `.example` files here are what that copy contains; the table below has
   the per-tool pins for a hand edit.
5. In `tool_0.cfg`, uncomment `[tmc2209 extruder]` and set `uart_pin:
   toolhead:gpio25` and `run_current`. Then `FIRMWARE_RESTART` and fix every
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

It loads six MCUs: the mainboard and the five boards. Each rear board reports
`CANBUS_FREQUENCY=1000000` and `RESERVE_PINS_CAN=gpio4,gpio5`, the build above.

What it does **not** prove: heating, PID, the 5 A fuse per board, the CAN chain,
dock alignment or the latch. Those need the machine.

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
  yours to design or print, with the CAN and heater terminals reachable.
- **The harness.** Each board needs a fused 24 V pair, a CAN pair to the `L`/`H`
  terminal, and the heater, thermistor and dock fan leads for its hotends. Gauge,
  fuse and current are in [Fusing and cable](#fusing-and-cable).

Four boards look the same in a dark frame, and a swapped pair heats the wrong
hotend. Label both ends of every lead with the board name (`HOTEND_1_2` …), write
the UUID on the board as you read it — [What
arrives](../../docs/parts.md#write-it-down-once) has the table — and meter before
power: about 60 Ω across CAN H and CAN L, right polarity at each board.

## Before you power it on

1. Power off. 120 Ω jumpers: on at the adapter and the Tool-Lite, off on all four
   Micro 4 boards. Meter across CAN H and CAN L: about 60 Ω.
2. One ground between the two supplies, if you run two. Every fuse on the +24 V
   side, 5 A per Micro 4. Every dock fan is a 24 V fan.
3. Nothing is wired to the Micro 4 `DIAG` jumpers.
4. `QUERY_PROBE` reads `open` with the nozzle in the air.
6. Config check `[OK]`, then `docs/first-change.md`, cold, one dock at a time.

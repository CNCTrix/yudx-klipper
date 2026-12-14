# 4 × Mellow Fly Micro 4 — alternative rear board set

This folder is one of the **three ways** to heat the eight hotends. The others
are your own heater outputs, and one Pulsar3D Hydra (all eight heaters on one
board, the easiest to flash). This set replaces the
one Hydra with four Mellow Fly Micro 4 V1.0 boards at the rear of the frame, two
hotends each.

Why choose it: each board has its own 5 A heater fuse, about 100 W per pair, so
a pair can heat together instead of all eight sharing one fuse. Why not: four
boards to build, flash and record an ID for, and 24 V dock fans.

Nothing else in the package changes. The same `toolchanger/` files, macros, dock
rows, offsets and docs are used. Only the rear board, its pins and its dock fans
differ. Two files here carry the parts that must be replaced, and a table below
lists the 24 single-line edits in `tool_0.cfg` … `tool_7.cfg`.

**Status: not loaded in Klipper and not tested on hardware.** The virtual
harness (`Virtual Testing/`) has no Micro 4 dictionary, so Test 1 cannot check
this layout. Treat it as a wiring plan until a real machine confirms it. Check
every pin in this page against your own board and its silkscreen.

Sources, all from Mellow:
[FLY-Micro4 docs](https://mellow.klipper.cn/en/docs/category/fly-micro4),
[pin distribution](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/pin),
[firmware flashing](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/),
[toolboard wiring and UUID search](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/toolboard),
and [Mellow Fly Tool-Lite CAN
pinout](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/pin),
[Tool-Lite CAN firmware
build](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/can),
and the [Tool-Lite CAN section](https://mellow.klipper.cn/en/docs/category/tool-lite-can)
and its [bootloader recovery
page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
— the board arrives with Katapult already flashed, so that page is for a
corrupted bootloader only.
The same pages as plain markdown, which is easier to read than the site's tabs:
[Mellow-3D/klipper-docs,
docs/board/fly_micro](https://github.com/Mellow-3D/klipper-docs/tree/master/docs/board/fly_micro)
(`flash.md` for flashing, `cfg.md` for the pins, `id.md` for the UUID search).
Also [Klipper's CANBUS page](https://www.klipper3d.org/CANBUS.html) for the host
side.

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
| Toolhead board | Mellow Fly Tool-Lite CAN | the same board; this rear board set does not change it |
| Part fan, hotend fan, probe, extruder stepper, TMC | unchanged | unchanged |

## What stays the same

- Every section name the macros look for: `[extruder]` … `[extruder7]`,
  `[heater_fan dock_fan_t0]` … `[dock_fan_t7]`, `[fan_generic hotend_fan]`.
  The startup check in `01_core.cfg` passes unchanged.
- All macros: `CHANGE_TOOL`, `SCHEDULE_HEAT`, `PREHEAT_TOOL`, `START_STANDBY`,
  `SET_DOCK_ROW`, `SET_TOOL_PA`, `SET_TOOL_Z_ADJUST`, `LOAD_FILAMENT`, and the
  rest.
- `[save_variables]`, the dock row, the nozzle offsets, `[verify_heater
  extruderN]`, the part fan and the gantry hotend fan.
- Everything in `docs/`, `mcu/`, `conversion/` and `Printer Config Converter/`.

## Power budget at 24 V (add-on hardware)

| Load | Power | Current |
|---|---|---|
| 8 hotend heaters, 48 W each | 384.0 W | 16.00 A |
| 8 dock axial fans, ~0.08 A each | 15.4 W | 0.64 A |
| 8 SK6812 RGBW LEDs (from the boards' 5 V) | 3.2 W | 0.13 A |
| 4 Micro 4 boards, ~1.5 W each | 6.0 W | 0.25 A |
| Tool-Lite CAN, 19.2–36 W | 19.2–36.0 W | 0.80–1.50 A |
| **Peak, all eight heaters at once** | **427.8–444.6 W** | **17.8–18.5 A** |

The shipped scheduler never reaches that peak: `_TCH_HEAT_TICK` lets at most two
heaters ramp at once, which is about 96 W of heaters. So a 500 W PSU is
comfortable in normal use, but 445 W is 89 % of 500 W. Use **600 W (25 A)** if
you want headroom and all eight heaters at 100 % at some point.

## Fusing and cable

Put every fuse on the **+24 V** side, near the busbar.

Two layers, not one. A fuse protects the wire **after** it, so fuse where the
wire gets thinner:

- **Before the busbar:** one 25 A fuse or breaker between the PSU and the +24 V
  busbar. It protects the 14–16 AWG feed and the busbar itself.
- **After the busbar:** one fuse per branch, as close to the busbar as the holder
  allows. It protects the 18 AWG branch wire and its board.

Do not rely on the main fuse for a branch fault. A 25 A fuse will not open for a
5 A branch short, and the 18 AWG melts long before it. If you can fit only one
layer, keep the branch fuses: they are the thin wires. The exception is a supply
with no protection of its own, where the main fuse also protects the supply.

Use a DC-rated fuse and holder rated for at least 32 V. A glass fuse sold for AC
only can arc and fail to clear at 24 V DC. Keep the unfused length short: fuse
holder at the busbar, then the cable to the board.

| Load | Cable | Fuse |
|---|---|---|
| Each Micro 4 pair board (2 heaters, 2 fans, logic, ≈4.3 A) | 18 AWG | 5 A |
| Tool-Lite CAN (≈1.5 A) | 18–20 AWG high-flex | 3 A |
| UTOC-1 or U2C adapter, if used (< 0.2 A) | 22 AWG | 1 A |
| PSU to the +24 V / −24 V busbars (18.5 A) | 14–16 AWG | one 25 A breaker or fuse |

Two 24 V supplies on a retrofit: tie the two **−24 V** rails together with one
reference wire so every CAN node shares a ground. Never tie the two **+24 V**
rails together.

The 5 V rail on each Micro 4 feeds two LEDs. Two SK6812 at full white draw about
160 mA, so keep the dock LEDs dim (the shipped files start them at 0).

## CAN bus

Six nodes: the CAN source (the motion mainboard's own CAN port, or **one**
USB-to-CAN adapter: a BTT U2C or a Mellow FLY-UTOC-1), the four heater boards,
and the Tool-Lite.

- Bitrate: **1000000**. That is Mellow's default (FlyOS sets 1 Mbps) and the
  rate in Klipper's own example. Every board, the adapter and the host must use
  the same number. On the host, in `/etc/network/interfaces.d/can0`:

  ```
  allow-hotplug can0
  iface can0 can static
      bitrate 1000000
      up ip link set $IFACE txqueuelen 128
  ```

- **One adapter, U2C or UTOC-1.** It takes USB from the host and puts one CAN
  bus on its terminals. The four heater boards and the Tool-Lite share that one
  bus. A U2C needs its 120 Ω jumper **on**, and its candleLight firmware left
  alone if the host already shows `can0`. A UTOC-1 has its 120 Ω fixed on, and
  its USB-A sockets are for STM32 CAN boards, not for a second bus. The adapter
  has no UUID of its own: every UUID you read belongs to a board.
- The USB-C port gives no UUID. The UUID belongs to the CAN bus, so you need the
  adapter, 24 V on the board, and `canbus_query.py` on the
  Linux host. A USB plug into a PC shows the RP2040 `RPI-RP2` drive in BOOT mode,
  or a `katapult` entry: both are for flashing, not for a config file.
- A UUID that is already in `printer.cfg` does not appear in a search. Configure
  one board at a time, or comment its line out, restart Klipper, power-cycle and
  search again.
- Katapult and Klipper on one board share the **same** CAN ID. A UUID you read
  with the board still in Katapult mode stays valid after Klipper is on it, so
  you do not scan twice.
- The search reports the state: `Application: Klipper` means ready to use,
  `Application: CanBoot` (or Katapult) means the board is waiting for firmware
  and its LED is blinking, and `Total 0 uuids found` means no board answered —
  check the rate, the wiring, and whether Klipper already holds the ID.
- Power each board from the 24 V busbar before you search for it. A board on USB
  power alone may not answer.
- Search and flash while the printer is **not** printing.
- One line, not a star. Chain the four rear boards in order, then the umbilical
  to the Tool-Lite at the far end.
- 120 Ω **on** at the two physical ends only: the source, and the Tool-Lite. When
  a U2C or a UTOC is the source, its own resistor **is** the source end, so all
  four Micro 4 jumpers stay **off**, including the first one next to the adapter.
  On the Tool-Lite it is a 2-pin header with a **jumper cap**, not a DIP switch:
  the cap connects the resistor, taking it off disconnects it. It sits next to
  the CAN terminal at the top-left of the board. On the Micro 4 it is the 2-pin
  header marked `120Ω`, next to the `BOOT` button. Power off before you move
  either one.
- **Off** on all four boards. The adapter is the source end, so the first
  Micro 4 next to it stays **off** too.
- Power-off check across CAN H and CAN L with everything connected: about
  **60 Ω**. One 120 Ω reads 120 Ω; three or more read below 60 Ω.
- Run power to each board from the busbar: a star from the PSU, not part of the
  chain. Do not carry 24 V through the CAN connectors.
- Rear links can be short (75–150 mm) with service slack. Use high-flex twisted
  pair on the 1–1.2 m moving umbilical.
- The Micro 4 breaks CAN out on a two-pin terminal marked `L` and `H` on the
  board edge. Land the incoming and outgoing pair there, or use a small 2-way
  splice next to the board. Do not put three wires in one clamp. Mellow's
  toolboard diagram shows an XT30 lead running to that terminal.
- Do not put a board on bridge firmware in this build. The adapter is the
  source, so all four Micro 4 boards take the same plain `CAN bus` file.

Tool-Lite CAN terminal labels: `OUT/H` = CAN H, `IN/L` = CAN L, `VIN-` = GND,
`VIN+` = +24 V.

## USB instead of CAN: one hub

Each Micro 4 is also a plain USB board. Mellow's flashing page offers this as
the normal choice when no CAN board hangs off the heaters: "USB firmware",
"stable communication, simple configuration". You still need 12-24 V on every
board: that input runs the board, its four drivers and its heaters, which is
what Mellow documents ("12-24 V DC power supply ... eliminating the need for a
step-down module"). Onboard 5 V and 3.3 V step-down regulators make the supply
for the MCU and its USB transceiver from that same 24 V input. The USB-C port
is the data link only, so no board draws power from the hub.

- **Any USB 2.0 hub will do.** Four ports is enough, and the hub does not need
  its own 5 V supply. A bus-powered hub carries almost no load here: each board
  runs from its 24 V input. A powered hub such as the BTT K-Hub V1.0 works the
  same way and adds headroom for a fifth device. Mount the hub near the four
  boards; when it has its own supply, keep that supply on the same 24 V branch
  as the boards so one switch stops everything.
- **A normal USB data cable, not a charge-only one.** USB-A to USB-C, 0.5-1.5 m.
  A charge-only cable has no data pairs and the board never appears.
- **Power off before you plug a board in.** Mellow's own hardware rules ask for
  it, and a board that is mid-flash is the one time a hot plug can cost the
  firmware.
- **One path per board**, from `ls /dev/serial/by-id/`:
  `/dev/serial/by-id/usb-Klipper_rp2040_<serial>-if00`. Write the whole path.
  Never `/dev/ttyACM0`: that number changes when a board is plugged in, removed
  or reflashed, and Klipper then talks to the wrong board.
- **One firmware file for all four:** build it with the USB communication
  interface (`micro4-usb.bin`), and flash each board over USB as
  [Flashing a Micro 4](#flashing-a-micro-4) says. The file is the same; only
  the path in the copy differs.
- **The copy:** `[mcu HOTEND_1_2]` with `serial: <path>` instead of
  `canbus_uuid:`. `configure.py --heater-board micro4 --heater-bus usb` writes
  the four blocks and names all four blanks.
- **No terminator jumpers, no adapter, no bitrate** on this build. Keep the
  USB-to-CAN adapter only for a Tool-Lite on the carriage.
- **Cable length: one metre is plenty.** USB 2.0 sets 5 m as the limit for one
  cable. Four cables of about 1 m to the hub, plus one short cable to the host,
  stay far inside it. Mount the hub near the boards and keep every run short.
  Only a board several metres from the host makes CAN the better choice: one
  4-wire line and one adapter.
- **Do not put these boards on the bridge firmware** either. The same rule
  holds here: one adapter is the CAN source, and no board is one.
- Klipper talks to all four at once. Each board carries two heaters, two
  thermistors, one fan and one dock LED, so the traffic is small.

## Pin map, per Micro 4 board

Each board runs two hotend positions: position 1 is the lower hotend number,
position 2 the higher one.

| Function | Position 1 | Position 2 |
|---|---|---|
| Hotend heater | `HE0` — `gpio20` | `BED_HE` — `gpio21` |
| Hotend thermistor | `TH0` — `gpio28` | `TH1` — `gpio29` |
| Dock axial fan (24 V) | `FAN0` — `gpio16` | `FAN1` — `gpio17` |
| Dock LED, chained | `RGB` — `gpio11`, first pixel | second pixel on the same output |
| Dock switch (optional) | `IO3` — `gpio12` + GND | `IO2` — `gpio13` + GND |

Mellow prints these as `GPIO20` on the board and in its diagrams. Klipper wants
lower case on this chip: write `gpio20`, not `GPIO20`. The name is case
sensitive, and a config with the upper-case form stops with `Unable to find pin
name`.

The two dock-switch pins are also the `DIAG` pins of drivers 3 and 0. Leave the
`DIAG` jumpers **off** on every Micro 4, or the switch input is held by the
driver.

`FAN2` has no control pin. It is always on while the board has 24 V, so keep a
board-cooling fan on it.

Unused on each Micro 4: the four TMC2209 drivers and their motors, `LASER`
(`gpio10`), the `PROBE` and `SERVO` pins (`gpio18`, `gpio19`) and the `BOOT`
button. In this build the probe and its servo belong to the Tool-Lite, so do not
configure them twice.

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
- `USB ids`: leave the default
- GPIO at startup: leave **Not set** on plain Klipper. Mellow's `!gpio18` is a
  FlyOS extension.

So you need **two files**: one for the four Micro 4 boards (RX 4 / TX 5) and one
for the Tool-Lite (RX 1 / TX 0). All four Micro 4 boards take the same plain
`CAN bus` file, because the adapter is the CAN source.

The build ends with `out/klipper.bin`. Press `Q`, then `Y` to save, then `make
-j4`.

### Flashing a Micro 4

One file serves all four boards: `micro4-can.bin`, built as above (16 KiB,
`CAN bus`, RX `gpio4`, TX `gpio5`, 1000000).

This board flashes over **USB**, for the first flash and for updates alike.
Mellow's only Katapult file for it is the USB one (`Mico_Katapult_USB.uf2`), so a
Micro 4 never answers as Katapult on the CAN bus. The Tool-Lite flashes over the
bus because its Katapult is a CAN build.

A board with no Klipper starts Katapult by itself when you plug the cable in, so
it needs no button. The board has one button, `BOOT`, and no reset button.

Do this for each board, one at a time:

1. Stop Klipper on the host: `sudo systemctl stop klipper`.
2. Plug the Type-C data cable into the board, then into the host.
3. Run `ls /dev/serial/by-id/` and write down the `usb-katapult_rp2040_...` name.
4. Flash the file:
   `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -f ~/micro4-can.bin -d /dev/serial/by-id/<the name from step 3>`
5. Unplug the cable. The LED stops blinking and stays on when Klipper starts.

That LED is the first sign the flash worked, before you touch `printer.cfg`.
Mellow's page runs `~/klipper/lib/canboot/flash_can.py` in place of
`flashtool.py`. That script is in Mellow's own Klipper, not in mainline Klipper.

For a board that already runs Klipper, do one thing before step 2: run
`~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -i can0 -u <that board's UUID> -r`.
That reboots the board into Katapult, and the rest of the list works as written.
The board still shows no serial line before this, because Klipper holds it.

Three things go wrong in practice. A charge-only Type-C cable gives no serial
line, so use a data cable. Klipper on the host holds the port, so stop it first.
A build with the `USB` interface instead of `CAN bus` flashes fine and then
cannot connect.

Mellow's [FLY-Micro4 pages](https://mellow.klipper.cn/en/docs/category/fly-micro4/)
cover this board: pinout, firmware, flashing and bootloader recovery.

### No Katapult on the board

The **16 KiB** build makes `out/klipper.bin`, and that file needs Katapult to
write it. With no Katapult, build once more with the same CAN pins and **No
bootloader** (offset `0`). That build makes `out/klipper.uf2`.

1. Hold the board's `BOOT` button down.
2. Plug the Type-C data cable in.
3. Let go of `BOOT` when a drive named `RPI-RP2` appears on the host.
4. Copy `out/klipper.uf2` onto that drive.
5. Wait. The board restarts by itself and the drive goes away.

`BOOT` is the RP2040's own USB boot mode, not Katapult, so this writes the flash
directly and erases Katapult. Mellow's rule if a board stays on `RPI-RP2`: let go
of `BOOT` and power-cycle it. Later updates then use the same `BOOT` and
`RPI-RP2` steps. Mellow's [Micro 4 bootloader recovery
page](https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl)
has the files.

### UUID order: four boards and the toolhead

Do not wire all six boards and scan once. You get six UUIDs and no way to tell
which board is which. Build the chain up instead. Each scan shows one new UUID,
and that one is the board you just added.

1. Build **one** plain `CAN bus` file (RX `gpio4`, TX `gpio5`, 16 KiB). With a
   U2C as the adapter, all four Micro 4 boards take this same file.
2. Flash it to each board with the list in "Flashing a Micro 4" above, one
   board at a time. No CAN bus and no 24 V are needed for this step.
3. Connect the U2C to the host and bring up `can0` at 1 Mbps. Put its 120 Ω
   jumper **on**. A U2C that already shows `can0` needs **no** flash: leave its
   candleLight firmware alone. Flash it only if the host never sees it.
4. Connect board 1 to the U2C, and give board 1 its 24 V. Board 1 is now the
   far end of a two-node bus, so its 120 Ω jumper is **on**. Scan
   `canbus_query.py can0` and write down the UUID next to `HOTEND_1_2`.
5. Add board 2 between board 1 and nothing: 120 Ω **off** on board 1, **on**
   on board 2. Scan again: the extra UUID is `HOTEND_3_4`. Repeat for boards 3
   and 4, and move the jumper the same way each time.
6. Add the Tool-Lite at the far end with its 120 Ω **on**, give it 24 V and
   scan. It answers as `Application: CanBoot` with one UUID: write it next to
   `toolhead`, then flash it over the bus, as the Tool-Lite page says.

At the end the jumpers are on in two places only: the U2C, and the Tool-Lite.
Stop Klipper before each scan, and keep the list of UUIDs on paper as you go.
If you already put a UUID in `printer.cfg`, that board stops appearing in a
scan, so add the lines to `printer.cfg` after all the scans are done.

## Toolhead: Fly Tool-Lite CAN

These are the vendor pins, and they match what `wiring/README.md` already
documents for the Tool-Lite.

| Function | Pin | Section |
|---|---|---|
| E-MOT `STEP` | `gpio24` | `step_pin` in `[extruder]` |
| E-MOT `DIR` | `gpio23` | `dir_pin` |
| E-MOT `EN` | `gpio29` | `enable_pin` |
| E-MOT `UART` | `gpio25` | `uart_pin` in `[tmc2209 extruder]` |
| `FAN0`, part cooling | `gpio13` | `[fan]` |
| `FAN1`, heat break | `gpio14` | `[fan_generic hotend_fan]` |
| Probe input, BLTouch header | `gpio22` | `[probe]`, NC switch, `^`, no `!` |
| BLTouch servo | `gpio7` | not used here |
| `Probe` header | `gpio19` | powered sensor input; that header also carries 24 V |

The board has two probe headers, and which one you use matters:

- **`Probe/servo/BLTOUCH`** — `GND`, `5 V`, `io7` (servo), `GND`, `io22` (probe
  signal). This is the ordinary 3.3 V input, the one a BLTouch uses.
- **`Probe`** — `24 V`, `io19`, `GND`. This one carries 24 V, for a powered
  sensor such as a PL08N.

So `io22` is the right pin, which is what the package's `wiring/README.md`
already says. Wire the Omron D2F-01 C + NC to `io22` and `GND`, and set:

```ini
[probe]
pin: ^toolhead:gpio22
```

Keep the NC contact. The pin is low at rest, so the probe reads triggered only
when the nozzle touches the bed. An open wire reads triggered too, which stops
the machine instead of driving the nozzle down.

Press the switch by hand after the first start and confirm with `QUERY_PROBE`
before the first `G28`.

The Tool-Lite's own heater (`gpio6`) and thermistor (`gpio28`) stay unused,
because every hotend is heated from its rear board. Do not configure them twice.

### Firmware build for this board

Mellow's build settings, in `make menuconfig`:

- Architecture Raspberry Pi RP2040/RP235x, processor model `rp2040`
- Bootloader offset **16 KiB**
- Communication interface **CAN bus**
- CAN RX gpio **1**, CAN TX gpio **0**
- CAN bus speed **1000000**
- `Optimize stepper code for step on both edges`
- GPIO-at-startup: leave unset on plain Klipper. Mellow shows `!gpio18` there,
  but that is a FlyOS extension.

### Flashing a Tool-Lite

One file serves the carriage board: `tool-lite-can.bin`, built as above. Mellow
flashes this board over its XT30 **CAN** cable, with the board on the bus, so no
USB cable is needed at the carriage.

Do this with the board on the bus:

1. Stop Klipper on the host: `sudo systemctl stop klipper`.
2. Connect the board's XT30 cable to the adapter, and give the board its 24 V.
3. Run `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` and
   write down the UUID. The line says `Application: CanBoot`.
4. Flash the file:
   `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -i can0 -u <the UUID from step 3> -f ~/tool-lite-can.bin`
5. Scan again. The same UUID now says `Application: Klipper`, and the board LED
   lights.

The UUID does not change when Klipper replaces Katapult, so one scan is enough.
Until the board has Klipper on it, it answers as `Application: CanBoot` and the
host reaches it through the U2C or UTOC-1.

Mellow's [TOOL-LITE-CAN pages](https://mellow.klipper.cn/en/docs/category/tool-lite-can)
cover this board: pinout, CAN firmware, burning and bootloader recovery.

If the board never answers on the bus, it has no working Katapult. Hold `BOOT`,
plug in a Type-C data cable and copy a `uf2` build onto the `RPI-RP2` drive;
Mellow's [bootloader recovery page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
has the files.

### Optional: input shaping

The board has an onboard LIS2DW. Nothing in the shipped package sets it up; add
this yourself after the machine moves:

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

1. Do the backup in the main `README.md` first.
2. Build the firmware. Two files, both at **1000000** bit/s:
   - the Micro 4 file, CAN RX `4` / TX `5`, for the four rear boards;
   - the Tool-Lite file, CAN RX `1` / TX `0`, for the toolhead.

   If the motion mainboard has no CAN port, add one USB-to-CAN adapter, a U2C or
   a UTOC-1, and plug it into the host. The menu settings are in each board's
   section above. The motion mainboard keeps its own build as today.
3. Flash them over USB with the lists in each board's section, then record the
   IDs. Both boards ship with **Katapult**, so Klipper goes on over a Type-C data
   cable and the bootloader is never touched. The UUID does not change when
   Klipper replaces Katapult, so one scan per board is enough.
4. Write the copy with the flag for this set. It writes the four `[mcu]`
   blocks, deletes `[controller_fan hydra_fan]` (these boards cool themselves
   from their always-on fan header), swaps the eight `[neopixel]` blocks for
   the four sections (two LEDs in series on each board output), and moves each
   tool's heater, thermistor and dock fan:

   ```bash
   python configure.py --out ~/yudx-install --heater-board micro4 \
       --interface can --mainboard <your board> \
       --hydra 0123456789ab --toolhead <the Tool-Lite UUID>
   ```

   The two `.example` files in this folder are what that copy contains, and
   the table below gives the per-tool pins if you would rather edit by hand.
5. In `tool_0.cfg`, uncomment `[tmc2209 extruder]` and set `uart_pin:
   toolhead:gpio25`, `run_current` for your motor.
6. `FIRMWARE_RESTART`, then fix every `Toolchanger: Error:` line until the
   config check is `[OK]`. Continue at `docs/first-change.md`.

## The 24 edits in `tool_0.cfg` … `tool_7.cfg`

The heater, the thermistor and the dock fan move to the rear board. Nothing else
in those files changes. Line 1 of each file also names the old Hydra pins in a
comment; update it so the file does not mislead.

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

## Known differences from the shipped build

- **Dock LEDs work through `SET_TOOL_LED`.** The copy sets
  `_TOOLHEAD_CFG.led_layout` to `two_in_series`, so the macro picks the section
  (`dock_led_1_2` …) and the position on it. By hand it is
  `SET_LED LED=dock_led_1_2 INDEX=1 RED=0.2 GREEN=0.8 BLUE=0.2`.
- **One LED on each dock is a different wiring.** If your build has one LED per
  dock instead of two in series, keep one `[neopixel dock_led_tN]` per dock and
  set `_TOOLHEAD_CFG.led_layout` to `per_dock`. The macro then addresses each
  dock's LED by its tool number. No board output is shared, so it needs one
  addressable output per dock.
- **The heater budget is per board, not per rack.** `configure.py` words the
  copy for this set: one 5 A (about 120 W) fuse holds the two hotends of each
  board, so `_TCH_POWER_STATUS` and the scheduler comments say so.
- **The heating scheduler still ramps two heaters at a time.** That is safe here
  and needs no change. Raising it would allow all eight at once, which is
  16 A of heaters; it is a settings change in `_TCH_HEAT_STATE`
  (`max_watts`, `hard_watts`, `max_ramping`), not a wiring one, and it belongs
  in its own revision.

## Virtual check, before any hardware

This layout can be loaded by Klipper on a computer. That does not heat or move
anything, but it proves the pins exist, the sections are valid and the macros
still load with four rear boards instead of one.

Set up Klipper first, once, as [Virtual Testing](../../Virtual%20Testing/README.md)
says; the same three board descriptions serve this check.

```bash
cd ~/yudx-klipper
python "board-sets/mellow-micro4-x4/prepare_virtual.py"
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d "$HOME/yudx-klipper/Virtual Testing/dict" \
    "$HOME/yudx-klipper/board-sets/mellow-micro4-x4/micro4.test" -v
```

`prepare_virtual.py` writes test copies into this folder's `generated/`, and
uses `00_boards.cfg.example` and `00_leds.cfg.example` as they stand, so a bad
pin or option in either file fails the check. Success is the last line reading
`All 1 test cases passed`.

It loads six MCUs: the mainboard, `HOTEND_1_2`, `HOTEND_3_4`, `HOTEND_5_6`,
`HOTEND_7_8` and `toolhead`. Each rear board reports `CANBUS_FREQUENCY=1000000`
and `RESERVE_PINS_CAN=gpio4,gpio5`, which is the Micro 4 build in this page.

What it does **not** prove: heating, PID, the 5 A fuse per board, the CAN chain,
dock alignment or the latch. Those need the machine.

### The same check inside a real prebuilt config

Test 1 uses a pretend machine. This one loads the board set into a **stock
prebuilt printer config** kept in `Virtual Testing/examples/`, with the Micro 4
boards in place of the Hydra and the Tool-Lite on the carriage. It is one sample,
not a machine you must own.

```bash
python "board-sets/mellow-micro4-x4/prepare_virtual.py"
python "board-sets/mellow-micro4-x4/prebuilt_check.py"
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d "$HOME/yudx-klipper/Virtual Testing/dict" \
    "$HOME/yudx-klipper/board-sets/mellow-micro4-x4/generated/prebuilt/prebuilt_micro4.test" -v
```

It passes. The copy it writes is in `generated/prebuilt/`.

The bundled file does not load on mainline Klipper as it stands, and the script
says what it changed. Four things belong to that vendor's fork, not Klipper:

| In the stock file | Why it has to change |
|---|---|
| `[output_pin main_led]` `cycle_time: 5` | mainline caps `cycle_time` at 3.0 |
| `max_accel_to_decel` in `[printer]` | removed from Klipper in 2022; use `minimum_cruise_ratio` |
| `[z_offset_calibration]` | a vendor plugin, not a Klipper section |
| `[include get_ip.cfg]` | defines `[gcode_shell_command]`, a Moonraker plugin |

The stock toolhead MCU `extra_mcu` and the sections that used it (`[adxl345]`,
`[resonance_tester]`, `[probe]`, `[extruder]`, its `[fan]`) are removed too,
because the package replaces them. That is what a real conversion does to this
printer: the machine keeps its motion, bed and leveling, and the package brings
the toolhead, the heaters and the probe.

## Mounting and the harness

This package gives the electrical side of the four boards, not the mechanical
one. Two things are yours, and neither is in the box or in the repository:

- **The bracket.** The upstream YUDX STLs are drawn for the stock electronics,
  so a plate that holds a Micro 4 and keeps its always-on fan clear of the
  gantry is a part you design or print. Mount it so the two-pin CAN terminal and
  the heater terminals stay reachable with the harness fitted.
- **The harness.** Each board needs its own fused 24 V pair, a CAN pair to the
  two-pin `L`/`H` terminal, and the heater, thermistor and dock fan leads to its
  two hotends. Gauge, fuse and current per branch are in
  [Fusing and cable](#fusing-and-cable) above.

Four boards look the same in a dark frame, and a swapped pair heats the wrong
hotend. So label both ends of every CAN and 24 V lead with the board name
(`HOTEND_1_2` …) before you fit them, and write the UUID on the board when you
read it — [What arrives](../../docs/parts.md#write-it-down-once) has the table.

Meter before power: about 60 Ω across CAN H and CAN L with every node
connected, and the right polarity at each board's 24 V terminal.

## Before you power it on

1. Power off. Check the 120 Ω jumpers: on at the adapter and at the Tool-Lite,
   off on all four Micro 4 boards. Meter across CAN H and CAN L: about 60 Ω.
2. One ground between the two supplies, if you run two.
3. Every fuse on the +24 V side, 5 A per Micro 4.
4. Every dock fan is a 24 V fan.
5. Nothing is wired to the Micro 4 `DIAG` jumpers.
6. `QUERY_PROBE` reads `open` with the nozzle in the air.
7. Config check `[OK]`, then `docs/first-change.md`, cold, one dock at a time.

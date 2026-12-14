# Wiring — YUDX with Hydra and optional toolhead board

This folder covers the whole electrical side of the build: how 24 V is
distributed, which links run over USB and which over CAN, and how the moving
toolhead is wired. It supplements the [MCU interface guide](../mcu/README.md),
which covers copying the `[mcu]` blocks into the config.

**The toolhead MCU is optional.** The stock YUDX wires the shared extruder
stepper, hotend fan, part fan and Z probe directly to the printer mainboard —
that is the `mcu/direct.cfg.example` scheme. A CAN toolhead board such as the
Mellow Fly Tool-Lite is an upgrade that replaces those individual wires with a
four-wire harness; the Tool-Lite fits in the YUDX rear cavity under the rear cap.

None of this has been run on a printer yet. The schemes below are the pinouts and
the reasoning behind them, and a real build is what will correct them.

## How the printer can be wired

Three choices decide the layout, and they are independent of each other:

- **What heats the eight hotends.** Three answers: your own heater outputs, one
  Pulsar3D Hydra (the shipped files; one board to flash, on CAN or USB), or four
  Mellow Fly Micro 4 boards in
  [that board set](../board-sets/mellow-micro4-x4/README.md). The three
  schemes below work for all of them; only the `[mcu]` blocks, the heater and
  fan pins and the dock fan voltage change.
- **Where the moving toolhead's wires go.** Either straight down the umbilical
  to the printer mainboard, which is what the stock YUDX does, or to a Mellow
  board on the toolhead that carries its own MCU and is reached over CAN
  through a four-wire harness. Mellow sells that board as the **Fly Tool-Lite
  CAN**; the KF version is the same board with screw terminals.
- **How the Hydra reaches the host.** Either USB, like any other serial board,
  or CAN through a BTT U2C or a Mellow FLY-UTOC-1.
- **How four Micro 4 boards reach the host.** One CAN daisy chain and one
  adapter, which is the default, or four USB cables into one powered hub with
  Mellow's USB firmware on each board. The two are the same power wiring; only
  the data link changes. The hub, the paths and the cable lengths are in
  [USB instead of CAN: one
  hub](../board-sets/mellow-micro4-x4/README.md#usb-instead-of-can-one-hub).

Three schemes cover the combinations people actually build, and this page
follows that order:

- **Scheme A — stock direct wiring.** No toolhead board. Two MCU firmwares,
  mainboard and Hydra, and no CAN adapter unless you choose CAN for the Hydra.
- **Scheme B — Mellow Fly Tool-Lite with the FLY-UTOC-1.** Everything on the CAN
  bus, with the UTOC-1 also feeding the toolhead board's 24 V.
- **Scheme C — USB and power.** Nothing on CAN unless a toolhead board is
  fitted; the fewest parts, and the section to read if you only want every
  board powered and talking to the host.

The four builds on [Pick your build](../docs/start.md#the-four-builds) map onto
these three schemes: build A (direct wiring) is Scheme A, build B (Tool-Lite and
Hydra both on CAN) is Scheme B, and builds C and D are Scheme C - D simply has
nothing on CAN. Where the docks park changes no wire: it is chosen with
`--dock-style` on the command in that page.

Power is common to all three: every 24 V branch is fused, and the motion side
and the Hydra's heaters stay on separate branches or separate supplies. Each
scheme shows the arrangement for its boards, and the component sections that
follow give the connectors and pin maps board by board.

## The toolhead board: Fly Tool-Lite, or none

Two things can sit on the carriage:

| Carriage board | Firmware | The pins |
|---|---|---|
| **Mellow Fly Tool-Lite CAN** | RP2040, CAN, 16 KiB bootloader, RX 1 / TX 0, 1 Mbps | fans `io13`/`io14`, probe on the BLTouch header `io22`, 24 V probe input `io19`, servo `io7`, endstops `io16`/`io17`/`io20`, LIS2DW on 9/10/11/8, heater `io6`, thermistor `io28` |
| **Nothing - direct umbilical** | no toolhead firmware | the seven signals are printer mainboard pins |

The seven pins: probe `gpio22`, part fan `gpio13`, hotend fan `gpio14`, and the
E stepper on `gpio24` (step), `gpio23` (dir), `gpio29` (enable), `gpio25` (UART).
The probe signal sits on the `Probe/servo/BLTOUCH` header, next to `io7` for a
BLTouch servo; the separate `Probe` header carries 24 V and `io19` for a powered
sensor. The heater port (`io6`) and thermistor (`io28`) stay empty in this
build, because the heaters are on the rear board.

### One board, three names

Mellow writes this board as **Fly Tool-Lite CAN**, as **Fly Lite**, and as **Fly
Tool-Lite KF CAN** for the version with KF screw terminals instead of the XT30
plug. It is one board: same pins, same 1 Mbps, same 120 Ω cap by the CAN
terminal, same 12-24 V feed, same firmware. This package and its command line
call it **Tool-Lite**, and that is the name in every message and error here.

On the command line the board is **`tool-lite`**, Mellow's own name:
`--toolhead-board tool-lite`, and `--mainboard tool-lite` reads its pin table. One
name is offered, so a message or an error names the same board a user finds on
Mellow's pages. The build settings and the full pin map are in
[4 x Mellow Fly Micro 4](../board-sets/mellow-micro4-x4/README.md#toolhead-fly-tool-lite-can).

## Scheme A — stock direct wiring (no toolhead board)

```
Pi  ──USB──> printer mainboard (motion MCU: X/Y/Z, bed, endstops)
Pi  ──USB──> Hydra                     (USB option)
                  or
Pi  ──USB──> BTT U2C / Mellow FLY-UTOC-1 ──CAN──> Hydra   (CAN option)

Toolhead wires (stepper, hotend fan, part fan, probe)
    ──> printer mainboard pins          (direct umbilical)
```

- `configure.py --interface direct` writes this scheme as it stands: mainboard
  and Hydra on CAN, no `[mcu toolhead]` at all. For a USB Hydra, use
  `--interface usb` and delete the `[mcu toolhead]` block it writes, then re-pin
  the `toolhead:` references to mainboard pins - see
  [direct.cfg.example](../mcu/direct.cfg.example).
- Only **two** MCU firmwares are needed: mainboard and Hydra.
- No UTOC-1 is needed unless you choose CAN for the Hydra.

## Scheme B — with Mellow Fly Tool-Lite + Mellow FLY-UTOC-1

```
PSU1 (24 V)
 ├── fused branch ──> printer mainboard  (+24 V / GND)
 └── fused branch ──> UTOC-1 KF128 #1:  VCC(+24 V), GND

UTOC-1 KF128 #2:  VCC, GND, CAN_H, CAN_L
          └── 4-wire harness ──> Tool-Lite KF (order differs!)
                  UTOC-1 VCC   ──> Tool-Lite VCC / VIN+     (20 AWG typical)
                  UTOC-1 GND   ──> Tool-Lite GND / VIN-     (20 AWG typical)
                  UTOC-1 CAN_H ──> Tool-Lite OUT/H          (twisted pair)
                  UTOC-1 CAN_L ──> Tool-Lite IN/L           (twisted pair)

PSU2 (24 V)
 └── fused branch ──> Hydra 24 V main input

Hydra 4-pin CAN header ── 3-wire ──> UTOC-1
      CH (CAN_H) ──> CAN_H
      CL (CAN_L) ──> CAN_L
      GND        ──> GND        (+24 V pin on the header left unconnected)
```

**Why two supplies:** the Hydra heaters share a 5 A / ~120 W fuse and its
board input can draw up to 20.5 A; the motion side is a separate load. Pulsar3D
publishes 100 W per heater channel and 20.5 A total input in its
[Hardware Reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md),
and the four Micro 4 boards in
[the board set](../board-sets/mellow-micro4-x4/README.md) put two hotends on each
board when eight heater channels on one fuse is too little. Keeping
them on separate supplies (or separate fused branches of one suitably large
supply) prevents heater current surges from affecting motion. Never parallel
the positive outputs of two separate supplies.

The terminal-by-terminal detail is in [Component wiring](#component-wiring)
below. One thing to carry forward: the two ends of the harness have different
pin orders, so match by label, never by position.

## Scheme C — USB and power

Nothing on CAN, or CAN only between the host and one toolhead board. Every
board is a USB serial device on the host, and the only other wires are 24 V:

```
host ──USB──> printer mainboard   (motion MCU: X/Y/Z, bed, endstops)
host ──USB──> Hydra
host ──USB──> BTT U2C ──CAN──> Tool-Lite     (only if a toolhead board is fitted)

PSU1 (24 V) ── fused branch ──> printer mainboard
PSU2 (24 V) ── fused branch ──> Hydra
                                Tool-Lite, if fitted, gets 24 V from a fused PSU1 branch
```

- The Hydra is not a CAN node here, so it needs no terminator: its USB cable is
  the ground reference to the host, and nothing else should bond the two
  supplies together (see Grounding and termination).
- The two-supply reasoning in Scheme B applies unchanged: fuse each branch, and
  never parallel the positive outputs of two supplies.
- A Tool-Lite is reached only through a U2C here. Then the U2C's terminator is
  enabled at the host end and the Tool-Lite's onboard 120 Ω is the second.

## Component wiring

Board by board, in the order the schemes use them.

### Printer mainboard

The motion MCU — X/Y/Z, bed and endstops — plus, without a toolhead board, the
four toolhead wires.

**Used in:** every scheme.

```
host ──USB──> mainboard
PSU1 ── fused 24 V branch ──> mainboard +24 V / GND
toolhead umbilical ──> shared extruder stepper, hotend fan, part fan, Z probe
                       (Schemes A and C, when no toolhead board is fitted)
```

In Schemes A and C without a toolhead board the umbilical carries those items
to mainboard pins and `[mcu toolhead]` is deleted; the re-pinning steps are in
Scheme A above.

### Extruder head components

The same five things move with every toolhead. Only where their wires end up
changes with the scheme.

**Used in:** every scheme.

| Item | Config pin | Notes |
|---|---|---|
| Shared extruder stepper | `toolhead:__E_STEP_PIN__`, `__E_DIR_PIN__`, `__E_ENABLE_PIN__`, `toolhead:__E_UART_PIN__` | Onboard TMC2209 on the Tool-Lite. The UART pin is used by the commented `[tmc2209 extruder]` example in `tool_0.cfg` — uncomment it to set run current |
| Part cooling fan | `toolhead:__PART_FAN_PIN__` | `[fan]` |
| Gantry hotend fan | `toolhead:__HOTEND_FAN_PIN__` | `[fan_generic hotend_fan]` |
| Omron D2F-01 Z probe | `toolhead:__PROBE_PIN__` | NC switch, pull-up (`^`), no inversion. Used for Z home, QGL/Z-tilt and bed mesh |
| 24 V power | Tool-Lite XT30/KF input | Travels with CAN in the four-wire harness when using a UTOC-1 |

The hotend heater and thermistor are **dock-side** on the Hydra
(`heater_pin: Hydra:...` in each `tool_N.cfg`), not on the toolhead board. Dock
fans and dock LEDs are also on the Hydra. Leave the Tool-Lite's `HEAT0`/`TH0`
unconnected unless you deliberately move the hotend onto it.

- **Schemes A and C without a toolhead board:** the wires run in the umbilical
  down to printer mainboard pins.
- **Scheme B:** they land on the Tool-Lite's own connectors, and that board's
  24 V arrives in the four-wire harness rather than as a separate pair.

### Hydra

Frame-mounted, and the board that carries the eight docks, the hotend heaters
and their thermistors.

**Used in:** every scheme.

```
PSU2 ── fused 24 V branch ──> Hydra main 24 V screw-terminal input
Hydra USB ──> host                                           (Scheme C)
Hydra 4-pin CAN header, CH / CL / GND ──3 wires──> UTOC-1 or U2C
                                             (Scheme B, or Scheme A on CAN)
```

You can power the Hydra from PSU2 and connect it by USB to the **host running
Klipper**:

- If the printer mainboard carries the host (CB1/CB2/CM4/CM5 on the board),
  plug the Hydra's USB into that host's USB port.
- If the host is a separate Raspberry Pi, plug the Hydra into the Pi — **not**
  into the mainboard, which is only an MCU in that case.

In USB mode the Hydra is not on the CAN bus, so only the Tool-Lite (if fitted)
is a CAN node. No CAN termination is needed for the Hydra.

The CAN side is the 4-pin header below. Its `+24V` pin stays empty because the
screw terminal already feeds the board.

#### Hydra CAN header (board revision 1.2)

The Hydra's silkscreen (printed on the back of the PCB) labels its 4-pin CAN
header as:

| Pin | Meaning | Use here |
|---|---|---|
| `CH` | CAN_H | Connect to UTOC-1 `CAN_H` |
| `CL` | CAN_L | Connect to UTOC-1 `CAN_L` |
| `+24V` | Bus power | **Leave unconnected** — Hydra is powered through its main 24 V screw terminal |
| `GND` | Ground | Connect to the UTOC-1/common ground |

The board also has a separate large 24 V screw-terminal input for main power;
that is the one PSU2 feeds. Do not feed 24 V into both the screw terminal and
the CAN header. The other silkscreen labels (FAN0–FAN8, TH0–TH7, HE0–HE7,
PE9 for T0's heater, and the selectable 3.3 V / 5 V sensor headers) match the
pin names used in `toolchanger/00_config.cfg` and `tool_0.cfg`.

### Optional toolhead board — Mellow Fly Tool-Lite

Fitted to the toolhead in Scheme B, or in Scheme C when a U2C is used. It
replaces the four umbilical wires with one four-wire harness, and that harness
has to be wired by label because the two ends are ordered differently.

**Used in:** Schemes B and C.

```
UTOC-1 KF128 #2 ──4 wires──> Tool-Lite KF            (Scheme B)
   VCC      ──> VCC / VIN+      (20 AWG typical)
   GND      ──> GND / VIN-
   CAN_H    ──> OUT/H           (twisted pair)
   CAN_L    ──> IN/L            (twisted pair)
```

With a U2C (Scheme C) only the CAN pair comes from the adapter: the 24 V pair
is a fused branch of the motion supply, and the grounds are bonded at the U2C.

#### Fly Tool-Lite CAN board pinout

| Connector / pin | Meaning | Use in this package |
|---|---|---|
| KF `OUT/H` | CAN_H | From UTOC-1 `CAN_H` |
| KF `IN/L` | CAN_L | From UTOC-1 `CAN_L` |
| KF `GND` / `VIN-` | Ground | From UTOC-1 `GND` |
| KF `VCC` / `VIN+` | 12–24 V input | From UTOC-1 `VCC` (24 V) |
| E-MOT `STEP` | gpio24 | `toolhead:__E_STEP_PIN__` |
| E-MOT `DIR` | gpio23 | `toolhead:__E_DIR_PIN__` (add `!` if reversed) |
| E-MOT `EN` | gpio29 | `toolhead:__E_ENABLE_PIN__` (add `!` if needed) |
| E-MOT `UART` | gpio25 | `toolhead:__E_UART_PIN__` for the TMC2209 |
| FAN0 | io13, 24 V | `toolhead:__PART_FAN_PIN__` |
| FAN1 | io14, 24 V | `toolhead:__HOTEND_FAN_PIN__` |
| Probe/servo 5-pin: `io22` + adjacent `GND` | GPIO with pull-up | `toolhead:__PROBE_PIN__` for the Omron D2F-01 (`^toolhead:gpio22`) |
| Probe 3-pin: `24V / io19 / GND` | 24 V sensor input | **Not for the Omron** — that header is for 24 V inductive sensors |
| TEMP | io28 | Unused — the thermistor is on Hydra |
| OUT (HEAT0) | io6 / VCC | Unused — the hotend heater is on Hydra |
| ENDSTOP | io16, io17, io20, GND, 5 V | Available for future use |
| LIS2DW | CS gpio9, SCLK gpio10, MOSI gpio11, MISO gpio8 | Onboard accelerometer; no wiring |

The board has an **onboard 120 Ω** CAN termination resistor. Together with
the UTOC-1's always-on 120 Ω, that gives exactly two terminators — do not add a
third. Verify with the powered-off 60 Ω measurement below.

Mellow's own pages, which these pins come from:
[TOOL-LITE-CAN section](https://mellow.klipper.cn/en/docs/category/tool-lite-can),
[pinout](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/pin),
[CAN firmware and burning](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/can),
[reference config](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/cfg),
[wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/wiring),
[accelerometer](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/adxl) and
[bootloader recovery](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl).
Mellow pre-flashes Katapult at the factory. The recovery page is for a corrupted
bootloader only — not for a normal Klipper update.

### BTT U2C (USB-to-CAN, no power distribution)

**Used in:** Scheme A and Scheme C, in place of the UTOC-1.

The U2C is a USB-to-CAN adapter **without the UTOC-1's power distribution**.
Wire it like this:

- USB-C from the U2C to the Pi.
- CAN_H / CAN_L from the U2C to the Hydra and (if fitted) the Tool-Lite.
- Power each CAN device **locally** from a fused 24 V branch of its own supply
  (Tool-Lite from the motion supply, Hydra from the heater supply).
- Bond the device grounds to the U2C ground for a common reference.
- The U2C has a selectable 120 Ω terminator — enable it at the host end and
  put the second at the far end — see CAN termination below.

### Mellow FLY-UTOC-1

A USB-to-CAN adapter **with** power distribution: it feeds the toolhead board
over the harness as well as carrying the bus, which is why Scheme B needs no
separate supply for the Tool-Lite.

**Used in:** Scheme B, and Scheme A when the Hydra is on CAN.

#### What each connector does

| Connection | Carries | Notes |
|---|---|---|
| PSU1 → UTOC-1 KF128 #1 | +24 V, GND | Fuse this branch. Pin order: `VCC, GND, CAN_H, CAN_L` |
| UTOC-1 KF128 #2 → Tool-Lite | +24 V, GND, CAN_H, CAN_L | Four wires, but **match by label, not by position**: UTOC-1 order is `VCC, GND, CAN_H, CAN_L`; Tool-Lite order is `OUT/H, IN/L, GND, VCC/VIN+`. **20 AWG** is ample for the power pair (the board only feeds the stepper and two fans, not the hotend); 22 AWG is fine for a short harness at low current. Use ≥26 AWG twisted pair for CAN. Step up to 18 AWG only if you later move the hotend heater onto the Tool-Lite |
| PSU2 → Hydra | +24 V, GND | Fuse sized to the cable; Hydra has its own internal 5 A heater fuse |
| Hydra 4-pin CAN header → UTOC-1 (XH2.54 or KF128 #1) | CH, CL, GND | Three wires only. Leave the Hydra header's `+24V` pin and the UTOC-1's +5 V pin unconnected |

The Tool-Lite's 10 A heater output stays unused, which is why Mellow's generic
18 AWG harness recommendation does not apply here.

The UTOC-1's **XH2.54-4P** sockets output 5 V on one pin — they cannot power the
Tool-Lite, which needs 12–24 V. Use the **KF128 screw terminals** for the
Tool-Lite. The XH socket is fine for the Hydra CAN connection as long as you
only use CAN_H, CAN_L and GND.

You may land the Hydra's three wires in the same KF128 #1 that carries PSU1's
24 V: keep PSU1 on `VCC`, and share `GND`, `CAN_H` and `CAN_L` with the Hydra.
The terminal block accepts two wires per position.

## Grounding and termination

Both apply whenever a CAN bus is in use, whichever adapter carries it.

### Grounding — pick one reference

- Either the 3-wire Hydra CAN cable provides the common ground between PSU1
  and PSU2, **or** the two supply negatives are bonded at a single star point
  (frame or PSU ground lug) — **not both**, or you create a ground loop.
- Ground cable shields at one end only.

### CAN termination

The UTOC-1's 120 Ω resistor is **always enabled** and the Tool-Lite CAN board has
an **onboard 120 Ω** resistor. That is exactly two terminators — the correct
setup. Do not add a third at the Hydra or anywhere else. With all power off,
measure across CAN_H and CAN_L:

| Reading | Meaning |
|---|---|
| ~60 Ω | Correct — two terminators |
| ~120 Ω | Only one terminator enabled |
| ~40 Ω | Three terminators — remove one |

**Use one daisy chain.** Run one pair of wires from the source through every
board in turn: source to board 1, board 1 to board 2, and on to the last board.
Each board taps the same CAN H and CAN L pair. A break at any board, or a pulled
connector, stops every board behind it until the pair is joined again: service
the chain with the power off. Do not run a star of separate branches back to
the source: the chain is the shortest wiring and the easiest to check.

**The chain is for CAN only. Power is a star.** Run a separate +24 V and −24 V
pair from the busbar (or the PSU terminals) to each board, with its own fuse.
Do not carry the heater current through the CAN connectors from board to board:
the wire is thin, the drop is large, and one loose screw removes power from
every board behind it.

The resistors go in two places and two only: the **source** end and the **last
board** of the chain. Every board between them has its 120 Ω off. On a ten-node
chain that is the adapter or mainboard port, and the carriage board at the far
end.

All nodes must run at 1,000,000 baud.

## Power-on sequence

1. Power the Pi / host first and let it boot.
2. Power PSU1 and PSU2.
3. Check `ls /dev/serial/by-id/` and
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
4. Confirm one UUID per CAN node; use the unplug-one-board trick in the main
   README to label them, and record them in your notes.
5. Only then energize heaters, watching `HEAT_STATUS` / `_TCH_POWER_STATUS`.

## References

- [Mellow FLY-UTOC-1 wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring)
- [Mellow FLY-UTOC-1 pin diagram](https://mellow-3d.github.io/fly-utoc_pins.html)
- [Mellow FLY-UTOC-1 termination](https://mellow-3d.github.io/fly-utoc_120r.html)
- [Pulsar3D Hydra hardware reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
- [Esoterical's CAN bus guide](https://canbus.esoterical.online/)

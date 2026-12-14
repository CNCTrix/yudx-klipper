# Wiring and power

The electrical side: how 24 V reaches each board, which links run on CAN and
which on USB, and how the moving toolhead is wired. It applies to every heater
way. Your heater board's own page has its pins and its fuse:

- [one Pulsar3D Hydra](../board-sets/pulsar3d-hydra/README.md)
- [four Mellow Fly Micro 4 boards](../board-sets/mellow-micro4-x4/README.md)
- [your own outputs](../mcu/README.md#your-own-heater-boards)

The `[mcu]` blocks themselves are in [MCU options](../mcu/README.md).

> **Nothing here has run on a printer yet.** Treat this page as a wiring plan,
> and meter before you power on.

## Before you wire

1. **Fuse every 24 V branch**, close to the busbar. A 25 A main fuse will not
   open for a 5 A branch fault.
2. **Use one ground reference.** Either the CAN cable carries the ground between
   the supplies, or the two negatives are bonded at one star point — never both.
   Ground a cable shield at one end only.
3. **With CAN, measure about 60 Ω** across CAN_H and CAN_L with the power off.
   That is exactly two terminators.
4. **Run power as a star and CAN as one chain.** Each board gets its own fused
   24 V pair from the busbar. Only the CAN pair goes board to board.
5. **Label both ends of every lead** with the board name, and write each ID on
   the board as you read it.

## What is wired where

| Part | Connection | What it owns |
|---|---|---|
| Host (Pi, CB1/CB2, CM4/CM5, Linux PC) | USB or CAN | Klipper and Moonraker |
| Printer mainboard | USB to the host, own 24 V branch | X/Y/Z, endstops, bed, frame fans |
| Heater board (Hydra, four Micro 4, or your own) | CAN or USB to the host | eight hotend heaters, thermistors, dock fans |
| Carriage board — optional | CAN through an adapter, or USB; 24 V from the printer supply | shared extruder stepper, two toolhead fans, Z probe |
| USB-to-CAN adapter — only for CAN | USB to the host, CAN to the boards | the bus |

## The three schemes

The schemes differ in what sits on the carriage and which bus each board uses.
The heater board is the same in all three.

### Scheme A — stock direct wiring, no carriage board

```
host ──USB──> printer mainboard     (X/Y/Z, bed, endstops)
host ──USB──> heater board                         (USB option)
                  or
host ──USB──> U2C / UTOC-1 ──CAN──> heater board   (CAN option)

toolhead wires ──> printer mainboard pins          (direct umbilical)
```

Two MCU firmware builds: the mainboard and the heater board. There is no
`[mcu toolhead]`, and the seven toolhead signals are mainboard pins. An adapter
is needed only when the heater board uses CAN. `configure.py --interface direct`
writes this scheme with the heater board on CAN.

### Scheme B — Fly Tool-Lite with the FLY-UTOC-1

```
PSU1 (24 V)
 ├── fused branch ──> printer mainboard
 └── fused branch ──> UTOC-1 KF128 #1:  VCC (+24 V), GND

UTOC-1 KF128 #2:  VCC, GND, CAN_H, CAN_L
          └── 4-wire harness ──> Tool-Lite KF  (match by label, not position!)
                  VCC   ──> VCC / VIN+     (20 AWG typical)
                  GND   ──> GND / VIN-
                  CAN_H ──> OUT/H          (twisted pair)
                  CAN_L ──> IN/L           (twisted pair)

PSU2 (24 V)
 └── fused branch ──> heater board 24 V input

heater board CAN header ── CH, CL, GND ──> UTOC-1
```

The UTOC-1 both carries the bus and powers the carriage board, so the Tool-Lite
needs no supply of its own. Everything is on one CAN chain.

Why two supplies: the heaters are a large, switched load and the motion side is
not. Separate supplies, or separate fused branches of one large supply, stop a
heater surge from disturbing motion. **Never parallel the positive outputs of two
supplies.** Bond the negatives at one point only.

### Scheme C — USB and power

Every board is a USB serial device on the host. CAN, if used at all, goes only
from a U2C to a carriage board.

```
host ──USB──> printer mainboard
host ──USB──> heater board
host ──USB──> U2C ──CAN──> Tool-Lite     (only with a carriage board)

PSU1 (24 V) ── fused branch ──> printer mainboard
PSU2 (24 V) ── fused branch ──> heater board
                                Tool-Lite gets 24 V from a fused PSU1 branch
```

- The heater board is not a CAN node here, so it needs no terminator. Its USB
  cable is its ground reference to the host, and nothing else should bond the two
  supplies together.
- A Tool-Lite still needs CAN, so a U2C sits between the host and that board.
  The U2C's terminator is the host end and the Tool-Lite's is the far end.

The four builds on [Pick your build](../docs/start.md#the-four-builds) map onto
these schemes: build A is Scheme A, B is Scheme B, and C and D are Scheme C.

## The toolhead board: Fly Tool-Lite, or none

**The carriage board is optional.** The stock YUDX wires the shared extruder
stepper, both toolhead fans and the Z probe straight to the printer mainboard.
A Mellow Fly Tool-Lite CAN replaces those wires with one four-wire harness, and
fits the YUDX rear cavity under the rear cap.

| Carriage board | Firmware | The pins |
|---|---|---|
| **Mellow Fly Tool-Lite CAN** | RP2040, CAN, 16 KiB bootloader, RX 1 / TX 0, 1 Mbps | fans `io13`/`io14`, probe on the BLTouch header `io22`, 24 V probe input `io19`, servo `io7`, endstops `io16`/`io17`/`io20`, LIS2DW, heater `io6`, thermistor `io28` |
| **Nothing — direct umbilical** | no toolhead firmware | the seven signals are printer mainboard pins |

The seven signals are probe `gpio22`, part fan `gpio13`, hotend fan `gpio14`, and
the E stepper on `gpio24` (step), `gpio23` (dir), `gpio29` (enable) and `gpio25`
(UART). The probe sits on the `Probe/servo/BLTOUCH` header next to `io7`; the
separate `Probe` header carries 24 V and `io19` for a powered sensor. `io6` and
`io28` stay empty, because the heaters are on the rear board.

### Fly Tool-Lite CAN pinout

| Connector / pin | Meaning | Use in this package |
|---|---|---|
| KF `OUT/H` | CAN_H | from the adapter's `CAN_H` |
| KF `IN/L` | CAN_L | from the adapter's `CAN_L` |
| KF `GND` / `VIN-` | Ground | from the adapter's `GND` |
| KF `VCC` / `VIN+` | 12–24 V input | from the adapter's `VCC`, or a fused 24 V branch on Scheme C |
| E-MOT `STEP` | gpio24 | `toolhead:__E_STEP_PIN__` |
| E-MOT `DIR` | gpio23 | `toolhead:__E_DIR_PIN__` (add `!` if reversed) |
| E-MOT `EN` | gpio29 | `toolhead:__E_ENABLE_PIN__` (add `!` if needed) |
| E-MOT `UART` | gpio25 | `toolhead:__E_UART_PIN__` for the TMC2209 |
| FAN0 | io13, 24 V | `toolhead:__PART_FAN_PIN__` |
| FAN1 | io14, 24 V | `toolhead:__HOTEND_FAN_PIN__` |
| Probe/servo 5-pin: `io22` + `GND` | GPIO with pull-up | `toolhead:__PROBE_PIN__` (`^toolhead:gpio22`) |
| Probe 3-pin: `24V / io19 / GND` | 24 V sensor input | not for the Omron switch |
| TEMP | io28 | unused — the thermistor is on the rear board |
| OUT (HEAT0) | io6 | unused — the hotend heater is on the rear board |
| ENDSTOP | io16, io17, io20 | available for future use |
| LIS2DW | CS gpio9, SCLK gpio10, MOSI gpio11, MISO gpio8 | onboard accelerometer, no wiring |

The board has an **onboard 120 Ω** terminator. Together with the adapter's it
gives exactly two — do not add a third.

### One board, three names

Mellow writes it as **Fly Tool-Lite CAN**, **Fly Lite**, and **Fly Tool-Lite KF
CAN** for the terminal version. It is one board: same pins, same 1 Mbps, same
120 Ω cap, same 12–24 V feed. The command line calls it **`tool-lite`**
(`--toolhead-board tool-lite`; `--mainboard tool-lite` reads its pin table).
The older spelling `flylite` still works.

When the toolhead wires go to the mainboard instead, give `--pin` the bare pin
name (`PROBE_PIN=PA3`) and the copy writes it without an MCU prefix. Do not keep
`[mcu toolhead]` plus mainboard pins for the same signals.

## Adapters

An adapter is needed only where something uses CAN, and one adapter serves the
whole chain. [Host setup](../docs/host-setup.md) installs and configures either.

### BTT U2C — USB-to-CAN, no power distribution

- USB-C to the host, CAN_H / CAN_L to every board.
- Power each CAN device **locally** from a fused 24 V branch, and bond its ground
  to the U2C's for one reference.
- Its 120 Ω terminator is selectable: enable it at the host end and put the second
  at the far end.

### Mellow FLY-UTOC-1

A USB-to-CAN adapter **with** power distribution: it feeds the carriage board
over the harness as well as carrying the bus.

| Connection | Carries | Notes |
|---|---|---|
| PSU1 → KF128 #1 | +24 V, GND | fuse this branch; pin order `VCC, GND, CAN_H, CAN_L` |
| KF128 #2 → Tool-Lite | +24 V, GND, CAN_H, CAN_L | match by label: the Tool-Lite order is `OUT/H, IN/L, GND, VCC/VIN+`. 20 AWG suits the power pair, ≥26 AWG twisted pair the CAN pair |
| PSU2 → heater board | +24 V, GND | fuse sized to the cable; the Hydra has its own 5 A heater fuse |
| heater board CAN header → UTOC-1 | CH, CL, GND | three wires only; leave the header's `+24V` and the UTOC-1's +5 V pin empty |

The Tool-Lite's 10 A heater output stays unused, so Mellow's 18 AWG harness
recommendation does not apply. The UTOC-1's **XH2.54-4P** sockets output 5 V on
one pin and cannot power the Tool-Lite, which needs 12–24 V: use the **KF128
screw terminals** for it. The XH socket is fine for the heater board's CAN link
as long as you use only CAN_H, CAN_L and GND.

Terminals for the U2C, the UTOC-1 and the carriage board are also in
[Host setup](../docs/host-setup.md#3-the-adapter-u2c-or-utoc-1).

## Power and fusing

- **Before the busbar:** one fuse or breaker between the supply and the +24 V
  busbar. It protects the feed wire and the busbar.
- **After the busbar:** one fuse per branch, close to the busbar. It protects the
  thinner branch wire and its board.
- Use a DC-rated fuse and holder for at least 32 V. A glass fuse sold for AC only
  can arc at 24 V.
- Two supplies on a retrofit: tie the **−24 V** rails with one reference wire,
  never the **+24 V** rails.

Each heater board's cable, fuse and current are on its own page:
[Hydra](../board-sets/pulsar3d-hydra/README.md#power-and-the-heater-fuse) and
[four Micro 4](../board-sets/mellow-micro4-x4/README.md#fusing-and-cable).

## Grounding and termination

### Grounding — pick one reference

- Either the CAN cable provides the common ground between the two supplies,
  **or** the two negatives are bonded at a single star point (frame or supply
  ground lug) — **not both**, or you create a ground loop.
- Ground cable shields at one end only.

### CAN termination

Exactly two 120 Ω resistors: the **source** end and the **last board** of the
chain. Every board between them has its terminator off. All nodes run at
1,000,000 baud.

| Reading across CAN_H and CAN_L, power off | Meaning |
|---|---|
| ~60 Ω | correct — two terminators |
| ~120 Ω | one terminator |
| ~40 Ω | three or more — remove one |

**Use one daisy chain.** Run one pair from the source through every board in
turn. A break at any board, or a pulled connector, stops every board behind it,
so service the chain with the power off. Do not run a star of separate branches
back to the source.

## Power-on sequence

1. Power the host first and let it boot.
2. Power the motion supply and the heater supply.
3. Check `ls /dev/serial/by-id/` and
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
4. Confirm one ID per CAN node, and write each one next to its board.
5. Only then energize heaters, watching `HEAT_STATUS` and `_TCH_POWER_STATUS`.

## References

- [Mellow FLY-UTOC-1 wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring)
- [Mellow FLY-UTOC-1 pin diagram](https://mellow-3d.github.io/fly-utoc_pins.html)
- [Mellow FLY-UTOC-1 termination](https://mellow-3d.github.io/fly-utoc_120r.html)
- [Pulsar3D Hydra hardware reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
- [Esoterical's CAN bus guide](https://canbus.esoterical.online/)

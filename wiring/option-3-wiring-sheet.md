# Option 3 wiring sheet — existing printer, four Micro 4 boards, Fly Tool-Lite CAN

This is the build called **Option 3**: the existing printer keeps its 24 V
power supply, four Mellow Fly Micro 4 boards heat the eight hotends, and a
Mellow Fly Tool-Lite CAN sits on the carriage. In the front-page
[six-combination table](../README.md#the-six-combinations) it is combination 6
(`--heater-board micro4 --toolhead-board tool-lite`).

**Status:** this is a wiring plan. Nothing has run on a printer yet. Meter
before you power on. All figures are at 24 V DC unless the table says AC.

This sheet uses one AC inlet module (C14, 10 A fuse, 16 A switch, 16 AWG
factory wires) and three AC bus bars: L, N and PE.

## 1. Mains side (AC)

### Inlet and bus bars

| Run | Wire | Fuse | Notes |
|---|---|---|---|
| C14 inlet → L, N, PE bus bars | 16 AWG | 10 A fuse in the inlet module | Keep the 10 A fuse. 16 AWG matches it. |
| L, N, PE bus bars | 3 bus bars, 4 positions each, 15 A or more, 250 V AC | — | One feed and three branches on each bar. Bond the PE bar to the frame. |
| Bus bar → existing printer PSU (L, N, PE) | 18 AWG for a 5 A fuse; 16 AWG for a 10 A fuse | 1.25 × the current on the PSU label | See the notes below the table. |
| Bus bar → added 24 V heater PSU, 360 W (L, N, PE) | 18 AWG | 5 A time-lag | The added PSU feeds the four Micro 4 boards only. |
| Bus bar → host 5 V PSU, 25 W (L, N, PE) | 18 AWG | 2 A time-lag | 5 V, 5 A supply for the Raspberry Pi. |
| PE bus bar → each PSU chassis and the frame | 16 AWG green/yellow | — | One bond per chassis. |

- **Inlet limit:** the 10 A fuse in the C14 module limits the whole printer.
  Keep the total continuous AC current at 8 A or less (about 960 W at 120 V).
  Do not fit a 15 A fuse: the inlet and its fuse holder are rated 10 A. A
  15 A fuse or 14 AWG wires do not raise that rating. For 15 A, use a C14
  inlet module marked 15 A 125 V AC with a 15 A fuse holder, plus 14 AWG
  wires and a 15 A (14 AWG) cord.
- **Existing printer PSU:** read the current on its label. Choose the branch
  fuse at 1.25 × that current. Example: a 250 W unit → 5 A fuse and 18 AWG; a
  350 W unit → 10 A fuse and 16 AWG. A supply without active PFC can draw
  about twice watts ÷ volts; the label current is the one to use.
- **Fuse position:** put each branch fuse close to its bus bar (within
  150 mm).
- **Switch:** the switch in the module is marked 16 A. Check that it also
  shows 250 V AC. Keep the fuse in the L line.
- **PE:** the C14 earth pin goes to the frame and the PE bus bar. Bond every
  PSU chassis to it.

### AC load budget (120 V, 60 Hz)

All three branches come from the same C14 inlet module with the 10 A fuse.
Plan for **8 A continuous or less**.

| Load | DC output | AC current at 120 V |
|---|---:|---:|
| Added 24 V PSU (four Micro 4 boards, 360 W) | 360 W | ~3.5 A |
| Existing printer PSU (motors, mainboard, frame fans) | 250–350 W | ~2.5–3.5 A |
| Host 5 V PSU (Raspberry Pi) | 25 W | ~0.25 A |
| **Total** | **~635–735 W** | **~6.2–7.2 A** |
| Limit: 10 A inlet fuse, 8 A continuous | — | **8 A max** |
| Headroom | — | **~0.8–1.8 A** |

- The AC currents above assume supplies with active PFC (~85 % efficiency).
  Check the current printed on each PSU label and add those numbers. Keep
  the sum at 8 A or less.
- A supply without active PFC draws more. For example, the Mean Well
  LRS-350-24 (24 V, 14.6 A) is marked 6.8 A at 115 V. If your added 360 W
  supply has no active PFC, its label current alone can be about 6.8 A, and
  the 10 A inlet will not carry the printer PSU as well. Use a supply with
  active PFC (or a 15 A inlet module).
- **DC bed heater:** if the existing printer PSU also feeds a 24 V bed heater
  (200–300 W), add ~2–3 A at 120 V. The total then reaches ~8–10 A and the
  10 A inlet is too small. Move the bed to its own circuit, or use a 15 A
  inlet module.
- **AC bed heater:** a 750 W bed adds ~6.3 A and a 1000 W bed adds ~8.3 A at
  120 V. Neither fits behind the 10 A inlet with the PSUs above. Put the bed
  on its own circuit, or use a 15 A inlet module (and a 20 A circuit for a
  1000 W bed with the rest).
- At 230 V, the same loads draw about half the current (~3.1–3.6 A total).

## 2. 24 V side (YUDX only)

The existing printer PSU stays on the printer side. The added 24 V PSU feeds
only the YUDX boards and carriage.

| Run | Wire | Fuse | Notes |
|---|---|---|---|
| Added PSU + → fuse block | 14 AWG, 0.5 m | 15 A DC-rated blade fuse (≥ 32 V DC), inline at the PSU + output | One feed. |
| Added PSU − → main V− lug | 14 AWG, 0.5 m | — | The single star point. |
| Main V− lug → existing printer PSU V− | 10–16 AWG, 0.5 m | — | One ground jumper, one point only. |
| Fuse block → each Micro 4 VIN+ / VIN− | 16 AWG, 0.5 m, 2 wires | 7.5 A or 10 A ATO/ATC per board | One way per board. |
| Fuse block → Tool-Lite 24 V (direct with a U2C, or KF128 #1 with a UTOC-1) | 20 AWG, 0.5–1.2 m | 3 A ATO/ATC | The Tool-Lite draws ~0.8–1.5 A. |
| Fuse block → USB hub (24 V input) | 18 AWG, 0.5 m | 5 A ATO/ATC | If the hub takes 5 V or 12 V, add a buck; do not feed it 24 V. |
| Fuse block → adapter 12–24 V input | 22 AWG, 0.5 m | 1 A ATO/ATC | UTOC-3 only; the UTOC-1 uses the 3 A branch, the U2C takes 5 V from USB. |

- **Fuse block:** 8-way ATO/ATC block, 12–32 V DC, LED indicator: 4 board
  ways + Tool-Lite + hub + adapter = 7 ways used, 1 spare. (With a 6-way
  block, use 4 ways for the boards and 2 for the hub and Tool-Lite; add a
  1 A inline fuse for the adapter.)
- **Board fuses:** 7.5 A or 10 A per Micro 4 board. Each board draws
  ~4.6–5.0 A with both heaters, fans and LEDs.
- **Scheduler:** the generated Micro 4 copy sets `max_ramping: 4`,
  `max_watts: 200` and `hard_watts: 220`. Two boards (four heaters, ~192 W)
  ramp together; the next boards wait. Do not size the PSU from the 445 W
  nameplate: the added PSU is **360 W / 15 A**.
- **Ground:** never parallel the +24 V outputs of the two 24 V PSUs. Bond
  the negatives at the main V− lug only.
- **Tool-Lite CAN:** 26 AWG or thicker twisted pair, 1.1–1.2 m. Two 120 Ω
  terminators only: the adapter (or mainboard CAN port) and the Tool-Lite's
  onboard one. Power off: measure ~60 Ω across CAN_H and CAN_L. Ground the
  shield at the adapter end only.
- **Host power alternative:** a 24 V → 5 V buck (≥ 5 A) from the fuse block
  (20 AWG input, 3 A fuse; 18 AWG 5 V output) replaces the 5 V PSU.

## 3. Wire and cable list

**Pins** = wires or connector pins in one item.

| Component | AWG | Pins | Qty |
|---|---:|---:|---:|
| C14 inlet → L, N, PE bus bars (feed), 0.3–0.5 m | 16 | 3 | 1 |
| Existing printer PSU AC branch (L, N, PE), fuse from its label | 18 (5 A) or 16 (10 A) | 3 | 1 |
| Added 24 V PSU AC branch (L, N, PE), 5 A fuse | 18 | 3 | 1 |
| Host 5 V PSU AC branch (L, N, PE), 2 A fuse | 18 | 3 | 1 |
| PE branch, bus bar to PSU chassis or frame | 16 | 1 | 4 |
| Added PSU + → fuse block, through 15 A fuse, 0.5 m | 14 | 1 | 1 |
| Added PSU − → main V− lug, 0.5 m | 14 | 1 | 1 |
| Ground jumper, added PSU V− → existing PSU V−, 0.5 m | 10–16 | 1 | 1 |
| Micro 4 board feed, VIN+ and VIN−, 0.5 m | 16 | 2 | 4 |
| Tool-Lite 24 V pair, 1.1–1.2 m | 20 | 2 | 1 |
| Tool-Lite CAN pair, twisted, 1.1–1.2 m | 26 or thicker | 2 | 1 |
| USB hub 24 V feed, 0.5 m | 18 | 2 | 1 |
| USB-to-CAN adapter 12–24 V feed, 0.5 m | 22 | 2 | 1 |
| Host 5 V PSU output → Pi, ≤ 0.5 m | 18 | 2 | 1 |
| Host 5 V buck input, 24 V, 0.5 m (alternative) | 20 | 2 | 1 |
| Host 5 V buck output, 5 V, ≤ 0.5 m (alternative) | 18 | 2 | 1 |
| Part-cooling blower leads, 0.3 m | 22–24 | 2 | 2 |
| Part-cooling Y lead, to Tool-Lite FAN0, 0.3 m | 22–24 | 2 | 1 |
| Hotend fan lead, to Tool-Lite FAN1, 0.3 m | 22–24 | 2 | 1 |
| Hotend heater leads, high-temperature, 1.0 m | 20 | 2 | 8 |
| Hotend thermistor leads, 1.0 m | 26 | 2 | 8 |
| Dock fan leads, 24 V, 0.8 m | 26 | 2 | 8 |
| Dock LED leads, 5 V / GND / data, 0.8 m | 26 | 3 | 8 |
| Extruder stepper cable, as supplied | — | 4 | 1 |
| Cartographer probe cable, as supplied | — | — | 1 |
| USB cables, board to hub, 0.5–1.5 m | — | 4 | 4 |
| USB cable, hub to host, 0.5–1.5 m | — | 4 | 1 |
| USB cable, adapter to host | — | 4 | 1 |

## 4. Fuses

| Fuse | Rating | Where | Wire |
|---|---|---|---|
| AC inlet | 10 A (built into the module) | C14 inlet | 16 AWG feed |
| AC branch: existing printer PSU | 1.25 × label current (5 A or 10 A typical) | L bus bar | 18 or 16 AWG |
| AC branch: added 24 V PSU | 5 A time-lag | L bus bar | 18 AWG |
| AC branch: host 5 V PSU | 2 A time-lag | L bus bar | 18 AWG |
| 24 V main | 15 A DC-rated blade fuse, ≥ 32 V DC | Added PSU + output | 14 AWG feed |
| Micro 4 boards | 7.5 A or 10 A ATO/ATC, one per board | Fuse block | 16 AWG |
| Tool-Lite 24 V | 3 A ATO/ATC | Fuse block | 20 AWG |
| USB hub 24 V | 5 A ATO/ATC | Fuse block | 18 AWG |
| USB-to-CAN adapter 12–24 V | 1 A ATO/ATC | Fuse block | 22 AWG |

## 5. Checks before power-on

- Power off: measure ~60 Ω across CAN_H and CAN_L.
- One ground point only: added PSU V− to existing PSU V− at the main V− lug.
  Never join the two +24 V outputs.
- Every 24 V branch has its own fuse at the fuse block; every AC branch has
  its own fuse at the L bus bar.
- The sum of the PSU label currents is 8 A or less (10 A inlet fuse).
- PE is bonded from the C14 earth pin to the frame, the PE bus bar and every
  PSU chassis.
- Check every Micro 4 pin against the board silkscreen and
  [the Micro 4 page](../board-sets/mellow-micro4-x4/README.md).

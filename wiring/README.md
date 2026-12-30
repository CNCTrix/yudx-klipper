# Wiring and power

The electrical side: how 24 V reaches each board, which cables run to the host,
and how the moving toolhead is wired. It applies to every heater way.

Two facts cover the whole page:

- **Every heater board is a USB device.** One Hydra, four Micro 4 boards, or your
  own output boards: each one gets its own fused 24 V branch and its own USB
  cable to the host (or to a USB 2.0 hub).
- **CAN appears in one place only: the Mellow Fly Tool-Lite on the carriage.**
  Nothing else in this package uses CAN, so there is no CAN chain, no bitrate to
  set and no terminator to count unless you fit that board.

Your heater board's own page has its pins and its fuse:

- [one Pulsar3D Hydra](../board-sets/pulsar3d-hydra/README.md)
- [four Mellow Fly Micro 4 boards](../board-sets/mellow-micro4-x4/README.md)
- [your own outputs](../mcu/README.md#your-own-heater-boards)

The `[mcu]` blocks themselves are in [MCU options](../mcu/README.md).

> **Nothing here has run on a printer yet.** Treat this page as a wiring plan,
> and meter before you power on.

## Before you wire

1. **Fuse every 24 V branch**, close to the busbar. A 25 A main fuse will not
   open for a 5 A branch fault.
2. **Use one ground reference.** With a Tool-Lite, either the CAN cable carries
   the ground between the two supplies, or the two negatives are bonded at one
   star point — never both. Ground a cable shield at one end only.
3. **With a Tool-Lite, measure about 60 Ω** across CAN_H and CAN_L with the power
   off. That is exactly two terminators on that one link.
4. **Run power as a star.** Each board gets its own fused 24 V pair from the
   busbar. Only the Tool-Lite's CAN pair goes board to board.
5. **Label both ends of every lead** with the board name, and write each ID on
   the board as you read it.

## What is wired where

| Part | Connection | What it owns |
|---|---|---|
| Host (Pi, CB1/CB2, CM4/CM5, Linux PC) | USB, plus one CAN link if a Tool-Lite is fitted | Klipper and Moonraker |
| Printer mainboard | USB to the host, own 24 V branch | X/Y/Z, endstops, bed, frame fans |
| Heater board (Hydra, four Micro 4, or your own) | USB to the host | eight hotend heaters, thermistors, dock fans |
| Carriage board — optional Fly Tool-Lite CAN | CAN, through an adapter or the mainboard's CAN port; 24 V from the printer supply | shared extruder stepper, two toolhead fans, Z probe |
| USB-to-CAN adapter — only with a Tool-Lite | USB to the host, CAN to that board | the one CAN link |

## The two schemes

The schemes differ in what sits on the carriage. The heater board is the same in
both: one USB cable, one fused 24 V branch.

### Scheme A — direct wiring, nothing on the carriage

```
host ──USB──> printer mainboard     (X/Y/Z, bed, endstops)
host ──USB──> heater board          (one path per board)

toolhead wires ──> printer mainboard pins   (direct umbilical)
```

Two MCU firmware builds: the mainboard and the heater board. There is no
`[mcu toolhead]`, no CAN device and no adapter. The seven toolhead signals are
mainboard pins.
`configure.py --build a` writes this scheme, or `--toolhead-board none`.

### Scheme B — Fly Tool-Lite CAN on the carriage

```
host ──USB──> printer mainboard
host ──USB──> heater board          (one path per board)
host ──USB──> U2C, UTOC-1 or UTOC-3 ──CAN──> Tool-Lite
```

The adapter exists for the Tool-Lite and nothing else. If your mainboard has its
own CAN port, that port takes the adapter's place: one CAN link from the
mainboard to the Tool-Lite, and no adapter at all.

24 V reaches the Tool-Lite in one of two ways: from the UTOC-1's KF128 power
terminal over the same four-wire harness, or from its own fused branch when a
U2C carries the bus.

```
UTOC-1 KF128 #1:  VCC (+24 V), GND          <- fused branch from the PSU
UTOC-1 KF128 #2:  VCC, GND, CAN_H, CAN_L    -> 4-wire harness -> Tool-Lite KF
                  VCC   -> VCC / VIN+     (20 AWG typical)
                  GND   -> GND / VIN-
                  CAN_H -> OUT/H          (twisted pair)
                  CAN_L -> IN/L           (twisted pair)

heater board 24 V input     <- its own fused branch
```

Why two supplies: the heaters are a large, switched load and the motion side is
not. Separate supplies, or separate fused branches of one large supply, stop a
heater surge from disturbing motion. **Never parallel the positive outputs of two
supplies.** Bond the negatives at one point only.

The two builds on [Pick your build](../docs/start.md) map onto
these schemes: build A is Scheme A, build B is Scheme B.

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
| KF `OUT/H` | CAN_H | from the adapter's or mainboard's `CAN_H` |
| KF `IN/L` | CAN_L | from the adapter's or mainboard's `CAN_L` |
| KF `GND` / `VIN-` | Ground | from the adapter's `GND`, or the same star point |
| KF `VCC` / `VIN+` | 12–24 V input | from a UTOC-1's power terminal, or a fused 24 V branch |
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

The board has an **onboard 120 Ω** terminator. Together with the adapter's, or
with the mainboard's, it gives exactly two — do not add a third.

### One board, three names

Mellow writes it as **Fly Tool-Lite CAN**, **Fly Lite**, and **Fly Tool-Lite KF
CAN** for the terminal version. It is one board: same pins, same 1 Mbps, same
120 Ω cap, same 12–24 V feed. The command line calls it **`tool-lite`**
(`--toolhead-board tool-lite`). Build B fills its seven pins from the built-in
Tool-Lite table automatically; `--mainboard tool-lite` names that table
explicitly. The older spellings `can`, `flylite` and `fly-lite` still work.

When the toolhead wires go to the mainboard instead, give `--pin` the bare pin
name (`PROBE_PIN=PA3`) and the copy writes it without an MCU prefix. Do not keep
`[mcu toolhead]` plus mainboard pins for the same signals.

## Adapters

An adapter is needed only when a Tool-Lite is fitted, and one adapter serves that
one board. [Host setup](../docs/host-setup.md) installs and configures any of the three.
A mainboard with its own CAN port needs no adapter at all.

### BTT U2C — USB-to-CAN, no power distribution

- USB-C to the host, CAN_H / CAN_L to the Tool-Lite.
- Power the Tool-Lite **locally** from a fused 24 V branch, and bond its ground
  to the U2C's for one reference.
- Its 120 Ω terminator is selectable: enable it at the host end and keep the
  Tool-Lite's on at the far end.

### Mellow FLY-UTOC-1

A USB-to-CAN adapter **with** power distribution: it feeds the carriage board
over the harness as well as carrying the bus.

| Connection | Carries | Notes |
|---|---|---|
| PSU1 → KF128 #1 | +24 V, GND | fuse this branch; pin order `VCC, GND, CAN_H, CAN_L` |
| KF128 #2 → Tool-Lite | +24 V, GND, CAN_H, CAN_L | match by label: the Tool-Lite order is `OUT/H, IN/L, GND, VCC/VIN+`. 20 AWG suits the power pair, ≥26 AWG twisted pair the CAN pair |

The Tool-Lite's 10 A heater output stays unused, so Mellow's 18 AWG harness
recommendation does not apply. The UTOC-1's **XH2.54-4P** sockets output 5 V on
one pin and cannot power the Tool-Lite, which needs 12–24 V: use the **KF128
screw terminals** for it.

### Mellow FLY-UTOC-3

Same USB-to-CAN job as the UTOC-1, with two extra USB-A ports. Unlike the
UTOC-1, it can also connect up to two STM32 boards that have no CAN transceiver.

- **Ports:** USB-C to the host, a 12–24 V and GND power input, and a CANBUS
  connector for boards with an onboard CAN transceiver, like the Tool-Lite.
- **Terminator:** the 120 Ω resistor on the main CAN bus is fixed and always on.
  Keep it and keep the Tool-Lite's terminator at the far end.
- **USB-A ports (CANBUS\*):** for STM32 boards without a CAN transceiver, on
  their USB data pins (PA11/PA12). The Tool-Lite does not use them. They are not
  a USB hub. Each port has a 120 Ω jumper and a +5 V jumper.
- **Cable:** Mellow asks for four wires: two signal wires at 26 AWG or thicker
  and two power wires at 18 AWG or thicker.
- **Firmware:** ships installed. Restoring it uses the DFU jumper and
  `dfu-util`. The host side needs only the `can0` file.
- **Power:** the 12–24 V input feeds the adapter. Check Mellow's pin diagram for
  your board before you power the Tool-Lite from any other socket.

Mellow's pages: [general
notes](https://mellow-3d.github.io/fly-utoc_general.html), [pin
diagram](https://mellow-3d.github.io/fly-utoc_pins.html),
[termination](https://mellow-3d.github.io/fly-utoc_120r.html), [host
configuration](https://mellow-3d.github.io/fly-utoc_klipper.html),
[firmware](https://mellow-3d.github.io/fly-utoc_firmware.html).

Terminals for the U2C, the UTOC-1, the UTOC-3 and the carriage board are also in
[Host setup](../docs/host-setup.md#3-the-adapter-u2c-utoc-1-or-utoc-3).

## Power distribution: bus bars, fusing, and wiring sizing

This section covers the complete 24 V power distribution for every component in
the build: Hydra, four Micro 4 boards, Fly Tool-Lite CAN board, USB-to-CAN
adapters, and USB hubs. Every component gets its own fused 24 V branch from a
bus bar star topology.

### Bus bar sizing (V+ and V-)

Run a **+24 V busbar** and a **−24 V busbar** as the central power distribution
points. Every board taps off the bus bars with its own fused lead — star topology,
no daisy-chaining board to board.

| Bus bar | Current rating | Wire gauge (PSU → bus bar) | Notes |
|---|---|---|---|
| +24 V feed | ≥ 40 A | 10 AWG | One feed from PSU main fuse |
| −24 V feed | ≥ 40 A | 10 AWG | Matched to +24 V feed |
| +24 V branch (per Micro 4) | 7.5–10 A | 16 AWG | Fused at 7.5 A or 10 A |
| +24 V branch (Hydra) | 5 A | 16 AWG | Fused at 5 A (factory) |
| +24 V branch (Tool-Lite CAN) | 1.5–3 A | 18 AWG | Fused at 3 A |
| +24 V branch (USB-to-CAN adapter) | 1 A | 22 AWG | Fused at 1 A |
| +24 V branch (USB hub, if powered) | 2–5 A | 18 AWG | Fused at 5 A |

- **Bus bar material:** tinned copper or brass, rated for at least 40 A continuous.
- **Bus bar slots:** one slot per branch (4 Micro 4 + 1 Hydra + 1 Tool-Lite + 1 USB hub = minimum 7 slots; use an 8-position or 12-position block for expansion).
- **Daisy-chaining is prohibited:** every board gets its own fused lead directly from the bus bar.
- **Wire gauge (branch):** sized for the branch fuse, not the load. 16 AWG for 7.5–10 A branches; 18 AWG for 3–5 A branches; 22 AWG for 1 A branches.

**Wire gauge note:** For short printer runs (under ~2 meters), ampacity is the limiting factor, not voltage drop. 16 AWG handles 10A easily at 24V DC. If you run cables longer than 2 meters, upsize one gauge to compensate for voltage drop (5% at 24V = 1.2V max).

### Fuse sizing per component

| Component | Fuse rating | Fuse location | Wire gauge (branch) |
|---|---|---|---|
| PSU main feed (before bus bar) | 25 A breaker or fuse | Before bus bar | 12–10 AWG |
| Micro 4 #1 (hotends 1+2) | 7.5 A or 10 A | After bus bar, per board | 16 AWG |
| Micro 4 #2 (hotends 3+4) | 7.5 A or 10 A | After bus bar, per board | 16 AWG |
| Micro 4 #3 (hotends 5+6) | 7.5 A or 10 A | After bus bar, per board | 16 AWG |
| Micro 4 #4 (hotends 7+8) | 7.5 A or 10 A | After bus bar, per board | 16 AWG |
| Hydra (all 8 heaters) | 5 A time-delay (factory) | On Hydra board | 14–16 AWG |
| Fly Tool-Lite CAN | 3 A | After bus bar, per board | 18–20 AWG |
| USB-to-CAN adapter (U2C) | 1 A | After bus bar | 22 AWG |
| USB hub (if powered) | 5 A | After bus bar | 18 AWG |

- **Fuse type:** DC-rated blade fuses or breakers, rated for at least 32 VDC. Never use AC-rated glass fuses on 24 V DC — they can arc.
- **Fuse placement:** as close to the bus bar as possible (within 6 inches / 150 mm).
- **Do not put fuses in the V−/ground path.** Keep ground common on the −24 V bus bar.

### Grounding strategy

#### Single ground reference

Use **one** ground reference for the entire build:

- **Two-supply retrofit:** bond the original PSU −24 V to the new PSU −24 V bus bar with a **ground jumper** (10–16 AWG or larger, single point). Do not bond at multiple points — that creates ground loops.
- **Single-supply new build:** all components share the PSU −24 V bus bar. No jumpers needed between supplies.

#### Ground paths per component

| Component | Ground connection |
|---|---|
| Host (Pi/CB1/CM5) | USB ground to each Micro 4; separate earth ground for the host itself |
| Micro 4 boards | −24 V bus bar + USB ground to host |
| Hydra | −24 V bus bar + USB ground to host |
| Fly Tool-Lite CAN | −24 V bus bar + CAN cable ground to adapter/mainboard |
| USB-to-CAN adapter | USB ground to host + CAN ground to Tool-Lite |
| USB hub | −24 V bus bar (if powered) + USB ground to host |
| Printer mainboard | −24 V bus bar + USB ground to host |

- **Shielded cables:** ground the shield at one end only (the host end).
- **CAN cable shield:** ground at the host/adapter end only.

### Component-specific wiring diagrams

#### Four Micro 4 board array (USB heater boards)

```
PSU +24 V ──[25 A main fuse]──> +24 V bus bar ──[7.5–10 A fuse per board]──> each Micro 4 VIN+
PSU −24 V ─────────────────────────> −24 V bus bar ────────────────────────> each Micro 4 VIN−

Host USB ── USB hub ── USB cable ──> each Micro 4 (data only; power from 24 V)
```

Each Micro 4 branch: 16 AWG, fused 7.5 A or 10 A at the bus bar.

#### Hydra single board (USB heater board)

```
PSU +24 V ──[25 A main fuse]──> +24 V bus bar ──[5 A fuse]──> Hydra VIN+
PSU −24 V ─────────────────────────> −24 V bus bar ──────────> Hydra VIN−

Host USB ── USB cable ──> Hydra (data only; power from 24 V)
```

Hydra branch: 14–16 AWG, fused 5 A (factory fuse on board).

#### Fly Tool-Lite CAN board (USB-to-CAN adapter option B)

```
PSU +24 V ──[3 A fuse]──> +24 V bus bar ──> UTOC-1 KF128 #1 VCC
PSU −24 V ─────────────────────────> −24 V bus bar ─────────> UTOC-1 KF128 #1 GND

UTOC-1 KF128 #2: VCC/GND/CAN_H/CAN_L ── 4-wire harness ──> Tool-Lite KF

CAN_H ── twisted pair ──> Tool-Lite OUT/H
CAN_L ── twisted pair ──> Tool-Lite IN/L
CAN_GND ── (shared in harness) ──> Tool-Lite GND
```

Tool-Lite CAN branch: 18–20 AWG power pair, ≥26 AWG twisted pair for CAN, fused 3 A.

#### USB-to-CAN adapter options

**BTT U2C (USB-to-CAN, no power distribution):**
- USB-C to host (data only)
- CAN_H/CAN_L to Tool-Lite (≥26 AWG twisted pair)
- Tool-Lite powered locally from fused 24 V branch (3 A, 18–20 AWG)
- Bond Tool-Lite ground to U2C ground for one reference
- U2C's 120 Ω terminator: enable at host end

**Mellow FLY-UTOC-1 (USB-to-CAN with power distribution):**
- PSU +24 V → KF128 #1 (VCC, GND) → fused branch (3 A, 18–20 AWG)
- KF128 #2 → Tool-Lite (VCC, GND, CAN_H, CAN_L in one harness)
- Power pair: 20 AWG; CAN pair: ≥26 AWG twisted
- Use KF128 screw terminals (not XH2.54-4P, which outputs 5 V only)

#### USB hub for four Micro 4 boards

```
Host USB ── USB 2.0 hub ── USB cable ──> Micro 4 #1
                            └── USB cable ──> Micro 4 #2
                            └── USB cable ──> Micro 4 #3
                            └── USB cable ──> Micro 4 #4
```

- **Powered USB 2.0 hub** recommended (bus-powered works but adds no headroom)
- **No passive USB splitters** — one port per board
- **One USB cable per board** (USB-A to USB-C, 0.5–1.5 m, data cable not charge-only)
- **Hub power (if separate supply):** keep on same 24 V branch as boards
- **USB 2.0 limit:** 5 m per cable; four 1 m cables + short host cable well within limit

### Power-on sequence

1. Power the host first and let it boot.
2. Power the motion supply and the heater supply.
3. Check `ls /dev/serial/by-id/` for the USB boards, and — with a Tool-Lite —
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
4. Confirm one path per USB board and one UUID for the Tool-Lite, and write each
   one next to its board.
5. Only then energize heaters, watching `HEAT_STATUS` and `_TCH_POWER_STATUS`.

## PSU sizing: retrofit vs new build

### Heater board options and their power profiles

Two heater board choices are supported. Each has a different fuse topology and
concurrent-draw profile:

| Item | Four Mellow Fly Micro 4 (USB) | One Pulsar3D Hydra (USB) |
|---|---|---|
| Boards | 4 × RP2040, RP2040 | 1 × STM32F446 |
| Heater outputs | 2 per board (8 total) | 8 on one board |
| Heater fuse topology | One fuse per board (per pair of heaters) | One 5 A fuse for all eight |
| Heater fuse rating | 7.5 A or 10 A per board | 5 A time-delay, shared |
| Heater budget per board | ~96–100 W per pair (2 × 48 W) | ~120 W shared (all 8) |
| Concurrent ramping (scheduler) | All four pairs (up to 8 heaters, 400 W budget) | Max 2 heaters (100 W budget) |
| Dock fans | 24 V, on board FAN0/FAN1 | 5 V or 24 V, board selector |
| Dock LEDs | 2–4 SK6812 per board, on GPIO11 | 1 per output, PE0–PE7 |
| Board logic draw | ~1.5 W each, ~6 W total | ~5–8 W total |
| USB paths | 4 paths, one hub | 1 path |

### YUDX add-on loads (heater boards only, both options)

| Load | Power | Current at 24 V | Notes |
|---|---|---|---|
| 8 hotend heaters, 48 W each (nameplate, all on) | 384 W | 16.0 A | Same for both options |
| 8 dock axial fans (~0.08 A each) | ~15 W | ~0.6 A | Same for both options |
| 2–8 SK6812 RGBW LEDs (board 5 V ports) | ~1–3 W | ~0.04–0.1 A | Same for both options |
| 4 Micro 4 board logic | ~6 W | ~0.25 A | Micro 4 only |
| Hydra board logic | ~5–8 W | ~0.2–0.3 A | Hydra only |
| Tool-Lite CAN board | ~19–36 W | ~0.8–1.5 A | Only if carriage board fitted |
| **YUDX nameplate total** | **~427–445 W** | **~17.8–18.5 A** | Both options, all heaters on |
| **YUDX scheduler-limited concurrent (Hydra copy)** | **~96–120 W** | **~4–5 A** | Scheduler allows at most 2 heaters ramping |
| **YUDX scheduler-limited concurrent (Micro 4 copy)** | **up to ~384 W heaters; ~445 W with fans and Tool-Lite** | **up to ~16 A heaters; ~18.5 A total** | All four pairs can ramp together |

**The scheduler (`_TCH_HEAT_TICK` in `toolchanger/02_setup.cfg`) allows at most two
heaters ramping at once on the shipped Hydra copy (~96 W, 100 W soft / 115 W
hard). The generated Micro 4 copy sets `max_ramping: 8`, `max_watts: 400` and
`hard_watts: 420`, so all four pairs can ramp together (~384 W maximum heater
draw, about 4 A per board). Size your PSU for the nameplate total if all eight
heaters can run together; size for the concurrent draw only if you trust the
scheduler and want a smaller supply.**

---

### Scenario 1: Existing printer (retrofit YUDX onto current machine)

Your printer already has a PSU for its bed, motors, and frame fans. The YUDX
adds its own heater power on top. Measure your existing PSU's spare capacity
before deciding.

**Per-board fuse draw (Micro 4 option):** each board with both heaters on draws
~4.0–4.2 A at the heater level; with fans and LEDs ~4.6–5.0 A. Size each
board's branch fuse at **7.5 A or 10 A**.

**Hydra fuse draw:** all eight heaters share one 5 A fuse (~120 W total). Two
48 W heaters at full power draw 96 W (4 A) — inside the limit. Three would draw
144 W (6 A) and eventually open the fuse.

| Your situation | Recommended approach |
|---|---|
| Retrofit, existing PSU has spare 24 V capacity (~20 A+) | Feed YUDX boards from existing PSU on their own fused branches |
| Retrofit, existing PSU is at capacity | Add dedicated 24 V supply for YUDX heater boards; bond negatives at one star point |
| Retrofit, you will run all 8 heaters simultaneously | Size the dedicated supply at the nameplate (~445 W, ~18.5 A) |

**Never parallel the positive outputs of two supplies.** Bond negatives at one
point only.

---

### Scenario 2: New printer build (complete system with YUDX)

#### Bed heater type — AC vs DC (critical for PSU sizing)

Your bed heater type changes the 24 V PSU load dramatically:

| Bed heater type | Power source | Draws from 24 V PSU? | Typical power |
|---|---|---|---|
| **DC bed heater** (24 V PCB or silicone) | 24 V PSU | **Yes** | 200–300 W (8.3–12.5 A) |
| **AC bed heater** (mains 110/220 V, relay/SSR) | Mains AC | **No** | 0 A from 24 V PSU |

If your bed heater is AC mains-powered, subtract the entire bed heater load
(8.3–12.5 A at 24 V equivalent) from the 24 V PSU sizing below. The bed is
controlled by a relay or SSR on mains voltage, not by the 24 V system.

#### Option A: Four Micro 4 boards (recommended for new builds)

| Load | DC bed heater | AC bed heater |
|---|---|---|
| YUDX 8 hotend heaters (nameplate) | 384 W / 16.0 A | 384 W / 16.0 A |
| Bed heater (200–300 W typical) | 200–300 W / 8.3–12.5 A | 0 W / 0 A (mains) |
| Motors, frame fans, electronics | ~50–100 W / ~2–4 A | ~50–100 W / ~2–4 A |
| Tool-Lite CAN board | ~19–36 W / ~0.8–1.5 A | ~19–36 W / ~0.8–1.5 A |
| Micro 4 board logic | ~6 W / ~0.25 A | ~6 W / ~0.25 A |
| **Complete system total** | **~660–826 W / ~27.5–34.4 A** | **~459–526 W / ~19.1–21.9 A** |

**With DC bed heater:** Recommended PSU **800 W–1000 W at 24 V (33–42 A).**
If your bed heater is larger (e.g., 400 W), move up to 1000 W–1200 W.

**With AC bed heater:** Recommended PSU **500 W–600 W at 24 V (21–25 A).**
The 24 V PSU only needs to cover YUDX heaters + motors + electronics, not the bed.

#### Option B: One Pulsar3D Hydra

| Load | DC bed heater | AC bed heater |
|---|---|---|
| YUDX 8 hotend heaters (nameplate, shared 5 A fuse) | 384 W / 16.0 A | 384 W / 16.0 A |
| Bed heater (200–300 W typical) | 200–300 W / 8.3–12.5 A | 0 W / 0 A (mains) |
| Motors, frame fans, electronics | ~50–100 W / ~2–4 A | ~50–100 W / ~2–4 A |
| Tool-Lite CAN board | ~19–36 W / ~0.8–1.5 A | ~19–36 W / ~0.8–1.5 A |
| Hydra board logic | ~5–8 W / ~0.2–0.3 A | ~5–8 W / ~0.2–0.3 A |
| **Complete system total** | **~659–818 W / ~27.4–34.1 A** | **~458–518 W / ~19.1–21.6 A** |

**With DC bed heater:** Recommended PSU **800 W–1000 W at 24 V (33–42 A).**
Same as Micro 4 option; the Hydra shares the same heater load, just on one fuse
instead of four.

**With AC bed heater:** Recommended PSU **500 W–600 W at 24 V (21–25 A).**

#### How to choose

| Your situation | Recommended PSU |
|---|---|
| Retrofit, existing PSU has spare 24 V capacity | Use existing PSU; add YUDX boards on fused branches |
| Retrofit, existing PSU is at capacity | Add dedicated 24 V supply for YUDX boards; bond negatives |
| New build, DC bed heater (200–300 W) | 800 W–1000 W, 24 V |
| New build, DC bed heater (400 W+) | 1000 W–1200 W, 24 V |
| New build, AC bed heater (mains-powered) | 500 W–600 W, 24 V |
| New build, you will run all 8 heaters simultaneously | Size at the top of the range; do not rely on the scheduler alone |

---

### Important rules

- **Never parallel the positive outputs of two supplies.** Bond negatives at
  one point only.
- **Every 24 V branch is fused** — one 25 A main before the busbar, one 7.5 A
  or 10 A per Micro 4 board after it, or one 5 A time-delay fuse for all eight
  Hydra heaters.
- **Measure before you trust.** After the first power-on, run
  `_TCH_POWER_STATUS` with all used tools at target temperature and confirm the
  measured total matches your PSU sizing assumptions. The scheduler estimates
  draw from PWM duty cycle; a clamp meter on the live feed gives the real number
  (optional but suggested — skip it if you trust the scheduler estimate and stay
  under your fuse rating).
- **The scheduler is a helper, not a fuse.** It limits concurrent ramps to stay
  under `variable_max_watts` (100 W on Hydra and own, 400 W in the generated
  Micro 4 copy), but it does not replace physical fusing. Size fuses and PSU for
  the nameplate, not the scheduler.

---

### Single 15A AC circuit — wall outlet limit

A standard 15A AC wall circuit = **1800W max input** at 120V. With PSU
efficiency (~85–90%), you get roughly **1530–1620W DC output** usable. Every
component in the YUDX build draws from this single circuit. This is usually
plenty — the constraint is rarely the wall circuit, it's the 24V PSU and branch
fuses.

#### Per-component power draw (24V DC side)

| Component | What it runs | Power | Current at 24V | Fuse |
|---|---|---|---|---|
| **Micro 4 board #1** (2 hotends) | 2 × 48W heaters + 2 fans + 2–4 LEDs | ~96W heaters + ~15W fans + ~1–3W LEDs = **~112–114W** | **~4.7–4.8A** | 7.5A or 10A |
| **Micro 4 board #2** (2 hotends) | same as #1 | **~112–114W** | **~4.7–4.8A** | 7.5A or 10A |
| **Micro 4 board #3** (2 hotends) | same as #1 | **~112–114W** | **~4.7–4.8A** | 7.5A or 10A |
| **Micro 4 board #4** (2 hotends) | same as #1 | **~112–114W** | **~4.7–4.8A** | 7.5A or 10A |
| **Hydra** (all 8 hotends) | 8 × 48W heaters + dock fans + dock LEDs | **~384–400W** | **~16.0–16.7A** | 5A factory (shared) |
| **Fly Tool-Lite CAN** | extruder motor + parts fan + hotend fan + Omron switch | **~19–36W** | **~0.8–1.5A** | 3A |
| **USB-to-CAN adapter (U2C)** | pass-through, no power distribution | **~2–5W** | **~0.1–0.2A** | 1A |
| **USB-to-CAN adapter (UTOC-1)** | pass-through + power distribution | **~2–5W + Tool-Lite power** | **~0.1–0.2A** | 1A (adapter only) |
| **Powered USB hub** (if separate supply) | hub electronics only | **~5–10W** | **~0.2–0.4A** | 5A |
| **Motors, frame fans, electronics** | printer mainboard XY/Z/bed fans | **~50–100W** | **~2–4A** | mainboard fuse |
| **Bed heater (DC 24V)** | mains or 24V | **200–300W** | **8.3–12.5A** | bed PSU fuse |
| **Bed heater (AC mains)** | relay/SSR on mains | **0W from 24V** | **0A** | mains circuit |

#### Component wiring details

**Fly Tool-Lite CAN — what it actually powers:**
- Extruder stepper motor (TMC2209, gpio24/23/29/25)
- Parts cooling fan 5020 (gpio13, 24V)
- Hotend/heatbreak fan 2510 (gpio14, 24V)
- Omron D2F-01 microswitch (gpio22, probe input, normally closed)
- Heater (gpio6) and thermistor (gpio28) stay **unused** — heaters are on the rear board

**USB-to-CAN adapter — U2C vs UTOC-1:**

| Adapter | Power distribution? | Tool-Lite power source |
|---|---|---|
| **BTT U2C** | Pass-through only. USB-C to host, CAN_H/CAN_L to Tool-Lite. | Tool-Lite powered locally from fused 24V branch (3A, 18–20AWG) |
| **Mellow FLY-UTOC-1** | Pass-through + power distribution. KF128 screw terminals feed Tool-Lite over the 4-wire harness. | Tool-Lite powered via UTOC-1 KF128 #1 (VCC/GND from fused 24V branch) |

The UTOC-1's XH2.54-4P sockets output 5V only — **cannot** power the Tool-Lite (needs 12–24V). Use the KF128 screw terminals for Tool-Lite power.

**Powered USB hub — jack wiring:**
Most powered USB hubs have a DC barrel jack (typically 5V or 12V input). If you're wiring the hub into your 24V PSU:
- **Do not wire 24V directly into a 5V or 12V hub jack.** You'll destroy the hub.
- Use a **24V-to-hub-voltage buck converter** (e.g., 24V→5V or 24V→12V) rated for at least 5A, OR
- Use a bus-powered hub (no separate jack needed) — each Micro 4 draws almost nothing from USB 5V since each board runs from its own 24V input.
- If the hub has a 12V jack, use a 24V→12V buck converter. If 5V, use 24V→5V.
- Bond the buck converter ground to the −24V bus bar star point.

#### Retrofit vs new build — single 15A AC circuit

**Retrofit (existing printer + YUDX):**
- Your existing PSU already powers bed, motors, frame fans. Measure its spare 24V capacity.
- If spare capacity ≥ ~20A: feed YUDX heater boards from existing PSU on their own fused branches. Bond negatives at one star point.
- If spare capacity < ~20A: add a dedicated 24V PSU for YUDX heater boards only. Bond negatives at one star point. **Never parallel +24V outputs.**
- The 15A AC circuit feeds both PSUs. Total AC draw = existing PSU draw + YUDX PSU draw. With AC bed heater, YUDX adds ~400W DC (~440W AC). With DC bed, YUDX adds ~800W DC (~890W AC). Either way, well under 15A (1800W).
- **With AC bed heater 750W–1000W:** adds another 6.3A–8.3A at 120V to the wall circuit. Total retrofit AC draw could reach ~10–13A at 120V — still under 15A but monitor other loads on the same circuit.

**New build (single PSU for everything):**
- One 24V PSU powers everything: YUDX heaters + bed (if DC) + motors + fans + electronics + Tool-Lite.
- **With AC bed heater:** 500W–600W 24V PSU is enough (bed on mains). Total AC draw ~600–700W without bed heater; **~1300–1700W with 750W–1000W AC bed heater** — still under 15A (1800W) but getting close with 1000W bed heater.
- **With DC bed heater (200–300W):** 800W–1000W 24V PSU. Total AC draw ~900–1100W. Still under 15A (1800W).
- **With DC bed heater (400W+):** 1000W–1200W 24V PSU. Total AC draw ~1100–1300W. Still under 15A but getting close — monitor.

**Key takeaway:** A single 15A AC circuit is sufficient for either Micro 4 or Hydra builds, with either AC or DC bed heater, as long as you size the 24V PSU correctly and don't run all 8 heaters simultaneously without the scheduler. The wall circuit is rarely the bottleneck — the branch fuses and PSU capacity are. **With a 1000W AC bed heater, you're at ~12.4A at 120V (83% of breaker) — avoid running other high-draw appliances on the same circuit during printing.**

---

### Universal AC Power Requirements — Worldwide

This section covers AC wall-outlet draw for **every** mains voltage and plug type you might encounter. All figures assume **85% PSU efficiency** (conservative) — AC draw = DC draw ÷ 0.85, then AC current = AC watts ÷ AC voltage.

---

#### Per-Component AC Draw (Building Blocks)

| Component | Power Draw | Current at 120V | Current at 240V | Notes |
|-----------|------------|-----------------|-----------------|-------|
| Micro-4 board ×4 (2 hotends + 2 fans + 2–4 LEDs each) | ~450W | ~3.5A | **1.8A** | All 4 boards running heaters |
| Hydra board (8 hotends + fans + LEDs) | ~400W | ~3.3A | **1.7A** | Single board, all 8 heaters |
| DC bed heater (200W) | 200W | 1.7A | 0.8A | Runs from 24V PSU |
| DC bed heater (300W) | 300W | 2.5A | 1.3A | Runs from 24V PSU |
| DC bed heater (400W+) | 400W | 3.3A | 1.7A | Runs from 24V PSU |
| AC bed heater 750W (mains) | 750W | 6.3A | 3.1A | Runs directly from wall |
| AC bed heater 1000W (mains) | 1000W | 8.3A | 4.2A | Runs directly from wall |
| Fly Tool-Lite CAN board | ~25W | 0.2A | 0.1A | CAN bus toolhead board |
| USB-to-CAN adapter (U2C / UTOC-1) | ~4W | 0.03A | 0.02A | Pass-through / power distribution |
| Powered USB hub | ~8W | 0.07A | 0.03A | Hub electronics only |
| Motors, frame fans, electronics | ~80W | 0.7A | 0.3A | Mainboard + stepper drivers |
| Host PC (Raspberry Pi 5) | 10W | 0.08A | 0.04A | Idle to light load |
| Host PC (full desktop PC) | 200W | 1.7A | 0.8A | Depends on CPU/GPU load |
| LED strip lighting (5m) | 15W | 0.13A | 0.06A | Addressable RGB |
| LED panel / room light | 60W | 0.5A | 0.25A | Depends on brightness |
| Chamber heater (small) | 300W | 2.5A | 1.3A | Heats build chamber for ABS/ASA |
| Chamber heater (large) | 600W | 5.0A | 2.5A | Larger enclosure, higher temps |
| Air scrubber / fume extractor | 100W | 0.8A | 0.4A | HEPA/carbon filter with fan |
| UV-C sterilizer lamp | 30W | 0.25A | 0.13A | Germicidal lamp |

---

#### Complete System Scenarios — All Voltages, All Combinations

**How to read:** Each row shows total AC current draw. If your total draw exceeds **~12A at 120V** (~80% of a 15A breaker), upgrade to 20A. At 230V/240V, almost everything fits on a standard 10A or 16A circuit.

| # | Scenario | Total AC Draw | **120V / 60Hz** | **240V / 60Hz** (NA shop) | **230V / 50Hz** (EU) | **240V / 50Hz** (UK/AU) | Circuit Needed |
|---|----------|---------------|-----------------|---------------------------|----------------------|----------------------|----------------|
| 1 | Micro-4 ×4 + DC bed heater 200W | ~972W | **8.1A** | **4.1A** | **4.2A** | **4.1A** | 15A ✅ |
| 2 | Micro-4 ×4 + DC bed heater 400W | ~1082W | **9.0A** | **4.5A** | **4.7A** | **4.5A** | 15A ✅ |
| 3 | Micro-4 ×4 + AC bed heater 750W | ~1232W | **10.3A** | **5.1A** | **5.4A** | **5.1A** | 15A ✅ |
| 4 | Micro-4 ×4 + AC bed heater 1000W | ~1482W | **12.4A** | **6.2A** | **6.4A** | **6.2A** | 15A ✅ |
| 5 | Hydra + DC bed heater 200W | ~962W | **8.0A** | **4.0A** | **4.2A** | **4.0A** | 15A ✅ |
| 6 | Hydra + DC bed heater 400W | ~1080W | **9.0A** | **4.5A** | **4.7A** | **4.5A** | 15A ✅ |
| 7 | Hydra + AC bed heater 750W | ~1222W | **10.2A** | **5.1A** | **5.3A** | **5.1A** | 15A ✅ |
| 8 | Hydra + AC bed heater 1000W | ~1472W | **12.3A** | **6.1A** | **6.4A** | **6.1A** | 15A ✅ |

#### Add-On Loads (Add to Any Scenario Above)

| Additional Load | Power | Current at 120V | Current at 240V | Circuit Impact |
|-----------------|-------|-----------------|-----------------|----------------|
| LED strip lighting (5m) | 15W | 0.13A | 0.06A | Negligible |
| LED panel / room light | 60W | 0.5A | 0.25A | Minor |
| Chamber heater (small) | 300W | 2.5A | 1.3A | Noticeable |
| Chamber heater (large) | 600W | 5.0A | 2.5A | Significant |
| Air scrubber / fume extractor | 100W | 0.8A | 0.4A | Minor |
| Host PC (full desktop) | 300W | 2.5A | 1.3A | Noticeable |
| Monitor / display | 60W | 0.5A | 0.25A | Minor |

---

#### Complete System Scenarios — With Additional Loads

| Scenario | Total AC Draw | **120V / 60Hz** | **240V / 60Hz** | **230V / 50Hz** | **240V / 50Hz** | Circuit Needed |
|----------|---------------|-----------------|-----------------|-----------------|-----------------|----------------|
| Micro-4 ×4 + DC bed heater 400W + LED strip | ~1097W | **9.1A** | **4.6A** | **4.8A** | **4.6A** | 15A ✅ |
| Micro-4 ×4 + DC bed heater 400W + chamber heater 300W | ~1382W | **11.5A** | **5.8A** | **6.0A** | **5.8A** | 15A ✅ |
| Micro-4 ×4 + AC bed heater 1000W + LED strip | ~1497W | **12.5A** | **6.2A** | **6.5A** | **6.2A** | 15A ✅ |
| Micro-4 ×4 + AC bed heater 1000W + chamber heater 300W | ~1529W | **12.7A** | **6.4A** | **6.6A** | **6.4A** | 15A ✅ |
| Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W | ~1822W | **15.2A** | **7.6A** | **7.9A** | **7.6A** | **20A required** |
| Micro-4 ×4 + AC bed heater 1000W + air scrubber 100W | ~1582W | **13.2A** | **6.6A** | **6.9A** | **6.6A** | 15A ✅ |
| Micro-4 ×4 + AC bed heater 1000W + chamber heater 300W + desktop PC | ~1829W | **15.2A** | **7.6A** | **7.9A** | **7.6A** | **20A required** |
| Hydra + AC bed heater 1000W + chamber heater 300W | ~1529W | **12.7A** | **6.4A** | **6.6A** | **6.4A** | 15A ✅ |
| Hydra + AC bed heater 1000W + chamber heater 600W | ~1822W | **15.2A** | **7.6A** | **7.9A** | **7.6A** | **20A required** |
| Hydra + AC bed heater 1000W + chamber heater 600W + desktop PC | ~2122W | **17.7A** | **8.9A** | **9.2A** | **8.9A** | **20A required** |

---

#### Circuit Breaker Headroom — When You Need 15A vs 20A

| Circuit Rating | 120V AC Max | 240V 60Hz Max | 230V AC Max | Worst-case build at 120V | Worst-case build at 230V | Safe? |
|----------------|-------------|---------------|-------------|--------------------------|--------------------------|-------|
| 10A | 1200W | 2400W | 2300W | 9.0A (75% of breaker) | 4.7A (47% of breaker) | ✅ Yes |
| **15A** | **1800W** | **3600W** | **3450W** | **15.2A (101% of breaker)** | **7.9A (47% of breaker)** | ⚠️ Overload at worst case |
| 16A | 1920W | 3840W | 3680W | 15.2A (79% of breaker) | 7.9A (32% of breaker) | ✅ Yes |
| 20A | 2400W | 4800W | 4600W | 15.2A (63% of breaker) | 7.9A (24% of breaker) | ✅ Yes |
| 30A | 3600W | 7200W | 6900W | 17.7A (49% of breaker) | 9.2A (13% of breaker) | ✅ Yes |

**Worst case at 120V:** Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W + desktop PC 300W = **17.7A** (exceeds 15A)

**Worst case at 240V 60Hz:** Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W + desktop PC 300W = **8.9A** (well under 15A)

**Worst case at 230V/240V 50Hz:** Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W + desktop PC 300W = **9.2A** (well under 15A/16A)

---

#### When You Need a 20A Circuit (120V)

| Scenario | 120V AC Draw | 15A Circuit? | 20A Circuit? | Recommendation |
|----------|--------------|--------------|--------------|----------------|
| Micro-4 ×4 + DC bed heater (400W) | ~9.0A | ✅ Yes (60%) | ✅ Yes | 15A is fine |
| Micro-4 ×4 + AC bed heater 1000W | ~12.4A | ✅ Yes (83%) | ✅ Yes | 15A OK, but no other loads |
| Micro-4 ×4 + AC bed heater 1000W + chamber heater 300W | ~12.7A | ⚠️ Tight (85%) | ✅ Yes | Consider 20A |
| Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W | ~15.2A | ❌ No (101%) | ✅ Yes (76%) | **20A required** |
| Hydra + AC bed heater 1000W + chamber heater 600W | ~15.2A | ❌ No (101%) | ✅ Yes (76%) | **20A required** |
| Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W + desktop PC (300W) | ~17.7A | ❌ No (118%) | ⚠️ Tight (89%) | **20A required, monitor load** |

---

#### When You Need a Dedicated Circuit

If your total AC draw exceeds **~12.5A at 120V** (~83% of a 15A breaker), you should either:

1. **Upgrade to a 20A circuit** — most homes and shops can accommodate this; an electrician can install a 20A breaker and 12 AWG wiring.
2. **Split loads across circuits** — put the bed heater or chamber heater on a separate circuit from the printer electronics.
3. **Reduce concurrent loads** — don't run the chamber heater and bed heater at maximum simultaneously; use the scheduler to stagger heating.

#### Quick Reference: When Is 15A Enough vs 20A Required?

| Total AC Draw at 120V | 15A Circuit | 20A Circuit | Verdict |
|-----------------------|-------------|-------------|---------|
| Under 10A | ✅ Comfortable | ✅ Overkill | 15A is fine |
| 10A–12A | ✅ OK | ✅ Comfortable | 15A OK, monitor other loads |
| 12A–15A | ⚠️ Tight | ✅ Comfortable | Consider 20A |
| Over 15A | ❌ No | ✅ Yes | **20A required** |

---

#### Remember: 230V/240V 50Hz and 240V 60Hz Are Much Easier

At 230V/240V, the same wattage draws roughly **half the current** compared to 120V. A 10A circuit at 230V can handle ~2300W — more than double what a 15A circuit at 120V can handle. If you're building in Europe, UK, Australia, or most of the world, a standard 10A or 16A circuit is sufficient for almost any YUDX configuration.

| Voltage | Circuit Rating | Max Power | Worst-case build draw | Safe? |
|---------|---------------|-----------|----------------------|-------|
| 120V 60Hz | 15A | 1800W | 15.2A (Micro-4 + AC 1000W + chamber 600W) | ⚠️ Overload — use 20A |
| 230V 50Hz | 10A | 2300W | 7.9A | ✅ Yes |
| 240V 50Hz | 10A | 2400W | 7.6A | ✅ Yes |
| 240V 60Hz | 15A | 3600W | 7.6A | ✅ Yes |
| 240V 60Hz | 20A | 4800W | 7.6A | ✅ Yes |

**Bottom line:** A single 15A circuit at 120V handles most configurations — but if you pair a 1000W AC bed heater with a large chamber heater (600W) or a desktop PC, you will exceed 15A and need a 20A circuit. At 230V/240V 50Hz or 240V 60Hz, almost any combination fits on a standard 10A or 16A circuit.

### Additional Loads — LED Lighting, Chamber Heaters, Air Scrubbers, Etc.

Custom 3D printer builds often add loads beyond the printer itself. These are **not** part of the YUDX tool-changer, but they share the same 15A or 20A AC circuit. This table shows typical draw so you can size your circuit correctly.

| Additional Load | Typical Power | Current at 120V AC | Current at 230V AC | Notes |
|-----------------|---------------|--------------------|--------------------|-------|
| LED strip lighting (per meter) | 5–15 W | 0.04–0.13 A | 0.02–0.07 A | Addressable RGB strips vary widely |
| LED panel / room light | 10–60 W | 0.08–0.50 A | 0.04–0.26 A | Depends on brightness and size |
| Chamber heater (small, enclosed) | 100–300 W | 0.83–2.50 A | 0.43–1.30 A | Heats build chamber for ABS/ASA |
| Chamber heater (large, enclosed) | 300–600 W | 2.50–5.00 A | 1.30–2.60 A | Larger enclosures, higher temps |
| Air scrubber / fume extractor | 50–150 W | 0.42–1.25 A | 0.22–0.65 A | HEPA/carbon filter with fan |
| HEPA filter fan only | 20–60 W | 0.17–0.50 A | 0.09–0.26 A | Just the fan motor |
| UV-C sterilizer lamp | 20–40 W | 0.17–0.33 A | 0.09–0.17 A | Germicidal lamp |
| Additional case fans (each) | 2–10 W | 0.02–0.08 A | 0.01–0.04 A | 120mm case fan |
| Host PC (Raspberry Pi 5) | 5–15 W | 0.04–0.13 A | 0.02–0.07 A | Idle to under load |
| Host PC (full desktop PC) | 100–300 W | 0.83–2.50 A | 0.43–1.30 A | Depends on CPU/GPU load |
| Monitor / display | 20–60 W | 0.17–0.50 A | 0.09–0.26 A | Depends on size and type |

#### Complete System Scenarios — Including Additional Loads

| Scenario | DC Draw | AC Draw @ 85% | **120V / 60Hz** | **230V / 50Hz** | **240V / 50Hz** | Circuit Needed |
|----------|---------|---------------|-----------------|-----------------|-----------------|----------------|
| Micro-4 + DC bed heater + LED strip (5m) | ~830W | ~977W | **8.1A** | **4.2A** | **4.1A** | 15A ✅ |
| Micro-4 + DC bed heater + chamber heater (300W) | ~1126W | ~1325W | **11.0A** | **5.8A** | **5.5A** | 15A ✅ |
| Micro-4 + AC bed heater 1000W + LED strip (5m) | ~526W DC + 1000W AC + 15W | ~1497W | **12.5A** | **6.5A** | **6.2A** | 15A ✅ |
| Micro-4 + AC bed heater 1000W + chamber heater (300W) | ~526W DC + 1300W AC | ~1529W | **12.7A** | **6.6A** | **6.4A** | 15A ✅ |
| Micro-4 + AC bed heater 1000W + chamber heater (600W) | ~526W DC + 1600W AC | ~1822W | **15.2A** | **7.9A** | **7.6A** | **20A recommended** |
| Hydra + DC bed heater + chamber heater (300W) | ~1118W | ~1315W | **11.0A** | **5.7A** | **5.5A** | 15A ✅ |
| Hydra + AC bed heater 1000W + chamber heater (300W) | ~518W DC + 1300W AC | ~1529W | **12.7A** | **6.6A** | **6.4A** | 15A ✅ |
| Hydra + AC bed heater 1000W + chamber heater (600W) | ~518W DC + 1600W AC | ~1822W | **15.2A** | **7.9A** | **7.6A** | **20A recommended** |

#### When You Need a 20A Circuit

| Scenario | 120V AC Draw | 15A Breaker? | 20A Breaker? | Recommendation |
|----------|--------------|--------------|--------------|----------------|
| Micro-4 + DC bed heater (400W) | ~9.0A | ✅ Yes (60%) | ✅ Yes | 15A is fine |
| Micro-4 + AC bed heater 1000W | ~12.4A | ✅ Yes (83%) | ✅ Yes | 15A OK, but no other loads |
| Micro-4 + AC bed heater 1000W + chamber heater 300W | ~12.7A | ⚠️ Tight (85%) | ✅ Yes | Consider 20A |
| Micro-4 + AC bed heater 1000W + chamber heater 600W | ~15.2A | ❌ No (101%) | ✅ Yes (76%) | **20A required** |
| Hydra + AC bed heater 1000W + chamber heater 600W | ~15.2A | ❌ No (101%) | ✅ Yes (76%) | **20A required** |
| Micro-4 + AC bed heater 1000W + chamber heater 600W + desktop PC (300W) | ~17.7A | ❌ No (118%) | ⚠️ Tight (89%) | **20A required, monitor load** |

#### When You Need a Dedicated Circuit

If your total AC draw exceeds **~12.5A at 120V** (~83% of a 15A breaker), you should either:

1. **Upgrade to a 20A circuit** — most homes and shops can accommodate this; an electrician can install a 20A breaker and 12 AWG wiring.
2. **Split loads across circuits** — put the bed heater or chamber heater on a separate circuit from the printer electronics.
3. **Reduce concurrent loads** — don't run the chamber heater and bed heater at maximum simultaneously; use the scheduler to stagger heating.

#### Quick Reference: When Is 15A Enough?

| Total AC Draw | 120V Circuit | Verdict |
|---------------|--------------|---------|
| Under 10A | 15A | Comfortable, plenty of headroom |
| 10A–12A | 15A | OK, but monitor other loads |
| 12A–15A | 15A | Tight; avoid other appliances |
| Over 15A | **20A required** | Upgrade circuit or split loads |

#### Remember: 230V/240V 50Hz Is Much Easier

At 230V, the same wattage draws roughly half the current. A 10A circuit at 230V can handle ~2300W — more than double what a 15A circuit at 120V can handle. If you're building in Europe, UK, Australia, or most of the world, a standard 10A or 16A circuit is sufficient for almost any YUDX configuration short of running multiple 1000W heaters simultaneously.

## Grounding and termination

### Grounding — pick one reference

- Either the CAN cable provides the common ground between the two supplies,
  **or** the two negatives are bonded at a single star point (frame or supply
  ground lug) — **not both**, or you create a ground loop.
- Ground cable shields at one end only.
- Every USB heater board already has one reference to the host through its USB
  cable, so do not bond its 24 V negative anywhere else.

### CAN termination — one link only

Exactly two 120 Ω resistors on the Tool-Lite's link: the **source** end (the
adapter, or the mainboard's CAN port) and the Tool-Lite at the far end. All nodes
run at 1,000,000 baud.

| Reading across CAN_H and CAN_L, power off | Meaning |
|---|---|
| ~60 Ω | correct — two terminators |
| ~120 Ω | one terminator |
| ~40 Ω | three or more — remove one |

There is one pair from the source to the Tool-Lite, and no other CAN node to add
to it.

## References

- [Mellow FLY-UTOC-1 wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring)
- [Mellow FLY-UTOC-1 pin diagram](https://mellow-3d.github.io/fly-utoc_pins.html)
- [Mellow FLY-UTOC-1 termination](https://mellow-3d.github.io/fly-utoc_120r.html)
- [Pulsar3D Hydra hardware reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
- [Esoterical's CAN bus guide](https://canbus.esoterical.online/)

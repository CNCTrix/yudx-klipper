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
host ──USB──> U2C or UTOC-1 ──CAN──> Tool-Lite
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

The two builds on [Pick your build](../docs/start.md#the-two-builds) map onto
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
(`--toolhead-board tool-lite`; `--mainboard tool-lite` reads its pin table).
The older spellings `can`, `flylite` and `fly-lite` still work.

When the toolhead wires go to the mainboard instead, give `--pin` the bare pin
name (`PROBE_PIN=PA3`) and the copy writes it without an MCU prefix. Do not keep
`[mcu toolhead]` plus mainboard pins for the same signals.

## Adapters

An adapter is needed only when a Tool-Lite is fitted, and one adapter serves that
one board. [Host setup](../docs/host-setup.md) installs and configures either.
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
[four Micro 4](../board-sets/mellow-micro4-x4/README.md#fusing-and-cable), plus
your own boards in [MCU options](../mcu/README.md#your-own-heater-boards).

### 4-channel automotive fuse block

Use a **4-channel blade fuse block** on the +24 V busbar, one channel per Micro 4
board. It is rated to at least 32 VDC, which covers both 12 V and 24 V systems.

- **Feed:** one cable from the PSU +24 V to the fuse block input, sized for the
  combined current of all four channels (up to ~20 A if every board heated at
  once — use 12–14 AWG).
- **Outputs:** one fused output per channel, each going to one Micro 4 board
  (16 AWG per branch).
- **Fuse sizes:** start with 7.5 A per channel at 24 V. Measure each board's
  actual current with a clamp meter in series while both heaters are at target
  temperature, then move to the next standard size up (7.5 A → 10 A → 15 A) that
  does not nuisance-trip. Never bypass or replace a factory fuse.
- **Mounting:** secure the block so it cannot vibrate loose, and label each
  channel (`Micro 4 #1`, `#2`, `#3`, `#4`).

**Do not put fuses in the V−/ground path.** Keep ground common on the −24 V busbar.

### Bus bar wiring (V+ and V-)

Run a **+24 V busbar** and a **−24 V busbar** to all four Micro 4 boards. Tap each
board off the busbar with its own fused lead.

- **+24 V:** from the PSU → main fuse (25 A) → busbar → per-board fuse (7.5 A or
  10 A) → Micro 4 board VIN+.
- **−24 V:** from the PSU −24 V → busbar → each Micro 4 board VIN−.
- Every board shares the same busbar potentials; do not daisy-chain board to
  board — star each one from the busbar.

### Ground jumper for retrofit builds

If this is built on an existing printer, add a **ground jumper** from the
original PSU −24 V (or its ground lug) to the new PSU −24 V busbar, or directly
to the new −24 V busbar. This single bond keeps all 0 V references at the same
potential, which is critical for:

- CAN bus signal integrity (the Tool-Lite needs a common ground with the host
  adapter);
- preventing ground loops or floating grounds between the frame, original
  electronics, and the new Micro 4 boards.

Use a short, low-resistance jumper (10–16 AWG or larger depending on current)
connected at a single point to avoid ground loops.

### USB hub for four Micro 4 boards

Every Micro 4 is a USB device. Four boards need one USB 2.0 hub:

- **Use a powered USB 2.0 hub.** A bus-powered hub works because each board runs
  from its own 24 V input and draws almost nothing from the hub's 5 V, but a
  powered hub adds headroom if you add a fifth device.
- **Do not use a passive USB splitter.** Use a hub with separate downstream
  ports, one cable per board.
- **One USB cable per Micro 4** from the hub to the board. Each board appears as
  its own `/dev/serial/by-id/...` device.
- **Cable:** normal USB data cable (not charge-only), USB-A to USB-C, 0.5–1.5 m.
  Power off before plugging a board in — Mellow's own rules ask for it, and a
  board mid-flash is the one time a hot plug can cost the firmware.
- **Hub power:** if the hub has its own supply, keep it on the same 24 V branch
  as the boards so a single switch stops everything.

USB 2.0 sets 5 m as the limit for one cable. Four 1 m cables plus one short
cable to the host stay far inside it. Klipper talks to all four at once, and
their traffic is small.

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
| Concurrent ramping (scheduler) | Max 2 heaters across all boards | Max 2 heaters on the Hydra |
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
| **YUDX scheduler-limited concurrent** | **~96–120 W** | **~4–5 A** | Both options, scheduler limits 2 heaters ramping |

**The scheduler (`_TCH_HEAT_TICK` in `toolchanger/02_setup.cfg`) allows at most two
heaters ramping at once (~96 W). Size your PSU for the nameplate total if you
might ever run all eight heaters together; size for the concurrent draw only if
you trust the scheduler and want a smaller supply.**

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
  draw from PWM duty cycle; a clamp meter on the live feed gives the real number.
- **The scheduler is a helper, not a fuse.** It limits concurrent ramps to stay
  under `variable_max_watts` (default 100 W), but it does not replace physical
  fusing. Size fuses and PSU for the nameplate, not the scheduler.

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

## Power-on sequence

1. Power the host first and let it boot.
2. Power the motion supply and the heater supply.
3. Check `ls /dev/serial/by-id/` for the USB boards, and — with a Tool-Lite —
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
4. Confirm one path per USB board and one UUID for the Tool-Lite, and write each
   one next to its board.
5. Only then energize heaters, watching `HEAT_STATUS` and `_TCH_POWER_STATUS`.

## References

- [Mellow FLY-UTOC-1 wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring)
- [Mellow FLY-UTOC-1 pin diagram](https://mellow-3d.github.io/fly-utoc_pins.html)
- [Mellow FLY-UTOC-1 termination](https://mellow-3d.github.io/fly-utoc_120r.html)
- [Pulsar3D Hydra hardware reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
- [Esoterical's CAN bus guide](https://canbus.esoterical.online/)

# Power and CAN wiring — YUDX with Hydra, optional toolhead board

This folder documents how 24 V is distributed and how the CAN bus is wired.
It supplements the [MCU interface guide](../mcu/README.md), which covers
which `[mcu]` blocks to copy into the config.

**The toolhead MCU is optional.** The stock YUDX wires the shared extruder
stepper, hotend fan, part fan and Z probe directly to the printer mainboard —
that is the `mcu/direct.cfg.example` scheme. A CAN toolhead board such as the
Mellow Fly Lite is an upgrade that replaces those individual wires with a
four-wire harness; the Fly Lite fits in the YUDX rear cavity under the rear cap.
USB is only possible with a board that supports USB Klipper firmware — the Fly
Lite is CAN/RS232 and its Type-C port is for flashing, not runtime communication.

## What is wired on the moving toolhead

| Item | Config pin | Notes |
|---|---|---|
| Shared extruder stepper | `toolhead:__E_STEP_PIN__`, `__E_DIR_PIN__`, `__E_ENABLE_PIN__`, `toolhead:__E_UART_PIN__` | Onboard TMC2209 on the Fly Lite. The UART pin is used by the commented `[tmc2209 extruder]` example in `tool_0.cfg` — uncomment it to set run current |
| Part cooling fan | `toolhead:__PART_FAN_PIN__` | `[fan]` |
| Gantry hotend fan | `toolhead:__HOTEND_FAN_PIN__` | `[fan_generic hotend_fan]` |
| **Omron D2F-01 Z probe** | `toolhead:__PROBE_PIN__` | NC switch, pull-up (`^`), no inversion. Used for Z home, QGL/Z-tilt and bed mesh |
| 24 V power | Fly Lite XT30/KF input | Travels with CAN in the four-wire harness when using a UTOC |

The hotend heater and thermistor are **dock-side** on the Hydra
(`heater_pin: Hydra:...` in each `tool_N.cfg`), not on the toolhead board. Dock
fans and dock LEDs are also on the Hydra. Leave the Fly Lite's `HEAT0`/`TH0`
unconnected unless you deliberately move the hotend onto it.

---

## Scheme A — stock direct wiring (no toolhead board)

```
Pi  ──USB──> printer mainboard (motion MCU: X/Y/Z, bed, endstops)
Pi  ──USB──> Hydra                     (USB option)
                  or
Pi  ──USB──> BTT U2C / Mellow UTOC ──CAN──> Hydra   (CAN option)

Toolhead wires (stepper, hotend fan, part fan, probe)
    ──> printer mainboard pins          (direct umbilical)
```

- Delete `[mcu toolhead]` from `00_config.cfg` and re-pin the `toolhead:`
  references to mainboard pins — see [direct.cfg.example](../mcu/direct.cfg.example).
- Only **two** MCU firmwares are needed: mainboard and Hydra.
- No UTOC is needed unless you choose CAN for the Hydra.

---

## Scheme B — with Mellow Fly Lite + Mellow FLY-UTOC-1

```
PSU1 (24 V)
 ├── fused branch ──> printer mainboard  (+24 V / GND)
 └── fused branch ──> UTOC KF128 #1:  VCC(+24 V), GND

UTOC KF128 #2:  VCC, GND, CAN_H, CAN_L
          └── 4-wire harness ──> Fly Lite KF (order differs!)
                  UTOC VCC   ──> Fly Lite VCC / VIN+     (20 AWG typical)
                  UTOC GND   ──> Fly Lite GND / VIN-     (20 AWG typical)
                  UTOC CAN_H ──> Fly Lite OUT/H          (twisted pair)
                  UTOC CAN_L ──> Fly Lite IN/L           (twisted pair)

PSU2 (24 V)
 └── fused branch ──> Hydra 24 V main input

Hydra 4-pin CAN header ── 3-wire ──> UTOC
      CH (CAN_H) ──> CAN_H
      CL (CAN_L) ──> CAN_L
      GND        ──> GND        (+24 V pin on the header left unconnected)
```

**Why two supplies:** the Hydra heaters share a 5 A / ~120 W fuse and its
board input can draw up to 20.5 A; the motion side is a separate load. Keeping
them on separate supplies (or separate fused branches of one suitably large
supply) prevents heater current surges from affecting motion. Never parallel
the positive outputs of two separate supplies.

### What each connector does

| Connection | Carries | Notes |
|---|---|---|
| PSU1 → UTOC KF128 #1 | +24 V, GND | Fuse this branch. Pin order: `VCC, GND, CAN_H, CAN_L` |
| UTOC KF128 #2 → Fly Lite | +24 V, GND, CAN_H, CAN_L | Four wires, but **match by label, not by position**: UTOC order is `VCC, GND, CAN_H, CAN_L`; Fly Lite order is `OUT/H, IN/L, GND, VCC/VIN+`. **20 AWG** is ample for the power pair (the board only feeds the stepper and two fans, not the hotend); 22 AWG is fine for a short harness at low current. Use ≥26 AWG twisted pair for CAN. Step up to 18 AWG only if you later move the hotend heater onto the Fly Lite |
| PSU2 → Hydra | +24 V, GND | Fuse sized to the cable; Hydra has its own internal 5 A heater fuse |
| Hydra 4-pin CAN header → UTOC (XH2.54 or KF128 #1) | CH, CL, GND | Three wires only. Leave the Hydra header's `+24V` pin and the UTOC's +5 V pin unconnected |

On this package the Fly Lite's power pair only feeds the shared stepper and
the two fans — a few amps at most, typically far less. At 24 V, 20 AWG over a
1–2 m umbilical drops well under half a volt, so it is comfortably sized; 22
AWG is acceptable for a short harness. The CAN pair is differential signalling
and does not carry heater current, so ≥26 AWG twisted pair is plenty. The
Fly Lite's 10 A heater output stays unused, which is why the heavy 18 AWG
recommendation from Mellow's generic harness guidance does not apply here.

The UTOC's **XH2.54-4P** sockets output 5 V on one pin — they cannot power the
Fly Lite, which needs 12–24 V. Use the **KF128 screw terminals** for the
Fly Lite. The XH socket is fine for the Hydra CAN connection as long as you
only use CAN_H, CAN_L and GND.

You may land the Hydra's three wires in the same KF128 #1 that carries PSU1's
24 V: keep PSU1 on `VCC`, and share `GND`, `CAN_H` and `CAN_L` with the Hydra.
The terminal block accepts two wires per position.

### Hydra CAN header (board revision 1.2)

The Hydra's silkscreen (printed on the back of the PCB) labels its 4-pin CAN
header as:

| Pin | Meaning | Use here |
|---|---|---|
| `CH` | CAN_H | Connect to UTOC `CAN_H` |
| `CL` | CAN_L | Connect to UTOC `CAN_L` |
| `+24V` | Bus power | **Leave unconnected** — Hydra is powered through its main 24 V screw terminal |
| `GND` | Ground | Connect to the UTOC/common ground |

The board also has a separate large 24 V screw-terminal input for main power;
that is the one PSU2 feeds. Do not feed 24 V into both the screw terminal and
the CAN header. The other silkscreen labels (FAN0–FAN8, TH0–TH7, HE0–HE7,
PE9 for T0's heater, and the selectable 3.3 V / 5 V sensor headers) match the
pin names used in `toolchanger/00_config.cfg` and `tool_0.cfg`.

### Fly Lite CAN board pinout (from Mellow's board diagram)

| Connector / pin | Meaning | Use in this package |
|---|---|---|
| KF `OUT/H` | CAN_H | From UTOC `CAN_H` |
| KF `IN/L` | CAN_L | From UTOC `CAN_L` |
| KF `GND` / `VIN-` | Ground | From UTOC `GND` |
| KF `VCC` / `VIN+` | 12–24 V input | From UTOC `VCC` (24 V) |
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
the UTOC's always-on 120 Ω, that gives exactly two terminators — do not add a
third. Verify with the powered-off 60 Ω measurement below.

### Grounding — pick one reference

- Either the 3-wire Hydra CAN cable provides the common ground between PSU1
  and PSU2, **or** the two supply negatives are bonded at a single star point
  (frame or PSU ground lug) — **not both**, or you create a ground loop.
- Ground cable shields at one end only.

### CAN termination

The UTOC's 120 Ω resistor is **always enabled** and the Fly Lite CAN board has
an **onboard 120 Ω** resistor. That is exactly two terminators — the correct
setup. Do not add a third at the Hydra or anywhere else. With all power off,
measure across CAN_H and CAN_L:

| Reading | Meaning |
|---|---|
| ~60 Ω | Correct — two terminators |
| ~120 Ω | Only one terminator enabled |
| ~40 Ω | Three terminators — remove one |

All nodes must run at 1,000,000 baud.

### Fly Lite heater — important

In this package the eight hotend heaters and thermistors remain on the
**Hydra docks**. Leave the Fly Lite's `HEAT0` / `TH0` unconnected. If you move
a heater onto the Fly Lite you must also edit the matching `tool_N.cfg`
`heater_pin:` / `sensor_pin:` and redo the power budget.

---

## Using a BTT U2C instead of the UTOC-1

The U2C is a USB-to-CAN adapter **without the UTOC's power distribution**.
Wire it like this:

- USB-C from the U2C to the Pi.
- CAN_H / CAN_L from the U2C to the Hydra and (if fitted) the Fly Lite.
- Power each CAN device **locally** from a fused 24 V branch of its own supply
  (Fly Lite from the motion supply, Hydra from the heater supply).
- Bond the device grounds to the U2C ground for a common reference.
- The U2C has a selectable 120 Ω terminator — enable it at the host end and
  put the second at the far end, as above.

---

## Hydra over USB instead of CAN

You can power the Hydra from PSU2 and connect it by USB to the **host running
Klipper**:

- If the printer mainboard carries the host (CB1/CB2/CM4/CM5 on the board),
  plug the Hydra's USB into that host's USB port.
- If the host is a separate Raspberry Pi, plug the Hydra into the Pi — **not**
  into the mainboard, which is only an MCU in that case.

In USB mode the Hydra is not on the CAN bus, so only the Fly Lite (if fitted)
is a CAN node. No CAN termination is needed for the Hydra.

---

## Power-on sequence

1. Power the Pi / host first and let it boot.
2. Power PSU1 and PSU2.
3. Check `ls /dev/serial/by-id/` and
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
4. Confirm one UUID per CAN node; use the unplug-one-board trick in the main
   README to label them, and record them in your notes.
5. Only then energize heaters, watching `HEAT_STATUS` / `_TCH_POWER_STATUS`.

## References

- [Mellow FLY-UTOC wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring)
- [Mellow FLY-UTOC pin diagram](https://mellow-3d.github.io/fly-utoc_pins.html)
- [Mellow FLY-UTOC termination](https://mellow-3d.github.io/fly-utoc_120r.html)
- [Pulsar3D Hydra hardware reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)
- [Esoterical's CAN bus guide](https://canbus.esoterical.online/)

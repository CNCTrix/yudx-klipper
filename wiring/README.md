# Wiring and power

Every heater board gets its **own fused 24V branch** from a bus bar — star topology, never daisy-chain board to board. The Mellow Fly Tool-Lite CAN (if used) is the only CAN device; nothing else uses CAN.

## Before you wire (power off)

1. **Fuse every 24 V branch** close to the bus bar. A 25 A main fuse will not open for a 5 A branch fault.
2. **One ground reference.** Two negatives bonded at one star point — never both. Ground cable shields at one end only.
3. **Fly Tool-Lite:** measure ~60 Ω across CAN_H and CAN_L with power off — that means two 120 Ω terminators (one per end).
4. **Label both ends of every lead** with the board name.

## Per-board wiring

| Component | VIN+ fuse | Wire | Ground |
|-----------|-----------|------|--------|
| Each Micro-4 board | 7.5A or 10A | 16 AWG | Bus bar −24V |
| Hydra board | 5A (factory, shared) | 16 AWG | Bus bar −24V |
| Fly Tool-Lite CAN | 3A | 18 AWG | Bus bar −24V |
| USB-to-CAN adapter (U2C) | 1A | 22 AWG | USB ground to host |
| USB hub (if powered) | 5A | 18 AWG | Bus bar −24V |

## Bus bar wiring

```
PSU +24 V ──[25 A fuse]──> +24 V bus bar ──[per-board fuse]──> each board VIN+
PSU −24 V ────────────────────────> −24 V bus bar ───────────> each board VIN−
```

Every board gets its own fused lead from the bus bar. No daisy-chaining board to board.

## Two wiring schemes

### Scheme A — Direct wiring, nothing on the carriage

```
host ──USB──> mainboard    (X/Y/Z, bed, endstops)
host ──USB──> heater board  (one path per board)

toolhead wires ──> mainboard pins   (direct umbilical)
```

Seven wires run from the toolhead to mainboard pins: stepper step/dir/enable/UART, part fan, hotend fan, probe.

### Scheme B — Fly Tool-Lite CAN on the carriage

```
host ──USB──> mainboard
host ──USB──> heater board    (one path per board)
host ──USB──> U2C or UTOC-1 ──CAN──> Tool-Lite
```

**UTOC-1 wiring:** `KF128 #1: VCC (+24V), GND` from fused bus bar → `KF128 #2: VCC, GND, CAN_H, CAN_L` → Tool-Lite. Power pair: 20 AWG. CAN pair: ≥26 AWG twisted pair. Use KF128 screw terminals (not XH2.54-4P — that's 5V only).

---

## USB hub for four Micro-4 boards

- **Powered USB 2.0 hub** recommended (bus-powered works but adds no headroom)
- **No passive USB splitters** — one port per board
- **One USB cable per board:** USB-A to USB-C data cable, 0.5–1.5 m
- **Hub power:** keep on same 24V branch as the boards
- **USB 2.0 limit:** 5 m per cable — four 1 m cables plus short host cable is fine

---

## Power-on sequence

1. Power the host first.
2. Power the motion supply and heater supply.
3. Check `ls /dev/serial/by-id/` for USB boards, and `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` for the Tool-Lite.
4. Confirm one path per USB board and one UUID for the Tool-Lite.
5. **Only then** energize heaters, watching `HEAT_STATUS` and `_TCH_POWER_STATUS`.

## PSU sizing

| Build type | Recommended PSU |
|------------|-----------------|
| Micro-4 ×4 + DC bed heater | 800W–1000W at 24V |
| Micro-4 ×4 + AC bed heater (mains) | 500W–600W at 24V |
| Hydra + DC bed heater | 800W–1000W at 24V |
| Hydra + AC bed heater (mains) | 500W–600W at 24V |

Estimate: YUDX heaters alone draw ~400W (16A at 24V) if all eight run at once. Add bed, motors, fans, electronics.

## Single 15A AC circuit

A 15A AC circuit = 1800W max input. Worst case (Micro-4 ×4 + AC bed heater 1000W + chamber heater 600W) draws ~15.2A — **exceeds 15A**, use 20A. Most setups are well under 15A.

At 230V/240V 50Hz, almost any configuration fits on a standard 10A or 16A circuit.

---

## Grounding

**Single ground reference:**
- **Two supplies:** bond original PSU −24V to new PSU −24V bus bar with a **ground jumper** (10–16 AWG, single point). Never bond at multiple points — that's a ground loop.
- **Single supply:** all boards share the PSU −24V bus bar. No jumpers needed.

**Ground cable shields at one end only** (host end).

**Do not put fuses in the V−/ground path.** Keep ground common on the −24V bus bar.

---

## Power-on sequence

1. Power host first, let it boot.
2. Power motion supply and heater supply.
3. Check `ls /dev/serial/by-id/` for USB boards, and `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` for Tool-Lite.
4. Confirm one path per USB board and one UUID for Tool-Lite.
5. **Only then** energize heaters, watching `HEAT_STATUS` and `_TCH_POWER_STATUS`.

---

## References

- [Mellow FLY-UTOC-1 wiring](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-utoc/wiring)
- [Pulsar3D Hydra hardware reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md)

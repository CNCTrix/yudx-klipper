# MCU interfaces and firmware

## CAN, USB, mixed, or direct — choose one

The firmware decides the interface at build time, so the config alone is not
enough. Pick one option and copy its `[mcu]` blocks into
`toolchanger/00_config.cfg`, replacing the CAN blocks there (for the direct
umbilical, delete `[mcu toolhead]` instead):

- **[CAN only](../mcu/canbus.cfg.example)** — both boards on `can0` via BTT U2C or Mellow FLY-UTOC-1; thin moving harness.
- **[USB only](../mcu/usb.cfg.example)** — both boards on `/dev/serial/by-id/`; simplest wiring. The toolhead board has to be one whose vendor ships USB firmware. The Tool-Lite is not: it has CAN firmware only.
- **[Mixed CAN + USB](../mcu/mixed.cfg.example)** — one board on each bus. The arrangement for the Tool-Lite is the frame-mounted Hydra on USB and the moving toolhead board on CAN, which is build C on [Pick your build](start.md#the-four-builds).
- **[Direct umbilical](../mcu/direct.cfg.example)** — no toolhead board: the shared extruder stepper, both toolhead fans and the Z probe are wired to the printer mainboard through the umbilical.

[mcu/README.md](../mcu/README.md) has the UUID lookup and the exact blocks.
[wiring/README.md](../wiring/README.md) has the power, USB and CAN routing.

CAN keeps the moving harness thin and needs 120 Ω at its two ends. USB needs one
cable per board and no termination, so the `[mcu]` line reads
`serial: /dev/serial/by-id/...` instead of `canbus_uuid:`.

`configure.py --interface can|usb|mixed|direct` writes the blocks for the option
you pick; the same four blocks are in `mcu/` if you would rather paste them.
`00_config.cfg` ships with the CAN blocks active. Do not leave a CAN and a USB
block for the same board active at once. All other files are
communication-agnostic.

### Pins when the wiring changes

The seven toolhead pins (`E_STEP`, `E_DIR`, `E_ENABLE`, `E_UART`, `PART_FAN`,
`HOTEND_FAN`, `PROBE`) mean the same signal in every build; only the board they
belong to changes. Give `--pin` the pin **without an MCU prefix** and the wiring
decides the rest:

| Build | `--pin PROBE_PIN=PA3` is written as | Where the pin is |
|---|---|---|
| A — direct umbilical | `pin: ^PA3` | printer mainboard, bare name |
| B, C, D — toolhead board | `pin: ^toolhead:PA3` | the `[mcu toolhead]` board |

A prefix you type anyway (`toolhead:PA3`) is stripped rather than doubled. On a
build with a toolhead board the Hydra keeps its own pins (`Hydra:PE9` for the
heaters), so nothing about the heater board changes with this choice.

## Two part-cooling blowers, one speed

The YUDX head takes two part-cooling blowers, and they must run at the same
speed. A pair of 5015s draws about 0.4 A at 24 V; toolhead fan outputs are
usually rated 1 A.

- **One output (`--part-fans 1`, default)** — both blowers in parallel on
  `PART_FAN_PIN`; `[fan]` drives them as one, so the wiring sets equal speed.
- **Two outputs (`--part-fans 2`)** — each on its own socket, plus
  `--pin PART_FAN2_PIN=...`. A `[multi_pin]` makes one `M106` move both. Both
  pins must be on the same board, or their PWM edges are queued apart and the
  fans drift a fraction of a cycle — audible, harmless.

Either way the slicer keeps sending `M106`/`M107`. Socket count is the limit: a
**Tool-Lite has two controllable fan outputs** and the heatsink fan takes one,
so it carries one part-cooling output — parallel there, or the second on the
mainboard (`--part-fans 2` says so on the sheet). Direct wiring with three spare
fan outputs (one PWM) has no such limit.

> The YUDX itself has no firmware — the tool heads are passive. The only
> "conversion" from RepRapFirmware is replacing the RRF `tfree/tpost` files
> with these Klipper macros. The Hydra is a **native Klipper** board.

## ⚠️ Read before starting Klipper

1. **Replace every `__PLACEHOLDER__` token** with a real pin, UUID or USB ID.
   They are invalid on purpose, so Klipper refuses to boot until all are real —
   that is a safety feature. `Hydra:...` pins come from Pulsar3D's
   `Hydra_example.cfg`: a known-good start, still check it against your board
   revision and wiring before power.
2. **All hotends on the Hydra share one 5 A heater fuse (~120 W aggregate).**
   Pulsar3D records a **700 W (29.2 A at 24 V)** development test of the PCB,
   which is **not a continuous rating** and exceeds the board's 20.5 A input
   limit. The 5 A time-delay fuse governs: brief overloads may pass, a
   sustained one opens it.

   Two 48 W heaters at full PWM draw 96 W (4 A), inside the limit; three would
   draw 144 W (6 A) and eventually blow the fuse. `max_power` is a per-heater
   PWM cap and cannot enforce a shared budget, so the package ships
   `max_power: 1.0` plus a **power-aware scheduler** (`_TCH_HEAT_TICK` in
   `02_setup.cfg`): it starts a queued heater only while the estimate stays
   under `variable_max_watts` (100 W), at most two ramps, and holds used tools
   at standby (170 °C) between passes. Do not raise `variable_max_watts` or heat
   outside the scheduler without confirming the 120 W figure with Pulsar3D.
   Never bypass or replace the factory fuse.
3. The gear open/close is **E-moves** on the shared stepper, and those are
   mechanical, so every extruder ships with `min_extrude_temp: 0`: the latch
   works cold, and the JIT preheater keeps the incoming tool hot.
4. Hall sensors / dock switches are **not implemented**. The placeholders are
   commented out in `tool_N.cfg` and `optional/`, and the design prefers Omron
   D2F-01 switches for any future tool-presence detection.

## Firmware reminder

The blocks themselves are in [mcu/README.md](../mcu/README.md).

### CAN firmware
- **Hydra:** STM32F446, 32 KiB offset, 8 MHz crystal, CAN on PB8/PB9 at
  1,000,000 baud. Katapult first, then Klipper with `flashtool.py`.
- **Toolhead board:** the vendor's CAN settings, at the same 1,000,000 baud.
- Terminate with 120 Ω at the two **physical ends** only.
- UUIDs come from `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.

### USB firmware
- **Hydra:** STM32F446, **no bootloader**, 8 MHz crystal, **USB on PA11/PA12**;
  flash with `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB).
- **Toolhead board:** the vendor's USB firmware.
- Names come from `ls /dev/serial/by-id/` after plugging in.

### Heater boards
- **Four Mellow Fly Micro 4 boards:** four builds, not one. The CAN form uses RX
  `gpio4` and TX `gpio5` at 16 KiB offset (`micro4-can.bin`); the USB form is
  `micro4-usb.bin`. Both are the same file on every board. The
  [board set](../board-sets/mellow-micro4-x4/README.md) has the flashing steps
  and the chain order.
- **Your own heater boards:** the vendor's firmware, and their pins go in the
  `--own-boards` file.

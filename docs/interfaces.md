# MCU interfaces and firmware

## USB on every heater board, CAN only on the carriage

The firmware decides the interface at build time, so the config alone is not
enough. This package has exactly two arrangements, and they differ in one block:

- **[Hydra on USB, Fly Tool-Lite CAN on the carriage](../mcu/toolhead-can.cfg.example)**
  — the shipped example. The Hydra appears as one `/dev/serial/by-id/` path; the
  Tool-Lite is the only CAN device, reached through a BTT U2C or Mellow
  FLY-UTOC-1 adapter, or through the mainboard's own CAN port.
- **[Hydra on USB, nothing on the carriage](../mcu/direct.cfg.example)** — the
  stock YUDX wiring. The shared extruder stepper, both toolhead fans and the Z
  probe are wired to the printer mainboard through the umbilical, and
  `[mcu toolhead]` is deleted rather than replaced.

The same two answers hold for the four Micro 4 boards and for your own heater
boards: every heater board is a USB device, and the carriage is the only place
CAN can appear. A heater board has no CAN form in this package, and the Tool-Lite
has no USB form.

[mcu/README.md](../mcu/README.md) has the exact blocks and how to find each ID.
[wiring/README.md](../wiring/README.md) has the power, USB and CAN routing.

`configure.py --build a|b` writes the blocks for the build you pick, and
`--toolhead-board none|tool-lite` picks the same two answers directly. The same
blocks are in `mcu/` if you would rather paste them; `00_config.cfg` ships with
the Tool-Lite's block active. Do not leave a CAN and a USB block for the same
board active at once. All other files are communication-agnostic.

### Pins when the wiring changes

The seven toolhead pins (`E_STEP`, `E_DIR`, `E_ENABLE`, `E_UART`, `PART_FAN`,
`HOTEND_FAN`, `PROBE`) mean the same signal in every build; only the board they
belong to changes. Give `--pin` the pin **without an MCU prefix** and the wiring
decides the rest:

| Build | `--pin PROBE_PIN=PA3` is written as | Where the pin is |
|---|---|---|
| A — direct umbilical | `pin: ^PA3` | printer mainboard, bare name |
| B — Fly Tool-Lite | `pin: ^toolhead:PA3` | the `[mcu toolhead]` board |

A prefix you type anyway (`toolhead:PA3`) is stripped rather than doubled. The
Hydra keeps its own pins (`Hydra:PE9` for the heaters), so nothing about the
heater board changes with this choice.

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

1. **Replace every `__PLACEHOLDER__` token** with a real pin, CAN UUID or USB
   path. They are invalid on purpose, so Klipper refuses to boot until all are
   real — that is a safety feature. `Hydra:...` pins come from Pulsar3D's
   `Hydra_example.cfg`: a known-good start, still check it against your board
   revision and wiring before power.
2. **All hotends on one Hydra share one 5 A heater fuse** (about 120 W), so two
   heat at a time and the scheduler staggers the rest. The [Hydra
   page](../board-sets/pulsar3d-hydra/README.md#power-and-the-heater-fuse) has
   the scheduler and the Pulsar3D limits. The four Micro 4 boards have one fuse
   per pair of hotends instead — size each at **7.5 A or 10 A** at 24 V (two 48 W
   heaters draw 4.0 A, plus fans and LEDs brings a board to ~4.6–5.0 A). Never
   bypass or replace a factory fuse.
3. The gear open/close is **E-moves** on the shared stepper, and those are
   mechanical, so every extruder ships with `min_extrude_temp: 0`: the latch
   works cold, and the JIT preheater keeps the incoming tool hot.
4. Hall sensors / dock switches are **not implemented**. The placeholders are
   commented out in `tool_N.cfg` and `optional/`, and the design prefers Omron
   D2F-01 switches for any future tool-presence detection.

## Firmware reminder

The blocks themselves are in [mcu/README.md](../mcu/README.md).

### USB firmware — every heater board
- **Hydra:** STM32F446, **no bootloader**, 8 MHz crystal, **USB on PA11/PA12**;
  flash with `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB).
- **Four Mellow Fly Micro 4 boards:** RP2040, 16 KiB bootloader offset,
  communication **USB**. One file runs on all four; only the path differs. [The
  board set](../board-sets/mellow-micro4-x4/README.md#firmware-build-for-the-micro-4)
  has the build and the flashing steps.
- **Your own heater boards:** the vendor's USB firmware, and their pins go in the
  `--own-boards` file.
- Paths come from `ls /dev/serial/by-id/` after plugging a board in.

### CAN firmware — the Fly Tool-Lite only
- **Tool-Lite:** Mellow's CAN settings, RX `gpio1` / TX `gpio0`, 16 KiB
  bootloader offset, 1,000,000 baud. [The board
  set](../board-sets/mellow-micro4-x4/README.md#flashing-a-tool-lite) has the
  build and the flashing steps.
- Terminate that one link with 120 Ω at its two **physical ends** only.
- The UUID comes from
  `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.

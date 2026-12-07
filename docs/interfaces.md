# MCU interfaces and firmware

## CAN, USB, mixed, or direct — choose one

Klipper's MCU firmware decides the interface at build time; changing only the
config is not enough. Pick one option and copy its `[mcu]` blocks into
`toolchanger/00_config.cfg`, replacing the CAN blocks that ship there
(for the direct umbilical, delete the `[mcu toolhead]` block instead):

- **[CAN only](../mcu/canbus.cfg.example)** — both boards on `can0` via BTT U2C or Mellow FLY-UTOC; thin moving harness.
- **[USB only](../mcu/usb.cfg.example)** — both boards on `/dev/serial/by-id/`; simplest wiring. The toolhead board has to be one whose vendor ships USB firmware: not the Fly Lite.
- **[Mixed CAN + USB](../mcu/mixed.cfg.example)** — one board on each bus. The arrangement for the Fly Lite is the frame-mounted Hydra on USB and the moving toolhead board on CAN, which is build C on [Pick your build](start.md#the-four-builds).
- **[Direct umbilical](../mcu/direct.cfg.example)** — no toolhead board: the shared extruder stepper, both toolhead fans and the Z probe are wired to the printer mainboard through the umbilical.

See [mcu/README.md](../mcu/README.md) for UUID/device-path lookup, firmware notes,
and exactly which blocks to copy. For how power, USB and CAN are routed between
the supplies, mainboard, Hydra, UTOC/U2C and optional toolhead board, and for the
three schemes that combine them, see [wiring/README.md](../wiring/README.md).

| | CAN | USB |
|---|---|---|
| Host hardware | BTT U2C or Mellow FLY-UTOC, `can0`, 120 Ω termination at bus ends | Plain USB cable, no bus or termination |
| Board firmware | CAN at 1 Mbps, UUID lookup | USB firmware, `/dev/serial/by-id/` path |
| `[mcu ...]` setting | `canbus_uuid: __..._CAN_UUID__` | `serial: /dev/serial/by-id/__..._USB_ID__` |
| Moving harness | Thin — preferred for a moving toolhead board | Adds a USB cable to the drag chain |

`configure.py --interface can|usb|mixed|direct` writes the blocks for the option you pick; the same four blocks are in `mcu/` if you would rather paste them. `00_config.cfg` ships with the CAN blocks active. If USB or mixed is chosen,
replace the `[mcu]` blocks for the boards in USB mode. Do not leave a CAN and
a USB block for the same board active at once. All other files are
communication-agnostic.

Mixed setups are fully supported: only the `[mcu]` block for the board being
moved changes. Everything else — pin names, heaters, fans, macros — stays
the same.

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

The YUDX head takes two part-cooling blowers. Wire them whichever way the board
allows; they must run at the same speed so neither side blows harder.

- **One output (default, `--part-fans 1`)** — both blowers in parallel on
  `PART_FAN_PIN`. `[fan]` drives them as one fan, so identical speed is
  guaranteed by the wiring. Check the output and its MOSFET can carry both
  fans: a pair of 5015s is around 0.4 A at 24 V, and toolhead fan outputs are
  usually rated 1 A.
- **Two outputs (`--part-fans 2`)** — each blower on its own socket, with a
  second `--pin PART_FAN2_PIN=...`. Klipper's `[multi_pin]` is inserted and
  `[fan]` points at it, so one `M106` updates both pins: one speed, one control,
  no extra macro. The pins must be on the same board, or their PWM edges are
  queued separately and the two fans can drift a fraction of a cycle apart —
  audible on a quiet machine, harmless for cooling.

Either way the slicer keeps sending ordinary `M106`/`M107`; nothing about print
files or macros changes.

Socket count is the limit, and it is the one place a small toolhead board runs
out. The **Mellow Fly Lite has two controllable fan outputs — `gpio13` (FAN0) and
`gpio14` (FAN1)** — and the hotend heatsink fan already takes one, so a Fly Lite
can carry the heatsink fan plus **one** part-cooling output: splice both blowers
onto it, or move the second one to the mainboard.

That is a mechanical fact as well as an electrical one: **the Fly Lite is the only
toolhead board that fits the YUDX rear cavity** under the rear cap. A board with
three fan outputs exists — the **Fly SB2040 / SB2040 V2** use `gpio13`, `gpio14`,
`gpio15` — but it does not fit there, so using it means mounting it somewhere
else on the machine and wiring to it from outside the housing. Inside the stock
housing, two part-cooling outputs are a direct-wiring (mainboard) option only;
every toolhead-board build splices the blowers in parallel. With `--part-fans 2` on a Fly Lite build the build
sheet says so. Direct wiring has no such problem: nearly every mainboard carries three or more
controllable fan outputs, and this build needs two for part cooling (one of them
PWM-capable) plus one for the heatsink fan. The build sheet states that
requirement rather than assuming a count.

> The YUDX itself has no firmware — the tool heads are passive. The only
> "conversion" from RepRapFirmware is replacing the RRF `tfree/tpost` files
> with these Klipper macros. The Hydra is a **native Klipper** board.

## ⚠️ Read before starting Klipper

1. **Replace every `__PLACEHOLDER__` token** with a real pin, UUID or USB ID.
   The placeholders are intentionally invalid so Klipper refuses to boot
   until they have all been edited — that is a safety feature.
2. `Hydra:...` pins are filled in from Pulsar3D's `Hydra_example.cfg` and are
   a known-good starting point. Verify against the actual board revision and
   wiring before energising anything.
3. **All hotends on the Hydra share one 5 A heater fuse (~120 W aggregate).**
   Pulsar3D's hardware reference notes that the board survived roughly
   **700 W (29.2 A at 24 V)** during development, but explicitly states that
   this was a test of the PCB's power-handling capability, **not a published
   continuous operating rating**. The 5 A fuse remains the governing
   protection: it is a time-delay overcurrent device, so brief overloads may
   pass before it opens, and sustained overload will still blow it. The
   700 W test also exceeds the board's published 20.5 A aggregate input limit.

   With the example's 48 W heaters this limit is a hard constraint: two
   heaters at full PWM draw 96 W (4 A) — inside the limit — while three
   would draw 144 W (6 A) and eventually blow the fuse. Klipper's
   `max_power` is a static per-heater PWM cap and cannot enforce a shared
   budget, so the package ships `max_power: 1.0` per heater (a 48 W heater
   needs full power to reach printing temperature) plus a **power-aware
   heating scheduler** (`_TCH_HEAT_TICK` in `02_setup.cfg`). It estimates
   the live draw from each heater's PWM and only starts a queued heater
   while the total stays under `variable_max_watts` (100 W by default),
   with a hard cap of two simultaneous ramps. Tools used by a print are
   held at their per-tool standby temperature (170 °C by default) between
   passes; only the mounted tool and the next tool in `TOOLS_ORDER` run at
   slicer temperature. Do not raise
   `variable_max_watts` or heat tools outside the scheduler without
   confirming the 120 W aggregate interpretation with Pulsar3D. Never
   bypass or replace the factory fuse.
4. The YUDX gear open/close is done by **E-moves** on the shared stepper.
   Those moves are mechanical, so every extruder ships with
   `min_extrude_temp: 0`: the latch works on a cold machine, and the JIT
   preheater (not a temperature gate) keeps the incoming tool hot before a
   swap during a print.
5. Hall sensors / dock switches are **not implemented** by the YUDX macros.
   The placeholders are commented out in the per-tool `tool_N.cfg` files and
   `optional/`, and the design prefers Omron D2F switches over hall sensors for
   any future tool-presence detection.

## Firmware reminder

See [mcu/README.md](../mcu/README.md) for the interface decision guide and which
MCU blocks to copy into `00_config.cfg`.

### CAN firmware
- **Hydra:** STM32F446, 32 KiB bootloader offset, 8 MHz crystal,
  CAN bus (PB8/PB9), 1,000,000 baud. Flash Katapult first, then Klipper with
  `flashtool.py`.
- **Toolhead board:** use the board vendor's recommended Klipper settings,
  with CAN at the same 1,000,000 baud (for the Mellow Fly Lite, Mellow's
  documented CAN firmware and settings).
- Terminate the CAN bus with 120 Ω at the two **physical ends** only.
- Get UUIDs with `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.

### USB firmware
- **Hydra:** STM32F446, **no bootloader**, 8 MHz crystal,
  **Communication interface: USB (on PA11/PA12)**. Flash with
  `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB).
- **Toolhead board:** use the board vendor's USB firmware variant.
- Find the stable device names with `ls /dev/serial/by-id/` after plugging in.

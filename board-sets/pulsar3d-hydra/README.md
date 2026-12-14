# Pulsar3D Hydra — one board for eight hotends

The Hydra is one STM32F446 board at the rear of the frame. It carries the eight
hotend heaters, their eight thermistors, eight dock fans and eight dock LEDs. It
is the shipped example, not a requirement. The other two ways to heat the hotends
are [four Mellow Fly Micro 4 boards](../mellow-micro4-x4/README.md) and
[your own outputs](../../mcu/README.md#your-own-heater-boards).

[Wiring and power](../../wiring/README.md) covers the cables that are the same
for every heater board. This page covers the Hydra itself.

## Choose it, or not

| | One Hydra | Four Micro 4 |
|---|---|---|
| Boards to buy, build and flash | one | four |
| IDs to record | one | four |
| Heater fuse | one 5 A fuse for all eight, about 120 W | one 5 A fuse per pair, about 96 W per pair |
| Dock fans | 5 V or 24 V, one selector per fan | 24 V only |
| Dock LEDs | one output per dock, eight outputs | two pixels chained on each of four outputs |
| If one board fails | all eight hotends stop | one pair stops |
| Mounting | one bracket or plate | four brackets |

**Choose the Hydra** when you want the fewest boards, one firmware build, one ID
and one LED per dock, and when two hotends heating at a time is enough. The
shipped files, the pin tables and the worked example all use it.

**Choose the Micro 4 set** when eight channels on one fuse is too little for
your printing, when you want a failed board to cost one pair of hotends, or when
four small boards fit your frame better than one large one.

**Choose your own outputs** when your printer already has heater, thermistor and
fan outputs to spare, and you do not need dock LEDs. The macros ask for
`[extruderN]` and `[dock_fan_tN]`, so any board that provides them works.

## What the Hydra owns

- **Heaters:** eight outputs, `HE0` to `HE7`. T0 uses `PE9`, and the tool files
  name the rest.
- **Thermistors:** eight inputs, `TH0` to `TH7`.
- **Dock fans:** eight outputs. Each dock fan is 5 V or 24 V, set by the fan
  voltage selector on the board. The shipped tool files assume a 5 V fan.
- **Dock LEDs:** eight Neopixel outputs, `PE0` to `PE7`, one LED per dock.
- **Board cooling:** `[controller_fan hydra_fan]` on `PB10`, with an optional
  tachometer on `PD8`.

The hotend heater, thermistor, dock fan and dock LED are **dock-side**. They stay
on the frame when a tool is picked up, so nothing about them moves with the
carriage. This is why a Tool-Lite's own heater and thermistor outputs stay
unused.

## Power and the heater fuse

The board has one 5 A time-delay heater fuse for all eight heaters, about 120 W
at 24 V. Two 48 W heaters at full power draw 96 W (4 A), which is inside the
limit. Three would draw 144 W (6 A) and eventually open the fuse.

Klipper's `max_power` caps one heater's PWM; it cannot enforce a shared budget.
So the package uses the **power-aware scheduler** in `02_setup.cfg`
(`_TCH_HEAT_TICK`): it starts a queued heater only while the estimate stays under
`variable_max_watts` (100 W), ramps at most two heaters, and holds used tools at
170 °C between passes. Do not raise `variable_max_watts` or heat outside the
scheduler without confirming the 120 W figure with Pulsar3D. Never bypass or
replace the factory fuse.

Pulsar3D publishes 100 W per channel and a 20.5 A board input limit. Feed the
board from its own fused 24 V branch, not from the branch that feeds the motion
side. [Wiring and power](../../wiring/README.md#power-and-fusing) gives the
branch, the ground rule and the two-supply case.

## CAN header (board revision 1.2)

The Hydra's 4-pin CAN header is labelled on the back of the PCB:

| Pin | Meaning | Use here |
|---|---|---|
| `CH` | CAN_H | to the adapter's `CAN_H` |
| `CL` | CAN_L | to the adapter's `CAN_L` |
| `+24V` | Bus power | **leave empty** — the screw terminal already powers the board |
| `GND` | Ground | to the adapter's ground |

Do not feed 24 V into both the screw terminal and the CAN header. The other
silkscreen names (`FAN0`–`FAN8`, `TH0`–`TH7`, `HE0`–`HE7`, and the 3.3 V / 5 V
sensor headers) match the pin names in `toolchanger/00_config.cfg` and
`tool_0.cfg`.

## USB instead of CAN

The Hydra also runs as a plain USB board (`--hydra-bus usb`). Its USB cable goes
to the **host running Klipper** — a Pi, a CB1/CB2, a CM4/CM5 or a Linux PC — and
not into a mainboard that is only an MCU.

On USB the Hydra is not a CAN node, so it needs no terminator, and the USB cable
is its ground reference to the host. The adapter is then needed only for a
carriage board on CAN. [MCU options](../../mcu/README.md) has the `[mcu]` block.

## Firmware

- **CAN:** STM32F446, 32 KiB bootloader offset, 8 MHz crystal, CAN on PB8/PB9 at
  1,000,000 baud. Katapult first, then Klipper with `flashtool.py`.
- **USB:** STM32F446, **no bootloader**, 8 MHz crystal, USB on PA11/PA12. Flash
  with `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB).

One build serves one interface. Changing CAN to USB later means reflashing.
[Host setup](../../docs/host-setup.md) brings `can0` up, and
[MCU options](../../mcu/README.md#finding-your-values) reads the ID.

## Check before you power on

1. The 5 A heater fuse is fitted and not bypassed.
2. Each dock fan matches the 5 V / 24 V selector, and the selector is not moved
   while the board has power.
3. One ground reference only: the CAN cable's ground **or** a star point at the
   supplies, never both.
4. With CAN, about 60 Ω across CAN_H and CAN_L with everything off.
5. Nothing is connected to the header's `+24V` pin.

Sources: Pulsar3D's [Hardware
Reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md),
and the shipped `00_config.cfg` and `tool_N.cfg` files.

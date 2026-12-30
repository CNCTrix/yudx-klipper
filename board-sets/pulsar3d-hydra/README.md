# Pulsar3D Hydra — one board for eight hotends

The Hydra is one STM32F446 board at the rear of the frame. It carries the eight
hotend heaters, their eight thermistors, eight dock fans and eight dock LEDs. It
is the shipped example, not a requirement. The other two ways to heat the hotends
are [four Mellow Fly Micro 4 boards](../mellow-micro4-x4/README.md) and
[your own outputs](../../mcu/README.md#your-own-heater-boards).

The Hydra is a **USB board**. It plugs into the host like any serial board and is
never a CAN node in this package: the only CAN device here is the Mellow Fly
Tool-Lite on the carriage, and only when one is fitted.

[Wiring and power](../../wiring/README.md) covers the cables that are the same
for every heater board. This page covers the Hydra itself.

## Choose it, or not

| | One Hydra | Four Micro 4 |
|---|---|---|
| Boards to buy and flash | one | four; one USB image serves all four |
| IDs to record | one USB path | one path per board (four) |
| Heater, thermistor, dock fan wiring | the same eight connections | the same eight connections, two per board |
| Heater fuse | one 5 A fuse for all eight, about 120 W; at most two heat at a time | one 7.5 A or 10 A fuse per board, about 96 W per pair; two boards (four heaters) heat at a time |
| Dock fans | 5 V or 24 V, one selector per fan | 24 V only |
| Dock LEDs | one output per dock, eight outputs | two pixels chained on each of four outputs |
| If one board fails | all eight hotends stop | one pair stops |
| Mounting | one bracket or plate | four small brackets |

Both sets use the same eight heater, thermistor and dock-fan connections.

**Choose the Hydra** when you want the printed default: one board, one USB path,
one firmware image, one LED per dock, and two hotends heating at a time is
enough. The shipped files, the pin tables and the worked example all use it.

**Choose the Micro 4 set** when you want two boards at a time to heat, a
failed board to cost only one pair of hotends, or four small boards to fit your
frame better than one large one.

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
- **Link to the host:** one USB cable, and one `serial:` path in `[mcu Hydra]`.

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
170 °C between passes. A generated Micro 4 copy instead sets `max_ramping: 4`,
`max_watts: 200` and `hard_watts: 220`, because each Micro 4 board has its own
fuse and two boards at a time are allowed; the shipped Hydra copy stays at two
ramps and a 100 W soft budget. Do not
raise `variable_max_watts` or heat outside the scheduler on the Hydra without
confirming the 120 W figure with Pulsar3D. Never bypass or replace the factory
fuse.

Pulsar3D publishes 100 W per channel and a 20.5 A board input limit. Feed the
board from its own fused 24 V branch, not from the branch that feeds the motion
side. [Wiring and power](../../wiring/README.md#power-distribution-bus-bars-fusing-and-wiring-sizing) gives the
branch, the ground rule and the two-supply case; [PSU
sizing](../../wiring/README.md#psu-sizing-retrofit-vs-new-build) compares the
Hydra's shared 5 A fuse topology against the Micro 4's per-board fuses and gives
recommended PSU wattage for both retrofit and new builds.

## The CAN header stays empty

The Hydra's 4-pin CAN header carries `CH`, `CL`, `+24V` and `GND`, and board
revision 1.2 labels it on the back of the PCB. **This package does not use it.**
The Hydra is a USB board here, so leave the header empty: no `CAN_H`, no `CAN_L`,
and above all no second 24 V feed into `+24V`, because the screw terminal already
powers the board.

If you want CAN on the moving carriage, fit the Mellow Fly Tool-Lite and give
that one board the CAN link. Do not put the Hydra on the bus as well: the package
writes no `canbus_uuid:` line for it.

The other silkscreen names (`FAN0`–`FAN8`, `TH0`–`TH7`, `HE0`–`HE7`, and the
3.3 V / 5 V sensor headers) match the pin names in `toolchanger/00_config.cfg`
and `tool_0.cfg`.

## USB

The Hydra's USB cable goes to the **host running Klipper** — a Pi, a CB1/CB2, a
CM4/CM5 or a Linux PC — and not into a mainboard that is only an MCU. Its block
is one line with a full path:

```ini
[mcu Hydra]
serial: /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00
```

`ls /dev/serial/by-id/` prints that path. Copy it whole, and never write
`/dev/ttyACM0`, whose number changes when a board is plugged in or reflashed.
`configure.py` fills it from `--hydra /dev/serial/by-id/...`, and
[MCU options](../../mcu/README.md) has the block and the blank.

On USB the Hydra is not a CAN node, so it needs no terminator and no bitrate. The
USB cable is its ground reference to the host. A USB-to-CAN adapter is needed
only for a Tool-Lite on the carriage, and if you fit none, the copy has no CAN
device at all.

## Firmware

The Hydra is built and flashed over **USB only**. [Step 3](../../docs/getting-started-step-03-flash-the-boards.md#3a-hydra-one-board-build)
runs the commands one at a time. In `make menuconfig`, enable **Enable extra
low-level configuration options**, then select:

- **Micro-controller Architecture** → **STMicroelectronics STM32**
- **Processor model** → **STM32F446**
- **Bootloader offset** → **No bootloader**
- **Clock Reference** → **8 MHz crystal**
- **Communication interface** → **USB (on PA11/PA12)**
- **GPIO pins to set at micro-controller startup** → leave empty (**Not set**)

After `make -j4`, put the Hydra in DFU mode by holding **BOOT**, pressing and
releasing **RESET**, then releasing **BOOT**. `lsusb` lists `0483:df11`; flash
from `~/klipper` with `make flash FLASH_DEVICE=0483:df11`. With Katapult
already fitted, use Katapult's Python `flashtool.py` over USB instead.
Pulsar3D's [flashing
guide](https://github.com/Pulsar3D-Official/Hydra/blob/main/Flashing/README.md)
covers the same DFU and Katapult routes.

One build serves USB only: this board has no CAN firmware in this package, so
there is nothing to switch later.

[Host setup](../../docs/host-setup.md) covers the host side, and
[MCU options](../../mcu/README.md#firmware-reminders) has the firmware table
and [finding your values](../../mcu/README.md#finding-your-values) reads the
path.

## Check before you power on

1. The 5 A heater fuse is fitted and not bypassed.
2. Each dock fan matches the 5 V / 24 V selector, and the selector is not moved
   while the board has power.
3. One ground reference only: the USB cable's ground **or** a star point at the
   supplies, never both.
4. The CAN header is empty, including its `+24V` pin.
5. With a Tool-Lite fitted, about 60 Ω across that link's CAN_H and CAN_L with
   everything off. With direct wiring, no CAN measurement is needed.

Sources: Pulsar3D's [Hardware
Reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md),
and the shipped `00_config.cfg` and `tool_N.cfg` files.

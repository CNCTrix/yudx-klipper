# 9 × Mellow Fly Tool-Lite CAN — one board per hotend

This folder is one of the **four ways** to heat the eight hotends. The others are
your own heater outputs, one Pulsar3D Hydra, and four Mellow Fly Micro 4 boards.

This set puts a **whole Tool-Lite CAN board at each dock**, one per hotend, and
keeps a ninth for the carriage. Three Mellow **FLY-CANBUS** boards split the CAN
trunk and the 24 V feed into short drops, so each dock has a small board with its
own heater port, thermistor input, fan output and CAN ID.

Nothing else in the package changes: the same `toolchanger/` files, macros, dock
rows and offsets are used.

**Status: not loaded in Klipper and not tested on hardware.** The pin map below
comes from Mellow's published pinout, and the folder's example file has not been
through the virtual harness yet. Treat it as a wiring plan until a real machine
confirms it.

## What it buys, and what it costs

| | This set | One Hydra |
|---|---|---|
| Heater fusing | one 5 A branch per hotend, no shared limit | one 5 A fuse for all eight, about 120 W |
| A board failure | one hotend stops | all eight stop |
| Per-dock wiring | four wires: 24 V pair and CAN pair | heater, thermistor, fan and LED back to one board |
| Boards to build, flash and record | nine, plus three passive expanders | one |
| Dock fans | 24 V on `FAN0` | 5 V on the Hydra fan outputs |
| Dock LEDs | **no RGB output on this board** — see below | one per dock |
| CAN nodes | 10 (source, eight rear, carriage) | 3 |

The heater port is rated 10 A, 5 A at 24 V, so a 2 A hotend cartridge is far
inside it. Each board also has a second fan output (`FAN1`, 1 A) and five
endstop inputs that this build does not use.

**Dock LEDs are the one loss.** Mellow's Tool-Lite CAN pinout lists a motor, a
heater, a thermistor, two fans, five endstops and one servo/PWM pin. It has no
addressable RGB output, so `[neopixel dock_led_t0]` … `[dock_led_t7]` have
nowhere to go on these boards. Two choices:

- Delete the eight `[neopixel]` blocks. `configure.py --heater-board
  tool-lite-x9` does this, and `SET_TOOL_LED` then reports that the layout has
  no LED output instead of failing.
- Keep the LEDs on a board that has an RGB output — your mainboard's `[neopixel]`
  pin, or one Micro 4 kept for lighting — and give the section that pin.

## What your printer and host must give you

This way needs nothing new from the changer, but it does need three things from
the machine around it. Check them before you buy nine boards.

| Question | What you need | If you do not have it |
|---|---|---|
| Does the printer already have a CAN bus? | a CAN port on the motion mainboard, or one USB-to-CAN adapter | a FLY-UTOC-1 or BTT U2C (22 AWG, 1 A fuse), or one Tool-Lite on the USB-to-CAN bridge build |
| What host do you have? | a Linux host with a free USB port: a Pi, CB1/CB2, CM4/CM5 or a PC | a host with its own CAN port also works. Klipper needs `can0` up at 1 Mbps either way |
| Which mainboard? | any board that runs Klipper today. It keeps motion, the bed and the endstops | no mainboard change is needed for this way: the eight docks never touch it |

- **A prebuilt printer.** The stock mainboard stays. Look for a CAN header on it
  before you buy an adapter: if it has one, add no adapter. Its Klipper config
  keeps working, and the package's one include line is the only addition.
- **A new build.** Prefer a mainboard with a CAN port, then no adapter is needed.
  A board without one needs the adapter, or the bridge build on one dock board.
- **The node count.** The host runs ten MCUs: the mainboard, eight dock boards
  and the carriage. On a small host that is the number to check. Nothing here
  measures host load.

## Parts

| Part | Count | Job |
|---|---|---|
| Mellow Fly Tool-Lite CAN (RP2040) | 9 | eight at the docks, one on the carriage |
| Mellow FLY-CANBUS expander | 3 | CAN and power, one in to four out each |
| 24 V dock axial fan, ~0.08 A | 8 | one per dock, on `FAN0` |
| 48 W 24 V heater, 100K NTC 3950 | 8 | one of each per hotend |
| Host computer | 1 | Klipper, Moonraker, Mainsail or Fluidd |
| CAN source | 1 | your mainboard's CAN port, or a FLY-UTOC-1 / BTT U2C |

Mellow's expander has one input and four outputs, each output being an XH2.54
connector for CAN and a `KF128-5.08-2P` block for power. It passes the input
voltage straight through, so feed it 24 V and every drop gets 24 V. It contains
no MCU and has no CAN ID, so the node count stays at ten.

## How the trunk runs

Chain the expanders; do not run three separate branches back to the source.

```
source (mainboard CAN, or UTOC-1 / U2C)
  -> expander 1     -> HOTEND_1 .. HOTEND_4   (4 drops)
  -> expander 2     -> HOTEND_5 .. HOTEND_8   (4 drops)
  -> expander 3     -> toolhead               (1 drop, 1-1.2 m umbilical)
```

Each drop is short, 75-150 mm with service slack, so one board can tilt out
without unplugging the rest.

Wire it as one **daisy chain**: source to expander 1, expander 1 to expander 2,
expander 2 to expander 3, and the last drop to the carriage board. Each board
taps the same CAN H and CAN L pair, so unplugging one does not stop the others.

Termination, 120 Ω at the two physical ends only:

| Board | Terminator |
|---|---|
| CAN source | ON — fixed on a UTOC-1, a jumper on a U2C or mainboard |
| Three expanders | none; they are passive |
| `HOTEND_1` … `HOTEND_8` | **OFF** on all eight |
| `toolhead` | **ON**, next to the Type-C port |

Power off, meter across CAN H and CAN L: about **60 Ω**.

## Power and fusing

| Load | Power | Current |
|---|---|---|
| 8 hotend heaters, 48 W each | 384.0 W | 16.00 A |
| 8 dock fans, ~0.08 A each | 15.4 W | 0.64 A |
| 9 Tool-Lite boards, ~1.5 W each | 13.5 W | 0.56 A |
| **All eight heating at once** | **412.9 W** | **17.2 A** |

The shipped scheduler ramps at most two heaters, so normal draw is about 6-7 A
of heaters plus the boards. Use a 500 W supply for the add-on hardware, or
600 W if it also feeds the motion side.

Fuses, all on the **+24 V** side, near the busbar:

| Branch | Cable | Fuse |
|---|---|---|
| Expander 1 input (four boards, ~8.6 A peak) | 16 AWG | 10 A |
| Expander 2 input (four boards, ~8.6 A peak) | 16 AWG | 10 A |
| Expander 3 input (carriage board, ~1.5 A) | 18 AWG | 3 A |
| UTOC-1 or U2C, if used | 22 AWG | 1 A |

Do not jump 24 V from one expander to the next: give each its own fused pair
from the busbar. The expander's `KF128-5.08-2P` blocks take one wire each.

Two supplies on a retrofit: tie the two **−24 V** rails together with one
reference wire, so every CAN node shares a ground. Never tie the two **+24 V**
rails together.

## Pin map, per rear Tool-Lite CAN

From Mellow's Tool-Lite CAN pinout page. Pin names are lower case on the RP2040
in Klipper: write `gpio6`, not `GPIO6`.

| Function | Pin | Section it feeds |
|---|---|---|
| Hotend heater | `gpio6` | `heater_pin` |
| Hotend thermistor | `gpio28` | `sensor_pin` |
| Dock axial fan, 24 V | `gpio13` (`FAN0`) | `[heater_fan dock_fan_tN]` |
| Spare fan | `gpio14` (`FAN1`) | unused; 1 A |
| Dock switch, optional | `gpio22` or `gpio16`/`gpio17`/`gpio20` | unused by the macros |
| Motor driver, thermistor, probe, servo | `gpio24`/`23`/`29`/`25`, `gpio28` | unused on the rear boards |
| Addressable LED | **none** | — |

Board order on the chain, and the hotend each one owns:

| Board | Hotend | Tools |
|---|---|---|
| `HOTEND_1` | 1 | T0 |
| `HOTEND_2` | 2 | T1 |
| `HOTEND_3` | 3 | T2 |
| `HOTEND_4` | 4 | T3 |
| `HOTEND_5` | 5 | T4 |
| `HOTEND_6` | 6 | T5 |
| `HOTEND_7` | 7 | T6 |
| `HOTEND_8` | 8 | T7 |

## Firmware

All nine boards take the **same** file, which is why this layout needs one build
instead of two:

- Raspberry Pi RP2040/RP235x, model `rp2040`
- Bootloader offset **16 KiB**
- Communication interface **CAN bus**
- CAN RX `gpio1`, TX `gpio0`
- CAN speed **1000000**
- `Optimize stepper code for step on both edges`
- GPIO at startup: leave **Not set**

If your mainboard has no CAN port and you use no adapter, one board can take the
**USB to CAN bus bridge** build instead: CAN RX `gpio4`, TX `gpio5`. That board
is then the source end and keeps its terminator on.

### Flashing a Tool-Lite

The boards ship with Katapult, so Klipper goes on over a Type-C **data** cable.
One file serves all nine boards: `tool-lite-can.bin`, built as above.

The board has one button, `BOOT`.

Do this for each board, one at a time:

1. Stop Klipper on the host: `sudo systemctl stop klipper`.
2. Plug the Type-C data cable into the board, then into the host.
3. Run `ls /dev/serial/by-id/` and write down the `usb-katapult_rp2040_...` name.
4. Flash the file:
   `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -f ~/tool-lite-can.bin -d /dev/serial/by-id/<the name from step 3>`
5. Unplug the cable. The board LED lights when Klipper starts.

The UUID does not change when Klipper replaces Katapult, so one scan per board
is enough. Mellow's own page flashes this board over the XT30 CAN cable, from a
UTOC-1 or a bridge board: `~/klippy-env/bin/python ~/katapult/scripts/flashtool.py -i can0 -u <that board's UUID> -f ~/tool-lite-can.bin`.
Use that when a board sits on the chain and a USB cable cannot reach it.

If step 3 shows no `usb-katapult_...` line but the host shows a drive named
`RPI-RP2`, the board has no working Katapult: Mellow's [bootloader recovery
page](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl)
has the files.

## Install

1. Do the backup in the main `README.md` first.
2. Build the firmware above. Nine boards, one file.
3. Flash them one at a time with the list above, and write down each UUID with
   the board it belongs to. Search with one board connected at a time:
   `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
4. Write the copy with the flag for this set. It writes the eight `[mcu]`
   blocks, deletes `[controller_fan hydra_fan]` (there is no Hydra, and a board
   that needs cooling uses its own `FAN1`), keeps no `[neopixel]` section
   because these boards have no addressable output, and moves each tool's
   heater, thermistor and dock fan to its own board:

   ```bash
   python configure.py --out ~/yudx-install --heater-board tool-lite-x9 \
       --interface can --mainboard <your board> \
       --hydra 0123456789ab --toolhead <the carriage UUID>
   ```

   The `.example` file in this folder is what that copy contains, and the
   table below gives the per-tool pins if you would rather edit by hand.
5. In `tool_0.cfg`, uncomment `[tmc2209 extruder]` and set `uart_pin:
   toolhead:gpio25`, `run_current` for your motor.
6. `FIRMWARE_RESTART`, then fix every `Toolchanger: Error:` line until the
   config check is `[OK]`. Continue at `docs/first-change.md`.

## The edits in `tool_0.cfg` … `tool_7.cfg`

The heater, the thermistor and the dock fan move to that tool's own board.
Nothing else in those files changes. Line 1 of each file also names the old
Hydra pins in a comment; update it so the file does not mislead.

| File | `heater_pin` | `sensor_pin` | dock `pin:` |
|---|---|---|---|
| `tool_0.cfg` (`[extruder]`) | `HOTEND_1:gpio6` | `HOTEND_1:gpio28` | `HOTEND_1:gpio13` |
| `tool_1.cfg` (`[extruder1]`) | `HOTEND_2:gpio6` | `HOTEND_2:gpio28` | `HOTEND_2:gpio13` |
| `tool_2.cfg` (`[extruder2]`) | `HOTEND_3:gpio6` | `HOTEND_3:gpio28` | `HOTEND_3:gpio13` |
| `tool_3.cfg` (`[extruder3]`) | `HOTEND_4:gpio6` | `HOTEND_4:gpio28` | `HOTEND_4:gpio13` |
| `tool_4.cfg` (`[extruder4]`) | `HOTEND_5:gpio6` | `HOTEND_5:gpio28` | `HOTEND_5:gpio13` |
| `tool_5.cfg` (`[extruder5]`) | `HOTEND_6:gpio6` | `HOTEND_6:gpio28` | `HOTEND_6:gpio13` |
| `tool_6.cfg` (`[extruder6]`) | `HOTEND_7:gpio6` | `HOTEND_7:gpio28` | `HOTEND_7:gpio13` |
| `tool_7.cfg` (`[extruder7]`) | `HOTEND_8:gpio6` | `HOTEND_8:gpio28` | `HOTEND_8:gpio13` |

**Use 24 V dock fans.** `FAN0` switches the 24 V rail. The shipped note about a
5 V fan and a Hydra voltage selector does not apply.

The carriage board keeps the package's seven pins: E stepper `gpio24`/`gpio23`/
`gpio29`/`gpio25`, part fan `gpio13`, hotend fan `gpio14`, probe `gpio22`. Keep
`^toolhead:gpio22` and the normally-closed switch as the package writes them.

## Known differences from the shipped build

- **No dock LEDs** unless you move them to a board with an RGB output.
  `SET_TOOL_LED` says so instead of doing nothing.
- **Ten CAN nodes.** Each board adds a UUID to keep in step, and one failed
  board takes its own hotend offline instead of all eight.
- **The heater budget is per board.** `configure.py` words the copy for this
  set: one 5 A (about 120 W) fuse holds one hotend, so `_TCH_POWER_STATUS` and
  the scheduler comments say that, not "eight share one fuse".
- **The heating scheduler still ramps two heaters at a time.** That is safe here
  and needs no change. Raising it is a settings change in `_TCH_HEAT_STATE`
  (`max_watts`, `hard_watts`, `max_ramping`), and it belongs in its own
  revision.

## Before you power it on

1. Power off. Check the 120 Ω jumpers: source on, carriage board on, all eight
   rear boards off. Meter across CAN H and CAN L: about 60 Ω.
2. One ground between the two supplies, if you run two.
3. Every fuse on the +24 V side, 10 A per expander 1 and 2, 3 A on expander 3.
4. Every dock fan is a 24 V fan.
5. Nothing is wired to the unused motor, probe and servo pins of a rear board.
6. `QUERY_PROBE` reads `open` with the nozzle in the air.
7. Config check `[OK]`, then `docs/first-change.md`, cold, one dock at a time.

## Sources

- [Tool-Lite CAN pinout](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/pin)
- [Tool-Lite CAN introduction](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can)
- [Tool-Lite CAN firmware](https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/can)
- [FLY-CANBUS expander](https://mellow.klipper.cn/en/docs/ProductDoc/ExtensionBoard/fly-canbus)
- [Klipper CANBUS](https://www.klipper3d.org/CANBUS.html)

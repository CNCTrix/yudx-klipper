# Hardware validation runbook

This is the sequence that closes issue #7, ordered so the cheapest failures
surface first: identity, then heat, motion, geometry and a print. Nothing below
has run on a real YUDX yet - that is the point of the run.

Record a reading at every step, including the ones that pass. A step is **PASS**
only when the expected reading is met; "looked fine" is not a result. If a step
fails, stop there - later stages assume the earlier ones work.

Values in backticks are the shipped defaults from `toolchanger/00_config.cfg` and
`toolchanger/04_nozzle.cfg`. If your machine differs, record what you used.

## What you need

- The machine assembled and wired, with the fuses fitted.
- A DC clamp meter rated for at least 10 A (the heater budget is ~5 A at 24 V).
- A stopwatch or phone, a thin piece of paper for the nozzle-Z check, and a
  marker for the offset check.
- About two hours for stages 1-5, plus an optional endurance run.
- For the four-board set: a 4-port USB 2.0 hub and one USB-A to USB-C data
  cable per board. The hub needs no 5 V supply; step 1.1b says why.
- Only with a Fly Tool-Lite on the carriage: a USB-to-CAN adapter (BTT U2C or
  Mellow FLY-UTOC-1), or the mainboard's own CAN port, and 120 Ω at each end of
  that one link.

## Stage 0 - Before power

No commands, meter and eyes only.

| Check | Expected |
|---|---|
| Every heater board | one USB cable to the host or hub, and its own fused 24 V branch |
| Fly Tool-Lite only: CAN link, power off, between CANH and CANL | ~60 Ω (two 120 Ω terminators in parallel) |
| 24 V at the Hydra screw terminal | 24 V ± 5 %, no sag when the bed heats |
| 5 V rail loaded | under 5 A total; eight dock fans plus one lit LED is roughly 1.5 A |
| Thermistor plugs | seated on all eight, no pinched wires at the docks |
| Dock leakage blockers | fitted, not fouling the nozzle path |
| Heater fuses | 5 A time-delay on the heater circuit, not bypassed |
| Four-board set, power off | four data cables seated in the hub and the host, each board also on its own 24 V branch, none run from a USB port |

## Stage 1 - Identity and cold readings

**1.1 USB IDs.** Every heater board is a USB device. With one board connected at
a time:

```bash
ls -l /dev/serial/by-id/
```

Expected: one entry per board, matching the `serial:` line that board has in
`00_config.cfg` - `usb-Klipper_stm32f446xx_...-if00` for a Hydra,
`usb-Klipper_rp2040_...-if00` for a Micro 4 or one of your own boards. Record
each one next to its board name. An entry that moved is the most common cause of
"Unable to connect".

**1.1b Four Micro 4 boards through one hub.** All four stay plugged in and the
list above shows four paths. With one board disconnected (power off first, as
Mellow asks) exactly that entry goes away, and it returns on the same path.
Record the four paths, the hub model, and whether the hub has a supply of its
own.

The hub does not need one: each board runs from its 24 V input, and the board's
own 5 V and 3.3 V regulators run the RP2040 and its USB transceiver, so the port
carries data only. A bus-powered hub is enough; a powered one such as the BTT
K-Hub V1.0 also works. Record which you used.

Never write `/dev/ttyACM0`: that number changes when a board is plugged in,
removed or reflashed. Then do 1.2 and 1.3, and run 2.1 and 2.2 on one tool from
each board, so every board's heater output is proved.

**1.1c The Fly Tool-Lite CAN link.** This is the only CAN device in the package,
so it is the only link that needs an adapter or a CAN port. With the link up at
1,000,000 baud and only that board powered:

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

Expected: one UUID, matching `__TOOLHEAD_CAN_UUID__` in `00_config.cfg`. Record
it. Skip this step when the carriage is wired straight to the mainboard.

**1.2 Boot.** Restart Klipper.

Expected: `Config Check [OK]`, then `Klipper state: Ready`, then the MCU ready in
Mainsail/Fluidd. Record the exact error text if it is not.

**1.3 State.** `TOOLCHANGER_STATUS`

Expected: a header with `tools=8 direction=… clearance=… push=… mount=… z=…
current=T-1` (`z=unset` until the row is saved, and always unset with
`variable_dock_mount: 'flying_gantry'`), then one line per tool. The shipped row
(`variable_dock_origin` X10 Y0, pitch 40) steps 40 mm: T0 X10, T1 X50 … T7 X290 at
the same Y, each marked `(row)` - example numbers, not your machine's. After
`SET_DOCK_ROW` the lines show your measured row. Record the whole list: a dock off
by one pitch is a setup error, not a firmware bug.

**1.4 Thermistors at rest.** With nothing heated, compare all eight.

Expected: ambient ± 2 °C, all eight within a couple of degrees of each other. A
reading of 0 °C, a negative value or `ADC out of range` is a wiring fault - fix it
before heating anything.

## Stage 2 - Heaters and the shared budget

This stage decides whether the 5 A / ~120 W fuse claim is true on your machine.
That figure is the shipped Hydra build: eight heater outputs on one fuse. A Micro
4 build has one 5 A fuse per board, so no fuse there carries more than two
heaters, about 96 W. Do this stage before any motion.

**2.1 One heater, timed.**

```
SET_HEATER_TEMPERATURE HEATER=extruder TARGET=200
```

Expected: reaches 200 °C and holds within ±2 °C; `heater power` drops below 1.0
and stops oscillating hard. Record the seconds from start to 200 °C and the
settled power. At 48 W from cold that is tens of seconds, not minutes.

**2.2 PID.**

```
PID_CALIBRATE HEATER=extruder TARGET=220
SAVE_CONFIG
```

Expected: completes without `Temperature is not sane` or a thermal-runaway error,
and prints `pid_Kp`, `pid_Ki`, `pid_Kd`. Record the three numbers. Repeat for
`HEATER=extruder1`; you do not need all eight unless one reads oddly in 1.4.

**2.3 The scheduler's own estimate.** With two tools at temperature:

```
_TCH_POWER_STATUS
```

Expected: one line per tool - `T0: … C target … PWM …% ~… W` - then `YUDX heater
estimate: … W of 100 W budget (~120 W fuse limit)`. The estimate is PWM ×
`variable_heater_watts` (48), so two hot tools at steady state read well under
100 W. `HEAT_STATUS` prints the summary form (`est …/100 W (hard 115) | ramping
0/2 | holding: T…`). Record both lines verbatim: the per-tool PWM shows a
cartridge working harder than the others.

**2.4 The fuse, measured.** Queue all eight and clamp the 24 V heater feed:

```
SCHEDULE_HEAT TOOLS="0,1,2,3,4,5,6,7" TARGETS="220,220,220,220,220,220,220,220"
```

Expected: never more than two ramping at once (`variable_max_ramping: 2`), the
rest queued; draw stays under 5 A, two ramping 48 W heaters being about 4 A at
24 V. Record peak amps and the 10-second average while ramping, plus how many were
ramping at the peak. `STOP_STANDBY` empties the queue.

If the peak exceeds 5 A, check `variable_max_ramping` first - more than two
ramping means a constant was edited - then use [the table
below](#if-the-peak-is-above-5-a).

**2.5 Heating-gain sanity.** From cold, start one heater at 200 °C and watch the
first 20 s.

Expected: no `Heater extruder not heating at expected rate` warning.
`verify_heater` uses `check_gain_time: 20` and `heating_gain: 1`; a warning at
48 W means the gain constant is wrong for these cartridges - record the message
and the trace.

**2.6 Hydra heater enable (`HEATER ENABLE: PB12`).** Nothing to wire. Pulsar3D's
Hardware Reference for revision 1.2 lists no heater-enable input, and the vendor
example drives the eight outputs directly; the caption names a production point
with no pad, header or test point. A heat from 2.1 that rises is the whole check.
If a heater does not rise, ask Pulsar3D which revision ties the heater bank to
PB12 before adding any pin, and send 2.1 to 2.5 as the evidence. Do not add an
`[output_pin]` for it: that would switch an undocumented net.

### If the peak is above 5 A

The config holds the arithmetic: a ~5 A fuse at 24 V, about 120 W;
`variable_max_ramping: 2`; `variable_heater_watts: 48`.

| Peak, two ramping | What it means | What changes |
|---|---|---|
| under 5 A | your cartridges match the 48 W the scheduler assumes | nothing |
| 5-6 A | around 60-72 W each | `variable_heater_watts` set to the real rating, and `variable_max_ramping: 1` so one heats at a time; re-run 2.1 to confirm one alone stays under 5 A |
| one heater alone over 5 A, or the fuse blows with one heating | the cartridge is beyond the 120 W this build assumes | stop, do not print, report the rating and the reading |

The published limits are 100 W per heater channel, a 5 A shared heater fuse
(~120 W at 24 V) and 20.5 A total board input, in the [Hardware
Reference](https://github.com/Pulsar3D-Official/Hydra/blob/main/Hardware%20Reference.md).
A larger fuse is not something this package can answer with: the settings are
written for a 5 A one. If your machine needs more, that is your hardware decision
and a settings change that has to come back into the repository as a new tagged
build - say so in the report and keep the machine offline until it does. The four
Mellow Fly Micro 4 boards in [the board set](../board-sets/mellow-micro4-x4/README.md)
put two hotends on each board, which lifts the shared-heater limit.

## Stage 3 - Latch and docks, cold

No heat needed: `min_extrude_temp` is 0 on all eight tools, so the latch moves on
a cold machine. Bed empty, hand near the emergency stop.

**3.1 Dry geometry.**

```
TEST_DOCK TOOL=0 DRY=1
```

Expected: `TEST_DOCK T0 start=(…) push=(…) dry=1` then `done`, with the standoff
`variable_dock_clearance` (50 mm) from the dock centre on the
`variable_dock_direction` side; for the shipped row and `Y+`, start Y −50 and push
Y +1. The refusals come in this order and none of them is a fault: until
`SET_DOCK_ROW` has run at all, `TEST_DOCK: T0 dock is not calibrated`; with a row
saved but no height, `T0 dock height is not set`; with the placeholder row
(`variable_dock_origin` Y = 0) the standoff is off the bed, so the bounds check
refuses with a message naming X, Y and the axis limits. `flying_gantry` gives
neither Z refusal. Record both points and the Z used.

**3.2 Real dock cycle, cold.**

```
TEST_DOCK TOOL=0
```

Expected: travel to the standoff, `E-5` to open the gears, push 1 mm, `E+6` to
close, travel back. It moves to that dock and back - it does not change tools - so
you should hear the latch engage and see the tool seat. No extrusion, no grinding.
Record: latch engaged (yes/no), tool seated (yes/no), any noise.

**3.3 Every dock.** `TEST_ALL_TOOLS`

Expected: `YUDX: testing T0` … `T7`, then `YUDX: all tools tested`. Record every
tool that failed and what it did instead (stalled, missed the latch, dragged).

**3.4 Timing.** With a stopwatch, time one `T0` to `T1` change from the console.

Expected: about 4-6 s with these speeds (60 mm/s docking, 120 mm/s travel), longer
with a wiper saved (18 mm, 3 passes at 250 mm/s). This is the number the preheat
lead time is tuned against. Upstream quotes about 1 s for the same mechanism at its
own speeds; if you raise `variable_docking_speed` and `variable_travel_speed`,
record the new time here.

**3.5 Wiper.** `SET_WIPE_POS TOOL=0 X=… Y=… [DIR=Y-]`, then a change to T0.

Expected: three 18 mm passes at Z 2.5 mm, finishing away from the dock and never
crossing the neighbouring dock (keep the travel under your measured pitch). A
change with no wiper saved prints `wipe skipped` - correct, not a bug.

## Stage 4 - Geometry

**4.1 Probe repeatability.**

```
PROBE_ACCURACY
```

Expected: `range` under 0.05 mm (`samples_tolerance: 0.05`, 3 samples, median).
Record min, max and range. Then `PROBE_CALIBRATE` and `SAVE_CONFIG`, and record
the `z_offset`.

**4.2 Levelling.** `QUAD_GANTRY_LEVEL` (or `Z_TILT_ADJUST`), then
`BED_MESH_CALIBRATE` if the printer defines it.

Expected: both complete using the Omron bed switch, no separate probe. Record the
mesh range; a large number points at a gantry problem, not at this package.

**4.3 Nozzle offsets survive a change.** Set a visible offset on one tool:

```
SAVE_TOOL_OFFSET TOOL=1 X=5 Y=0 Z=0
T1
T0
T1
```

Expected: T1's nozzle sits 5 mm off the reference both times it is mounted - the
offset is not reverted. Then clear it with `SAVE_TOOL_OFFSET TOOL=1 X=0 Y=0 Z=0`.
Record: offset applied on first mount (yes/no), still applied after T0 → T1
(yes/no). If the second mount reverts, the R27 fix is not in the loaded config.

## Stage 5 - The print path

Use a real sliced file, not a hand-typed macro call.

**5.1 Start.** `START_PRINT` via the slicer's start G-code, with `TOOLS_ORDER` from
the post-processor.

Expected: the initial tool is queued through the scheduler (`PRIORITY`), the
machine waits for it, and each later tool is promoted one change ahead. Record:
did the initial tool wait, and did the next tool arrive hot at the change? A cold
arrival on a short pass is why the preheat lead time exists - increase `--lead`.

**5.2 Pause and resume.** `PAUSE` mid-print, wait a minute, `RESUME`.

Expected: `PAUSE` docks the mounted tool (ooze lands on its blocker) and drops the
other used tools to their standby temperature - their own `standby_temp` when that
is above 0, otherwise `variable_idle_temp` (170 °C); `RESUME` picks the tool up,
purges 10 mm at its wiper, and returns to the paused position. Record the position
error after resume (measure a mark on the print) and whether the purge happened.

**5.3 Cancel.** `CANCEL_PRINT` during a print.

Expected: the tool is parked, heaters cool, state resets, and no heater keeps a
target.

**5.4 End.** `END_PRINT`.

Expected: the tool parks first (gear E-moves need that order), the standby chain
stops, then heaters turn off. No tool left mounted.

## Stage 6 - Endurance

**6.1** `TOOLCHANGE_DEMO SAMPLES=50` - fifty random changes, unattended but
supervised. Expected: no failures, no drift in dock position, no loosening.

**6.2 Optional overnight run.** 200-500 changes. Upstream validated 2000 on the
mechanism; anything you find here is more useful than a number.

## Unload and latch, against the published values

Upstream publishes `extruder_open_dist: 5`, `extruder_close_dist: 6` and
`push_distance: 1`
([toolhead.cfg](https://github.com/dumplinglab/YUDX-tool-changer/blob/main/Gcode/Klipper/toolhead.cfg));
the shipped defaults are the same three, so nothing needs tuning first.
`UNLOAD_FILAMENT` uses a staged retract (2.5 mm steps, 0.5 mm reset, 40-59 mm
total) because one pull past ~3 mm trips the one-way bearing and opens the clamp.
Confirm the lock point on your unit: with a tool mounted, retract 5, 10, 20 and
40 mm in one move and record where the clamp releases. A staged step plus its
reset must stay below that distance.

## What to post back

Use the [hardware validation
form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml)
and give the step number of every result, plus the milestone you reached (the
mapping is on [Start here](getting-started.md#the-twelve-steps)). It asks for the
machine, the heater boards, the carriage (nothing, or a Fly Tool-Lite), the host
and Klipper version, the cartridge ratings, the build and the values you changed.

- **Results:** `Step | Expected (this runbook) | Actual | PASS or FAIL`, starting
  `2.1 | ~200 C, settles +/-2 C` and `2.4 | <= 5 A, max 2 ramping`.
- **Failures:** the exact command, the full console output (copy/paste, not a
  paraphrase) and what you expected. Paste text for the console; a screenshot is
  fine for a Mainsail notification.
- **Not tested:** the steps you skipped and why. An honest gap is useful; a
  simulated or "should work" result is not.

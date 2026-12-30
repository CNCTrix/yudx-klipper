# Hardware validation runbook

This is the checklist from a built machine to a first tool change and print.
Record a reading at every step. A step is **PASS** only when the expected reading
is met — "looked fine" is not a result. If a step fails, stop there; later steps
assume earlier ones work.

> **Omron safety rule:** never home Z, run `QUAD_GANTRY_LEVEL` /
> `Z_TILT_ADJUST`, or run `BED_MESH_CALIBRATE` with a hotend mounted. The Omron
> button sits above the nozzle tip, so a loaded nozzle would hit the bed first.
> Run `PARK_TOOL` first (or remove the tool by hand and run `RESET_TOOL_STATE`)
> and check `TOOLCHANGER_STATUS` shows `current=T-1`. `START_PRINT` enforces
> this and refuses to start while a tool is mounted. `PROBE`,
> `PROBE_CALIBRATE` and `PROBE_ACCURACY` also refuse while a tool is mounted.
> The opt-in `optional/level_guards.cfg.example` wraps leveling and mesh
> commands; its `BED_MESH_CALIBRATE` wrapper parks a mounted tool first when
> `variable_park_before_mesh` is `True` (default) and refuses when the axes are
> not homed.

## Stage 0 — Before power (power off)

| Check | Expected |
|-------|----------|
| Every heater board | One USB cable to host/hub, its own fused 24 V branch |
| Fly Tool-Lite CAN | ~60 Ω across CAN_H/CAN_L (two 120 Ω terminators) |
| 24 V at Hydra input (Hydra build) | 24 V ± 5 %, no sag when bed heats |
| 5 V rail (Hydra only) | Under 5 A total (8 dock fans + 1 LED ≈ 1.5 A); Micro 4 dock fans are 24 V |
| Thermistor plugs | Seated on all eight, no pinched wires |
| Dock leakage blockers | Fitted, not fouling nozzle path |
| Heater fuses | Hydra: 5 A time-delay, not bypassed. Four Micro 4 boards: 7.5 A or 10 A per board branch |
| Four Micro-4 boards | Four USB cables in hub, each board on its own 24 V branch |

---

## Step 1 — Identity and cold readings

**1.1 USB IDs.** Plug one board in at a time:
```bash
ls /dev/serial/by-id/
```
Expected: one entry per board matching its `serial:` in `00_config.cfg`. Record each path next to its board name (`HOTEND_1_2`, etc.).

For four Micro-4 boards: leave all four on the hub, run the command, unplug one — exactly one line should disappear. Never write `/dev/ttyACM0`.

**1.1b Four Micro-4 boards through one hub:** All four stay plugged in; unplug one at a time to verify each path.

**1.1c Fly Tool-Lite CAN:**
```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```
Expected: one UUID, matching `__TOOLHEAD_CAN_UUID__`. Skip if the board is wired directly to the mainboard.

**1.2 Restart Klipper.** Expected: `Config Check [OK]`, then `Klipper state: Ready`.

**1.3 Tool state:** `TOOLCHANGER_STATUS`. Expected: tool count, current tool, and dock/offset lines for T0-T7. Board identity was checked in 1.1; with a Tool-Lite, `canbus_query.py can0` shows `Application: Klipper` after flashing.

**1.4 Thermistors at rest.** All eight within a couple of degrees of ambient. `0 °C`, negative, or `ADC out of range` is a wiring fault — fix before heating anything.

---

## Step 2 — Heaters and the shared budget

**2.1 One heater, timed.**
```bash
SET_HEATER_TEMPERATURE HEATER=extruder TARGET=200
```
Expected: reaches 200 °C and holds within ±2 °C. Record seconds to reach target and settled power.

**2.2 PID.**
```bash
PID_CALIBRATE HEATER=extruder TARGET=220
SAVE_CONFIG
```
Expected: completes without `Temperature is not sane`. Prints `pid_Kp`, `pid_Ki`, `pid_Kd`.

**2.3 Heating scheduler.** With two tools at temperature:
```bash
_TCH_POWER_STATUS
```
Expected: on the Hydra, `YUDX heater estimate: … W of 100 W budget (~120 W fuse limit)`; on four Micro 4 boards, `… W of 200 W budget (two boards at a time, 7.5 A or 10 A fuse per board)`. The estimate is PWM × 48 W per heater. Two heaters at steady state read well under the budget.

**2.4 Fuse measurement.** With all eight heaters at target:
```bash
SCHEDULE_HEAT TOOLS="0,1,2,3,4,5,6,7" TARGETS="220,220,220,220,220,220,220,220"
```
Expected: on the Hydra, never more than two ramping at once (2 × 48 W ≈ 4 A total at 24 V); on four Micro 4 boards, two boards (four heaters) ramp together under `max_ramping: 4` and the 200 W budget, about 8 A total at 24 V, and the rest wait their turn. Record peak amps. Then:
```bash
STOP_STANDBY
```

Hydra: the branch stays under 5 A; check `variable_max_ramping` is 2 and `variable_heater_watts` is 48, and keep the added 24 V supply under 240 W / 10 A. Four Micro 4 boards: measure each board's branch and stay under its 7.5 A or 10 A fuse (two heaters on one board are about 4 A at 24 V); check `variable_max_ramping` is 4, `variable_max_watts` is 200 and `variable_heater_watts` is 48, and keep the added 24 V supply under 360 W / 15 A. If a branch exceeds its fuse rating, or one heater alone draws over the board or cartridge rating, stop and find the fault.

---

## Step 3 — Latch and docks, cold

**3.1 Dry geometry.**
```bash
TEST_DOCK TOOL=0 DRY=1
```
Expected: `TEST_DOCK T0 start=(…) push=(…) dry=1` then `done`. Travels to standoff and back with no gear moves. If not calibrated yet: `TEST_DOCK: T0 dock is not calibrated`.

**3.2 Real dock cycle, cold.**
```bash
TEST_DOCK TOOL=0
```
Expected: travel to standoff, `E-5` to open gears, push 1 mm, `E+6` to close, travel back. You should hear the latch engage and see the tool seat. Record: latch engaged (yes/no), tool seated (yes/no), any noise.

**3.3 Every dock.** `TEST_ALL_TOOLS`
Expected: `YUDX: testing T0` … `T7`, then `YUDX: all tools tested`. Record any board that fails and what it did.

**3.3b One dock, repeated.** With no tool mounted and the axes homed:
```bash
TEST_TOOL TOOL=2 COUNT=3
```
Expected: `YUDX: TEST_TOOL T2 load 1/3` … `unload 1/3` … `done (3 round trip(s))`, ending with no tool mounted. Use this to isolate one dock. If a tool is mounted first, it stops and names `PARK_TOOL`.

**3.4 Wiper.** `SET_WIPE_POS TOOL=0 X=… Y=… [DIR=Y-]`, then `T0`.
Expected: three passes at Z 2.5 mm, finishing away from the dock and never crossing the neighboring dock. A change with no wiper saved prints `wipe skipped` — correct, not a bug.

---

## Step 4 — Geometry

**4.1 Probe repeatability and Z offset.** With **no hotend mounted**, home
(`G28`), then:
```bash
PROBE_ACCURACY
```
Expected: `range` under 0.05 mm. Do **not** run `PROBE_CALIBRATE` with a hotend
loaded; the nozzle would hit the bed before the Omron triggers. Instead measure
`[probe] z_offset` with the T0 paper method in [offset calibration](offset-calibration.md),
set it to the negative value in your installed `toolchanger/00_config.cfg`,
restart Klipper, and record the value. Confirm `position_min` in `[stepper_z]`
is at least as negative as `z_offset` (for example `-5`) so probing can reach
the trigger.

**4.2 Leveling.** After the restart, still with **no hotend mounted**, home
(`G28`), then run `QUAD_GANTRY_LEVEL` (or `Z_TILT_ADJUST`), then
`BED_MESH_CALIBRATE` if present. Expected: all complete using the Omron switch,
no separate probe. Record mesh range; a large number points at a gantry
problem, not this package.

**4.3 Nozzle offsets survive a change.** Set a visible offset on one tool:
```bash
SAVE_TOOL_OFFSET TOOL=1 X=5 Y=0 Z=0
T1
T0
T1
```
Expected: T1's nozzle sits 5 mm off the reference both times. Then clear it:
```bash
SAVE_TOOL_OFFSET TOOL=1 X=0 Y=0 Z=0
```

---

## Step 5 — The print path

**5.1 Start.** With no tool mounted, run `START_PRINT` from your slicer (with `TOOLS_ORDER=` from the post-processor).

Expected: the initial tool is queued through the scheduler, machine waits for it, each later tool is promoted one change ahead. If a tool is mounted, `START_PRINT` stops with an error naming it instead of homing or leveling.

**5.2 Pause and resume.** `PAUSE` mid-print, wait a minute, `RESUME`.
Expected: the mounted tool is docked (ooze lands on its blocker), other used tools drop to standby temperature; `RESUME` picks the tool up, purges 10 mm at its wiper, returns to paused position.

**5.2b Pickup ooze control.** During a print or pause, the pickup close is shortened by `variable_print_unretract_short` (default 1.0 mm). Watch that the latch closes fully and the nozzle stays clean; if the gears do not lock reliably, set it to `0` in `00_config.cfg` or lower it. Unloads and changes outside a print close fully, so repeated changes cannot walk the latch open. This check needs the machine.

**5.3 Cancel.** `CANCEL_PRINT` during a print.
Expected: the tool is parked, heaters cool, state resets, no heater keeps a target.

**5.4 End.** `END_PRINT`.
Expected: the tool parks first (gear E-moves need it mounted), heaters turn off. No tool left mounted.

---

## Step 6 — Endurance

**6.1** `TOOLCHANGE_DEMO SAMPLES=50` — fifty random changes, unattended but supervised.
Expected: no failures, no dock drift, no loosening.

**6.2 Optional overnight run.** 200–500 changes. Anything you find here is more useful than a number.

---

## Confirming clamp release (one-way bearing check)

With a tool mounted, retract 5, 10, 20, 40 mm in one move:
```bash
G1 E-40 F1800
```
The clamp should release at 5 mm (past the ~3 mm where the one-way bearing locks). `UNLOAD_FILAMENT` uses staged retracts (2.5 mm steps, 0.5 mm reset) precisely because a single pull past ~3 mm trips the clamp.

---

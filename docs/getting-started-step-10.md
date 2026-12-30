# Step 10 — Heating measurement with a clamp meter (optional but suggested)

This step is optional but suggested: measuring the real heater amps with a clamp meter confirms your
heater budget stays under your fuse rating. The scheduler only *estimates* draw from PWM duty cycle;
a clamp meter on the live feed gives the real number. If you skip this step, still check
`_TCH_POWER_STATUS` and keep the measured draw under your board fuse rating (validation.md).

**Where these commands run:** every command here is a **Klipper G-code command
or macro** typed into the Mainsail/Fluidd console, **one at a time**, and sent
with Enter. They are not Python scripts and do not run in your PC's terminal.
Heating is asynchronous: wait for the target temperature (or for the requested
macro to finish) before sending the next command.

1. Clamp the meter around one feed wire of the heater circuit you are
   measuring. Use a clamp meter rated for at least 10 A.
2. Heat one hotend with this Klipper command in the console:

   ```
   SET_HEATER_TEMPERATURE HEATER=extruder TARGET=200
   ```

   Replace `200` with your test temperature. Let it settle and read the clamp
   meter. This is a built-in Klipper command, not Python.
3. To measure the full heater budget, send this Klipper macro as one command:

   ```
   SCHEDULE_HEAT TOOLS="0,1,2,3,4,5,6,7" TARGETS="220,220,220,220,220,220,220,220"
   ```

   It schedules all eight hotends through the package's heater scheduler.
   Wait for them to reach target, clamp the feed wire and write down the
   highest current reading — this is your real amps for all eight hotends.
4. Check the scheduler's estimate in the console with this read-only Klipper
   macro:

   ```
   _TCH_POWER_STATUS
   ```

   Compare the estimate with the budget: the shipped Hydra copy ramps at most
   two heaters at a time (`variable_max_ramping: 2`, `variable_max_watts: 100`
   soft / `variable_hard_watts: 115` hard, shared 5 A time-delay fuse). The
   generated Micro 4 copy sets `variable_max_ramping: 4`,
   `variable_max_watts: 200` and `variable_hard_watts: 220`, so two boards
   (four heaters) ramp together within the 200 W heater budget until all are
   running (7.5 A or 10 A fuse per board).
5. When finished, cancel any queued heating and turn every tool heater off with
   this Klipper macro:

   ```
   COOL_ALL
   ```

   `STOP_STANDBY` alone only cancels the queue; heaters that already started
   keep their targets. `COOL_ALL` cancels the queue and sets every heater
   target to 0. Wait for the heaters to cool before touching the hotends.

Compare the measured current with your fuse rating and with
[Hardware validation](validation.md). Do not leave a reading unrecorded, and do
not continue if a fuse rating is exceeded.

---

**Done.** You've completed all ten steps. Optional next steps:
- [KAMP, exclude object and filament sensors](../integrations/README.md)
- [Virtual Testing](../Virtual%20Testing/README.md) to load the config on a computer before touching the printer

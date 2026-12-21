# Step 9 — First tool change (cold)

**Where these commands run:** every command here is a **Klipper G-code macro**
typed into the Mainsail/Fluidd console, **one at a time**. They are not Python
scripts and do not run on your PC. Wait for each command to finish and all
motion to stop before sending the next one.

**Safety first:** make sure no hotend is mounted (`PARK_TOOL` if one is;
`TOOLCHANGER_STATUS` must show `current=T-1`). Never home Z, level or mesh with
a tool mounted. Keep your hand near the emergency stop while testing.

1. Confirm the machine state with this Klipper macro in the console:

   ```
   TOOLCHANGER_STATUS
   ```

   It reports the current tool and dock coordinates without moving.
2. Home the printer with this Klipper command in the console:

   ```
   G28
   ```

3. Dry-run one dock with this Klipper test macro:

   ```
   TEST_DOCK TOOL=0 DRY=1
   ```

   `DRY=1` travels to the standoff and push point and back without moving the
   latch gears. Watch that the coordinates match the dock and the path is
   clear.
4. Make the first cold change with this Klipper macro:

   ```
   CHANGE_TOOL TOOL=1
   ```

   Wait for the whole change to finish while supervising, with your hand near
   the stop button. It exercises the latch cold; no heater is needed.

See [First tool change](first-change.md) for the complete cold checklist
(`TEST_DOCK`, `TEST_ALL_TOOLS`, `PARK_TOOL`, wipers and offsets) and the
expected replies from each macro.

---

**Continue to next step:** [Step 10 — Heating measurement](getting-started-step-10.md)

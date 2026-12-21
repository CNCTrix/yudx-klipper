# Step 7 — Find where the docks are

**Where these commands run:** every command below is a **Klipper G-code
command or macro**, typed **one at a time** into the Mainsail/Fluidd console
(or an SSH G-code console) and sent with Enter. They are not Python scripts and
do not run in your PC's terminal. Wait for each command to finish (and any
motion to stop) before sending the next one.

1. If a hotend may be mounted, send `PARK_TOOL`, then send
   `TOOLCHANGER_STATUS`. With **no hotend mounted**, `TOOLCHANGER_STATUS`
   shows `current=T-1`. Never home Z, level or mesh with a tool mounted.
2. Home the printer with `G28`. Make sure no hotend is mounted first: the
   Omron button sits above the nozzle tip.
3. Fit tool T0 into dock 1 by hand, then use the **Move** panel in
   Mainsail/Fluidd (not a script) to move X, Y and Z until the tool sits
   exactly in the dock.
4. Save the dock row by typing this one Klipper macro command in the console:

   ```
   SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
   ```

   Replace the numbers with your measured values. `X` and `Y` are the middle
   of dock 1. `Z` is the dock height; skip it if your docks ride the gantry
   (`flying_gantry`). `PITCH` is the distance from dock 1 to dock 2. The macro
   prints one line per tool plus a saved summary, and persists the row.
5. For any dock that is slightly off, type one correction per dock in the
   console and wait for it to finish before the next:

   ```
   SET_DOCK TOOL=n X=.. Y=..
   ```

   Replace `n` with the tool number (`0` through `7`) and the dots with your
   measured coordinates.
6. Once the docks are set, calibrate the Omron-to-T0 `[probe] z_offset` with
   the paper method and each nozzle's offsets relative to tool 0 on the YUDX
   sexball. The `z_offset` itself is a value you edit in
   `toolchanger/00_config.cfg` (a Klipper config text file, not a script); the
   per-tool offsets are saved with the Klipper console command
   `SAVE_TOOL_OFFSET TOOL=1 X=... Y=... Z=...`, one tool at a time. See
   [offset calibration](offset-calibration.md) for the full procedure and the
   never-probe-with-a-hotend-mounted warning.

---

**Continue to next step:** [Step 8 — Check the values](getting-started-step-08.md)

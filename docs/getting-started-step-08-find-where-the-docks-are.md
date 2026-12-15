# Step 8 — Find where the docks are

Home the printer (`G28`). Fit tool T0 into dock 1 by hand. Use the **Move** panel in
Mainsail/Fluidd to move X, Y, Z until the tool sits exactly in the dock.

Type in the console:

```
SET_DOCK_ROW X=10 Y=200 Z=200 PITCH=40
```

Replace the numbers with your measured values. `X` and `Y` are the middle of dock 1. `Z`
is the dock height; skip it if your docks ride the gantry (`flying_gantry`). `PITCH` is
the distance from dock 1 to dock 2. You will get eight lines back, one per tool. Run
`SET_DOCK TOOL=n X=.. Y=..` for any dock that is slightly off.

Once the docks are set, calibrate each nozzle's offset relative to tool 0. See
[offset calibration](offset-calibration.md) for the full procedure using the Omron
probe and YUDX sexball.

---

**Continue to next step:** [Step 9 — Check the values](getting-started-step-09-check-the-values.md)
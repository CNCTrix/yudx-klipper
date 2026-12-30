# Step 2 — Wire the boards (power off)

**Scripts in this step:** none. Keep the power off; there is no Python script
to run on your PC and no Klipper command to type yet.

See [Wiring and power](../wiring/README.md) for the full schemes, fusing, grounding and
the CAN link.

- Every heater board gets its **own fused 24 V branch** from a bus bar. Hydra: one 5 A
  time-delay fuse (factory, shared by all 8 heaters). Four Micro 4 boards: one 7.5 A or
  10 A fuse per board.
- The eight hotend heater, thermistor and dock-fan connections are the same for one
  Hydra and four Micro 4 boards; only which board pin they use changes.
- Four Micro 4 boards use one USB 2.0 hub, one cable per board. Every heater board is a
  USB device; the Fly Tool-Lite is the only CAN device.
- Fly Tool-Lite CAN uses one CAN link through a USB-to-CAN adapter (U2C, UTOC-1 or
  UTOC-3) or the mainboard's own CAN port. Keep 120 Ω at both ends of that one link.
- One ground reference only — do not bond the supplies at more than one point.
- Measure CAN_H to CAN_L with everything off: **~60 Ω** means two terminators (correct);
  ~120 Ω means one is missing.

---

**Continue to next step:** [Step 3 — Flash the boards](getting-started-step-03-flash-the-boards.md)

# Step 9 — Check the values that differ between machines

See [Per-printer verification](verify.md) — check pins, stop positions and temperatures
before starting heaters. Also confirm `endstop_pin: probe:z_virtual_endstop` and a
negative `position_min` at least as low as the negative `[probe] z_offset` in your
printer's own `[stepper_z]`.

---

**Continue to next step:** [Step 10 — First tool change](getting-started-step-10-first-tool-change.md)
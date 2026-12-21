# Step 10 — Heating measurement with a clamp meter

See [Hardware validation](validation.md). Start the heaters, clamp the feed wire, and
write down the highest current reading. Compare it to your fuse rating: 5 A time-delay
shared by all eight heaters on the Hydra, or 7.5 A / 10 A per board on the four Micro 4
boards. The shipped Hydra copy ramps at most two heaters at a time (`max_ramping: 2`,
100 W soft / 115 W hard). The generated Micro 4 copy sets `max_ramping: 8`,
`max_watts: 400` and `hard_watts: 420`, so all four pairs can heat together within
the 400 W heater budget. Run `_TCH_POWER_STATUS` and check the estimate against the
budget.

---

**Done.** You've completed all ten steps. Optional next steps:
- [KAMP, exclude object and filament sensors](../integrations/README.md)
- [Virtual Testing](../Virtual%20Testing/README.md) to load the config on a computer before touching the printer
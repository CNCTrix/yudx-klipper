# Known limits and open issues

These four limits are now published on the repository issue tracker, so anyone
can report against them. The text below is kept as the record of what each one
covers and what a useful report contains.

- [#7 Hardware validation: no live heat, motion, CAN or docking test yet](https://github.com/CNCTrix/yudx-klipper/issues/7)
- [#6 KAMP adaptive mesh and inline filament sensors need hardware reports](https://github.com/CNCTrix/yudx-klipper/issues/6)
- [#5 Converter cannot choose pins, offsets, interface or firmware](https://github.com/CNCTrix/yudx-klipper/issues/5)
- [#4 HelixScreen: per-tool filament mapping may not show for macro-based changers](https://github.com/CNCTrix/yudx-klipper/issues/4)

## 1 — Hardware validation not yet performed

**Issue:** [#7](https://github.com/CNCTrix/yudx-klipper/issues/7)

Only the virtual harness (Test 1) and the example configurations (Test 3) have
been checked. Unverified on a physical machine: hotend heating and PID with all
eight tools, the shared 5 A / ~120 W heater budget and `_TCH_POWER_STATUS`, CAN
discovery and UUID labelling, dock alignment and `TEST_DOCK`, gear E-moves and
nozzle offsets, tool-change timing and the JIT preheat, and probe homing / QGL /
bed mesh.

**Reports go through the form, not this thread.** The
[hardware validation form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml)
asks the same questions in the same order, so reports can be compared rather than
read one at a time; this issue records the limit itself.

**Report by milestone.** [For testers](https://github.com/CNCTrix/yudx-klipper/blob/main/docs/testers.md)
lists the work as these eight, so the form asks which one was reached: build the machine; wire it, power off; flash the
boards and record their IDs; install the settings; set the dock row; check the
per-printer values; first cold tool change; measure the heater current. Milestones 1 and 2 are the reporter's own machine, so they are
reported only if the docs disagreed with it.

**What the form asks for:** the milestone number, board set and firmware, the
Klipper version, the build, heater rating, the measured current, the exact
command, expected vs actual, pass or fail, the full console output as text, and
the milestones not done. Do not report a simulated result as a hardware result.


## 2 — Opt-in features untested on hardware

**Issue:** [#6](https://github.com/CNCTrix/yudx-klipper/issues/6)

`integrations/README.md` documents KAMP adaptive mesh (`ADAPTIVE_MESH=1` on
`START_PRINT`) and per-tool inline motion/runout sensors
(`optional/filament_motion.cfg.example`). Both are inert unless enabled, but
neither can be called supported without a real report.

**What to report:** how you enabled it, Klipper/Mainsail versions, the macro
output, and whether it matched the guide.

## 3 — HelixScreen per-tool mapping may not appear

**Issue:** [#4](https://github.com/CNCTrix/yudx-klipper/issues/4)

HelixScreen's per-tool filament panel appears only for changers it recognises
(the viesturz `[toolchanger]` object or MedusaHC). This package uses plain
`T0`–`T7` macros, so the panel may be absent. Spoolman tracking still works
through `SET_ACTIVE_SPOOL` and `SET_TOOL_SPOOL`.

**What to report:** HelixScreen version, whether the panel appeared, and whether
`SET_TOOL_SPOOL` changed the active spool.

## 4 — Converter scope

**Issue:** [#5](https://github.com/CNCTrix/yudx-klipper/issues/5)

`Printer Config Converter/` prepares a reversible copy of an existing config and
comments out clashing sections. It deliberately does not choose pin names or MCU
IDs, dock coordinates or offsets, the CAN/USB/direct interface, or which
firmware to flash — still the most common source of confusion on a first
conversion.

**What to report:** which decision was unclear, the config you started from, and
what you expected. Device IDs are fine; remove Wi-Fi credentials, passwords and
API keys.

## 5 — Gaps in the procedure, walked 2026-12-13

Walked the order from unboxing to a working eight-tool changer across all four
builds. The steps with no page were fixed the same day:

- **Incoming inspection** — `docs/parts.md`: what each way arrives as, what to
  look at on a board before building, what no box holds, and the paper table for
  the UUIDs.
- **Host preparation and the adapter** — `docs/host-setup.md`: Katapult and
  `flashtool.py`, the `can0` file at 1 Mbit/s with `allow-hotplug`, the U2C and
  UTOC-1 settings, and the node count to expect on each build.
- **A board that stops answering, or a replaced board** — `docs/recovery.md`.
- **The first print** — `docs/printing.md` now has a two-tool first print, which
  is where the offsets, the preheat lead and the end sequence show up.
- **Step 11 of the tester page** — now says the 5 A figure is the one-Hydra
  build and that a board set states its own limit.
- **Mounting and the harness** — stated as the builder's job on both board-set
  pages, with the connector, the gauge, the fuse and the labelling rule.
- **Dock LEDs on the nine-board set** — the one-chain route now has its wiring
  (data chain of eight, 5 V, about 60 mA each).

Still open after that pass:

- **No bracket exists** for a Micro 4 in the frame or a Tool-Lite at a dock. The
  pages say so; the part still has to be designed or printed.
- **The nine-board LED section** is not written by `configure.py`: the route is
  documented, and the `[neopixel]` block with `chain_count: 8` must be added by
  hand until a revision ships it.
- **Correction to the walk itself:** it reported that the Micro 4 page had no
  before-power list. The page has one, `Before you power it on`; the miss was in
  the walk, not in the page.

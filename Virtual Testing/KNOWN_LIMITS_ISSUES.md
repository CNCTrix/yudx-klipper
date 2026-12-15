# Known limits and open issues

These four limits have issue records on the repository issue tracker. Three are
open (#4, #6 and #7) and #5 is closed as documented scope. The text below is
the record of what each one covers and what a useful report contains.

- [#7 Hardware validation: no live heat, motion, CAN or docking test yet](https://github.com/CNCTrix/yudx-klipper/issues/7)
- [#6 KAMP adaptive mesh and inline filament sensors need hardware reports](https://github.com/CNCTrix/yudx-klipper/issues/6)
- [#5 Converter cannot choose pins, offsets, interface or firmware](https://github.com/CNCTrix/yudx-klipper/issues/5) — closed 2026-12-14 as documented scope
- [#4 HelixScreen: per-tool filament mapping may not show for macro-based changers](https://github.com/CNCTrix/yudx-klipper/issues/4)

## 1 — Hardware validation not yet performed

**Issue:** [#7](https://github.com/CNCTrix/yudx-klipper/issues/7)

Only the virtual harness (Test 1) and the example configurations (Test 3) have
been checked. Unverified on a physical machine: hotend heating and PID with all
eight tools, the Hydra shared 5 A / ~120 W heater budget, the Micro 4 per-board
fuses and 400 W all-pair copy, `_TCH_POWER_STATUS`, USB
paths and UUID labelling, the Fly Tool-Lite's CAN discovery, dock alignment and
`TEST_DOCK`, gear E-moves and
nozzle offsets, tool-change timing and the JIT preheat, and probe homing /
QGL / bed mesh with the Omron D2F-01 switch on `toolhead:gpio22`. The Omron
button touches the bed directly at a fixed height regardless of which nozzle is
loaded, so Z homing must be done with no hotend loaded — the nozzle extends
below the Omron button and would crash into the bed first.

**Reports go through the form, not this thread.** The
[hardware validation form](https://github.com/CNCTrix/yudx-klipper/issues/new?template=hardware-validation.yml)
asks the same questions in the same order, so reports can be compared rather than
read one at a time; this issue records the limit itself.

**Report by milestone.** [Start here](https://github.com/CNCTrix/yudx-klipper/blob/main/docs/getting-started.md)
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

Why it's an issue: `integrations/README.md` documents KAMP adaptive mesh
(`ADAPTIVE_MESH=1` on `START_PRINT`) and per-tool inline motion/runout sensors
(`optional/filament_motion.cfg.example`). Both are inert unless enabled, but
neither can be called supported without a real hardware report. KAMP needs the
Omron probe (already configured as `[probe]` on `toolhead:gpio22`) to probe the
bed, and the filament sensors need one inline sensor per tool — neither has been
verified on a physical printer.

The solution for KAMP: Install KAMP on the host, add `[exclude_object]` and the
two KAMP includes to `printer.cfg`, pass `ADAPTIVE_MESH=1` to `START_PRINT`,
and confirm `BED_MESH_CALIBRATE` runs with the Omron probe. The Omron button
touches the bed directly at a fixed height regardless of nozzle, so KAMP gets a
consistent reference.

The solution for filament sensors: Copy
`optional/filament_motion.cfg.example` into your install folder as a `.cfg`
file, replace `Hydra:SW1`…`Hydra:SW8` with real pins, set `pause_on_runout:
True`, and confirm only the mounted tool's sensor is active during a print.

**What to report:** how you enabled each feature, Klipper/Mainsail versions, the
macro output, and whether it matched the guide.

## 3 — HelixScreen per-dock panel and spool switching

**Issue:** [#4](https://github.com/CNCTrix/yudx-klipper/issues/4)

Why it's an issue: HelixScreen's own source counts the extruder heaters Klipper
reports. With this package's eight `[extruder]` sections, the per-dock panel
should appear without `klipper-toolchanger`. But no screen has shown it yet, so
we cannot confirm HelixScreen actually displays eight docks or switches spools
per tool. Additionally, HelixScreen reads `SET_ACTIVE_SPOOL` in each `Tn`
template and leaves the active spool to the macros — if `SET_TOOL_SPOOL` was
never assigned for a tool, HelixScreen will show no spool for it.

The solution: `SET_TOOL_SPOOL TOOL=n ID=<spool_id>` assigns a Spoolman spool to
each tool. Every `Tn` macro already contains `SET_ACTIVE_SPOOL ID={spool_id}`,
so running `T1` tells HelixScreen which spool is loaded. The spool IDs persist
in `variables.cfg` across restarts, so you assign them once.

**What to report:** HelixScreen version, whether the panel appeared with eight
docks, whether each dock showed its spool colour and material after linking it
in HelixScreen, and whether `SET_TOOL_SPOOL` changed the active spool when you
ran `T0` through `T7`.

## 4 — Converter scope (closed 2026-12-14)

**Issue:** [#5](https://github.com/CNCTrix/yudx-klipper/issues/5) — closed, not planned.

**Decision:** the scope stays as written. The converter is a copy, not a chooser.
`Printer Config Converter/` prepares a reversible copy of an existing config and
comments out clashing sections. It deliberately does not choose pin names or MCU
IDs, dock coordinates or offsets, the interface (a heater board is a USB device,
and the carriage carries the package's only CAN link), or which
firmware to flash — still the most common source of confusion on a first
conversion.

**Reopen it if** a decision is still unclear after `Printer Config Converter/README.md`
and [Start here](https://github.com/CNCTrix/yudx-klipper/blob/main/docs/getting-started.md),
which gives the order that covers those choices. Then report which decision was
unclear, the config you started from, and what you expected. That is a docs
fault, not a new feature. Device IDs are fine; remove Wi-Fi credentials,
passwords and API keys.

## 5 — Gaps in the procedure, walked 2026-12-13

Walked the order from unboxing to a working eight-tool changer across all six
combinations. The steps with no page were fixed the same day:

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
- **Mounting and the harness** — stated as the builder's job on the Micro 4
  page, with the connector, the gauge, the fuse and the labelling rule.

Still open after that pass:

- **No bracket exists** for a Micro 4 in the frame. The page says so; the part
  still has to be designed or printed.
- **The nine-board option is gone** (14 Dec): four Micro 4 boards plus one
  Tool-Lite on the carriage do the same job cheaper, so that set, its layout and
  its dock-LED question were removed with it.
- **Correction to the walk itself:** it reported that the Micro 4 page had no
  before-power list. The page has one, `Before you power it on`; the miss was in
  the walk, not in the page.

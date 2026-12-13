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
builds. These steps have no page, or one that only fits the Hydra build. None of
them is a wrong instruction; each is a step the reader has to invent.

1. **Incoming inspection.** No page says what each box holds and what to check on
   arrival: the kit, four Micro 4 boards, nine Tool-Lite boards with three
   expanders. `docs/testers.md` step 1 points at the upstream bill of materials,
   which describes the changer, not the electronics.
2. **Host preparation.** Katapult is never installed in the instructions: no page
   says to clone `Arksine/katapult`, that `flashtool.py` lives there, or which
   Python packages it needs. No page brings `can0` up at 1 Mbit/s
   (`/etc/network/interfaces.d/can0`, `txqueuelen 128`) except the Micro 4 board
   page, and `canbus_query.py` needs it first.
3. **Adapter setup.** The U2C and the UTOC-1 are named everywhere and set up
   nowhere: no steps for firmware, driver, which socket to use, or the
   termination jumper. Only Mellow's wiring page is linked.
4. **Mounting the boards.** No page and no bracket: where four Micro 4 boards or
   nine Tool-Lite boards sit on the frame or on the docks. The upstream STLs are
   made for the stock electronics.
5. **Harness lengths.** The per-dock drops appear as a length only (75-150 mm);
   no page says how to make one, which wire gauge, which connector, or how to
   label it. A wrong label swaps two hotends.
6. **Micro 4 before first power.** The nine-board set has a "Before you power it
   on" list; the Micro 4 page has no matching list for the four-board chain.
7. **The full node list.** No page shows what a correct bus looks like: the ten
   UUIDs on `can0`, or the MCU list Mainsail should show. A reader cannot tell
   "one board missing" from "all present".
8. **Dock LEDs on the nine-board set.** Open design question: the Tool-Lite has no
   RGB output, so the eight dock LEDs move to another board or stay dark. The page
   gives both choices and no page says how to wire the moved ones.
9. **Replacing a failed board.** No page. A new board means a new UUID, and
   `00_config.cfg` or the board-set `[mcu]` block has to change with it.
10. **First print with eight tools.** `docs/first-change.md` stops at cold motion
    and `docs/printing.md` covers the slicer; no page walks a real first layer
    through tool changes.
11. **Small mismatch.** `docs/testers.md` step 11 says the budget is "under about
    5 amps"; `docs/validation.md` stage 2 already says one fuse per board for the
    board sets. Step 11 needs the same sentence.

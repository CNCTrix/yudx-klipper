# Draft issues for known limits

Drafts, not published issues. There is no `gh` CLI or token in the authoring
environment, so paste them into <https://github.com/CNCTrix/yudx-klipper/issues>
by hand. Keep the "what to report" line — it is what makes a report useful.

## 1 — Hardware validation not yet performed

**Title:** Hardware validation: no live heat, motion, CAN or docking test yet

**Body:** Only the virtual harness (Test 1) and the example configurations
(Test 3) have been checked. Unverified on a physical machine: hotend heating and
PID with all eight tools, the shared 5 A / ~120 W heater budget and
`_TCH_POWER_STATUS`, CAN discovery and UUID labelling, dock alignment and
`TEST_DOCK`, gear E-moves and nozzle offsets, tool-change timing and the JIT
preheat, and probe homing / QGL / bed mesh.

**What to report:** which item, your board set and firmware, the exact command,
expected vs actual, and the full console output. Do not report a simulated
result as a hardware result.

## 2 — Opt-in features untested on hardware

**Title:** KAMP adaptive mesh and inline filament sensors need hardware reports

**Body:** `integrations/README.md` documents KAMP adaptive mesh
(`ADAPTIVE_MESH=1` on `START_PRINT`) and per-tool inline motion/runout sensors
(`optional/filament_motion.cfg.example`). Both are inert unless enabled, but
neither can be called supported without a real report.

**What to report:** how you enabled it, Klipper/Mainsail versions, the macro
output, and whether it matched the guide.

## 3 — HelixScreen per-tool mapping may not appear

**Title:** HelixScreen: per-tool filament mapping may not show for macro-based changers

**Body:** HelixScreen's per-tool filament panel appears only for changers it
recognises (the viesturz `[toolchanger]` object or MedusaHC). This package uses
plain `T0`–`T7` macros, so the panel may be absent. Spoolman tracking still
works through `SET_ACTIVE_SPOOL` and `SET_TOOL_SPOOL`.

**What to report:** HelixScreen version, whether the panel appeared, and whether
`SET_TOOL_SPOOL` changed the active spool.

## 4 — Converter scope

**Title:** Converter cannot choose pins, offsets, interface or firmware

**Body:** `Printer Config Converter/` prepares a reversible copy of an existing
config and comments out clashing sections. It deliberately does not choose pin
names or MCU IDs, dock coordinates or offsets, the CAN/USB/direct interface, or
which firmware to flash — still the most common source of confusion on a first
conversion.

**What to report:** which decision was unclear, the config you started from, and
what you expected. Device IDs are fine; remove Wi-Fi credentials, passwords and
API keys.

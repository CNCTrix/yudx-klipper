# Draft issues for known limits

These are **drafts**, not published issues. There is no `gh` CLI or GitHub
token in the authoring environment, so they must be copied into
<https://github.com/CNCTrix/yudx-klipper/issues> by hand. Keep each body's
"what to report" section intact — it is what makes a field report useful.

---

## Draft 1 — Hardware validation not yet performed

**Title:** Hardware validation: no live heat, motion, CAN or docking test yet

**Body:**

The package has only been checked with the virtual Klipper harness (Test 1)
and against example configurations (Test 3). None of the following has been
verified on a physical machine:

- Hotend heating and PID tuning with all eight tools on the Hydra
- The shared 5 A / ~120 W heater fuse budget and `_TCH_POWER_STATUS` estimates
- CAN bus discovery, termination and UUID labelling with a real U2C/UTOC
- Dock alignment, `TEST_DOCK`, gear E-moves and nozzle-offset calibration
- Tool-change timing, JIT preheat and the `TOOLS_ORDER` post-processor
- Omron D2F-01 probe homing, QGL/Z-tilt and bed mesh

**What to report:** which item you tested, your board set and firmware, the
exact command, expected vs actual behaviour, and the full console output.
Do not report a simulated result as a hardware result.

---

## Draft 2 — Opt-in features untested on hardware

**Title:** KAMP adaptive mesh and inline filament sensors need hardware reports

**Body:**

`integrations/README.md` documents two opt-in features that have not been
validated on a printer:

- KAMP adaptive bed mesh via `ADAPTIVE_MESH=1` on `START_PRINT`
- Per-tool inline filament motion / runout sensors in
  `optional/filament_motion.cfg.example`

Both are guarded so they do nothing unless explicitly enabled, but a real
report is needed before they can be called supported.

**What to report:** how you enabled the feature, the Klipper/Mainsail version,
the macro output, and whether the behaviour matched the guide.

---

## Draft 3 — HelixScreen per-tool mapping may not appear

**Title:** HelixScreen: per-tool filament mapping may not show for macro-based changers

**Body:**

HelixScreen's per-tool "filament mapping" panel appears only for changer
systems it recognises (the viesturz `[toolchanger]` object or MedusaHC). This
package uses plain `T0`–`T7` macros, so the panel may be absent. Spoolman
tracking still works: every `Tn` macro calls `SET_ACTIVE_SPOOL`, and
`SET_TOOL_SPOOL TOOL=n ID=<id>` assigns a spool from the console.

**What to report:** your HelixScreen version, whether the per-tool panel
appeared, and whether `SET_TOOL_SPOOL` changed the active spool correctly.

---

## Draft 4 — Converter scope

**Title:** Converter cannot choose pins, offsets, interface or firmware

**Body:**

`Printer Config Converter/` prepares a reversible copy of an existing config
and comments out clashing sections. It deliberately does not choose:

- pin names or MCU UUIDs / USB paths
- dock coordinates or nozzle offsets
- CAN / USB / mixed / direct interface
- which firmware to build and flash

That is documented in its README, but it is still the most common source of
confusion for a first conversion.

**What to report:** which decision was unclear, the config you started from,
and what you expected the converter to do. Device IDs and serial paths are
fine to include; remove Wi-Fi credentials, passwords and API keys.

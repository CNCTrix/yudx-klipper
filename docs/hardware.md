# Hardware, wiring and calibration

## Fans and the Hydra 5 V rail

| Fan | Trigger | Notes |
|---|---|---|
| `dock_fan_t0..t7` (Hydra outputs) | its own tool's heater > 50 °C | Cools parked hotends — one fan per dock, each triggered only by its own tool. 2-wire 5 V fans: set each Hydra output's voltage selector to 5 V; JST-XH 3-pos housings with two contacts populated. No tachometer. |
| `hotend_fan` (toolhead board) | the **mounted** tool's heater > 50 °C | Driven by the `_TCH_HOTEND_FAN_TICK` watcher (45 °C hysteresis, 2 s poll). Follows the active tool only — parked hotends are covered by their dock fans. The 2510/5020 toolhead fans are 24 V, powered from the toolhead board's supply. |
| `hydra_fan` (9th Hydra output) | any heater active (`controller_fan`) | Provisional — confirm with Pulsar3D whether the Hydra needs forced board cooling. Tach lines are commented out pending confirmation of that fan's wiring. |

The Hydra's shared 5 V rail is rated 5 A continuous. Eight 5 V dock
fans (~0.12 A each) total ~1 A, and the dock LEDs are dark except the
active one (`SET_TOOL_LED`), adding ~60 mA; even with all eight LEDs
lit the total stays ~1.4 A, leaving ~3.5 A for the Hydra electronics.
Verify actual fan and LED currents against Pulsar3D's documentation,
mind startup inrush, and **never backfeed the 5 V rail from another
supply**.

## Electrical power distribution

Machine-build guidance — the package itself defines no power wiring:

- Two separate 24 V supplies remain the preferred architecture
  (motion mainboard vs Hydra/heaters). Final ratings must come from
  the actual motor, heater, controller, fan and accessory loads.
- The Klipper host (Raspberry Pi 5 or similar) runs on its own USB-C
  supply.
- The Omron D2F-01 bed switch is wired **normally closed** (fail-safe):
  common + NC terminals, pull-up on the probe pin, no inversion.
- Each hotend umbilical carries only 4 conductors (2 heater + 2
  thermistor) plus the PTFE tube. A 4-wire connector at the tool end
  (USB-C style or Micro-Fit 3.0) keeps hotend swaps serviceable; the
  heater pair should be 20 AWG high-temp silicone, the thermistor pair
  twisted 24 AWG.
- The moving-toolhead fans (2510 heatsink, 5020 part cooling) are 24 V,
  powered from the toolhead board's supply.
- The 120 V AC bed circuit is fully independent of the 24 V DC system
  and requires its own protection and safety control.
- Never parallel the positive outputs of separate DC supplies.
- Fuse each distribution branch individually; size branch fuses to the
  wire, not the load.
- Establish deliberate DC return, protective-earth, USB and CAN
  grounding arrangements; ground cable shields at one end only.
- The Hydra's 20.5 A board-input limit is separate from its 5 A
  aggregate heater limit — budget for both.

## Z zero, leveling and bed mesh

The YUDX **Omron D2F-01 microswitch** is the Z probe. It is mounted under the
model-cooling-fan part (`#404`) on the moving carriage, and the nozzle
triggers it by contact. It provides:

- **Z homing / Z zero**
- **QGL or Z_TILT_ADJUST** (gantry leveling)
- **BED_MESH_CALIBRATE** (bed mesh)

No Beacon, Cartographer, Eddy, Klicky, BL Touch, CR Touch or similar bed
probe is needed or mounted. The `[probe]` section in `00_config.cfg` defines
the switch (`^toolhead:__PROBE_PIN__`, NC with pull-up), and the printer's own
`[stepper_z]` section must set `endstop_pin: probe:z_virtual_endstop` —
`printer_snippet.cfg` shows the exact lines. Calibrate the switch height with
`PROBE_CALIBRATE`. The switch wiring runs in the moving harness to the
toolhead board. Per-tool nozzle offsets are applied by the `Tn` macros, so
the single switch serves all eight tools.

Note: the optional `#226` hall sensor detects tool-change failure — it is not
a bed probe.

## Nozzle offset calibration — XY (and Z)

The YUDX docking mechanism is self-aligning, so nozzle-to-nozzle offsets are
usually small, but they are never assumed to be zero. T0 is the reference
tool; every other tool carries `variable_nozzle_offset_x/y/z` in its
`_VARS_Tn` block, applied with `SET_GCODE_OFFSET` on each tool change. XY
offsets align the nozzles laterally; Z offsets align them vertically.

Three alignment aids are documented here: **Axiscope**, **Nudge** and the
**Sexball probe**. Z zero and bed mesh are handled by the Omron bed switch
above, not by these tools.

None of these systems is wired into the active config. A given printer adds
the one matching its hardware; `optional/calibration.cfg.example` provides
guarded hooks, and manual calibration uses `SET_DOCK`, `SAVE_TOOL_OFFSET`,
`SET_TOOL_Z_ADJUST` and `TOOL_ALIGN_*` from the active files. Only **one**
offset-calibration system should be active at a time.

### Camera-assisted XY

**Axiscope** — [github.com/nic335/Axiscope](https://github.com/nic335/Axiscope)
A web-based alignment interface for printers running the Klipper Tool
Changer plugin. A camera pointing up at the nozzle shows a live crosshair;
T0 is captured as the reference, then each Tn is aligned over the crosshair
and Axiscope computes the XY offset automatically, with no manual math.
Optional automatic Z alignment uses a fixed or portable endstop switch.
It also supports PWM control of the Ember Prototypes CXC V2 camera LED.
Requirements: Klipper Tool Changer, Moonraker, a camera in Crowsnest and
Mainsail. Reference: [StealthChanger calibration tools](https://stealthchanger.com/hardware/calibration_tools).
**Compatibility note:** Axiscope and the Toolchanger `calibrate_offsets.cfg`
both register the `probe_multi_axis` chip name; only one may be enabled.

### Contact / nozzle-touch probes (XY and Z)

**Nudge** — [github.com/zruncho3d/nudge](https://github.com/zruncho3d/nudge)
A low-cost (~US$10), printable, multi-axis contact probe. A metal shaft is
held in a "wobbler" by magnets and screws; nudging the nozzle against the
tip in Z, then X and Y, breaks an electrical path and registers a hit.
Repeated nudges let a contact-probe calibration plugin compute offsets
between any number of toolheads. XY repeatability is at the single-microstep
level; Z is less precise, so the Omron bed switch remains the Z reference.
No electronics near the bed, so it can stay mounted in a hot chamber.

**Sexball probe** — [StealthChanger calibration tools](https://stealthchanger.com/hardware/calibration_tools)
A derivative of hartk's Sexbolt Z endstop: the shaft is replaced with an
M5 threaded shaft and a 12 mm threaded ball, giving XYZ contact probing.
Only Z endstops with a bushing are recommended; the deflanged-pulley style
is unsuitable. Normally-open wiring, so the signal pin needs inversion
(`!PG11` style). Hardware is included in LDO's Base StealthChanger Kit.
A dedicated reference is pending.

## Extruder calibration — `rotation_distance`

Klipper does not use a separate "E-steps/mm" setting. Filament feed is set by
`gear_ratio` plus `rotation_distance` (and the stepper microsteps). The
gear ratio is a hardware fact; `rotation_distance` is the number you must
measure on your own assembled extruder.

The upstream YUDX Klipper example (`Gcode/Klipper/tool_0.cfg`) gives:

```ini
rotation_distance: 10.0           # calibrate rotation_distance
gear_ratio: 46:10, 21:24
microsteps: 32
```

The CAD parts confirm those tooth counts — a 10-tooth pinion driving a
46-tooth gear, and a 24-tooth gear driving a 21-tooth one, on an HGX Lite-style
drive wheel. **Keep `gear_ratio` as shipped.** The `rotation_distance: 10.0`
is only a starting value the author explicitly marks for calibration.

All eight tools share the **one** physical extruder stepper (T1–T7 borrow it
via `SYNC_EXTRUDER_MOTION`), so you calibrate it **once** — the value lives in
`[extruder]` in `tool_0.cfg`.

Do **not** copy the Flashforge AD5X stock `rotation_distance` values you may
find online (e.g. 21.9). Those belong to the stock printer's own extruder and
gear train, not the YUDX double-reduction mechanism.

Procedure:

1. Mount a tool and heat its hotend to normal printing temperature. The dummy
   extruder lets you do gear work cold, but filament will not move through a
   cold nozzle — this test must be hot.
2. Disable pressure advance for the test (`SET_PRESSURE_ADVANCE
   EXTRUDER=<extruder> ADVANCE=0`) and put a mark on the filament 100–150 mm
   above the extruder inlet.
3. Put the extruder in relative mode (`M83`) and command a known move, e.g.
   `G1 E100 F300`.
4. Measure the distance the filament actually travelled (`measured` mm).
5. Compute `new_rotation_distance = old_rotation_distance × (100 / measured)`.
6. Try the new value live with `SET_ROTATION_DISTANCE EXTRUDER=extruder
   DISTANCE=<new>`, repeat the test, then save the final number in
   `tool_0.cfg` and restore your pressure advance value.

Full background and alternative methods are in the
[Ellis 3D Print Tuning Guide](https://ellis3dp.com/Print-Tuning-Guide/articles/extruder_calibration.html).

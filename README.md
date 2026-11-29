# YUDX 8-Tool Changer — Klipper configuration

Example configuration: an 8-hotend YUDX changer with a Hydra and a generic
toolhead board. Tool count and board types are open choices — the included
files use that hardware as the worked example, and all per-printer values
are left in the files for the end user to modify.

| Component | Connection | What it owns |
|---|---|---|
| Pulsar3D **Hydra** | CAN (`can0`, via BTT U2C) or USB to the host | 8 hotend heaters, 8 thermistors, 8 frame/dock fans, controller fan |
| **Toolhead board** (e.g. EBB36 v1.2) | CAN or USB to the host; **24 V power from the printer mainboard PSU** | Shared YUDX extruder stepper, gantry hotend fan, part cooling fan |
| **Klipper host** — Raspberry Pi, CB1, CB2, CM4, CM5 or Linux PC | USB to the printer mainboard; CAN/USB to Hydra and the toolhead board | Runs Klipper (klippy) and Moonraker; holds the configuration files |
| **Printer mainboard** (motion MCU) | USB to the host; its own 24 V PSU | X/Y/Z motion, endstops, bed heater, frame fans, LEDs |

The **host** is the computer running Klipper — a Raspberry Pi, CB1, CB2, CM4,
CM5 or a Linux PC. It is not a printer mainboard and not an MCU; it talks to
the printer mainboard over USB and to Hydra and the toolhead board over CAN or
USB. The printer mainboard is the separate motion-controller MCU that drives
X/Y/Z and the bed.

The toolhead board is referred to generically as `[mcu toolhead]` with
`toolhead:`-prefixed pins. Any board can be used — enable the matching CAN or
USB firmware and replace the pin names with the board's actual pins.

## CAN, USB, or mixed — choose one

Klipper's MCU firmware decides the interface at build time; changing only the
config is not enough. Pick one option and copy its `[mcu]` blocks into
`toolchanger/00_config.cfg`, replacing the CAN blocks that ship there:

- **[CAN only](mcu/canbus.cfg.example)** — both boards on `can0` via BTT U2C; thin moving harness.
- **[USB only](mcu/usb.cfg.example)** — both boards on `/dev/serial/by-id/`; simplest wiring.
- **[Mixed CAN + USB](mcu/mixed.cfg.example)** — e.g. frame-mounted Hydra on USB and the moving toolhead board on CAN, or the inverse.

See [mcu/README.md](mcu/README.md) for UUID/device-path lookup, firmware notes,
and exactly which blocks to copy.

| | CAN | USB |
|---|---|---|
| Host hardware | BTT U2C, `can0`, 120 Ω termination at bus ends | Plain USB cable, no bus or termination |
| Board firmware | CAN at 1 Mbps, UUID lookup | USB firmware, `/dev/serial/by-id/` path |
| `[mcu ...]` setting | `canbus_uuid: __..._CAN_UUID__` | `serial: /dev/serial/by-id/__..._USB_ID__` |
| Moving harness | Thin — preferred for a moving toolhead board | Adds a USB cable to the drag chain |

`00_config.cfg` ships with the CAN blocks active. If USB or mixed is chosen,
replace **both** `[mcu]` blocks — do not leave a CAN and a USB block for the
same board active at once. All other files are communication-agnostic.

Mixed setups are fully supported: only the `[mcu]` block for the board being
moved changes. Everything else — pin names, heaters, fans, macros — stays
the same.

> The YUDX itself has no firmware — the tool heads are passive. The only
> "conversion" from RepRapFirmware is replacing the RRF `tfree/tpost` files
> with these Klipper macros. The Hydra is a **native Klipper** board.

## ⚠️ Read before starting Klipper

1. **Replace every `__PLACEHOLDER__` token** with a real pin, UUID or USB ID.
   The placeholders are intentionally invalid so Klipper refuses to boot
   until they have all been edited — that is a safety feature.
2. `Hydra:...` pins are filled in from Pulsar3D's `Hydra_example.cfg` and are
   a known-good starting point. Verify against the actual board revision and
   wiring before energising anything.
3. **All hotends on the Hydra share one 5 A heater fuse (~120 W aggregate).**
   Pulsar3D's hardware reference notes that the board survived roughly
   **700 W (29.2 A at 24 V)** during development, but explicitly states that
   this was a test of the PCB's power-handling capability, **not a published
   continuous operating rating**. The 5 A fuse remains the governing
   protection: it is a time-delay overcurrent device, so brief overloads may
   pass before it opens, and sustained overload will still blow it. The
   700 W test also exceeds the board's published 20.5 A aggregate input limit.

   The settings in this package are deliberately conservative for that
   reason. Every hotend is capped at `max_power: 0.20`, giving roughly
   104 W aggregate with eight ~65 W heaters — comfortably under the published
   120 W. `START_PRINT` heats only the tools the slicer requests and brings
   the remaining ones up to standby 120 s apart through a non-blocking
   delayed-gcode chain; this reduces the *duration* of overlapping high-duty
   heating, which is what a time-delay fuse responds to. `STAGGER_HEAT` is
   the blocking equivalent for commissioning. If warm-up is too slow, add
   staggering rather than raising `max_power`. Any increase must be based on
   the actual heater wattage and must keep combined demand within the
   published limits. Never bypass or replace the factory fuse.
4. The YUDX gear open/close is done by **E-moves** on the shared stepper.
   Klipper blocks E-moves below `min_extrude_temp`, so keep tools at standby
   temperature before a swap, or configure the optional dummy extruder.
5. Hall sensors / dock switches are **not implemented** by the YUDX macros.
   The placeholders are commented out in `02_setup.cfg` / `optional/`.

## Files

```
yudx-klipper/
├── README.md                 this file
├── printer_snippet.cfg       add these lines to printer.cfg
├── toolchanger/              ← include with: [include toolchanger/*.cfg]
│   ├── 00_config.cfg         MCUs, save_variables, shared config, all 8 extruders' shared settings
│   ├── 01_core.cfg           config check, CHANGE_TOOL, PARK_TOOL, SET_CURRENT_TOOL (upstream YUDX)
│   ├── 02_setup.cfg          setup/calibration/status + Spoolman macros
│   ├── 03_print.cfg          START_PRINT / END_PRINT
│   ├── 04_nozzle.cfg          Tier 1: CLEAN_NOZZLE / PRIME_LINES
│   ├── 05_test.cfg            Tier 1: TOOLCHANGE_DEMO / TEST_ALL_TOOLS / TOOL_ALIGN_*
│   ├── 06_maintenance.cfg     Tier 2: per-tool PA / Z trim / LEDs / filament handling
│   ├── 07_recovery.cfg        Tier 1: PAUSE / RESUME / CLEAR_PAUSE with state capture
│   ├── tool_0.cfg            T0 + [extruder] (owns the shared toolhead stepper)
│   ├── tool_1.cfg … tool_7.cfg
├── mcu/                      ← pick CAN, USB, or mixed MCU blocks here
│   ├── README.md             decision guide, firmware notes, how to find IDs
│   ├── canbus.cfg.example    CAN only
│   ├── usb.cfg.example       USB only
│   └── mixed.cfg.example     one board on CAN, the other on USB
└── optional/
    ├── pause_resume.cfg.example        basic PAUSE/RESUME (alternative to 07_recovery)
    ├── hall_sensors.cfg.example        dock/toolhead sensor stubs
    ├── dummy_extruder.cfg.example      no-tool extruder (needs a spare GPIO)
    ├── tool_X.cfg.example              template for a 9th tool
    ├── spoolman_moonraker.conf.example [spoolman] section for moonraker.conf
    ├── calibration.cfg.example         Tier 3: NUDGE / Beacon / thermal hooks
    └── m104_m109_override.cfg.example  Tier 3: M104/M109 T overrides
```

Files in `optional/` end in `.example` so Klipper's wildcard include ignores
them. To enable one, copy it into the active config folder as `.cfg` —
`cp optional/pause_resume.cfg.example ~/printer_data/config/toolchanger/pause_resume.cfg`
— and the wildcard include picks it up. Alternatively, leave it where it is
and add one explicit `[include path/to/file.cfg]` line to printer.cfg. Do not
do both; that would define the same sections twice.
`spoolman_moonraker.conf.example` goes in **moonraker.conf**, not printer.cfg.

Files in `mcu/` are also `.example`: open the one for the chosen interface and copy
its `[mcu]` blocks into `toolchanger/00_config.cfg`. Do not rename them to
`.cfg` inside `toolchanger/` — that would create duplicate `[mcu]` sections.

`07_recovery.cfg` and `pause_resume.cfg.example` both define PAUSE/RESUME —
enable **only one**.

## Where the files go

- The **`toolchanger/` directory** goes next to `printer.cfg` in Klipper's
  config folder — normally `~/printer_data/config/toolchanger/` on any of the
  hosts listed above. Klipper resolves relative include paths from the folder
  containing `printer.cfg`, so keep them together unless an absolute path is
  used.
- The **include directive** goes **inside `printer.cfg`**, as a single line:
  `[include toolchanger/*.cfg]`. It is not a section of its own and does not
  need a separate file. Adding it to a different file is only useful if that
  file is itself included from `printer.cfg`.
- Files in **`mcu/`** are never included directly. Copy the `[mcu]` blocks
  from the chosen example into `toolchanger/00_config.cfg`.
- Files in **`optional/`** are not picked up by the wildcard. Enable one by
  copying it into `toolchanger/` with a `.cfg` extension, or by adding one
  explicit `[include ...]` line to `printer.cfg` pointing at its location.
- The Spoolman section goes in **`moonraker.conf`**, which is a different
  configuration file on the same host.

## Installation

1. Copy the whole `toolchanger/` directory into `~/printer_data/config/`,
   next to `printer.cfg`.
2. Add the contents of `printer_snippet.cfg` to `printer.cfg`. The only active
   line needed is the wildcard include; the rest are comments.
3. Pick the interface in the [CAN/USB decision guide](mcu/README.md) and copy
   the matching `[mcu]` blocks from `mcu/` into `toolchanger/00_config.cfg`.
   Then replace every placeholder (`__...__`) with the actual pin, UUID or USB
   device ID.
4. Set real dock coordinates in each `tool_N.cfg` (they currently contain
   example values) and real nozzle offsets after calibration.
5. Restart Klipper and check the console for `Config Check [OK]`. Any
   `Toolchanger: Error:` line must be fixed before attempting a tool change.
6. Commission with `TEST_DOCK TOOL=0 DRY=1` at low speed, then
   `CHANGE_TOOL TOOL=1` while supervising, before running a print.

## Disabling features (commenting out sections)

Any section, option or macro in these files can be taken out of service by
commenting it out. Prefix **every line of the block** with `#`, including the
section header, its options, and each line of a `gcode:` body. Leave the
indentation in place. Commenting only the header leaves orphaned options and
causes a Klipper config error.

To disable a whole optional file, comment out its `[include ...]` line in
`printer.cfg`:

```ini
# [include toolchanger/pause_resume.cfg]
```

To disable a single section inside an included file, comment the entire
block:

```ini
# [heater_fan hotend_fan]
# pin: toolhead:__HOTEND_FAN_PIN__
# heater: extruder, extruder1, extruder2, extruder3, extruder4, extruder5, extruder6, extruder7
# heater_temp: 50.0
# max_power: 1.0
```

The same applies to a macro — comment the header, its `description:`, and
every indented gcode line:

```ini
# [gcode_macro STAGGER_HEAT]
# description: Heat all tools with a delay between each.
# gcode:
#   {% set cfg = printer['gcode_macro _TOOLHEAD_CFG'] %}
#   {% set temp = params.TEMP|default(180)|float %}
#   SET_HEATER_TEMPERATURE HEATER=extruder TARGET={temp}
```

Files inside `toolchanger/` are loaded by the wildcard include
`[include toolchanger/*.cfg]`. To disable one of those files entirely,
rename it so it no longer ends in `.cfg`, for example `05_test.cfg.disabled`.
Klipper's wildcard will skip it. Renaming `tool_X.cfg.example` already uses
this mechanism.

**Check references before commenting.** Other sections may call the macro
being disabled. Common dependencies in this package:

- `cmd_after_docking: _APPLY_TOOL_SETTINGS` in `00_config.cfg` — if
  `_APPLY_TOOL_SETTINGS` is disabled, remove or replace that setting.
- `START_PRINT` calls `PRIME_LINES`, `CLEAN_NOZZLE` and `START_STANDBY`.
- `PRIME_LINES` reads `_TCH_PRINT_STATE`.
- `Tn` macros call `SET_ACTIVE_SPOOL` when a `spool_id` is assigned.
- `01_core.cfg`'s startup check expects one `[extruder]`, `_VARS_Tn`,
  `dock_fan_tn` and `Tn` per tool; reduce `variable_tool_count` when
  removing a tool, and remove references to that tool from the `heater:`
  lists and macros.

After commenting anything out, run `FIRMWARE_RESTART` and confirm
`Config Check [OK]` before moving the printer.

## Useful setup macros (in `02_setup.cfg`)

| Command | Purpose |
|---|---|
| `_TCH_HELP` | Print the command list |
| `TOOLCHANGER_STATUS` | Show dock positions, offsets and current tool |
| `SET_DOCK TOOL=n X=… Y=…` | Set/save a tool's dock coordinates |
| `SAVE_TOOL_OFFSET TOOL=n X=… Y=… Z=…` | Save nozzle offsets after calibration |
| `TEST_DOCK TOOL=n [DRY=1]` | Exercise a single dock move |
| `OPEN_GEARS` / `CLOSE_GEARS` | Manually open/close the extruder gears |
| `START_STANDBY TOOLS=1,2 TEMP=180 DELAY=120` | Non-blocking staggered standby heating |
| `STOP_STANDBY` | Cancel the standby chain |
| `STAGGER_HEAT [TEMP=180] [DELAY=120]` | Blocking staggered heating (commissioning) |
| `COOL_ALL` | Turn all tool heaters off |
| `RESET_TOOL_STATE` | Declare "no tool mounted" without moving |
| `SET_TOOL_SPOOL TOOL=n ID=ID` | Assign a Spoolman spool to a hotend |
| `CLEAR_TOOL_SPOOL TOOL=n` | Remove a spool assignment |
| `SET_ACTIVE_SPOOL ID=ID` / `CLEAR_ACTIVE_SPOOL` | Set / clear Spoolman tracking |

Dock positions and offsets saved with `SET_DOCK` / `SAVE_TOOL_OFFSET` are
persisted in `save_variables` and restored automatically on startup.

## START_PRINT: how many hotends get heated

`START_PRINT` works out which tools the print actually uses:

1. Per-tool slicer temperatures — `EXTRUDER_TEMP`, `EXTRUDER1_TEMP` … and
   `T0_TEMP`, `T1_TEMP` … — a tool counts as used when its value is > 0.
2. If none are supplied, `TOOLS=n`, `FILAMENTS=n` or `COLORS=n` is used.
3. Otherwise only the `INITIAL_TOOL` is heated. Pass `STANDBY_ALL=1` to
   heat every tool regardless.

The initial tool goes straight to print temperature. The other used tools
are brought to standby by `START_STANDBY`, 120 s apart by default
(`STAGGER_DELAY=` to change), so all hotends are never cold-started at once.
Each heater is also capped at `max_power: 0.20` in the tool files.

## Spoolman: material and colour per hotend

Every `Tn` macro has a `variable_spool_id` and a `variable_color`. With
Spoolman enabled in `moonraker.conf` (see
`optional/spoolman_moonraker.conf.example`), Mainsail and Fluidd detect those
variables and offer a spool picker **per hotend**. The spool's filament name
(material) and colour are then shown on that tool's button — no hard-coded
colours needed.

- Selecting `Tn` calls `SET_ACTIVE_SPOOL ID=<spool_id>` so filament usage is
  tracked against the correct spool.
- Spool assignments are saved as `Tn__SPOOL_ID` and restored on startup.
- Spools can also be assigned from gcode or the slicer with
  `SET_TOOL_SPOOL TOOL=n ID=<spool_id>`.

When Spoolman is not used, leave `spool_id` as `None` — the tool-change
macros simply skip the Spoolman call. Set `variable_color` manually if
coloured tool buttons are desired.

## Additional macro suites

### Tier 1 — daily use

| Command | Purpose |
|---|---|
| `CLEAN_NOZZLE [TEMP=150]` | Wipe the active nozzle on the dock wiper. Edit `clean_x/clean_y/clean_z` in `_TCH_NOZZLE_CFG` first. |
| `PRIME_LINES [TOOLS=0,2] [INITIAL_TOOL=0]` | Prime the tools the print uses; the initial tool is primed last. Edit `prime_x/prime_y` in `_TCH_NOZZLE_CFG`. |
| `TOOLCHANGE_DEMO [SAMPLES=20]` | Random tool-change stress test. |
| `TEST_ALL_TOOLS [PAUSE_MS=500]` | Pick up every tool in order, then park. |
| `TOOL_ALIGN_START TOOL=n` | Park and travel to a dock for manual jogging. |
| `TOOL_ALIGN_DONE TOOL=n` | Save the current X/Y as that dock's position. |
| `TOOL_ALIGN_TEST TOOL=n` | Dry-run the dock path after alignment. |
| `PAUSE` / `RESUME` | Save active tool + all heater targets, turn heaters off, then restore them. Defined in `07_recovery.cfg`. |

`CLEAN_NOZZLE` and `PRIME_LINES` are **opt-in from `START_PRINT`**:
`START_PRINT ... CLEAN=1 PRIME=1`. Both need printer-specific coordinates.

### Tier 2 — after calibration

| Command | Purpose |
|---|---|
| `SET_TOOL_Z_ADJUST TOOL=n DELTA=0.05` | Add a Z trim to one tool and persist it. |
| `SET_TOOL_PA TOOL=n ADVANCE=0.04` | Set per-tool pressure advance; applied after every tool change. |
| `SET_TOOL_LED TOOL=n [R= G= B=]` | Light only the active tool's Hydra dock LED. |
| `LOAD_FILAMENT [TOOL=n] [TEMP=220]` | Heat and load filament. |
| `UNLOAD_FILAMENT [TOOL=n]` | Heat and unload filament. |
| `UNLOAD_ALL_FILAMENT` | Unload all tools sequentially. |

`cmd_after_docking` calls `_APPLY_TOOL_SETTINGS`, which applies the stored
pressure advance and dock LED on every tool change. PA values are saved and
restored on startup. **Note:** retracting more than ~5 mm opens the YUDX
gears — intentional when unloading.

### Tier 3 — hardware-dependent (optional examples)

`optional/calibration.cfg.example` provides guarded hooks for NUDGE/kTAMV XY
calibration, Beacon Z calibration and thermal expansion compensation. They
report "not installed" unless the corresponding external macro exists.
`optional/m104_m109_override.cfg.example` adds `M104/M109 T=<tool>` wrappers —
enable only if the Klipper/slicer combination requires them. Rounded dock
paths require `rounded_path.py` from the toolchanger projects and are not
used here; the active macros use plain `G0`.

## Nozzle offset calibration — XY (and Z)

The YUDX docking mechanism is self-aligning, so nozzle-to-nozzle offsets are
usually small, but they are never assumed to be zero. T0 is the reference
tool; every other tool carries `variable_nozzle_offset_x/y/z` in its
`_VARS_Tn` block, applied with `SET_GCODE_OFFSET` on each tool change. XY
offsets align the nozzles laterally; Z offsets align them vertically. Some
systems below measure both, some only Z, and some only XY.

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

**kTAMV** — [github.com/TypQxQ/kTAMV](https://github.com/TypQxQ/kTAMV)
"Klipper Tool Alignment (using) Machine Vision." An upward-facing nozzle
camera plus a separate Flask/Waitress server running OpenCV. The server
performs the CPU-heavy image recognition off the Klipper MCU, avoiding
Klipper timing overruns. XY offsets are derived by finding the nozzle centre
in the image and comparing tools against a set origin; camera calibration
uses ten probe positions and filters out outliers. Commands added to
Klipper include `KTAMV_CALIB_CAMERA`, `KTAMV_FIND_NOZZLE_CENTER`,
`KTAMV_SET_ORIGIN`, `KTAMV_GET_OFFSET` and `KTAMV_START_PREVIEW`. An
automation example is included. Intended for advanced users; supervision
and a hand on emergency stop are advised.

### Contact / nozzle-touch probes (XY and Z)

**Nudge** — [github.com/zruncho3d/nudge](https://github.com/zruncho3d/nudge)
A low-cost (~US$10), printable, multi-axis contact probe. A metal shaft is
held in a "wobbler" by magnets and screws; nudging the nozzle against the
tip in Z, then X and Y, breaks an electrical path and registers a hit.
Repeated nudges let `tools_calibrate` compute offsets between any number of
toolheads. XY repeatability is at the single-microstep level; Z is less
precise, so retaining the normal Z endstop is recommended. No electronics
near the bed, so it can stay mounted in a hot chamber.

**Sexball probe** — [StealthChanger calibration tools](https://stealthchanger.com/hardware/calibration_tools)
A derivative of hartk's Sexbolt Z endstop: the shaft is replaced with an
M5 threaded shaft and a 12 mm threaded ball, giving XYZ contact probing.
Only Z endstops with a bushing are recommended; the deflanged-pulley style
is unsuitable. Normally-open wiring, so the signal pin needs inversion in
`tools_calibrate` (`!PG11` style). Hardware is included in LDO's Base
StealthChanger Kit.

**`tools_calibrate` (viesturz/klipper-toolchanger)** — [tools_calibrate.md](https://github.com/viesturz/klipper-toolchanger/blob/main/tools_calibrate.md)
The Klipper plugin that drives contact probes such as Nudge and Sexball.
It bumps the nozzle into the probe from multiple angles to pinpoint the
nozzle location. Workflow: `TOOL_LOCATE_SENSOR` to find the probe centre
with T0, then `TOOL_CALIBRATE_TOOL_OFFSET` for each other tool, and
`TOOL_CALIBRATE_PROBE_OFFSET` to relate nozzle contact to the bed probe Z
offset. Accuracy depends on clean nozzles.

### Eddy-current / bed probes (mainly Z and bed mesh)

**Beacon (Beacon3D)** — [docs.beacon3d.com/contact](https://docs.beacon3d.com/contact)
An eddy-current sensor with a **Contact** mode: physical nozzle touch is
detected through high-resolution induction as the nozzle loads the Z axis.
"TrueZero" gives automatic Z offset with no manual paper method, and models
can be regenerated every print, which suits nozzle swaps and different bed
plates. Also provides fast scan-mode bed meshes. Requirements: a metallic
target under the nozzle, Beacon mounted close to and rigidly coupled with
the hotend, and careful first-time testing with `BEACON_POKE`. XY offsets
between tools still come from a separate XY method.

**Cartographer (Cartographer3D)** — [github.com/Cartographer3D/cartographer3d-plugin](https://github.com/Cartographer3D/cartographer3d-plugin)
An eddy-current probe with both scan and touch modes. Z calibration uses
`CARTOGRAPHER_SCAN_CALIBRATE` and `CARTOGRAPHER_TOUCH_CALIBRATE`; bed mesh
uses `BED_MESH_CALIBRATE PROBE=cartographer METHOD=scan`. Supports Kalico's
central probe registry for multi-probe setups. Primarily a Z/bed-mesh
solution; XY tool-to-tool offsets are handled elsewhere.

**BTT Eddy (BigTreeTech)** — [Klipper Eddy_Probe.md](https://github.com/Klipper3d/klipper/blob/master/docs/Eddy_Probe.md)
A compact, inexpensive eddy-current sensor using the LDC1612 chip, available
as a USB unit or a bare coil. Proximity scanning produces very fast bed
meshes; the coil is typically mounted roughly 2.95 mm above the nozzle tip.
Z offset is established through calibration macros such as `LDC_CALIBRATE_DRIVE_CURRENT`
and Eddy-specific homing workflows rather than a mechanical trigger. Z/bed
mesh only — no native XY tool-offset measurement.

**Klicky probe** — [github.com/jlas1/Klicky-Probe](https://github.com/jlas1/Klicky-Probe)
A printable, magnetically attached microswitch bed probe aimed at CoreXY
machines, originally Voron. It docks and attaches automatically, detects
all print surfaces, and is cheap and temperature-tolerant. It pairs with
`klipper_z_calibration` to derive a Z offset from a nozzle-triggered Z
endstop. Typical accuracy is better than 0.025 mm range and 0.01 mm standard
deviation. Primarily bed probing / QGL / Z, not XY tool offsets.

**BL Touch** — [Klipper BLTouch docs](https://www.klipper3d.org/BLTouch.html)
The widely used retractable-pin bed probe from Creality/ANTLABS: a 5 V
servo deploys a pin carrying a microswitch. Provides a single Z probe point
for homing, mesh and Z offset; no XY tool-offset capability.

**CR Touch** — [Creality](https://www.creality.com/)
Creality's solid-state successor to the BL Touch. The probe pin is moved by
a magnetic mechanism rather than an external servo arm, making it more
compact and resistant to physical knocks. Functionally the same in Klipper:
a deployable Z bed probe, with no XY tool-offset measurement.

### Manual fallback

**Calibration prints** — [StealthChanger calibration tools](https://stealthchanger.com/hardware/calibration_tools)
When no alignment aid is available, printing a two-or-more-tool test pattern
and adjusting offsets from the measured mismatch is simple and reliable.
Repeat print → measure → adjust until aligned. The `SAVE_TOOL_OFFSET` macro
persists the result.

## What to verify for a specific printer

The package defines **no printer motion configuration**: there is no
`[printer]`, no kinematics, no X/Y/Z steppers, no bed heater, no endstops and
no probing setup. Those stay in each machine's own `printer.cfg`. The add-on
only owns the toolchanger hardware. The example files assume 8 hotends with
a Hydra + a toolhead board on CAN or USB; adapt the quantity and board types
as needed.

Verify and edit these values for each machine:

- The MCU placeholders for the chosen interface in
  [mcu/](mcu/README.md): `__HYDRA_CAN_UUID__` / `__TOOLHEAD_CAN_UUID__` for CAN,
  or `__HYDRA_USB_ID__` / `__TOOLHEAD_USB_ID__` for USB. A mixed setup uses one
  of each. Also verify the toolhead board pin names.
- Dock X/Y coordinates, nozzle offsets, `dock_direction`,
  `dock_fixed_to_gantry`, clearance/push distances and travel speeds
  (speeds must be within the machine's `max_velocity` / `max_accel`).
- Safe park coordinates in `START_PRINT` / `END_PRINT` (default `X0 Y0`) and
  in `optional/pause_resume.cfg.example`.
- The bed-leveling macro names: `QUAD_GANTRY_LEVEL`, `Z_TILT_ADJUST` and
  `BED_CALIBRATION` are auto-detected, so a machine without one of them
  simply skips that step.
- `rotation_distance`, PID values and `sensor_type` per tool/hotend.

**Conflicts to remove from each base `printer.cfg`** (Klipper rejects
duplicate section names):

- Any existing `[extruder]` and its TMC section — this set supplies all
  eight, with the stepper on the toolhead board.
- `[fan]` and `[heater_fan hotend_fan]` — supplied by `00_config.cfg`.
- `[save_variables]` — keep only one copy.
- Existing `START_PRINT`, `END_PRINT`, and `T0`–`T7` macros.
- `PAUSE`, `RESUME`, `CANCEL_PRINT` if the optional file is enabled.

## Firmware reminder

See [mcu/README.md](mcu/README.md) for the interface decision guide and which
MCU blocks to copy into `00_config.cfg`.

**CAN firmware**
- **Hydra:** STM32F446, 32 KiB bootloader offset, 8 MHz crystal,
  CAN bus (PB8/PB9), 1,000,000 baud. Flash Katapult first, then Klipper with
  `flashtool.py`.
- **Toolhead board:** use the board vendor's recommended Klipper settings,
  with CAN at the same 1,000,000 baud (for EBB36 v1.2, BigTreeTech's).
- Terminate the CAN bus with 120 Ω at the two **physical ends** only.
- Get UUIDs with `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.

**USB firmware**
- **Hydra:** STM32F446, **no bootloader**, 8 MHz crystal,
  **Communication interface: USB (on PA11/PA12)**. Flash with
  `make flash FLASH_DEVICE=0483:df11` (or Katapult over USB).
- **Toolhead board:** use the board vendor's USB firmware variant (for EBB36
  v1.2, BigTreeTech's).
- Find the stable device names with `ls /dev/serial/by-id/` after plugging in.

## References and acknowledgements

This configuration is a synthesis of work from many projects and companies.
Recognition is due to all of them; the licences of the original works remain
with their respective authors.

### Core toolchanger and macros

- **dumplinglab** — YUDX tool changer and the upstream Klipper macros that
  `01_core.cfg` is derived from. GPL-3.0.
  https://github.com/dumplinglab/YUDX-tool-changer
- **Irbis3D** — MedusaHC configuration layout that inspired the setup,
  calibration and per-tool variable macros. GPL-3.0.
  https://github.com/Irbis3D/MedusaHC
- **viesturz** — klipper-toolchanger plugin (`tools_calibrate`,
  `tool_probe`, rounded paths) used as the reference for the contact-probe
  calibration section. GPL-3.0.
  https://github.com/viesturz/klipper-toolchanger
- **DraftShift / StealthChanger** — calibration-tool documentation and
  toolchanger macro patterns (clean, prime, alignment, crash recovery).
  https://stealthchanger.com/ and https://github.com/DraftShift/klipper-toolchanger
- **PrintStructor** — klipper-toolchanger-extended safety and recovery
  concepts. GPL-3.0.
  https://github.com/PrintStructor/klipper-toolchanger-extended
- **TypQxQ** — Klipper_ToolChanger macro ecosystem.
  https://github.com/TypQxQ/Klipper_ToolChanger
- **Klipper3D / OpenNept4une** — firmware, config reference and G-code
  command definitions. GPL-3.0.
  https://www.klipper3d.org/ and https://github.com/Klipper3d/klipper

### Calibration tools and probes

- **nic335 and N3MI-DG** — Axiscope camera-assisted tool alignment. MIT.
  https://github.com/nic335/Axiscope
- **TypQxQ** — kTAMV machine-vision tool alignment. GPL-3.0.
  https://github.com/TypQxQ/kTAMV
- **zruncho3d / jkutianski** — Nudge multi-axis contact probe.
  https://github.com/zruncho3d/nudge
- **hartk** — Sexbolt Z endstop, from which the Sexball probe is derived.
  https://github.com/hartk096/sexbolt
- **LDO Motors** — Sexball probe hardware in the Base StealthChanger Kit and
  thermistor guidance. https://docs.ldomotors.com/
- **Ember Prototypes** — CXC V2 alignment camera with PWM LED.
  https://emberprototypes.com/
- **Beacon3D** — Beacon eddy-current probe and Contact/TrueZero technology.
  https://docs.beacon3d.com/
- **Cartographer3D** — Cartographer eddy-current probe and plugin. GPL-3.0.
  https://docs.cartographer3d.com/ and
  https://github.com/Cartographer3D/cartographer3d-plugin
- **BigTreeTech** — Eddy probe and EBB36 toolhead board.
  https://github.com/bigtreetech/Eddy and https://bttwiki.com/
- **jlas1** — Klicky magnetic microswitch probe.
  https://github.com/jlas1/Klicky-Probe
- **Creality / ANTLABS** — BL Touch and CR Touch bed probes.
  https://www.creality.com/

### Software and services

- **Donkie** — Spoolman filament inventory and Moonraker integration. MIT.
  https://github.com/Donkie/Spoolman
- **Mainsail Crew** — Mainsail UI, including per-tool Spoolman support.
  https://github.com/mainsail-crew/mainsail
- **Fluidd Core** — Fluidd UI, including per-tool Spoolman support.
  https://github.com/fluidd-core/fluidd
- **Arksine** — Katapult bootloader for CAN/USB flashing. GPL-3.0.
  https://github.com/Arksine/katapult
- **Pulsar3D** — Hydra multi-hotend controller and its example config.
  https://github.com/Pulsar3D-Official/Hydra
- **Moonraker** — host API and Spoolman bridge.
  https://moonraker.readthedocs.io/

**Work in progress — test at low speed and supervise initial tool changes.**

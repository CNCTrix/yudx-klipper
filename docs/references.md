# References and acknowledgements

This package is a synthesis of other projects. Their licences stay with them.
All Klipper toolchanger macro projects listed here are GPL-3.0 unless stated
otherwise. Where a macro from one of them is redefined for the YUDX design, the
difference is stated below.

### Core toolchanger and macros

- **dumplinglab** — YUDX tool changer, the Klipper macros `01_core.cfg` derives
  from, and the whole mechanical build: STLs, bill of materials, CAD, CNC parts
  and the assembly PDF. GPL-3.0.
  https://github.com/dumplinglab/YUDX-tool-changer
- **Irbis3D** — MedusaHC layout, the model for the setup, calibration and
  per-tool variable macros. GPL-3.0. https://github.com/Irbis3D/MedusaHC
- **viesturz** — klipper-toolchanger (`tool_probe`, rounded paths and contact
  XY calibration). GPL-3.0. https://github.com/viesturz/klipper-toolchanger
  Its `CALIBRATE_TOOL_OFFSETS` macro is called by
  `optional/calibration.cfg.example` when that project is installed. The active
  YUDX macros send plain `G0`, so rounded dock paths are not used.
- **PrintStructor** — klipper-toolchanger-extended: safety checks, two-stage
  pickup, tool-loss detection, Nudge and Beacon batch calibration, LED effects,
  purge and filament-load watch. GPL-3.0.
  https://github.com/PrintStructor/klipper-toolchanger-extended
  `UNLOAD_ALL` and `TOGGLE_FILAMENT_SENSORS` here are redefined for the YUDX
  eight-tool row, shared extruder and optional per-tool sensors. The calibration
  hook calls `NUDGE_CALIBRATE_ALL_TOOLS_XY` / `NUDGE_CALIBRATE_RING_XY` and
  `BEACON_CALIBRATE_ALL_TOOLS_Z` when installed. Its Python `[tool]` modules and
  detection sensors are not installed: the YUDX hardware has no tool-presence
  sensor, and this package stays a standalone Klipper config.
- **jwellman80** — klipper-toolchanger-easy, a fork of viesturz with example
  configs and `CALIBRATE_ALL_OFFSETS`. GPL-3.0.
  https://github.com/jwellman80/klipper-toolchanger-easy
  The calibration hook calls `CALIBRATE_ALL_OFFSETS` when installed.
- **Contomo** — klipper-toolchanger-hard: heater power distributor, tool-drop
  detection, sensorless tuning, auto purge, interruptable heatsoak and per-tool
  shaper helpers. GPL-3.0.
  https://github.com/Contomo/klipper-toolchanger-hard
  The built-in `_TCH_HEAT_STATE` scheduler already limits the Hydra and Micro 4
  heater draw. The drop-detection and shaper modules need extra hardware or a
  Klipper Python module, so they are not copied.
- **TypQxQ** — KTC universal Klipper toolchanger logic: per-tool heaters and
  standby temperatures, multiple fans, tool remapping, and optional
  RepRapFirmware-compatible `G10`, `M116` and `M568` macros. GPL-3.0.
  https://github.com/TypQxQ/KTC
  This package keeps its own YUDX variables and Klipper-native print flow, so
  those compatibility macros are not copied.
- **DraftShift / StealthChanger** — toolchanger configuration and calibration
  patterns built on viesturz. GPL-3.0.
  https://github.com/DraftShift/StealthChanger
- **heartland-eng/toolchainer** — G-code post-processor with a YUDX preset. MIT.
  https://github.com/heartland-eng/toolchainer
  Its YUDX preset is a four-tool RepRapFirmware example, not Klipper macros;
  it is listed as a comparison only.
- **Klipper3D / OpenNept4une** — firmware, config reference and G-code
  definitions. GPL-3.0. https://www.klipper3d.org/ and
  https://github.com/Klipper3d/klipper

### Reviewed but not used

- **minimal3dp/yudx-m3dp** — no licence visible and no macros published at the
  time of review; not copied. https://github.com/minimal3dp/yudx-m3dp
- **TMcTrain-TechLab/Relux-TC** — GPL-3.0, but its Klipper folder was empty at
  the time of review; not copied.
  https://github.com/TMcTrain-TechLab/Relux-TC
- Upstream YUDX forks such as `wmac001/YUDX-tool-changer-reverse` and
  `Eisbaeeer/YUDX-tool-changer` change hardware or mounts and share the upstream
  Klipper macros; no separate macro package was found.

### Open printer designs and configs

These are the open designs in `machines/printers.json`. GPL-compatible sources
were inspected with the intake; non-commercial sources are linked only and no
files from them are copied. A profile records shape facts (motion, drive, dock
style, travel), never a complete printer configuration.

- **VoronDesign** — official GPL-3.0 Klipper configurations for the Voron 2.4,
  Voron Trident and Voron 0.2, and the mainboard pin sources used here. The
  Manta M8P v1.1/v2.0, Spider v2.2 and Octopus entries in
  `machines/boards.json` take their E, fan and probe pins from these files.
  https://github.com/VoronDesign/Voron-2
  https://github.com/VoronDesign/Voron-Trident
  https://github.com/VoronDesign/Voron-0
  The package does not copy these configs. A new Voron build may use a copy as
  its donor through the conversion branch (see
  [Add Your Printer Config](bring-your-own-config.md)).
- **Sovol3d** — SV08, GPL-3.0. Official flying-gantry CoreXY config; a snapshot
  is in `Virtual Testing/examples/sv08/`. https://github.com/Sovol3d/SV08
- **SnakeOilXY** — SnakeOil XY, GPL-3.0. Official sample Klipper config.
  https://github.com/SnakeOilXY/SnakeOil-XY
- **MirageC79** — HevORT, GPL-3.0. Sample Klipper configs, including the
  Octopus Pro/TMC5160 280 mm sample. https://github.com/MirageC79/HevORT
- **PrintersForAnts** — Micron and Salad Fork, GPL-3.0. Firmware configs and
  sample Klipper configs for the small CoreXY platforms.
  https://github.com/PrintersForAnts/Micron
  https://github.com/PrintersForAnts/Salad_Fork
- **Rat Rig / RatOS** — V-Core 3 and V-Core 4. Rat Rig wiki and design files
  are CC-BY-NC-SA 4.0 (link only, no files copied); RatOS configuration was
  read for shape facts. https://github.com/Rat-Rig/V-core-3
  https://wiki.ratrig.com/products/v-core-4-1/files
  https://github.com/Rat-OS/ratos-configuration
- **VzBoT3D** — Vz330 and Vz235, CC-BY-NC-4.0 (link only, no files copied).
  Official AWD configs and docs were read for shape facts.
  https://github.com/VzBoT3D/VzBoT-Vz330
  https://github.com/VzBoT3D/VzBoT-Vz235
- **RailCore Labs** — RailCore II 300ZL. Klipper configs are MIT; the designs
  are CC-BY-SA 4.0. https://github.com/railcore/configs
  https://railcore.org/
- **Monolith3D / LDO** — Monolith Gantry V2 and VT for Voron 2.4 and Trident
  frames, 2WD/AWD, standard 250-350 mm beds. Design files are CC-BY-NC-SA 4.0
  (link only, no files copied). Compatible toolheads and belt clamps:
  https://github.com/Monolith3D/Monolith_Gantry
  https://github.com/Monolith3D/LDO_Monolith_Gantry_Kits
  https://github.com/Monolith3D/Toolheads_for_Monolith
- **ZeroGDesign** — Mercury One.1, a CoreXY conversion for the Ender 5 family.
  CC-BY-NC-SA 4.0 (link only, no files copied). No preset is stored because
  sizes vary with the donor. https://github.com/ZeroGDesign/MercuryOne
- **Mellow** — Fly Tool-Lite CAN toolhead board, the only carriage board this
  package supports. https://github.com/Mellow-3D

### Calibration tools and probes

- **nic335 and N3MI-DG** — Axiscope camera-assisted tool alignment. MIT. https://github.com/nic335/Axiscope
- **zruncho3d / jkutianski** — Nudge multi-axis contact probe. https://github.com/zruncho3d/nudge
- **hartk** — Sexbolt Z endstop, the base of the Sexball probe. https://github.com/hartk1213/MISC/tree/main/Voron%20Mods/Voron%202-Trident/2.4/Voron2.4_SexBolt_ZEndstop
- **LDO Motors** — Sexball probe hardware in the Base StealthChanger Kit, and thermistor guidance. https://docs.ldomotors.com/
- **Ember Prototypes** — CXC V2 alignment camera with PWM LED. https://emberprototypes.com/

### Software and services

- **Donkie** — Spoolman filament inventory and its Moonraker link. MIT. https://github.com/Donkie/Spoolman
- **Mainsail Crew** — Mainsail UI, including per-tool Spoolman support. https://github.com/mainsail-crew/mainsail
- **Fluidd Core** — Fluidd UI, including per-tool Spoolman support. https://github.com/fluidd-core/fluidd
- **Arksine** — Katapult bootloader for CAN and USB flashing. GPL-3.0. https://github.com/Arksine/katapult
- **Pulsar3D** — Hydra multi-hotend controller and its example config. https://github.com/Pulsar3D-Official/Hydra
- **Moonraker** — host API and Spoolman bridge. https://moonraker.readthedocs.io/
- **corexy-klipper-config-gen** — a single-toolhead config generator, usable as a donor through the converter. GPL-3.0, same author. https://github.com/CNCTrix/corexy-klipper-config-gen

**License:** `01_core.cfg` derives from dumplinglab's GPL-3.0 YUDX macros, so this package is **GPL-3.0** — see `LICENSE`. The macro adaptations credited above stay GPL-3.0.

**Work in progress — test at low speed and supervise initial tool changes.**

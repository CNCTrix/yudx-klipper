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
  The built-in `_TCH_HEAT_STATE` scheduler already limits the Hydra (2 ramps,
  100 W soft / 115 W hard) and the generated Micro 4 copy (4 ramps, 200 W soft /
  220 W hard, one fuse per board) heater draw. The drop-detection and shaper
  modules need extra hardware or a Klipper Python module, so they are not copied.
- **TypQxQ** — KTC universal Klipper toolchanger logic: per-tool heaters and
  standby temperatures, multiple fans, tool remapping, and optional
  RepRapFirmware-compatible `G10`, `M116` and `M568` macros. GPL-3.0.
  https://github.com/TypQxQ/KTC
  This package keeps its own YUDX variables and Klipper-native print flow, so
  those compatibility macros are not copied.
- **DraftShift** — StealthChanger and the DraftShift fork of klipper-toolchanger,
  with toolchanger configuration and calibration commands (`TOOL_LOCATE_SENSOR`,
  `TOOL_CALIBRATE_TOOL_OFFSET`, `TOOL_CALIBRATE_PROBE_OFFSET`). GPL-3.0.
  https://github.com/DraftShift/StealthChanger
  https://github.com/DraftShift/klipper-toolchanger
  https://stealthchanger.com/
  StealthChanger's `Klipper/printer.cfg` includes the klipper-toolchanger
  module's macros (`toolchanger.cfg`, `homing.cfg`, `tool_detection.cfg`) and
  expects per-tool `[tool Tn]`, `[tool_probe Tn]`, `[extruderN]` and
  `[fan_generic]` sections, `[rounded_path]` and a per-tool tool-presence
  sensor. The YUDX toolhead shares one extruder, has one Omron probe that only
  works with no tool mounted, and has no tool-presence sensor, so those hooks
  cannot load here. The StealthChanger instructions also home and probe with
  T0, while YUDX homes, levels and meshes with no tool mounted. Its per-tool
  input shaper settings (`params_input_shaper_*`) and `_TAP_PROBE_ACTIVATE`
  temperature clamp are noted, not copied. The StealthChanger website
  (Software, Calibration, Resources and Usermods pages) was reviewed for this
  comparison; its Usermods page lists DraftShift community hardware mods, not
  Klipper macro usermods. Its Python toolchanger module is not installed here:
  this package keeps its standalone macro set, so those commands are not copied.
- **sakitume** — BBox-Launchpad: Klipper toolchanger extension and web panel
  with YUDX setup support (`toolchanger_type: 'yudx'`, E-retract latch), heater
  and dock tests, and tool-mounted guards for probe and leveling commands.
  GPL-3.0 extension, MIT panel.
  https://github.com/sakitume/BBox-Launchpad
  Its Z-switch mode wraps `PROBE`, `PROBE_CALIBRATE`, `PROBE_ACCURACY`,
  `SCREWS_TILT_CALCULATE`, `Z_TILT_ADJUST`, `QUAD_GANTRY_LEVEL` and
  `BED_MESH_CALIBRATE` in Python at connect, so a missing command is skipped;
  the mesh guard unloads a mounted tool first and the others refuse. The probe
  guards in `09_guards.cfg` follow its rule that probe commands refuse while a
  tool is mounted. `optional/level_guards.cfg.example` wraps the leveling and
  mesh commands the same way, opt-in with `rename_existing`; the leveling
  wrappers refuse with `PARK_TOOL` named, and `BED_MESH_CALIBRATE` parks a
  mounted tool first like BBox (`variable_park_before_mesh: True`, refusing
  until the axes are homed; `False` makes it refuse too).
  Its YUDX retract sequences use one `retract_during_dock` value (7-8 mm, with
  a 12 mm ceiling) and reduce the closing unretract on a load during a print or
  pause by `unretract_during_dock_delta` (1.0 mm), unretracting over the nozzle
  stop (`unretract_over_nozzle_stop: 1`). Our fixed open/close moves already
  close inside the dock before exit; `variable_print_unretract_short` (1.0 mm)
  adds the print-time shortfall to the pickup close only. Its per-tool
  `max_extrude_cross_section: 5.0` was already on every tool file here. Its
  fan/heater tests and `BT_TEST_*` commands need its Python extension; the
  macro-only dock test taken is `TEST_TOOL TOOL=n [COUNT=1]`.
  Its Moonraker and web-client hooks were reviewed too. It adds
  `[update_manager BBox-Launchpad]` (`type: git_repo`, `channel: dev`,
  `managed_services: klipper`, `install_script: install.sh`) so Mainsail's and
  Fluidd's update manager shows its repository; the Update button pulls the
  clone but does not run `install.sh`. It adds `[webcam BBox Launchpad]`
  (`service: iframe`, `stream_url: /bbox/?embed=1`, `aspect_ratio: 4:3`) as an
  embedded panel in Mainsail's Webcam page and Fluidd's camera card (Moonraker
  webcams are shared by both), a Mainsail `.theme/navi.json` sidebar entry to
  `/cam`, an Nginx `/bbox/` location block in each web client's site file
  (Mainsail and Fluidd have separate files and ports), a
  `~/printer_data/config/bbox-ui` link to its built panel, and the panel at
  `http://<printer>/bbox/`. Its extension changes `moonraker.conf` and the
  Nginx files with a backup and restarts Klipper or Moonraker through
  Moonraker's REST API.
  Its extension, panel, `BT_*` macro set and dock sequences are not installed:
  it needs Klipper Python modules and has no user T0-T7 macros (it renames
  `M104`, `M109`, `M106`, `M107` and `TURN_OFF_HEATERS`), which conflicts with
  this package's standalone T0-T7 macros and shared extruder. The Moonraker
  hooks serve that panel and a git-linked install, so they have nothing to
  serve here: this package installs copies of config files and its only
  Moonraker section is the optional `[spoolman]` example.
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

These are the open designs credited here. Earlier GPL-compatible
sources were inspected with the intake; later public configs were read only for
shape facts, and non-commercial or unlicensed sources are linked only. No printer
config files from any source are copied into this repository. Shape facts
(motion, drive, dock style, travel) are recorded, never a complete printer
configuration. The user's mechanical-fit reports from 2026-12-15 are not
validation by this repository. Closed-source and adapted projects are credited in
the next section.

- **Annex Engineering** — Denali, a moving-bed CoreXY platform. The Annex
  Engineering License Agreement is non-commercial; link only, no files copied.
  The official 250 mm config was read for shape facts; the 350 mm profile is a
  user-reported size within the README range.
  https://github.com/Annex-Engineering/Denali
  https://github.com/Annex-Engineering/ANNEX-Engineering-License-Agreement
- **BLV / Ben Levi** — BLV MGN Cube, an open-front CoreXY with triple-Z bed
  leveling. Design files are CC-BY-NC-SA 3.0; link only, no files copied. Public
  specs were read for shape facts; no official Klipper config is in the repo.
  https://github.com/BenBlv/blvprojects
  https://www.blvprojects.com/mgn-cube
- **ChaosCompiler** — souptik-samanta's custom 310 mm CoreXY, MIT. CAD, BOM and
  build notes only; no Klipper config published, no files copied.
  https://github.com/souptik-samanta/ChaosCompiler
- **RH3D / Pewpy** — CR-10 NG (CR-10(S) NG v1.2 is a remix of Ender 3 NG v1.2
  by RH3D). Printables listing, CC-BY-NC-SA; link only, no files copied. The
  beta listing was superseded by v1.2; community S4 and S5 remixes are
  unproven and have no preset.
  https://www.printables.com/model/1662747-cr-10s-ng-v12-corexy-conversion
  https://www.printables.com/model/1096584-cr-10-ng-corexy-beta
- **Justus1234** — CR-10 CoreXY Conversion (Thingiverse thing 6246205), author's
  build with videos. Licence not confirmed on the listing; link only, no preset
  because no config or gantry detail is published.
  https://www.thingiverse.com/thing:6246205
- **Icarus3D** — Dynasty, CC-BY-NC-SA 4.0 (declared in the README; link only, no
  files copied). The official config was read for shape facts (travel
  325 x 324.5 mm, three Z motors).
  https://github.com/Icarus3D/Dynasty-3D-Printer
- **Martin Budden** — MaybeCube, CC-BY-NC-SA 4.0 (link only, no files copied).
  README variant table and Klipper files were read for shape facts; MC400 and
  MC450 profiles use the published build volumes.
  https://github.com/martinbudden/MaybeCube
- **My Machines / Edgar Mata** — MY-CoreXY, CC-BY-NC-SA 4.0 (link only, no files
  copied). Official project page and documentation hub were read for shape
  facts; the original GitHub repository was not available at review.
  https://my-machines.com/my-corexy-3d-printer
  https://docs.my-machines.com/3d-printers/my-corexy/
- **Shane Hooper / 3D Distributed** — SolidCore CoreXY, GPL-3.0. Modular
  all-metal CoreXY with a triple-Z kinematic bed; CAD/STL files, no Klipper
  config copied. Project docs were read for shape facts.
  https://github.com/ShaneHooper/SolidCore-CoreXY
  https://3ddistributed.com/corexy-3d-printer/
- **Sovol3d** — SV08, GPL-3.0. Official flying-gantry CoreXY config; a snapshot
  is in `Virtual Testing/examples/sv08/`. SV08 Max is also listed; its official
  repository has no licence file, so it is link only and no files are copied.
  Stock `printer.cfg` files and `mcu_update_fw.sh` were read for the stock-printer
  section of [Host setup](host-setup.md#8-stock-printers-sovol-sv08-and-sv08-max).
  https://github.com/Sovol3d/SV08
  https://github.com/Sovol3d/SV08MAX
- **SnakeOilXY** — SnakeOil XY, GPL-3.0. Official sample Klipper config.
  SnakeOilXY-LFR is an in-progress large-format design with no published size
  or config; the user reports it unproven, so no preset is stored.
  https://github.com/SnakeOilXY/SnakeOil-XY
  https://github.com/SnakeOilXY/SnakeOilXY-LFR
- **MirageC79** — HevORT, GPL-3.0. Sample Klipper configs, including the
  Octopus Pro/TMC5160 280 mm sample; the official printer-size page designs
  315-615 mm cubes, and the 315/415/515 profiles record user-reported sizes.
  https://github.com/MirageC79/HevORT
- **PrintersForAnts** — Micron and Salad Fork, GPL-3.0. Firmware configs and
  sample Klipper configs for the small CoreXY platforms.
  https://github.com/PrintersForAnts/Micron
  https://github.com/PrintersForAnts/Salad_Fork
- **Rat Rig / RatOS** — V-Core 3 and V-Core 4. Rat Rig wiki and design files
  are CC-BY-NC-SA 4.0 (link only, no files copied); RatOS configuration was
  read for shape facts. Rat Rig Lab documents the V-Core 3.1 IDEX and wide-boy
  variants. Profiles cover the standard CoreXY AB shapes; the user reports the
  Hybrid and IDEX kits fit YUDX mechanically, but this package does not
  generate their kinematics. https://github.com/Rat-Rig/V-core-3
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
- **VoronDesign** — official GPL-3.0 Klipper configurations for the Voron 0.2,
  2.4 and Trident, and the mainboard pin sources used here. The Manta M8P
  v1.1/v2.0, Spider v2.2 and Octopus entries in `machines/boards.json` take
  their E, fan and probe pins from these files. The other 15 mainboard tables
  come from CNCTrix/yudx-klipper-config-gen `data/boards.json`.
  https://github.com/VoronDesign/Voron-0
  https://github.com/VoronDesign/Voron-2
  https://github.com/VoronDesign/Voron-Trident
  The package does not copy these configs. A new Voron build may use a copy as
  its donor through the conversion branch (see
  [Add Your Printer Config](bring-your-own-config.md)).
- **ZeroGDesign** — Mercury One.1, a CoreXY conversion for the Ender 5 family.
  CC-BY-NC-SA 4.0 (link only, no files copied). Official docs give assembly
  sizes 235 (Ender 5/Pro) and 370 (Ender 5 Plus) and state no Klipper config is
  published; the 235 and 370 profiles are kit-size defaults only, so measure
  your donor. https://github.com/ZeroGDesign/MercuryOne
  https://docs.zerog.one/
- **vn-corexy** — majekw's parametric OpenSCAD CoreXY, CC-BY-SA 4.0 (link only,
  no files copied). README was read for shape facts; the project is work in
  progress and publishes no Klipper config. Profile uses the author's 300 mm
  build plate design size. https://github.com/majekw/vn-corexy
- **Mellow** — Fly Tool-Lite CAN toolhead board, the only carriage board this
  package supports. https://github.com/Mellow-3D

### Closed-source and adapted printer projects

These projects give closed-source or partly open printers a Klipper path, or
convert a closed-source bed-slinger to CoreXY. They are linked only: no vendor
or community firmware, config or design files are copied into this repository.
Closed-source profiles apply only after standard Klipper is reached. Check each
project's licence, warranty warning, board revision support and recovery path
before flashing. None of these machines has a YUDX build report.

- **CrealityOfficial** — K1 Series and K2 Series Klipper forks (GPL-3.0);
  official public configs were read for K1/K1C/K1 Max travel and K2 shape facts.
  Some compiled vendor modules lack source; newer firmware may block root. No
  Creality files copied. https://github.com/CrealityOfficial/K1_Series_Klipper
  https://github.com/CrealityOfficial/K2_Series_Klipper
- **QIDITECH / Qidi community** — Q1 Pro and Plus 4 official Klipper configs,
  X-Plus 3/X-Max 3 source repositories and community configs. Qidi repos are
  GPL-3.0/AGPL-3.0 per metadata; no files copied.
  https://github.com/QIDITECH/QIDI_Q1_Pro
  https://github.com/QIDITECH/QIDI_PLUS4
  https://github.com/QIDITECH/QIDI_PLUS3
  https://github.com/QIDITECH/QIDI_MAX3
  https://github.com/qidi-community/config-xplus3
  https://github.com/3dwork-io/3dwork-klipper-qidi
- **FlashForge / community mods** — FlashForge AD5M Series Klipper source
  (GPL-3.0), xblax KlipperMod and ghzserg ZMod (Apache-2.0). No files copied.
  https://github.com/FlashForge/AD5M_Series_Klipper
  https://github.com/xblax/flashforge_ad5m_klipper_mod
  https://github.com/ghzserg/zmod
- **OpenCentauri** — COSMOS community Klipper/Kalico firmware for the Elegoo
  Centauri Carbon, GPL-3.0, flashed over USB on the stock mainboard. Read the
  resource warnings and keep recovery. No files copied.
  https://github.com/OpenCentauri/cosmos
  https://docs.opencentauri.cc/klipper-conversion/cosmos/cosmos
- **ChazLayyd / BLKC** — Bambu Lab Klipper Conversion, a beta open-hardware
  electronics replacement for Bambu Lab X1/P1 running Kalico/Klipper. X1Plus is
  not Klipper. AMS reuse needs OpenAMS. No files copied.
  https://github.com/ChazLayyd/Bambu-Lab-Klipper-Conversion
  https://openams.si-forge.com/
- **Prusa / community Klipper ports** — Prusa CORE One community Klipper port
  (coreone-firmware, GPL-3.0; experimental, not affiliated with Prusa) and
  KlipperXL (GPL-3.0) for Prusa XL. Prusa firmware is GPL-3.0; CORE One CAD uses
  the Prusa Open Community License, not an OSI open-source licence. No Prusa or
  community files copied.
  https://github.com/packerlschupfer/coreone-firmware
  https://github.com/racoutlaw/KlipperXL
- **Snapmaker U1** — vendor Klipper/Moonraker/Fluidd source (GPL-3.0), some
  modules closed; stock firmware offers Root access/SSH and community PAXX
  Extended Firmware. The stock 4-tool SnapSwap toolchanger is not YUDX. No files
  copied. https://github.com/Snapmaker/u1-klipper
- **Anycubic / Rinkhals** — Anycubic Klipper-go (GPL-3.0) and Rinkhals (MIT)
  custom firmware for Kobra series. GoKlipper is not vanilla Klipper and is not
  supported for this package's config tooling. No files copied.
  https://github.com/ANYCUBIC-3D/Klipper-go
  https://github.com/rinkhals-community/Rinkhals
  https://github.com/Kobra-S1/klipper-kobra-s1
- **RH3D / E3NG** — Ender 3 NG v1.2 CoreXY conversion for Ender 3/Pro/V2,
  CC-BY-NC-SA 4.0 (link only, no files copied). Profile uses the RH3D published
  235 x 235 x 245 mm build volume. https://github.com/RH3D/E3NG
  https://rh3d.xyz/e3ng
- **Ender 5 CoreXY conversions** — Mercury One.1 (already credited above),
  Capybara conversion for Ender 5 Plus and the Ender 5 S1 conversion; link only,
  no files copied. Stock Ender 5 is Cartesian and not a direct fit.
  https://www.printables.com/model/1737476-creality-ender-5-plus-corexy-capybara-conversion
  https://www.printables.com/model/979226-corexy-conversion-for-ender-5-s1-printer
- **Klipper mainline configs** — Tronxy X5SA/X5SA Pro and Two Trees Sapphire Pro
  configs are in Klipper3d/klipper (GPL-3.0) and were read for shape facts only.
  No files copied.
  https://github.com/Klipper3d/klipper/blob/master/config/printer-tronxy-x5sa-v6-2019.cfg
  https://github.com/Klipper3d/klipper/blob/master/config/printer-twotrees-sapphire-pro-sp-3-2020.cfg

### Calibration tools and probes

- **Cartographer3D** — Cartographer V4 eddy-current probe, its Klipper plugin and
  its firmware. The optional probe in [Cartographer V4](cartographer-v4.md) uses
  these; no files are copied. https://docs.cartographer3d.com/
  https://github.com/Cartographer3D
- **zruncho3d / jkutianski** — Nudge multi-axis contact probe. https://github.com/zruncho3d/nudge
- **hartk** — Sexbolt Z endstop, the base of the Sexball probe. https://github.com/hartk1213/MISC/tree/main/Voron%20Mods/Voron%202-Trident/2.4/Voron2.4_SexBolt_ZEndstop
- **LDO Motors** — Sexball probe hardware in the Base StealthChanger Kit, and thermistor guidance. https://docs.ldomotors.com/
- **Ember Prototypes** — CXC V2 alignment camera with PWM LED. https://emberprototypes.com/
- **nic335** — Axiscope camera-assisted XY tool alignment, listed on the
  StealthChanger calibration tools page. https://github.com/nic335/Axiscope
- **TypQxQ** — kTAMV, machine-vision XY tool alignment. https://github.com/TypQxQ/kTAMV
- **viesturz** — NozzleAlign, a DIY multi-axis contact probe. https://github.com/viesturz/NozzleAlign

### Software and services

- **dw-0** — KIAUH, the Klipper installer used by the host setup steps.
  GPL-3.0. https://github.com/dw-0/kiauh
- **CNCTrix** — yudx-klipper-config-gen, the companion machine-config generator.
  Its `data/boards.json` supplies the 19 mainboard pin tables in
  `machines/boards.json`, and its bundles supply the printer-side wiring and BOM
  (R258). https://github.com/CNCTrix/yudx-klipper-config-gen
- **Donkie** — Spoolman filament inventory and its Moonraker link. MIT. https://github.com/Donkie/Spoolman
- **Mainsail Crew** — Mainsail UI, including per-tool Spoolman support. https://github.com/mainsail-crew/mainsail
- **Fluidd Core** — Fluidd UI, including per-tool Spoolman support. https://github.com/fluidd-core/fluidd
- **Arksine** — Katapult bootloader for CAN and USB flashing. GPL-3.0. https://github.com/Arksine/katapult
- **Pulsar3D** — Hydra multi-hotend controller and its example config. https://github.com/Pulsar3D-Official/Hydra
- **Moonraker** — host API and Spoolman bridge. https://moonraker.readthedocs.io/

**License:** `01_core.cfg` derives from dumplinglab's GPL-3.0 YUDX macros, so this package is **GPL-3.0** — see `LICENSE`. The macro adaptations credited above stay GPL-3.0.

**Work in progress — test at low speed and supervise initial tool changes.**

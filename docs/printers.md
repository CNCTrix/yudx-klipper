# Printers that fit YUDX — open-source and adapted

The YUDX tool changer is a gantry tool changer for CoreXY and Monolith printers.
This package's Klipper side is printer-agnostic and covers any CoreXY or Monolith
gantry that fits the carriage and dock hardware, open-source or closed-source.
The mechanism is not tied to one brand: the catalogue has 40 families and 73
shape presets. They include open designs from Annex Denali and BLV MGN Cube to
Voron and VzBot, and closed-source printers with a Klipper path from Creality,
Qidi, FlashForge, Elegoo, Prusa and others. Voron is one family in the
catalogue, not the default.

The catalogue is **examples, not an allow-list**: it is not a list of printers
that work. Any other CoreXY or Monolith config loads with `--from-config` or the
generic flags, with no profile and no catalogue entry. For a custom CoreXY build,
[corexy-klipper-config-gen](https://github.com/CNCTrix/corexy-klipper-config-gen)
can write the donor config; its bundle `manifest.json` feeds `--from-config`
directly.

The compatibility reports below were supplied by the user on 2026-12-15. They
are mechanical-fit reports, not tests run by this repository. No machine in this
repository has been validated with YUDX on hardware. Closed-source entries are
candidates with a documented Klipper route; none has a YUDX build report.

## What "fits" means

A printer is a candidate when all of these are true:

- **Motion:** its Klipper config is CoreXY (AB with two XY motors, or AWD with
  four) or a Monolith Gantry build. Monolith Gantry is a CoreXY gantry platform,
  so its own `printer.cfg` keeps Klipper's kinematics (`corexy` for 2WD, or the
  four-motor layout for AWD). `--kinematics monolith` labels the Monolith
  family on the build sheet and fills the corresponding presets; this package
  does not add a Klipper kinematics module.
- **Dock mount:** docks ride the Z-moving gantry (`gantry`), bolt to a fixed
  gantry (`fixed`), or bolt to the frame (`frame_front_top`). Match your
  machine's gantry style; check dock height and clearance in
  [where the docks can go](hardware.md#where-the-docks-can-go).
- **Travel:** the dock row must fit. Eight docks at 40 mm pitch reach 280 mm
  from T0; use `--tools` for fewer than eight or `--dock-direction` / `--pitch`
  for a shaped row. Builds smaller than about 250 mm can hold fewer tools.
- **Carriage and toolhead:** the YUDX toolhead, latch and docks need a mounting
  on your gantry. The package supplies the Klipper side, not a mechanical
  adapter for every XY joint. Check the carriage, belt path and endstop position
  on your printer. For a Monolith gantry, also check
  [Toolheads for Monolith](https://github.com/Monolith3D/Toolheads_for_Monolith).

Machines outside this list can still use the package if they match the rules
above. Open-source is not required: closed-source printers are listed when they
have a public or documented Klipper route and fit the mechanics. A closed-source
printer on stock Marlin or a non-vanilla Klipper fork is not a direct fit until
it runs standard Klipper on a CoreXY gantry. A Klipper conversion of an unlisted
printer can still use `--from-config` if the converter accepts its geometry.

**Not covered by this package's config tooling.** Cartesian bed-slingers,
CoreXZ, delta, cross-gantry designs (such as Annex K3), and hybrid or IDEX
configs are refused by the intake. Some frames have Hybrid or IDEX kit variants
(Rat Rig V-Core 3.1 and V-Core 4, for example). The user reports those frames
fit YUDX mechanically, but build a single-carriage CoreXY config for this
package or adapt manually; this package does not generate hybrid or IDEX
kinematics.

## Open-source and community catalogue

A profile fills **shape**: kinematics, XY drive, dock style and travel. It may
also carry optional numeric toolchanger presets for the hotend fan thresholds
and poll, park position or ramp band; unset values keep the shipped defaults.
It does not choose the mainboard, wiring, board IDs, dock origin, direction,
pitch, offsets or wipe points. Explicit flags still win. For a closed-source
printer, the profile applies only after standard Klipper is reached; it does
not change vendor firmware.

| Family | Gantry and XY | Sizes (mm) | Dock mount | Profile keys | Upstream and licence |
|---|---|---|---|---|---|
| **Annex Denali** | Moving bed, fixed gantry, CoreXY AB | 250; 350 reported | `fixed` | `denali-250`, `denali-350` | [Annex-Engineering/Denali](https://github.com/Annex-Engineering/Denali), Annex Engineering EULA (non-commercial; link only) |
| **BLV MGN Cube** | Fixed gantry, CoreXY AB, triple-Z bed | 300; 350 custom | `fixed` | `blv-mgn-300`, `blv-mgn-350` | [BenBlv/blvprojects](https://github.com/BenBlv/blvprojects), CC-BY-NC-SA 3.0 (link only) |
| **ChaosCompiler** | Moving bed, fixed gantry, CoreXY AB | 310 | `fixed` | `chaoscompiler-310` | [souptik-samanta/ChaosCompiler](https://github.com/souptik-samanta/ChaosCompiler), MIT |
| **CR-10 CoreXY (Thingiverse)** | CoreXY AB; gantry not published | 300 reported | `fixed` | no preset; use `--from-config` or flags | [Thingiverse thing 6246205](https://www.thingiverse.com/thing:6246205), licence not confirmed (link only) |
| **CR-10 NG** | Fixed gantry, CoreXY AB, triple-Z bed | 305 × 310 (v1.2); S4/S5 remixes about 400/500, unproven | `fixed` | `cr10ng-305` | [CR-10(S) NG v1.2](https://www.printables.com/model/1662747-cr-10s-ng-v12-corexy-conversion), CC-BY-NC-SA (Printables; link only) |
| **Ender 3 NG** | Fixed gantry, CoreXY AB, triple-Z bed; conversion for Ender 3 / Pro / V2 | 235 × 235 × 245 | `fixed` | `ender3-ng-235` | [RH3D/E3NG](https://github.com/RH3D/E3NG), CC-BY-NC-SA 4.0 (link only) |
| **HevORT** | Fixed gantry, CoreXY AB | 280 sample; 315, 415, 515 reported; official range 315-615 | `fixed` | `hevort-280`, `hevort-315`, `hevort-415`, `hevort-515` | [MirageC79/HevORT](https://github.com/MirageC79/HevORT), GPL-3.0 |
| **Icarus3D Dynasty** | Moving bed, fixed gantry, CoreXY AB | 300 class (config travel 325 × 324.5) | `fixed` | `dynasty-300` | [Icarus3D/Dynasty-3D-Printer](https://github.com/Icarus3D/Dynasty-3D-Printer), CC-BY-NC-SA 4.0 (link only) |
| **MaybeCube** | Moving bed, fixed gantry, CoreXY AB | MC400 276 × 260; MC450 326 × 310 | `fixed` | `maybecube-mc400`, `maybecube-mc450` | [martinbudden/MaybeCube](https://github.com/martinbudden/MaybeCube), CC-BY-NC-SA 4.0 (link only) |
| **Mercury One.1** | Fixed gantry, CoreXY AB conversion for Ender 5 family | 235; 370 | `fixed` | `mercuryone-235`, `mercuryone-370` | [ZeroGDesign/MercuryOne](https://github.com/ZeroGDesign/MercuryOne), CC-BY-NC-SA 4.0 (link only) |
| **Micron** | Flying gantry, CoreXY AB | 120 kit (travel 113 × 130); 180 kit (travel 173 × 190) | `gantry` | `micron-120`, `micron-180` | [PrintersForAnts/Micron](https://github.com/PrintersForAnts/Micron), GPL-3.0 |
| **Monolith Gantry V2** | Flying gantry, Monolith family, 2WD or AWD | 250, 300, 350 | `gantry` | `monolith-v2-250`, `monolith-v2-300`, `monolith-v2-350` | [Monolith3D/Monolith_Gantry](https://github.com/Monolith3D/Monolith_Gantry), CC-BY-NC-SA 4.0 (link only) |
| **Monolith Gantry VT** | Fixed gantry, Monolith family, 2WD or AWD | 250, 300, 350 | `fixed` | `monolith-vt-250`, `monolith-vt-300`, `monolith-vt-350` | [Monolith3D/Monolith_Gantry](https://github.com/Monolith3D/Monolith_Gantry), CC-BY-NC-SA 4.0 (link only) |
| **MY-CoreXY** | Flying gantry, fixed bed, CoreXY AB | 250, 300, 400 | `gantry` | `mycorexy-250`, `mycorexy-300`, `mycorexy-400` | [MY-CoreXY project page](https://my-machines.com/my-corexy-3d-printer), CC-BY-NC-SA 4.0 (link only) |
| **RailCore II 300ZL** | Fixed gantry, CoreXY AB | 300 kit (config travel 290 × 290) | `fixed` | `railcore2-300` | [railcore/configs](https://github.com/railcore/configs), configs MIT, designs CC-BY-SA 4.0 |
| **Rat Rig V-Core 3** | Fixed gantry, CoreXY AB | 200, 300, 400, 500; 3.0/3.1/3.2H; 3.1 IDEX / Wide Boy | `fixed` | `ratrig-vcore3-200`, `ratrig-vcore3-300`, `ratrig-vcore3-400`, `ratrig-vcore3-500` | [Rat-Rig/V-core-3](https://github.com/Rat-Rig/V-core-3), design files CC-BY-NC-SA 4.0 (link only) |
| **Rat Rig V-Core 4** | Fixed gantry, CoreXY AB | 300, 400, 500; 4.0/4.1 Standard, Hybrid, IDEX | `fixed` | `ratrig-vcore4-300`, `ratrig-vcore4-400`, `ratrig-vcore4-500` | [Rat Rig V-Core 4 files](https://wiki.ratrig.com/products/v-core-4-1/files), design files CC-BY-NC-SA 4.0 (link only) |
| **Salad Fork** | Fixed gantry, CoreXY AB | 120, 160, 180 | `fixed` | `saladfork-120`, `saladfork-160`, `saladfork-180` | [PrintersForAnts/Salad_Fork](https://github.com/PrintersForAnts/Salad_Fork), GPL-3.0 |
| **SnakeOil XY** | Fixed gantry, CoreXY AB | 180; 250 × 240 | `fixed` | `snakeoil-180`, `snakeoil-250` | [SnakeOilXY/SnakeOil-XY](https://github.com/SnakeOilXY/SnakeOil-XY), GPL-3.0 |
| **SnakeOilXY-LFR** | Flying gantry (design), CoreXY AWD (4 XY motors) | No size published | `gantry` | no preset; unproven, use `--from-config` or flags | [SnakeOilXY/SnakeOilXY-LFR](https://github.com/SnakeOilXY/SnakeOilXY-LFR), GPL-3.0 |
| **SolidCore CoreXY** | Moving bed, fixed gantry, CoreXY AB | 350, 400 | `fixed` | `solidcore-350`, `solidcore-400` | [ShaneHooper/SolidCore-CoreXY](https://github.com/ShaneHooper/SolidCore-CoreXY), GPL-3.0 |
| **Sovol SV08** | Flying gantry, CoreXY AB, 4 Z | 350 | `gantry` | `sv08-350` | [Sovol3d/SV08](https://github.com/Sovol3d/SV08), GPL-3.0 |
| **Sovol SV08 Max** | Flying gantry, CoreXY AB, 4 Z | 500 (500 × 500 × 450 enclosed) | `gantry` | `sv08-max-500` | [Sovol3d/SV08MAX](https://github.com/Sovol3d/SV08MAX), no licence file in repo (link only) |
| **vn-corexy** | Moving bed, fixed gantry, CoreXY AB | 300 | `fixed` | `vn-corexy-300` | [majekw/vn-corexy](https://github.com/majekw/vn-corexy), CC-BY-SA 4.0 (link only) |
| **Voron 0.2** | Fixed gantry, CoreXY AB | 120 | `fixed` | `voron0-120` | [VoronDesign/Voron-0](https://github.com/VoronDesign/Voron-0), GPL-3.0 |
| **Voron 2.4** | Flying gantry, CoreXY AB | 250, 300, 350 official; scaled 500/600 reported | `gantry` | `voron24-250`, `voron24-300`, `voron24-350` | [VoronDesign/Voron-2](https://github.com/VoronDesign/Voron-2), GPL-3.0 |
| **Voron Trident** | Fixed gantry, CoreXY AB | 250, 300, 350 | `fixed` | `trident-250`, `trident-300`, `trident-350` | [VoronDesign/Voron-Trident](https://github.com/VoronDesign/Voron-Trident), GPL-3.0 |
| **VzBot Vz330 / Vz235** | Fixed gantry, CoreXY AWD (2WD variants exist) | 330; 235 | `fixed` | `vz330`, `vz235` | [VzBoT3D/VzBoT-Vz330](https://github.com/VzBoT3D/VzBoT-Vz330), [VzBoT-Vz235](https://github.com/VzBoT3D/VzBoT-Vz235), CC-BY-NC-4.0 (link only) |

Notes on the values:

- **Shape facts only, no copied printer configs.** Official configs were read for
  shape facts where public: Annex Denali (non-commercial EULA), Icarus3D
  Dynasty, MaybeCube, Micron, RailCore II (MIT), Salad Fork, SnakeOil XY, Sovol
  SV08, Sovol SV08 Max (no licence in repo), HevORT, and Voron 0.2/2.4/Trident
  (GPL-3.0). No config files were added to this repository.
- **Link-only entries** (Annex Denali, BLV MGN Cube, Icarus3D Dynasty, MaybeCube,
  MY-CoreXY, Rat Rig, VzBot, Monolith, Mercury One.1, CR-10 NG, Ender 3 NG,
  CR-10 CoreXY, vn-corexy, and Sovol SV08 Max) record public shape facts and link
  upstream. No files from those projects are copied.
- **Ender 3 NG** is an open-source CoreXY conversion design for the closed-source
  Ender 3 / Pro / V2; the profile is for the converted machine, not a stock
  Ender 3. It is CC-BY-NC-SA 4.0 and linked only.
- **Micron** profile labels are kit names; travel is the official config's
  `position_max`. **RailCore II** uses the current config's 290 × 290 mm travel
  for the 300ZL kit. **Icarus3D Dynasty** uses the official config travel
  325 × 324.5 mm for the 300 mm class. **Sovol SV08 Max** uses the 500 mm
  nominal size; its config shows 502/505 mm `position_max`. Measure your own
  machine before saving dock positions.
- **Annex Denali** publishes an official 250 mm config; the 350 mm profile is
  the user-reported size inside the README's supported range.
- **HevORT** has an official 280 mm sample config; the 315/415/515 profiles
  are user-reported sizes. The official printer-size page designs 315-615 mm.
- **MaybeCube** profiles use the README table values: MC400 276 × 260 and MC450
  326 × 310. The user reports MC300 built and MC400/MC450 not built.
- **Mercury One.1** profiles use the ZeroG kit-size labels 235 (Ender 5/Pro) and
  370 (Ender 5 Plus). The docs state no Klipper config is published; measure the
  donor travel.
- **Rat Rig V-Core 3 and 4** profiles cover the standard CoreXY AB shapes only.
  The user reports the Hybrid and IDEX kits fit YUDX mechanically, but this
  package's intake accepts only single-carriage CoreXY forms; use a
  single-carriage config or adapt manually.
- **CR-10 NG** v1.2 is current; the beta is superseded. Community S4 and S5
  remixes are reported at about 400 and 500 mm and remain unproven; no presets
  are stored for them. **CR-10 CoreXY (Thingiverse)** and **SnakeOilXY-LFR**
  publish no Klipper config or travel figures, so neither has a preset.
- **SnakeOil XY 250** is 250 × 240 mm. Its 4PR extended-kinematics and IDEX
  variants need their own kinematics and are not covered by the preset.
- **Monolith** profiles default to 2WD (`ab`); pass `--xy-drive awd` for a
  four-motor build. They use `--kinematics monolith` as the family label; your
  own config keeps its Klipper `[printer] kinematics`. Check that your YUDX
  carriage fits the Monolith XY joint and belt path.
- **VzBot** profiles default to AWD because the official sample configs are
  AWD; pass `--xy-drive ab` for a 2WD build.
- **vn-corexy** is a parametric OpenSCAD design with a moving bed and v-slot
  wheel support; the fixed-gantry profile is a shape default only. Verify on
  your build.

## Closed-source and adapted printers

A closed-source printer can use YUDX when three things are true:

1. It is CoreXY AB/AWD or a Monolith-style CoreXY gantry, and the dock row fits
   the usable travel.
2. Standard Klipper can run on it: vendor Klipper with root/SSH, a mainline
   reflash, a community firmware port, or a replacement controller.
3. The carriage and docks have a safe mechanical mounting. YUDX supplies the
   Klipper side, not a bracket for every printer.

Profiles in this section are **post-conversion shapes**. They do not install
firmware, unlock a vendor board or guarantee that YUDX hardware will bolt to the
carriage. Read the route and notes before choosing a closed-source printer.

| Family | Openness / Klipper route | Gantry and XY | Profiles (travel, mm) | Notes | Upstream |
|---|---|---|---|---|---|
| **Anycubic Kobra S1** | Closed-source; GoKlipper via Rinkhals (not vanilla Klipper) | Fixed gantry, CoreXY AB, triple-Z bed | 250 × 250 (`kobra-s1-250`) | Mainboard swap or full Klipper port needed; stock GoKlipper cannot be trusted for this package. Kobra 3 is a bed-slinger, not a direct fit. | [rinkhals-community/Rinkhals](https://github.com/rinkhals-community/Rinkhals) |
| **Bambu Lab X1 / P1** | Closed-source; BLKC controller replacement (beta) | Fixed gantry, CoreXY AB | 256 × 256 (`bambu-x1-p1-256`) | No stock Klipper; X1Plus is not Klipper. BLKC replaces electronics; AMS reuse needs OpenAMS. Major rework. | [ChazLayyd/Bambu-Lab-Klipper-Conversion](https://github.com/ChazLayyd/Bambu-Lab-Klipper-Conversion) |
| **Creality K1 Series** | Closed-source; vendor Klipper, root/SSH | Fixed gantry, CoreXY AB, Z-moving bed | K1 229 × 226 (`k1-220`); K1C 229 × 227 (`k1c-220`); K1 Max 306.5 × 306 (`k1-max-300`) | Official config travel; K1/K1C ~220 mm fits fewer than eight docks. K1 SE uses K1 firmware; verify board revision. Newer firmware may block root. | [CrealityOfficial/K1_Series_Klipper](https://github.com/CrealityOfficial/K1_Series_Klipper) |
| **Creality K2 Series** | Closed-source; vendor Klipper, root/SSH | Fixed gantry, CoreXY AB, Z-moving bed | K2 260 (`k2-260`); K2 Pro 300 (`k2-pro-300`); K2 Plus 350 (`k2-plus-350`) | Nominal build sizes; stock configs include extra Y travel. K2 SE uses K1-family firmware; verify. Newer firmware may block root. | [CrealityOfficial/K2_Series_Klipper](https://github.com/CrealityOfficial/K2_Series_Klipper) |
| **Elegoo Centauri Carbon** | Closed-source; community COSMOS (Klipper/Kalico) over USB | Fixed gantry, CoreXY AB | 256 × 256 (`centauri-carbon-256`) | Stock Elegoo OS has no SSH/Klipper path. Stock mainboard has very little headroom; avoid extra plugins. | [OpenCentauri/cosmos](https://github.com/OpenCentauri/cosmos) |
| **FlashForge Adventurer 5M** | Closed-source; vendor Klipper FlashOS, KlipperMod or ZMod | Fixed gantry, CoreXY AB | 220 × 220 (`ad5m-220`) | Covers 5M and 5M Pro. 220 mm travel fits fewer than eight docks. AD5X uses similar mods but needs its own travel check. | [FlashForge/AD5M_Series_Klipper](https://github.com/FlashForge/AD5M_Series_Klipper) |
| **Prusa CORE One** | Partly open; community Klipper port on stock xBuddy | Fixed gantry, CoreXY AB | 250 × 220 (`core-one-250`) | Experimental single-machine port; custom firmware may need a board appendix break. Replaces Nextruder/loadcell toolhead; verify modules. | [packerlschupfer/coreone-firmware](https://github.com/packerlschupfer/coreone-firmware) |
| **Prusa XL** | Partly open; community KlipperXL on stock XLBuddy | Fixed gantry, CoreXY AB | 360 × 360 (`prusa-xl-360`) | **Not ready for YUDX**: stock 5-tool Dwarf toolchanger and docks are not YUDX. Removing them is major mechanical and firmware rework. | [racoutlaw/KlipperXL](https://github.com/racoutlaw/KlipperXL) |
| **Qidi Tech Klipper Series** | Closed-source; vendor Klipper, SSH | Fixed gantry, CoreXY AB, Z-moving bed | Q1 Pro 245 × 245 (`qidi-q1-pro-245`); X-Plus 3 280 × 280 (`qidi-x-plus-3-280`); X-Max 3 325 × 325 (`qidi-x-max-3-325`); Plus 4 305 × 305 (`qidi-plus-4-305`) | Nominal sizes; stock configs show extra Y travel. 245 and 280 need fewer tools or exact travel check. Plus 4 mks account works for SSH. | [QIDITECH/QIDI_Q1_Pro](https://github.com/QIDITECH/QIDI_Q1_Pro) |
| **Snapmaker U1** | Partly open; vendor Klipper, root/SSH | Fixed gantry, CoreXY AB | 270 × 270 (`snapmaker-u1-270`) | **Not ready for YUDX**: stock 4-tool SnapSwap toolchanger is not YUDX. 270 mm travel fits seven 40 mm docks, not eight. Major rework. | [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper) |
| **Tronxy X5SA** | Vendor Marlin; mainline Klipper reflash via Chitu bootloader | Fixed gantry, CoreXY AB | 330 × 330 (`x5sa-330`) | Stock touchscreen is lost. Mainline config lists X 350 (bed-mesh margin), Y 330. X5SA-500 needs its own config check. | [Klipper Tronxy X5SA config](https://github.com/Klipper3d/klipper/blob/master/config/printer-tronxy-x5sa-v6-2019.cfg) |
| **Two Trees Sapphire Pro** | Vendor Marlin; mainline Klipper reflash over SD | Fixed gantry, CoreXY AB | 230 × 230 (`sapphire-pro-235`) | Mainline config travel is 230 × 230 for the 235 mm class. Stock display not supported; verify SP-3 board revision. | [Klipper Sapphire Pro config](https://github.com/Klipper3d/klipper/blob/master/config/printer-twotrees-sapphire-pro-sp-3-2020.cfg) |

### Adaptation paths

- **Vendor Klipper with root or SSH** — Creality K1/K2, Qidi, FlashForge
  (KlipperMod/ZMod), Prusa CORE One/XL (community ports), Snapmaker U1. Enable
  the vendor or community access path, back up the stock image and config, and
  keep recovery. Remove vendor-specific sections in a copy; do not edit the live
  vendor config directly.
- **Mainline Klipper reflash** — Tronxy X5SA/X5SA Pro, Two Trees Sapphire Pro,
  and CoreXY conversions such as Ender 3 NG. Flash the stock board with a
  mainline or project config; accept that the stock screen may stop working.
  Use the project's recovery path if the flash fails.
- **Community full firmware** — Elegoo Centauri Carbon gets COSMOS (Klipper/
  Kalico) over USB on the stock board. Community firmware is not vendor-supported
  and can void warranty; verify board revision and recovery before flashing.
- **Controller replacement** — Bambu Lab X1/P1 uses the BLKC beta open-hardware
  set; Anycubic Kobra S1 needs a standard Klipper board or full port. Reuse
  motors, heaters, bed and sensors only after the new board runs; map every pin
  and test the motion system with heaters off first.
- **Existing toolchanger rework** — Prusa XL (5 Dwarf tools) and Snapmaker U1
  (4 SnapSwap tools) already have toolchangers. YUDX needs the stock carriage and
  docks removed and new YUDX mounts fitted; this is major mechanical rework, not
  a drop-in.
- **Mechanical conversion bases for closed-source bed-slingers** — stock
  Ender 3/Pro/V2 -> [Ender 3 NG](https://github.com/RH3D/E3NG) (235 × 235 × 245
  profile `ender3-ng-235`); CR-10/CR-10S ->
  [CR-10 NG](https://www.printables.com/model/1662747-cr-10s-ng-v12-corexy-conversion);
  Ender 5/5 Pro/5 Plus -> [Mercury One.1](https://github.com/ZeroGDesign/MercuryOne);
  Ender 5 Plus -> [Capybara conversion](https://www.printables.com/model/1737476-creality-ender-5-plus-corexy-capybara-conversion);
  Ender 5 S1 -> [Ender 5 S1 CoreXY conversion](https://www.printables.com/model/979226-corexy-conversion-for-ender-5-s1-printer).
  The stock intake refuses Cartesian kinematics; convert first, then use the
  converted CoreXY config or a profile.

### How to adapt a closed-source printer

1. **Check the mechanics first.** Confirm CoreXY AB/AWD or Monolith motion, a
   fixed or flying gantry, usable travel for the dock row, a carriage mounting,
   and belt/endstop clearance. Do not buy a printer for YUDX until root/flash
   access and carriage mounting are confirmed.
2. **Pick one Klipper route and keep recovery.** Back up the stock firmware image
   and full config outside this repository. Keep the vendor recovery file or
   bootloader. Custom firmware can void warranty.
3. **Build a clean donor config.** Copy the config to
   `Printer Config Converter/my_printer/` only for analysis; keep the original in
   your backup. Keep them out of commits: do not copy vendor configs into
   tracked files. Run `inspect_config.py`, then `convert_config.py` on a separate
   copy. Remove vendor-only modules, stock toolhead MCU, filament-system sections
   and stock macros; keep standard Klipper motion, heaters and probe.
4. **Mount the YUDX hardware.** Fit the YUDX carriage and dock mounts, check
   dock depth inside an enclosure, check toolhead/wiring clearance, and verify
   the bed does not hit docks. No closed-source profile claims this is done.
5. **Install and test.** Run `configure.py --from-config --profile KEY`, review
   `BUILD_SHEET.txt` for the source type and Klipper route, then test motion with
   heaters off and do the first tool change cold at low speed.

### Not direct fits

These are not CoreXY/Monolith stock machines, or need major electronics work
before a profile applies: Ender 3/Pro/V2, CR-10, Ender 5/5 Pro/5 Plus/5 S1
(Cartesian; use a conversion above), Anycubic Kobra 3/Kobra 3 Max, Elegoo
Neptune 4 series, Bambu Lab A1, Prusa MK4/MK3S and Sovol SV06/SV07 (bed-slingers),
and delta, CoreXZ, cross-gantry or hybrid/IDEX machines. FlashForge AD5X uses
similar community Klipper mods to AD5M; check its build volume and gantry before
using a preset. Assume nothing here has been physically validated by this
repository: closed-source adaptation is a builder project, not a supported
vendor upgrade.

## Mechanical-fit reports (user list, 2026-12-15)

The user supplied this list of printers that can take the YUDX changer. The
statuses are the user's reports, not tests run by this repository. Bed sizes are
the user's figures; the catalogue tables above record verified config travel
where available.

| Printer | Bed sizes (mm) | Reported status |
|---|---|---|
| Voron 2.4 | 250 / 300 / 350 (scaled 500, 600) | Proven |
| Voron Trident | 250 / 300 / 350 | Proven |
| Sovol SV08 | 350 | Proven |
| Sovol SV08 Max | 500 / 450 enclosed | Proven (sold product) |
| Rat Rig V-Core 3.0 / 3.1 / 3.2H | 200 / 300 / 400 / 500 | Proven (kit) |
| Rat Rig V-Core 3.1 IDEX / Wide Boy | 300 / 400 / 500 | Proven (kit) |
| Rat Rig V-Core 4.0 / 4.1 Standard, Hybrid, IDEX | 300 / 400 / 500 | Proven (kit) |
| HevORT | 315 / 415 / 515 | Proven |
| Annex Denali | 250 / 350 | Proven |
| VzBot Vz330 | 330 | Proven |
| Icarus3D Dynasty | 300 | Proven (author's build) |
| BLV MGN Cube | 300 / 350 | Proven |
| SolidCore CoreXY | 350 / 400 | Proven |
| MaybeCube | 275 (MC400) / 326×310 (MC450) | Proven (MC300 built; MC400/450 not) |
| vn-corexy | 300 | Proven (parametric, author's build) |
| MY-CoreXY | 250 / 300 / 400 | Proven (author's build) |
| ChaosCompiler | 310 | Proven (author's build) |
| Mercury One.1 | 235 / 370 | Proven |
| CR-10 NG v1.2 | 305×310×345 | Proven |
| CR-10 NG beta | 305×310×345 | Superseded by v1.2 |
| CR-10 NG S4 remix | about 400 | Unproven |
| CR-10 NG S5 remix | about 500 | Unproven |
| SnakeOilXY-LFR | No size published | Unproven |
| CR-10 CoreXY (Thingiverse) | 300 | Author's own build, videos |

## Reference catalogue (read-only snapshot)

`machines/catalog-snapshot/` holds a pinned read-only copy of the 11 CoreXY
records from the sibling
[klipper-machine-catalog](https://github.com/CNCTrix/klipper-machine-catalog)
at commit `0f37197` (GPL-3.0; schema, licence and SHA-256 hashes in `PIN.json`).
Every record has `verified_by: null`, so its own spec forbids using it to
generate a config. YUDX keeps it for reference only: unverified records are
never used to generate a profile, pin, travel value or config, and profiles
stay in `machines/printers.json`. Some volumes are raw `position_max` values,
for example CR30 `z: 20000000`, which is one more reason nothing here drives a
build. See [the snapshot README](../machines/catalog-snapshot/README.md).

## Use a preset

```bash
python configure.py --out ~/yudx-build --profile sv08-350 --build b \
  --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 \
  --toolhead 0123456789ab

python configure.py --out ~/yudx-build --profile sv08-max-500 --build a \
  --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00

python configure.py --out ~/yudx-build --profile monolith-v2-350 --build a \
  --xy-drive awd --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00
```

`python configure.py --list-profiles` prints every family, key, source, licence,
source type, Klipper route (for closed-source entries), reported fit status and
shape. `BUILD_SHEET.txt` repeats the source type and Klipper route when a profile
has them. A profile only fills defaults; explicit flags win. For the rest of the
build, follow [Start here](getting-started.md) or, for an existing printer,
[Add Your Printer Config](bring-your-own-config.md).

## Add another printer family

`machines/printers.json` is the one list. Add a family with its repository,
licence, kinematics, XY drive, dock style, source note and profile sizes. For a
closed-source or partly open printer, also add `openness` and `klipper_route`;
state that a profile applies only after standard Klipper is reached. Add
`fit_status` when a user or builder reports mechanical fit, and state that it is
not this repository's validation. Each profile needs a unique key, a label and
positive `travel_x` / `travel_y`; a family can have no profiles when its size is
unpublished or no config exists (see SnakeOilXY-LFR and CR-10 CoreXY). A family
or profile may also carry an optional `toolchanger` object with numeric values
for `hotend_fan_on_temp`, `hotend_fan_off_temp`, `hotend_fan_poll`, `park_x`,
`park_y`, `park_z` or `ramp_band`; profile values win over family values and
explicit flags win over both. Keep
entries to shape facts and links. Do not copy configs from a project whose
licence is not compatible with GPL-3.0; link it and credit it in
[References and acknowledgements](references.md#open-printer-designs-and-configs).

A catalogue entry is a convenience only. Any CoreXY or Monolith printer can use
`--from-config` or the generic flags without one. If your printer is missing,
open an issue with its repository, licence, gantry style, XY drive, build area
and official Klipper config link.

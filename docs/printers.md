# Open printers that fit YUDX

The YUDX tool changer is a gantry tool changer for open CoreXY and Monolith
printers. This package's Klipper side is printer-agnostic and covers any CoreXY
or Monolith gantry that fits the carriage and dock hardware. The mechanism is
not tied to one brand: the catalogue has 27 open families and 53 shape presets,
from Annex Denali and BLV MGN Cube to Voron and VzBot. Voron is one family here,
not the default.

The compatibility reports below were supplied by the user on 2026-12-15. They
are mechanical-fit reports, not tests run by this repository. No machine in this
repository has been validated with YUDX on hardware.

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
above. Closed-source printers are not listed; a Klipper conversion of one can
still use `--from-config` if the converter accepts its geometry.

**Not covered by this package's config tooling.** Cartesian bed-slingers,
CoreXZ, delta, cross-gantry designs (such as Annex K3), and hybrid or IDEX
configs are refused by the intake. Some frames have Hybrid or IDEX kit variants
(Rat Rig V-Core 3.1 and V-Core 4, for example). The user reports those frames
fit YUDX mechanically, but build a single-carriage CoreXY config for this
package or adapt manually; this package does not generate hybrid or IDEX
kinematics.

## Open-printer catalogue

A profile fills **shape only**: kinematics, XY drive, dock style and travel.
It does not choose the mainboard, wiring, board IDs, dock origin, direction,
pitch, offsets or wipe points. Explicit flags still win.

| Family | Gantry and XY | Sizes (mm) | Dock mount | Profile keys | Upstream and licence |
|---|---|---|---|---|---|
| **Annex Denali** | Moving bed, fixed gantry, CoreXY AB | 250; 350 reported | `fixed` | `denali-250`, `denali-350` | [Annex-Engineering/Denali](https://github.com/Annex-Engineering/Denali), Annex Engineering EULA (non-commercial; link only) |
| **BLV MGN Cube** | Fixed gantry, CoreXY AB, triple-Z bed | 300; 350 custom | `fixed` | `blv-mgn-300`, `blv-mgn-350` | [BenBlv/blvprojects](https://github.com/BenBlv/blvprojects), CC-BY-NC-SA 3.0 (link only) |
| **ChaosCompiler** | Moving bed, fixed gantry, CoreXY AB | 310 | `fixed` | `chaoscompiler-310` | [souptik-samanta/ChaosCompiler](https://github.com/souptik-samanta/ChaosCompiler), MIT |
| **CR-10 CoreXY (Thingiverse)** | CoreXY AB; gantry not published | 300 reported | `fixed` | no preset; use `--from-config` or flags | [Thingiverse thing 6246205](https://www.thingiverse.com/thing:6246205), licence not confirmed (link only) |
| **CR-10 NG** | Fixed gantry, CoreXY AB, triple-Z bed | 305 × 310 (v1.2); S4/S5 remixes about 400/500, unproven | `fixed` | `cr10ng-305` | [CR-10(S) NG v1.2](https://www.printables.com/model/1662747-cr-10s-ng-v12-corexy-conversion), CC-BY-NC-SA (Printables; link only) |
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
  MY-CoreXY, Rat Rig, VzBot, Monolith, Mercury One.1, CR-10 NG, CR-10 CoreXY,
  vn-corexy, and Sovol SV08 Max) record public shape facts and link upstream.
  No files from those projects are copied.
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

## Mechanical-fit reports (user list, 2026-12-15)

The user supplied this list of printers that can take the YUDX changer. The
statuses are the user's reports, not tests run by this repository. Bed sizes are
the user's figures; the catalogue table above records verified config travel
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
reported fit status and shape. A profile only fills defaults; explicit flags
win. For the rest of the build, follow [Start here](getting-started.md) or, for
an existing printer, [Add Your Printer Config](bring-your-own-config.md).

## Add another printer family

`machines/printers.json` is the one list. Add a family with its repository,
licence, kinematics, XY drive, dock style, source note and profile sizes. Add
`fit_status` when a user or builder reports mechanical fit, and state that it is
not this repository's validation. Each profile needs a unique key, a label and
positive `travel_x` / `travel_y`; a family can have no profiles when its size is
unpublished or no config exists (see SnakeOilXY-LFR and CR-10 CoreXY). Keep
entries to shape facts and links. Do not copy configs from a project whose
licence is not compatible with GPL-3.0; link it and credit it in
[References and acknowledgements](references.md#open-printer-designs-and-configs).

If your printer is missing, open an issue with its repository, licence, gantry
style, XY drive, build area and official Klipper config link.

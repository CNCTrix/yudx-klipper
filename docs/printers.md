# Open printers that fit YUDX

The YUDX tool changer is a gantry tool changer for open CoreXY and Monolith
printers. This package's Klipper side is printer-agnostic and covers any CoreXY
or Monolith gantry that fits the carriage and dock hardware. The mechanism is
not tied to one brand: the catalogue has 15 open families, from HevORT, Micron,
Monolith Gantry, RailCore II, Rat Rig V-Core, Salad Fork, SnakeOil XY, Sovol
SV08 and VzBot to Voron. Voron is one family here, not the default.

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

**Not covered.** Cartesian bed-slingers, CoreXZ, delta, cross-gantry designs
(such as Annex K3), IDEX and hybrid-kinematics builds are refused by the intake
unless their config is one of the CoreXY forms above.

## Open-printer catalogue

A profile fills **shape only**: kinematics, XY drive, dock style and travel.
It does not choose the mainboard, wiring, board IDs, dock origin, direction,
pitch, offsets or wipe points. Explicit flags still win.

| Family | Gantry and XY | Sizes (mm) | Dock mount | Profile keys | Upstream and licence |
|---|---|---|---|---|---|
| **HevORT** | Fixed gantry, CoreXY AB | 280 mm sample; scalable | `fixed` | `hevort-280` | [MirageC79/HevORT](https://github.com/MirageC79/HevORT), GPL-3.0 |
| **Mercury One.1** | Fixed gantry, CoreXY conversion for Ender 5 family | Depends on donor | `fixed` | no preset; use `--from-config` or flags | [ZeroGDesign/MercuryOne](https://github.com/ZeroGDesign/MercuryOne), CC-BY-NC-SA 4.0 (link only) |
| **Micron** | Flying gantry, CoreXY AB | 120 kit (travel 113 × 130); 180 kit (travel 173 × 190) | `gantry` | `micron-120`, `micron-180` | [PrintersForAnts/Micron](https://github.com/PrintersForAnts/Micron), GPL-3.0 |
| **Monolith Gantry V2** | Flying gantry, Monolith family, 2WD or AWD | 250, 300, 350 | `gantry` | `monolith-v2-250`, `monolith-v2-300`, `monolith-v2-350` | [Monolith3D/Monolith_Gantry](https://github.com/Monolith3D/Monolith_Gantry), CC-BY-NC-SA 4.0 (link only) |
| **Monolith Gantry VT** | Fixed gantry, Monolith family, 2WD or AWD | 250, 300, 350 | `fixed` | `monolith-vt-250`, `monolith-vt-300`, `monolith-vt-350` | [Monolith3D/Monolith_Gantry](https://github.com/Monolith3D/Monolith_Gantry), CC-BY-NC-SA 4.0 (link only) |
| **RailCore II 300ZL** | Fixed gantry, CoreXY AB | 300 kit (config travel 290 × 290) | `fixed` | `railcore2-300` | [railcore/configs](https://github.com/railcore/configs), configs MIT, designs CC-BY-SA 4.0 |
| **Rat Rig V-Core 3** | Fixed gantry, CoreXY AB | 200, 300, 400, 500 | `fixed` | `ratrig-vcore3-200`, `ratrig-vcore3-300`, `ratrig-vcore3-400`, `ratrig-vcore3-500` | [Rat-Rig/V-core-3](https://github.com/Rat-Rig/V-core-3), design files CC-BY-NC-SA 4.0 (link only) |
| **Rat Rig V-Core 4** | Fixed gantry, CoreXY AB | 300, 400, 500 | `fixed` | `ratrig-vcore4-300`, `ratrig-vcore4-400`, `ratrig-vcore4-500` | [Rat Rig V-Core 4 files](https://wiki.ratrig.com/products/v-core-4-1/files), design files CC-BY-NC-SA 4.0 (link only) |
| **Salad Fork** | Fixed gantry, CoreXY AB | 120, 160, 180 | `fixed` | `saladfork-120`, `saladfork-160`, `saladfork-180` | [PrintersForAnts/Salad_Fork](https://github.com/PrintersForAnts/Salad_Fork), GPL-3.0 |
| **SnakeOil XY** | Fixed gantry, CoreXY AB | 180; 250 × 240 | `fixed` | `snakeoil-180`, `snakeoil-250` | [SnakeOilXY/SnakeOil-XY](https://github.com/SnakeOilXY/SnakeOil-XY), GPL-3.0 |
| **Sovol SV08** | Flying gantry, CoreXY AB, 4 Z | 350 | `gantry` | `sv08-350` | [Sovol3d/SV08](https://github.com/Sovol3d/SV08), GPL-3.0 |
| **Voron 0.2** | Fixed gantry, CoreXY AB | 120 | `fixed` | `voron0-120` | [VoronDesign/Voron-0](https://github.com/VoronDesign/Voron-0), GPL-3.0 |
| **Voron 2.4** | Flying gantry, CoreXY AB | 250, 300, 350 | `gantry` | `voron24-250`, `voron24-300`, `voron24-350` | [VoronDesign/Voron-2](https://github.com/VoronDesign/Voron-2), GPL-3.0 |
| **Voron Trident** | Fixed gantry, CoreXY AB | 250, 300, 350 | `fixed` | `trident-250`, `trident-300`, `trident-350` | [VoronDesign/Voron-Trident](https://github.com/VoronDesign/Voron-Trident), GPL-3.0 |
| **VzBot Vz330 / Vz235** | Fixed gantry, CoreXY AWD (2WD variants exist) | 330; 235 | `fixed` | `vz330`, `vz235` | [VzBoT3D/VzBoT-Vz330](https://github.com/VzBoT3D/VzBoT-Vz330), [VzBoT-Vz235](https://github.com/VzBoT3D/VzBoT-Vz235), CC-BY-NC-4.0 (link only) |

Notes on the values:

- **Compatible official configs were inspected** with the local intake: HevORT,
  Micron, RailCore II (configs MIT), Salad Fork, SnakeOil XY, Sovol SV08 and
  the Voron 0.2, 2.4 and Trident configs (GPL-3.0).
- **Link-only entries** (Rat Rig, VzBot, Monolith, Mercury One.1) record public
  shape facts and link upstream. No files from those non-commercial projects are
  copied into this GPL-3.0 repository.
- **Micron** profile labels are kit names; travel is the official config's
  `position_max` so the dock-row check uses real travel. **RailCore II** uses the
  current config's 290 × 290 mm travel for the 300ZL kit. Measure your own
  machine before saving dock positions.
- **SnakeOil XY 250** is 250 × 240 mm. Its 4PR extended-kinematics and IDEX
  variants need their own kinematics and are not covered by the preset.
- **Monolith** profiles default to 2WD (`ab`); pass `--xy-drive awd` for a
  four-motor build. They use `--kinematics monolith` as the family label; your
  own config keeps its Klipper `[printer] kinematics`. Check that your YUDX
  carriage fits the Monolith XY joint and belt path.
- **VzBot** profiles default to AWD because the official sample configs are
  AWD; pass `--xy-drive ab` for a 2WD build.

## Use a preset

```bash
python configure.py --out ~/yudx-build --profile sv08-350 --build b \
  --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 \
  --toolhead 0123456789ab

python configure.py --out ~/yudx-build --profile monolith-v2-350 --build a \
  --xy-drive awd --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00
```

`python configure.py --list-profiles` prints every family, key, source, licence
and shape. A profile only fills defaults; explicit flags win. For the rest of
the build, follow [Start here](getting-started.md) or, for an existing printer,
[Add Your Printer Config](bring-your-own-config.md).

## Add another printer family

`machines/printers.json` is the one list. Add a family with its repository,
licence, kinematics, XY drive, dock style, source note and profile sizes. Each
profile needs a unique key, a label and positive `travel_x` / `travel_y`; a
family can also have no profiles when its size varies with the donor (see
Mercury One.1). Keep entries to shape facts and links. Do not copy configs from
a project whose licence is not compatible with GPL-3.0; link it and credit it
in [References and acknowledgements](references.md#open-printer-designs-and-configs).

If your printer is missing, open an issue with its repository, licence, gantry
style, XY drive, build area and official Klipper config link.

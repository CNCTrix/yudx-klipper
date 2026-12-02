# Example printer configs — test fixtures only

These files are **snapshots of third-party configurations used only as inputs
for the virtual integration test** (`REAL_PRINTER.md`). They are not part of
the YUDX package, are not maintained by this project, and must never be copied
onto a real printer without review. Do not treat them as current upstream
releases — re-fetch them if you need a newer snapshot.

All three upstream projects are GPL-3.0; their licence terms remain with their
authors.

| Folder | Upstream source | Branch / snapshot | Local files |
|---|---|---|---|
| `voron2_octopus/` | [VoronDesign/Voron-2](https://github.com/VoronDesign/Voron-2) | `Voron2.4`, `firmware/klipper_configurations/Octopus/Voron2_Octopus_Config.cfg` | `printer.cfg` |
| `trident_octopus/` | [VoronDesign/Voron-Trident](https://github.com/VoronDesign/Voron-Trident) | `main`, `Firmware/Octopus/Trident_Octopus_Config.cfg` | `printer.cfg` |
| `sv08/` | [Sovol3d/SV08](https://github.com/Sovol3d/SV08) | `main`, `home/sovol/kiauh-backups/configs/240312-0858/printer_data/config/` | `printer.cfg`, `Macro.cfg`, `get_ip.cfg`, `timelapse.cfg` |

Fetched 2026-12-02.

## Notes on the snapshots

- The Voron 2.4 and Trident examples are self-contained single-file configs for
  a BigTreeTech Octopus (STM32F446). They therefore need an `stm32f446.dict`
  data dictionary for `[mcu]` in the integration test.
- The SV08 example shows the **stock** machine: two STM32F103 MCUs, `[mcu]` and
  `[mcu extra_mcu]`. The YUDX conversion removes that factory toolhead board,
  so delete `[mcu extra_mcu]` and its pin references. What remains is the
  mainboard `[mcu]` (STM32F103), plus Hydra and optionally the Mellow Fly Lite.
  Do not add an `extra_mcu` dictionary for a converted machine.
- `sv08/timelapse.cfg` in this fixture is a **stub**. The upstream file is a
  symlink target string (`/home/sovol/moonraker-timelapse/klipper_macro/timelapse.cfg`),
  which is not a parseable Klipper config. The stub keeps the include line
  valid without installing that plugin.

## Why these are useful

They represent three different "host + existing printer" starting points:
two community-built CoreXY machines with a common controller board, and one
factory-derived printer config with vendor macros. Running
`check_conflicts.py` against them shows the real scope of what has to be
removed or merged before `toolchanger/` can be included.

Any other open Klipper configuration can be dropped into a sibling folder and
tested the same way.

# Ready-made printer configs for testing

These are copies of other people's printer configurations. We keep them here
so you have a real "before" example to practise on without using your own
printer.

**They are only test files.** Do not copy them onto a real machine. They are
snapshots, so they may be older than the current upstream versions. If you want
the newest version, visit the source page and download the file again.

All three upstream projects are GPL-3.0. The original authors keep their
licence rights.

## What is in each folder

| Folder | Where it came from | Files |
|---|---|---|
| `voron2_octopus/` | [VoronDesign/Voron-2](https://github.com/VoronDesign/Voron-2), branch `Voron2.4`, file `firmware/klipper_configurations/Octopus/Voron2_Octopus_Config.cfg` | `printer.cfg` |
| `trident_octopus/` | [VoronDesign/Voron-Trident](https://github.com/VoronDesign/Voron-Trident), branch `main`, file `Firmware/Octopus/Trident_Octopus_Config.cfg` | `printer.cfg` |
| `sv08/` | [Sovol3d/SV08](https://github.com/Sovol3d/SV08), branch `main`, folder `home/sovol/kiauh-backups/configs/240312-0858/printer_data/config/` | `printer.cfg`, `Macro.cfg`, `get_ip.cfg`, `timelapse.cfg` |
| `spider_ab_350/` | cnctrix.github.io review-and-download page, screenshots taken 2026-12-07, transcribed by hand | `manifest.json` |

Downloaded on 2026-12-02.

## Important details

- The two Voron files are single files. They use a BigTreeTech Octopus board
  (STM32F446). For Test 3 they can use `stm32f446.dict`.
- The SV08 snapshot shows the **stock** printer. It still has its factory
  toolhead board (`[mcu extra_mcu]`). That is correct — it is the "before"
  picture. The conversion guide explains how to remove it.
- `spider_ab_350/` is not a printer.cfg: it is a `manifest.json` in the
  generator's bundle format, for exercising `configure.py --from-config`
  without a config to parse. It describes the donor as it is being built:
  `probe: sensorless` and `Z homing: endstop` are the stock toolhead's state,
  and they are why a build from it asks for `PROBE_PIN` - the changer supplies
  the probe on each YUDX toolhead and uses it as the Z datum.
- `sv08/timelapse.cfg` here is a harmless stub. The real upstream file points
  to a plugin that is not installed in the test, so the stub keeps the
  `[include]` line from failing.

## How to use them

1. Copy one whole folder into `Virtual Testing/real_host/`.
2. Run the clash report:

   ```bash
   python "Printer Config Converter/check_conflicts.py" "Virtual Testing/real_host"
   ```

3. Follow [Test 3](../REAL_PRINTER.md) and the matching page in
   [conversion/](../../conversion/).

Any other open Klipper configuration can be added the same way: make a new
folder, copy the config files in, and run the clash report.

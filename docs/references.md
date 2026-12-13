# References and acknowledgements

This configuration is a synthesis of work from many projects and companies.
Recognition is due to all of them; the licences of the original works remain
with their respective authors.

### Core toolchanger and macros

- **dumplinglab** — YUDX tool changer and the upstream Klipper macros that
  `01_core.cfg` is derived from. The mechanical build lives there too: STLs,
  bill of materials, CAD, CNC parts and the assembly instruction PDF. GPL-3.0.
  https://github.com/dumplinglab/YUDX-tool-changer
- **Mellow** — Mellow Fly Tool-Lite CAN toolhead board, the example toolhead
  board for this package and the only one that fits the YUDX rear access
  under the cover.
  https://github.com/Mellow-3D
- **Irbis3D** — MedusaHC configuration layout that inspired the setup,
  calibration and per-tool variable macros. GPL-3.0.
  https://github.com/Irbis3D/MedusaHC
- **viesturz** — klipper-toolchanger plugin (`tool_probe`, rounded paths)
  used as a general reference for toolchanger concepts. GPL-3.0.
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
- **zruncho3d / jkutianski** — Nudge multi-axis contact probe.
  https://github.com/zruncho3d/nudge
- **hartk** — Sexbolt Z endstop, from which the Sexball probe is derived.
  https://github.com/hartk1213/MISC/tree/main/Voron%20Mods/Voron%202-Trident/2.4/Voron2.4_SexBolt_ZEndstop
- **LDO Motors** — Sexball probe hardware in the Base StealthChanger Kit and
  thermistor guidance. https://docs.ldomotors.com/
- **Ember Prototypes** — CXC V2 alignment camera with PWM LED.
  https://emberprototypes.com/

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
- **yudx-config-gen** — the matching machine-side generator for this package:
  CoreXY and Monolith frames, and `--changer yudx` writes the machine side plus
  the include line. GPL-3.0, same author.
  https://github.com/CNCTrix/yudx-config-gen
- **corexy-klipper-config-gen** — the single-toolhead generator it came from,
  still usable as a donor through the converter. GPL-3.0, same author.
  https://github.com/CNCTrix/corexy-klipper-config-gen

**License:** `01_core.cfg` is derived from dumplinglab's GPL-3.0 YUDX
macros, so this package is licensed **GPL-3.0** — see `LICENSE`.

**Work in progress — test at low speed and supervise initial tool changes.**

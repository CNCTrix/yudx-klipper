# References and acknowledgements

This package is a synthesis of other projects. Their licences stay with them.

### Core toolchanger and macros

- **dumplinglab** — YUDX tool changer, the Klipper macros `01_core.cfg` derives from, and the whole mechanical build: STLs, bill of materials, CAD, CNC parts and the assembly PDF. GPL-3.0. https://github.com/dumplinglab/YUDX-tool-changer
- **Mellow** — Fly Tool-Lite CAN toolhead board, the worked example here; it is the board that fits the YUDX rear access. https://github.com/Mellow-3D
- **Irbis3D** — MedusaHC layout, the model for the setup, calibration and per-tool variable macros. GPL-3.0. https://github.com/Irbis3D/MedusaHC
- **viesturz** — klipper-toolchanger (`tool_probe`, rounded paths), a reference for toolchanger concepts. GPL-3.0. https://github.com/viesturz/klipper-toolchanger
- **DraftShift / StealthChanger** — calibration-tool notes and macro patterns (clean, prime, alignment, crash recovery). https://stealthchanger.com/ and https://github.com/DraftShift/klipper-toolchanger
- **PrintStructor** — klipper-toolchanger-extended safety and recovery ideas. GPL-3.0. https://github.com/PrintStructor/klipper-toolchanger-extended
- **TypQxQ** — Klipper_ToolChanger macro ecosystem. https://github.com/TypQxQ/Klipper_ToolChanger
- **Klipper3D / OpenNept4une** — firmware, config reference and G-code definitions. GPL-3.0. https://www.klipper3d.org/ and https://github.com/Klipper3d/klipper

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

**License:** `01_core.cfg` derives from dumplinglab's GPL-3.0 YUDX macros, so this package is **GPL-3.0** — see `LICENSE`.

**Work in progress — test at low speed and supervise initial tool changes.**

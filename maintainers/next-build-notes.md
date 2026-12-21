# Next build notes — 20 December 2026

Handoff for whoever checks or rebuilds the release. Nothing here has run on
a physical printer.

## Current build

No release tags or zips. Clone the repository:

```bash
git clone https://github.com/CNCTrix/yudx-klipper.git
```

The folder you need is **`toolchanger/`** — that folder *is* the package.

## Rules that still hold

- You bring the printer config. The package adapts the machine; it does not
  design it. `printer.cfg` motion, bed, endstops and leveling stay yours.
- `configure.py` writes the `toolchanger/` files and the include line. It never
  writes `[printer]`, `[stepper_*]`, `[bed_mesh]`, `[quad_gantry_level]` or
  `[z_tilt]`.
- Do not put a vendor config in this repository. Keep backups outside it.
- Do not move a tag for a docs fix. Only a change to the settings earns a new
  tag and a new file.
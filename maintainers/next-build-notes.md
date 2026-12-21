# Next build notes — 20 December 2026

Handoff for whoever checks or rebuilds the release. Nothing here has run on
a physical printer.

## Current build

- Release `v0.1.14-test`, tag `v0.1.14-test`, built from commit `d878a3a`.
- `v0.1.11-test` and older stay frozen with their own tags. Do not move
  a tag.

## What changed in v0.1.14-test since v0.1.11-test

- `docs/offset-calibration.md`: Step 1 no longer saves the bed mesh before
  `[probe] z_offset` is measured; Step 3 rebuilds the mesh and saves it once
  the negative offset is final. `SAVE_CONFIG` stays distinct from
  `SAVE_TOOL_OFFSET` and `variables.cfg`.
- `maintainers/verify_release_zip.py` and `Virtual Testing/tests/test_release.py`
  — removed (no longer needed; no release zips are built).
- `Virtual Testing/tests/test_docs.py` guards invalid `SET_GCODE_OFFSET ...
  TOOL` arguments, equals signs in motion G-code parameters, step references
  outside 1–12, and the twelve-step Start here wording.

## Cloning the repo

Testers clone the repository:

```bash
git clone https://github.com/CNCTrix/yudx-klipper.git
```

Or, on the GitHub page, click **Code → Download ZIP**.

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
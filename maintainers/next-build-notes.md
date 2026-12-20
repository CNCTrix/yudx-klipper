# Next build notes — 20 December 2026

Handoff for whoever checks or rebuilds the release zip. Nothing here has run on
a physical printer.

## Current build

- Release `v0.1.11-test`, id `489858434`, carries `yudx-klipper-0.1.11-test.zip`
  built from the `v0.1.11-test` tag on commit `5abeb7b`. The zip includes the
  R228 calibration fixes, the no-hotend warnings and the `START_PRINT`
  mounted-tool guard, and has 145 entries (121 files and 24 folders).
- `v0.1.10-test` and older stay frozen with their own tags and zips. Do not move
  a tag or replace an older zip.
- The tag stays on one commit. Documentation fixes after the tag go to the page
  on `main`, not into the zip. R232 (saving the mesh only after measuring
  `z_offset`, plus the release zip verifier) is on `main`, not in this frozen zip.

## What changed in v0.1.11-test since v0.1.10-test

- `docs/offset-calibration.md` separates the Omron machine reference (negative
  `[probe] z_offset`, T0 paper method, `[stepper_z] position_min: -5`) from
  sexball per-hotend T1–T7 offsets relative to T0 (`SAVE_TOOL_OFFSET` into
  `variables.cfg`). `PROBE_CALIBRATE`, `SET_GCODE_OFFSET TOOL=...` and
  `G0 X10 Y=200 Z=200` guidance is removed.
- Warnings that Z homing, QGL/Z tilt and bed mesh need no hotend mounted are on
  the entry, step, conversion and validation pages, in `printer_snippet.cfg`
  and `toolchanger/00_config.cfg`.
- `START_PRINT` refuses before heating or motion while a tool is mounted and
  names `PARK_TOOL` and `RESET_TOOL_STATE`.
- `README.md`, step 4, the invite and `AGENTS.md` name `v0.1.11-test`.

## Checking the zip

Use Python's `zipfile` if needed (`zip` is not installed in Git Bash on this PC):

```bash
git -c core.autocrlf=false archive --format=tar v0.1.11-test | tar -x -C <empty folder>
```

Then walk that folder with `zipfile.ZipFile(..., "w", zipfile.ZIP_DEFLATED)`, add
one stored entry for each folder (`name + "/"`), and add each file at its
relative path with no wrapper folder. Use `core.autocrlf=false` so the files
keep their repository line endings.

Before publishing, and again against the uploaded asset, compare the zip with
the tag entry for entry and byte for byte:

```bash
python maintainers/verify_release_zip.py yudx-klipper-0.1.11-test.zip v0.1.11-test
python maintainers/verify_release_zip.py https://github.com/CNCTrix/yudx-klipper/releases/download/v0.1.11-test/yudx-klipper-0.1.11-test.zip v0.1.11-test
```

Both must print `OK: ... matches v0.1.11-test (121 files, 24 folders)`. The check
also catches CRLF/LF changes, missing or extra entries, and wrong entry types.

Spot-check the content as well:

```bash
unzip -p yudx-klipper-0.1.11-test.zip CHANGELOG.md | grep -c R230
unzip -p yudx-klipper-0.1.11-test.zip docs/getting-started-step-04-download-the-release-zip.md | grep -c "v0.1.11-test"
unzip -p yudx-klipper-0.1.11-test.zip toolchanger/03_print.cfg | grep -c "START_PRINT: T"
```

They must print `2`, `1` and `1`.

## Rules that still hold

- You bring the printer config. The package adapts the machine; it does not
  design it. `printer.cfg` motion, bed, endstops and leveling stay yours.
- `configure.py` writes the `toolchanger/` files and the include line. It never
  writes `[printer]`, `[stepper_*]`, `[bed_mesh]`, `[quad_gantry_level]` or
  `[z_tilt]`.
- Do not put a vendor config in this repository. Keep backups outside it.
- Do not move a tag for a docs fix. Only a change to the settings earns a new
  tag and a new file.

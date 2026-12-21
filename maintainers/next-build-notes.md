# Next build notes — 20 December 2026

Handoff for whoever checks or rebuilds the release zip. Nothing here has run on
a physical printer.

## Current build

- Release `v0.1.14-test`, id `489878062`, carries `yudx-klipper-0.1.14-test.zip`
  built from the `v0.1.14-test` tag on commit `d878a3a`. It adds the R232 fixes
  on top of `v0.1.11-test`: the bed
  mesh is saved only after the Omron `[probe] z_offset` is measured, the
  release zip verifier is included, and the prose guards are stronger. It has
  147 entries (123 files and 24 folders).
- `v0.1.11-test` and older stay frozen with their own tags and zips. Do not move
  a tag or replace an older zip.
- The tag stays on one commit. Documentation fixes after the tag go to the page
  on `main`, not into the zip.

## What changed in v0.1.14-test since v0.1.11-test

- `docs/offset-calibration.md`: Step 1 no longer saves the bed mesh before
  `[probe] z_offset` is measured; Step 3 rebuilds the mesh and saves it once
  the negative offset is final. `SAVE_CONFIG` stays distinct from
  `SAVE_TOOL_OFFSET` and `variables.cfg`.
- `maintainers/verify_release_zip.py` and `Virtual Testing/tests/test_release.py`
  check a local or uploaded release zip against its tag entry for entry and byte
  for byte.
- `Virtual Testing/tests/test_docs.py` guards invalid `SET_GCODE_OFFSET ...
  TOOL` arguments, equals signs in motion G-code parameters, step references
  outside 1–12, and the twelve-step Start here wording.
- `README.md`, step 4, the invite and `AGENTS.md` name `v0.1.14-test`.

## Checking the zip

Use Python's `zipfile` if needed (`zip` is not installed in Git Bash on this PC):

```bash
git -c core.autocrlf=false archive --format=tar v0.1.14-test | tar -x -C <empty folder>
```

Then walk that folder with `zipfile.ZipFile(..., "w", zipfile.ZIP_DEFLATED)`, add
one stored entry for each folder (`name + "/"`), and add each file at its
relative path with no wrapper folder. Use `core.autocrlf=false` so the files
keep their repository line endings.

Before publishing, and again against the uploaded asset, compare the zip with
the tag entry for entry and byte for byte:

```bash
python maintainers/verify_release_zip.py yudx-klipper-0.1.14-test.zip v0.1.14-test
python maintainers/verify_release_zip.py https://github.com/CNCTrix/yudx-klipper/releases/download/v0.1.14-test/yudx-klipper-0.1.14-test.zip v0.1.14-test
```

Both must print `OK: ... matches v0.1.14-test (123 files, 24 folders)`. The check
also catches CRLF/LF changes, missing or extra entries, and wrong entry types.

Spot-check the content as well:

```bash
unzip -p yudx-klipper-0.1.14-test.zip CHANGELOG.md | grep -c R233
unzip -p yudx-klipper-0.1.14-test.zip docs/getting-started-step-04-download-the-release-zip.md | grep -c "v0.1.14-test"
unzip -p yudx-klipper-0.1.14-test.zip toolchanger/03_print.cfg | grep -c "START_PRINT: T"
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

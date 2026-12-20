# Next build notes — 20 December 2026

Handoff for whoever rebuilds the release zip. Nothing here has run on a physical
printer.

## What changed on `main`

- `docs/start.md`: one new paragraph, "You need a starting printer config". It
  names the donor for a new build: the sample config from your mainboard maker,
  or a Klipper example config for your CoreXY or Monolith printer, changed only
  for the size and the pins.
- `CNCTrix/yudx-config-gen` is archived (read-only). This package is a converter,
  not a printer-config generator. A user brings their own `printer.cfg`.
- No config, macro, pin or board setting changed. The version stays
  `v0.1.10-test`, so every page that names the build is still correct.

## Release state

- Release `v0.1.10-test`, id `487538597`. The text no longer says the build is
  frozen. It says the zip is rebuilt from `main` while nobody holds a copy, and
  that it freezes again when a tester does.
- Tag `v0.1.10-test` points at the tip of `main`, the commit this note is in.
- **The attached asset is still the 18 December zip** (505,078 bytes, sha256
  `a9a13e20e57fee71f1d5483de3007ac62dba39573308d7f2f2dec96a4c5a402e`). It
  carries the old `docs/start.md` and has no donor paragraph.

## What to do

1. Rebuild the zip from `main`, files at the top level and no wrapper folder:

   ```bash
   curl -sL -o main.zip https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip
   unzip -q main.zip
   cd yudx-klipper-main
   zip -qr ../yudx-klipper-0.1.10-test.zip .
   ```

   The 20 December build is about 508 KB with 145 entries. A copy of that exact
   zip was built and checked by the chat that made this change. It is not in the
   repository: binaries do not go through the chat's file API. Rebuilding takes
   one command, above.

2. Check the new page is inside the zip:

   ```bash
   unzip -p yudx-klipper-0.1.10-test.zip docs/start.md | grep -c "You need a starting printer config"
   ```

   It must print `1`.

3. Replace the asset on release `487538597`: delete
   `yudx-klipper-0.1.10-test.zip`, upload the rebuilt one, then update the
   release. Until this is done, the download button gives the old zip.

4. Add one line at the top of `CHANGELOG.md` and one in `PROGRESS.md`: the start
   page now names where a starting printer config comes from, and
   `yudx-config-gen` is archived. Both files were too large to edit safely in the
   chat that made the change.

## Rules that still hold

- You bring the printer config. The package adapts the machine; it does not
  design it. `printer.cfg` motion, bed, endstops and leveling stay yours.
- `configure.py` writes the `toolchanger/` files and the include line. It never
  writes `[printer]`, `[stepper_*]`, `[bed_mesh]`, `[quad_gantry_level]` or
  `[z_tilt]`.
- Do not put a vendor config in this repository. Keep backups outside it.

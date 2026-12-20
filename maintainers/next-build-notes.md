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

- Release `v0.1.10-test`, id `487538597`. The text says the tag does not move, as
  `AGENTS.md` requires, and that the zip matches `main` while nobody holds a copy.
- Tag `v0.1.10-test` is on `a479aed`. It is not moved by a zip rebuild.
- The attached asset matches the 20 December `main` and carries the donor
  paragraph. The size, sha256 and asset id of the current file are on the
  release page; they are not copied into tracked files, because a zip cannot
  carry its own checksum.

## What to do

1. Rebuild the zip from `main`, files at the top level and no wrapper folder.
   `zip` is not installed in Git Bash on this PC, so use Python's `zipfile`:

   ```bash
   git archive --format=tar HEAD | tar -x -C <empty folder>
   ```

   Then walk that folder with `zipfile.ZipFile(..., "w", zipfile.ZIP_DEFLATED)`,
   add one entry for each folder (`name + "/"`, stored), and add each file at its
   relative path. Use `git -c core.autocrlf=false archive` so the files keep
   their repository line endings; the plain working tree gives CRLF files.

   The 20 December build is 146 entries (121 files and 25 folders) at the top
   level.

2. Check before upload:

   ```bash
   unzip -p yudx-klipper-0.1.10-test.zip CHANGELOG.md | grep -c R222
   unzip -p yudx-klipper-0.1.10-test.zip docs/start.md | grep -c "You need a starting printer config"
   ```

   They must print `2` and `1`.

3. Replace the asset on release `487538597`: delete
   `yudx-klipper-0.1.10-test.zip`, then upload the rebuilt one under the same
   filename. Download it again and check the sha256 and both greps, so the file
   you checked is the file testers get.

## Rules that still hold

- You bring the printer config. The package adapts the machine; it does not
  design it. `printer.cfg` motion, bed, endstops and leveling stay yours.
- `configure.py` writes the `toolchanger/` files and the include line. It never
  writes `[printer]`, `[stepper_*]`, `[bed_mesh]`, `[quad_gantry_level]` or
  `[z_tilt]`.
- Do not put a vendor config in this repository. Keep backups outside it.
- Do not move a tag for a docs fix. Only a change to the settings earns a new
  tag and a new file.

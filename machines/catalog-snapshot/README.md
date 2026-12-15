# klipper-machine-catalog snapshot (read-only, unverified)

This folder is a pinned copy of the CoreXY records from the sibling repository
[klipper-machine-catalog](https://github.com/CNCTrix/klipper-machine-catalog)
at commit `0f3719713f0bf727a423604708b71f0d998b0c69` (2026-12-15). The upstream
project is GPL-3.0, same author as this package; `LICENSE` is copied with the
records.

## What is here

- `PIN.json` — source URL, full commit hash, record list and SHA-256 for every
  copied file.
- `schema/catalog.schema.json` — the upstream JSON Schema the records validate
  against.
- `printers/` — the 11 CoreXY records only. The 90 Cartesian records are not
  copied because this package adapts CoreXY and Monolith gantries only.

## What it is not

- **Not verified.** All 11 records have `provenance.verified_by: null`. The
  catalog's own spec says an unverified record must never generate a config.
- **Not a profile or pin source.** `configure.py` does not read this folder and
  `machines/printers.json` does not list these records. Profiles stay in
  `machines/printers.json`.
- **Not reviewed data.** Some volumes are raw `position_max` values, for example
  `creality-cr30-2021` has `z: 20000000`. That is one more reason nothing here
  drives a build.

`Virtual Testing/tests/test_catalog.py` checks the hashes, record shape,
`kinematics == "corexy"`, unique IDs, the unverified state and that no snapshot
record is used as a profile key or read by `configure.py`.

## Refresh

Recopy the CoreXY records and schema from a newer catalog commit, regenerate
`PIN.json` hashes, and update this file and the test count. Do not copy from a
branch: pin a commit.

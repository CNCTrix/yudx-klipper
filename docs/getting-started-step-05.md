# Step 5 — Add the include line to `printer.cfg`

**Scripts in this step:** none. This is a Klipper configuration edit, not a
Python script and not a G-code console command. Open `printer.cfg` in the
Mainsail/Fluidd Configuration files editor (or in a text editor on your PC and
upload the saved file).

Klipper loads the package through one line in `printer.cfg`. Add this line at
the bottom of `printer.cfg`:

```ini
[include toolchanger/*.cfg]
```

Save the file. With placeholders still present, Klipper is not expected to
start cleanly until Step 6 is done.

**New build:** edit your printer's `printer.cfg` and add that line. If you plan
to install the folder under another name in Step 6 (`configure.py --folder
NAME`), use `[include NAME/*.cfg]` instead. `printer_snippet.cfg` is a text
reference file in the repository; it is not a script. It repeats the default
line and the `[stepper_z]` probe notes.

**Existing printer:** do not edit the running `printer.cfg`. The converter from
Step 4 already added the include line to the converted copy's file that holds
`[printer]`; if you chose `--folder NAME` for the conversion, the copy already
has `[include NAME/*.cfg]`. Install that converted copy as described in
[Add Your Printer Config](bring-your-own-config.md).

## Check before starting Klipper

These are all configuration edits, not commands to run in a terminal or the
console.

- **One `[save_variables]` only.** The package defines one in
  `toolchanger/00_config.cfg` at `~/printer_data/config/variables.cfg`. If your
  own config also has one, keep only one block and preserve the existing
  `variables.cfg` file (it holds dock positions, offsets, Z trims and the
  current tool).
- **Keep `[pause_resume]`.** It must be live in `printer.cfg` or the converted
  copy because `07_recovery.cfg` renames `PAUSE` and `RESUME`.
- **Z probe endstop.** In the printer's own `[stepper_z]`, set
  `endstop_pin: probe:z_virtual_endstop` and a negative `position_min` at least
  as low as the negative `[probe] z_offset`. `printer_snippet.cfg` has the
  exact lines.
- **Do not probe with a hotend mounted.** Never home Z, run QGL/Z tilt or bed
  mesh with a tool loaded; the Omron button sits above the nozzle tip. Run
  `PARK_TOOL` first and confirm `TOOLCHANGER_STATUS` shows `current=T-1`.
  (`PARK_TOOL` and `TOOLCHANGER_STATUS` are Klipper console commands explained
  in Step 7.)

Step 6 fills the remaining placeholders.

---

**Continue to next step:** [Step 6 — Fill the placeholders](getting-started-step-06.md)

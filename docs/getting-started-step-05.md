# Step 5 — Add the include line to `printer.cfg`

For a new build, edit your own `printer.cfg` and add this line at the bottom:

```ini
[include toolchanger/*.cfg]
```

For an existing printer, the converter already added this line to the converted
copy's file that holds `[printer]`; do not add it to the original running file.
Keep exactly one `[save_variables]`: for a converted copy, check that the
package block points at your `variables.cfg`. `printer_snippet.cfg` shows the include and the `[stepper_z]` probe lines (`endstop_pin` and a negative
`position_min`).

If you copied macro config files into `Printer Config Converter/my_printer/` in step 4, run the converter now (see [Add Your Printer Config](bring-your-own-config.md)) before installing the converted copy.

---

**Continue to next step:** [Step 6 — Fill the blanks](getting-started-step-06.md)
# Step 4 — Upload the toolchanger folder

Copy the **`toolchanger/`** folder from the repository into your printer's config folder, next to `printer.cfg`:

```bash
cp -r toolchanger/ ~/printer_data/config/
```

That folder *is* the package — all eight tool configs, macros and settings live in it.

## Bring your existing macro config files

If you have macro config files from your current printer (for example, from `Printer Config Converter/my_printer/` or from a previous Klipper config), copy them into `Printer Config Converter/my_printer/` **before** running `configure.py`. The converter reads all included `.cfg` files, names any macro clashes with YUDX's own macros (`START_PRINT`, `END_PRINT`, `PARK_TOOL`, `T0`–`T7`, `CHANGE_TOOL`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT`), and comments out anything that clashes — in a separate copy, never rewriting your running config.

If you are converting an existing printer, see [Add Your Printer Config](bring-your-own-config.md) for the full conversion procedure.

---

**Continue to next step:** [Step 5 — Add the include line](getting-started-step-05.md)

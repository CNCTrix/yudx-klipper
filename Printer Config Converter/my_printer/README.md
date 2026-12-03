# Your printer's files go here

This folder is yours. Copy the configuration from the printer you want to
convert into here. Nothing in this folder is saved to GitHub, so your device
names and IDs stay private.

The files you leave here are the **"before"** copy. The converter never edits
them. It writes its draft into the `converted/` folder next to this one.

## Step 1 — Download from Mainsail or Fluidd

1. Open the web page you normally use to control your printer.
2. In Mainsail: **Machine → Configuration files**. In Fluidd: the configuration
   icon, then **Configuration**.
3. Click `printer.cfg`, then click the **Download** button.
4. Move the downloaded file into this folder.

   On Windows: open Downloads, click the file, press **Ctrl + X**, open this
   folder, press **Ctrl + V**.

5. Open `printer.cfg` in Notepad. Look near the top for lines like:

   ```ini
   [include macros.cfg]
   ```

   Download each of those files too and put them here. If the printer uses a
   subfolder such as `options/`, make that same subfolder here.

## Step 2 — Alternative: copy with SSH

Open a terminal and type this, replacing `<user>` and `<printer-host>`:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* "Printer Config Converter/my_printer/"
```

Copy the line, paste it, press Enter, type your printer password if asked.

## Step 3 — Run the conflict report

In the repo root, type these two commands one at a time (copy, paste, Enter,
wait):

```bash
cd ~/yudx-klipper
python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/my_printer"
```

The report lists sections and macros that both your config and our package
define. Write it down or leave the window open.

## Step 4 — Convert

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
```

Open `Printer Config Converter/converted/CONVERSION_REPORT.txt` and follow the
rest of the main guide in [`../README.md`](../README.md).

## Privacy

Git ignores the contents of `my_printer/` (except this README) and `converted/`.
Your personal IDs and Wi-Fi names will not be committed.

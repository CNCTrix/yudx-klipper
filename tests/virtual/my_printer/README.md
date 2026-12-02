# Your printer's files go here — step by step

This folder is yours. You copy the configuration from the printer you want to
convert into here, then let the tools read it.

Nothing in this folder is saved to GitHub, so your device names and IDs stay
private.

The files you leave here are the **"before"** copy. We never edit them. We edit
a copy in `real_host/` for Test 3.

---

## Step 1 — Find the download button on your printer's web page

1. Open the web page you normally use to control your printer (Mainsail or
   Fluidd).
2. In Mainsail, look at the left-hand menu and click **Machine**, then
   **Configuration files**.
3. In Fluidd, click the spanner/config icon, then **Configuration**.
4. You will see a list of files. Click `printer.cfg`.
5. Look for a **Download** button — often a small arrow pointing down into a
   line. Click it.
6. Your browser saves the file, usually in the **Downloads** folder.
7. Move the file into this folder:

   ```text
   G:\Projects\yudx-klipper\tests\virtual\my_printer\
   ```

   On Windows, open the Downloads folder, click the file, press **Ctrl + X**,
   then open the folder above, press **Ctrl + V**.

---

## Step 2 — Download the other files the main file needs

Open `printer.cfg` in Notepad. Look near the top for lines like:

```ini
[include macros.cfg]
[include options/lcd.cfg]
```

Each one names another file. Download each of those from the same web page and
put it in this folder. If the printer has them inside a subfolder (for example
`options/`), make that same subfolder here.

If you miss one, the test in Step 4 will complain that the file is missing.

---

## Step 3 — Alternative: copy from a computer with SSH

If you prefer typing, open a terminal and type this command, replacing
`<user>` and `<printer-host>` with your printer's details:

```bash
scp -r <user>@<printer-host>:~/printer_data/config/* tests/virtual/my_printer/
```

`scp` means "copy files over the network". The `*` means "everything in that
folder". Copy the line, paste it, press Enter, type your printer password if
asked.

---

## Step 4 — Check which files clashed

Open a terminal, then type these two commands one at a time (copy, paste,
Enter, wait):

```bash
cd ~/yudx-klipper
python tests/virtual/check_conflicts.py tests/virtual/my_printer
```

The screen prints a report. It changes nothing. It lists sections and macros
that both your config and our package define — for example `[extruder]`,
`[fan]`, `[probe]`, `START_PRINT`, `PAUSE`.

Keep that list. It is your "to-do" list for the conversion.

---

## Step 5 — Make a working copy

Do **not** edit the files in this folder. Copy them into the Test 3 workspace:

```bash
cp -r tests/virtual/my_printer/* tests/virtual/real_host/
```

If the folder `real_host` does not exist, create it first:

```bash
mkdir -p tests/virtual/real_host
```

Then follow [Test 3](../REAL_PRINTER.md) to edit that copy and run the test.

The conversion instructions are in:

- [Generic conversion guide](../../conversion/README.md)
- [SV08 worked example](../../conversion/sv08.md)
- [Voron worked example](../../conversion/voron.md)

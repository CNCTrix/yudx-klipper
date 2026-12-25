# Step 6 — Fill the placeholders, or let `configure.py` fill them

## What the files and commands are

- `toolchanger/*.cfg` are **Klipper configuration files**, not Python scripts.
  Klipper reads them when it starts; you edit them in Mainsail/Fluidd's
  Configuration files editor or a text editor, not by running them.
- `__HYDRA_USB_ID__`, `__PROBE_PIN__` and the other `__...__` tokens are
  **placeholders** for values from your machine. They are invalid on purpose:
  Klipper will not start while any one remains.
- `configure.py` is a **Python 3 script run on your PC**, in a terminal opened
  in the repository folder that contains `configure.py`
  ([Get the repository folder](getting-started.md#get-the-repository-folder)).
  No extra packages or installation are needed. It writes a new finished
  folder and never modifies the repository or the printer by itself.

**Where these commands run:** the `configure.py` commands run on your PC in the
repository-folder terminal; the file edits happen in a text editor or
Mainsail/Fluidd's **Configuration files** editor; the copy commands run on the
printer host (`mkdir`) and from your PC's terminal (`scp`) or in
Mainsail/Fluidd. None of these are Klipper G-code console commands.

Pick **one** of the two options below: let `configure.py` fill the copy
(recommended), or edit the `.cfg` files by hand. Do not do both.

## Option A — Let `configure.py` build a filled folder

Run one command in your PC's repository-folder terminal. The flags in the
table and the bullets below are all parts of **that same one command**; a flag
is not a separate script to run.

Pick the row for your heater and carriage setup:

| Heater board | Carriage board | Flags |
|---|---|---|
| Your own outputs | nothing (direct) | `--heater-board own --toolhead-board none` |
| Your own outputs | Fly Tool-Lite CAN | `--heater-board own --toolhead-board tool-lite` |
| One Hydra | nothing (direct) | `--build a` |
| One Hydra | Fly Tool-Lite CAN | `--build b` |
| Four Micro 4 boards | nothing (direct) | `--heater-board micro4 --toolhead-board none` |
| Four Micro 4 boards | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite` |

Then add the IDs you recorded in Step 3 and describe the machine:

- **One Hydra:** `--hydra /dev/serial/by-id/...` (the full path from Step 3).
- **Four Micro 4 boards:** one `--pin` for each board, from
  `HOTEND_1_2_USB_ID` through `HOTEND_7_8_USB_ID`, using the full
  `/dev/serial/by-id/...` paths.
- **Fly Tool-Lite:** `--toolhead <12-character UUID>`.
- **Direct wiring (nothing on the carriage):** add `--mainboard` with
  `btt_octopus`, `btt_manta_m8p_v1_1`, `btt_manta_m8p_v2_0` or
  `spider_v2_2` to fill the seven pins, or pass each missing pin with
  `--pin NAME=VALUE`. A Fly Tool-Lite build fills its own pins.
- **Your own heater outputs:** add `--own-boards FILE` naming your boards and
  pins ([MCU options](../mcu/README.md#your-own-heater-boards)).
- **Machine shape and docks:** pass `--kinematics`, `--xy-drive`, `--size` (or
  `--travel-x`/`--travel-y`), `--dock-style`, `--dock-mount` and the dock row
  flags. `--from-config` fills what it detected from a converted printer's
  `machine.json`.

[Step 5 of Add Your Printer Config](bring-your-own-config.md#step-5--build-the-yudx-config)
lists the exact flags, IDs and pins for all six combinations. One example for
one Hydra with direct wiring (this is **one command on one line**, even if the
page wraps it visually; replace the example USB path with the real one from
Step 3):

```bash
python configure.py --out ~/yudx-install --build a --kinematics corexy --xy-drive ab --size 350x350 --dock-style gantry --dock-mount frame_front_top --mainboard btt_octopus --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00
```

Press Enter once and wait for the script to finish. It writes the finished
files directly inside the `--out` folder (`~/yudx-install` here):
`00_config.cfg` through `08_compat.cfg`, `tool_0.cfg` through `tool_7.cfg`
(fewer with `--tools N`), plus three reference files, `BUILD_SHEET.txt`,
`printer_snippet.txt` and `WIRING_AND_BOM.md`. Those reference files are notes
for you; they are not loaded by Klipper. `WIRING_AND_BOM.md` is the combined
wiring and bill of materials for the whole printer: the toolchanger side comes
from this run, and the printer side comes from your `yudx-klipper-config-gen`
bundle when `--from-config` points at its `manifest.json` or folder (or pass
its `WIRING_AND_BOM.md` with `--wiring-and-bom`). Without a bundle the file has
the toolchanger side only and says what is missing.

- **Exit status 0** and `No placeholders left`: the folder is complete.
- **Exit status 2:** the output lists the missing IDs, pins or values. Add
  those flags and rerun with `--force` if reusing the same `--out` folder, or
  choose a new `--out` name. Use the real board paths from Step 3; `--force`
  only replaces an earlier build folder.

### Copy the finished folder to the printer

The build wrote the files directly into `~/yudx-install`, so put them in a
folder named `toolchanger` (or the `--folder NAME` you chose) inside the
printer's config folder. First create the destination folder on the printer
host (Linux shell command; run it on the host, for example over SSH):

```bash
mkdir -p ~/printer_data/config/toolchanger
```

Then, from your PC's repository-folder terminal, copy the files to it (replace
`<user>` and `<printer-host>` and remove the `< >`; on Windows `cmd.exe`, use
`%USERPROFILE%` in place of `$HOME`):

```bash
scp -r "$HOME/yudx-install/"* <user>@<printer-host>:~/printer_data/config/toolchanger/
```

This sends the finished files over SSH and replaces the earlier filenames in
the folder you copied in Step 4. You can instead upload the same files with
Mainsail/Fluidd's Configuration files page into that folder. `printer_snippet.txt`
in the build repeats the exact include line.

After copying, restart Klipper from Mainsail/Fluidd (or send the Klipper
command `FIRMWARE_RESTART` in the console) and confirm `Config Check [OK]`.

### Converted existing printer

Run the same Python script on your PC with `--from-config` pointing at
`Printer Config Converter/inspection/machine.json`, so the build uses the
converted machine and compatible extruder values. Add the flags for your
hardware; this example is one Hydra plus Fly Tool-Lite (replace IDs):

```bash
python configure.py --from-config "Printer Config Converter/inspection/machine.json" --out "$HOME/yudx-build" --build b --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 --toolhead 0a1b2c3d4e5f
```

It reuses the folder name recorded by the intake; pass `--folder NAME` if you
chose a custom name. Then install the built folder with the converted copy as
described in [Add Your Printer Config](bring-your-own-config.md). All install
commands are one at a time; copy the finished `toolchanger` files and the
converted `.cfg` files into `~/printer_data/config/` on the printer host.

## Option B — Or fill the placeholders by hand

Skip this if `configure.py` reported no placeholders left. This option uses a
text editor and no Python. For a new build, first put the matching `[mcu]`
blocks in `toolchanger/00_config.cfg` (replacing its two shipped blocks):
[MCU options](../mcu/README.md) for one Hydra or direct wiring, or the
[Micro 4 page](../board-sets/mellow-micro4-x4/README.md) for four boards
(which also lists the per-tool pin edits). Then search every file in
`toolchanger/` (on the printer, or in your local copy before uploading) for
`__` and replace each placeholder:

| Placeholder | Where to find it |
|---|---|
| `__HYDRA_USB_ID__` | Full `/dev/serial/by-id/...` path from `ls /dev/serial/by-id/` (Hydra only) |
| `__HOTEND_1_2_USB_ID__` | Full `/dev/serial/by-id/...` path from `ls /dev/serial/by-id/` (Micro 4 #1) |
| `__HOTEND_3_4_USB_ID__` | Full `/dev/serial/by-id/...` path from `ls /dev/serial/by-id/` (Micro 4 #2) |
| `__HOTEND_5_6_USB_ID__` | Full `/dev/serial/by-id/...` path from `ls /dev/serial/by-id/` (Micro 4 #3) |
| `__HOTEND_7_8_USB_ID__` | Full `/dev/serial/by-id/...` path from `ls /dev/serial/by-id/` (Micro 4 #4) |
| `__TOOLHEAD_CAN_UUID__` | `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` |
| `__PROBE_PIN__` | Your probe GPIO pin |
| `__PART_FAN_PIN__` | Your part cooling fan GPIO pin |
| `__PART_FAN2_PIN__` | Second part cooling fan GPIO pin, only with `--part-fans 2` |
| `__HOTEND_FAN_PIN__` | Your hotend fan GPIO pin |
| `__E_STEP_PIN__` | Extruder stepper step pin |
| `__E_DIR_PIN__` | Extruder stepper dir pin |
| `__E_ENABLE_PIN__` | Extruder stepper enable pin |
| `__E_UART_PIN__` | Extruder stepper UART pin |

The `ls` and `canbus_query.py` entries in that table are the printer-host
commands explained in Step 3; they fill in a value, not a script inside the
config. Then upload the edited folder if you changed a local copy. Restart
Klipper and confirm `Config Check [OK]`. Fix every `Toolchanger: Error:` line
before moving anything.

---

**Continue to next step:** [Step 7 — Find where the docks are](getting-started-step-07.md)

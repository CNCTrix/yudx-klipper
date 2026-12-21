# Step 6 — Fill the placeholders, or let `configure.py` fill them

Klipper will not start while any `__...__` placeholder remains in the installed
files. Fill them in one of two ways.

## Let `configure.py` build a filled folder

Run `configure.py` from the repository folder (the folder that contains
`configure.py`; [get it here](getting-started.md#get-the-repository-folder) if
you have not downloaded it yet). It writes a finished copy into `--out` and
never modifies the repository. Pick the row for your heater and carriage setup:

| Heater board | Carriage board | Flags |
|---|---|---|
| Your own outputs | nothing (direct) | `--heater-board own --toolhead-board none` |
| Your own outputs | Fly Tool-Lite CAN | `--heater-board own --toolhead-board tool-lite` |
| One Hydra | nothing (direct) | `--build a` |
| One Hydra | Fly Tool-Lite CAN | `--build b` |
| Four Micro 4 boards | nothing (direct) | `--heater-board micro4 --toolhead-board none` |
| Four Micro 4 boards | Fly Tool-Lite CAN | `--heater-board micro4 --toolhead-board tool-lite` |

Then add the IDs you recorded in Step 3 and describe the machine:

- **One Hydra:** `--hydra /dev/serial/by-id/...`.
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
lists the exact flags, IDs and pins for all six combinations. Example (one
Hydra, direct wiring):

```bash
python configure.py --out ~/yudx-install --build a \
    --kinematics corexy --xy-drive ab --size 350x350 \
    --dock-style gantry --dock-mount frame_front_top \
    --mainboard btt_octopus \
    --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00
```

`configure.py` writes `00_config.cfg` through `08_compat.cfg`, `tool_0.cfg`
through `tool_7.cfg` (fewer with `--tools N`), `BUILD_SHEET.txt` and
`printer_snippet.txt`. It exits 0 when every placeholder is filled. If it exits
2, its output lists the missing IDs, pins or values; add those flags and rerun.

Upload the finished folder to `~/printer_data/config/` as the folder named in
the include line — `toolchanger` by default, or the `--folder NAME` you chose.
Replace any raw folder copied in Step 4. `printer_snippet.txt` in the build
repeats the exact include line.

**Converted existing printer:** pass `--from-config` with
`Printer Config Converter/inspection/machine.json` so the build uses the
converted machine and compatible extruder values, then install the built folder
with the converted copy as described in
[Add Your Printer Config](bring-your-own-config.md).

## Or fill the placeholders by hand

Skip this if `configure.py` reported no placeholders left. For a new build you
fill by hand, first put the matching `[mcu]` blocks in `toolchanger/00_config.cfg`
(replacing its two shipped blocks): [MCU options](../mcu/README.md) for one Hydra
or direct wiring, or the [Micro 4 page](../board-sets/mellow-micro4-x4/README.md)
for four boards (which also lists the per-tool pin edits). Then search every file in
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

Then upload the edited folder if you changed a local copy. Restart Klipper and
confirm `Config Check [OK]`. Fix every `Toolchanger: Error:` line before moving
anything.

---

**Continue to next step:** [Step 7 — Find where the docks are](getting-started-step-07.md)

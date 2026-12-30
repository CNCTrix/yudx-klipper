# Pick your build

Two choices decide what you build:

| Choice | Options | What it changes |
|--------|---------|-----------------|
| **Heater board** | Own outputs, one Hydra, or four Fly Micro 4 boards | Board count, fuse size, heat-up scheduler defaults |
| **Carriage board** | Nothing (direct wiring), or Fly Tool-Lite CAN | Wiring, CAN adapter |

All six combinations and what each one changes are in the table on the front page:
[README.md — The six combinations](../README.md#the-six-combinations).

All three ways use the same eight heater, thermistor and dock-fan connections;
two go on each Micro 4 board instead of eight on the Hydra.

Each heater way has one page:

- [One Pulsar3D Hydra](../board-sets/pulsar3d-hydra/README.md) — one USB board for eight hotends, 5 A fuse, at most two heat at a time.
- [Four Mellow Fly Micro 4 boards](../board-sets/mellow-micro4-x4/README.md) — same eight connections, two per USB board, one 7.5 A or 10 A fuse each, two boards at a time (four heaters) heat together.
- [Your own outputs](../mcu/README.md#your-own-heater-boards) — your JSON file names your boards and pins.

The machine and these settings come from two projects; see
[Where this package fits](upstream.md) for what comes from upstream and what this package adds.

---

## Before you run configure.py

**Fuse each board.** Every heater board gets its own fused 24 V branch:

| Board type | Fuse per board |
|------------|----------------|
| Micro 4 | 7.5 A or 10 A |
| Hydra | 5 A (factory, shared by all 8 heaters) |
| Your own outputs | Size the branch fuse from your board's rating |

**Check your PSU.** Size the added 24 V PSU from the fuse and scheduler ceiling,
not the 445 W nameplate (all eight heaters at once): **240 W / 10 A** for a Hydra,
or **360 W / 15 A** for four Micro 4 boards. See
[PSU sizing: retrofit vs new build](../wiring/README.md#psu-sizing-retrofit-vs-new-build)
for full power calculations, including AC vs DC bed heater and worldwide mains voltages.

Power note: the Hydra shares one 5 A fuse across all eight heaters, so the scheduler
runs at most two heaters at a time (~120 W). Four Micro 4 boards give each pair its
own fuse, and the generated copy runs two boards (four heaters, ~192 W) at a time
until all are running. With your own outputs, size your supply and fusing for the
load your scheduler allows.

## One command

```bash
# Hydra, direct wiring
python configure.py --out ~/yudx-build --build a \
  --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_AAAAAAAA-if00

# Hydra + Fly Tool-Lite CAN
python configure.py --out ~/yudx-build --build b \
  --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_AAAAAAAA-if00 \
  --toolhead 0123456789ab

# Four Micro 4 boards, direct wiring
python configure.py --out ~/yudx-build --heater-board micro4 \
  --toolhead-board none

# Four Micro 4 boards + Fly Tool-Lite CAN
python configure.py --out ~/yudx-build --heater-board micro4 \
  --toolhead-board tool-lite --toolhead 0123456789ab

# Your own heater outputs
python configure.py --out ~/yudx-build --heater-board own \
  --own-boards mcu/own-example.json --toolhead-board none
```

For an open-source printer kit or design, add shape flags to set the motion, XY
drive, dock style, travel and sheet label:

```bash
python configure.py --out ~/yudx-build --kinematics corexy --xy-drive ab \
    --size 350x350 --dock-style gantry --dock-mount frame_front_top \
    --build b --hydra /dev/serial/by-id/... --toolhead <UUID>
```

Any CoreXY or Monolith printer can be adapted. Use `--from-config` with your own
converted printer config, or set the generic shape flags. No single brand is the
default; explicit flags win. For any other CoreXY/Monolith printer, use
`--from-config` on its own config or the generic flags. On a **direct-wiring** build, pass `--mainboard` to
fill the seven changer pins from our table: `btt_octopus`,
`btt_manta_m8p_v1_1`, `btt_manta_m8p_v2_0` or `spider_v2_2`
(`--list-mainboards` prints every pin and source). Build B fills the Fly
Tool-Lite's own pins automatically.

**You need a starting printer config.** This package ships none: it adapts your
machine, it does not design it. For a new build, take a donor config — the
sample config from your mainboard maker, or a Klipper example config for your
CoreXY or Monolith printer — put it in `Printer Config Converter/my_printer/`,
then run `configure.py --from-config`. Change only the size and the pins.
[Add Your Printer Config](bring-your-own-config.md) lists what the converter
comments out and what the package adds.

Add `--kinematics monolith`, `--dock-style fixed`, `--dock-direction Y+`,
`--dock-x 10 --dock-y 200 --pitch 40` as needed for your machine. With no `--out`,
`--help` prints every flag; the same list is in
[README.md](../README.md#every-choice-on-the-command-line).

### Advanced: stock toolhead board carries motion sections

Some printer configs (for example certain SKR 1.3 / SKR 1.4 builds) wire Z
motors, endstops or other motion sections to the stock toolhead board. The
converter refuses to remove that board because doing so would disable axes the
printer still needs.

To use that board with the YUDX changer, rewire the motion sections to the
mainboard (so `[stepper_z]`, `[stepper_z1]`, `[stepper_z2]` stay on the SKR
mainboard MCU, for example), keep the shared extruder, hotend fan, part fan and
Omron probe on the Fly Tool-Lite CAN board, then run the converter with
`--allow-motion-removal` after you have checked the converted copy yourself:

```bash
python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer" \
    --out ~/yudx-converted --allow-motion-removal
```

This is an advanced override. You are responsible for verifying your
`printer.cfg` before you import it — the converter skips the safety check but
does not move pins, fix endstops, or add missing sections. Read
`CONVERSION_REPORT.txt` line by line and run `check_conflicts.py` before
installing.

See [Add Your Printer Config](bring-your-own-config.md#step-4--convert-a-separate-copy)
for the full explanation, and the SKR examples in
`Virtual Testing/examples/voron2_skr13/` (refused) and
`Virtual Testing/examples/trident_skr14_expmot/` (converts cleanly).

## The seven pins

These seven signals live on the Tool-Lite when one is fitted, or on your mainboard with
direct wiring. Build B fills the Tool-Lite column for you; a direct build fills the
mainboard column from the board table, or with `--pin`:

| Placeholder | Signal | Tool-Lite pin |
|---|---|---|
| `__E_STEP_PIN__` | Extruder step | `gpio24` |
| `__E_DIR_PIN__` | Extruder direction | `gpio23` |
| `__E_ENABLE_PIN__` | Extruder enable | `gpio29` |
| `__E_UART_PIN__` | TMC2209 UART | `gpio25` |
| `__PART_FAN_PIN__` | Part cooling fan | `gpio13` |
| `__HOTEND_FAN_PIN__` | Hotend/heatbreak fan | `gpio14` |
| `__PROBE_PIN__` | Z probe (Omron D2F-01) | `gpio22` |

Give `--pin` the bare pin name (no `toolhead:` prefix); the wiring decides where it goes.
With `--part-fans 2`, also pass `__PART_FAN2_PIN__`.

## Next steps

1. Flash the boards and read their IDs: [Start here](getting-started-step-03-flash-the-boards.md).
2. Prepare the files, add the include line and fill the placeholders: [Step 4](getting-started-step-04.md) through [Step 6](getting-started-step-06.md).
3. Measure the dock row and test cold: [Start here](getting-started-step-07.md).

To convert an existing printer, start from
[Add Your Printer Config](bring-your-own-config.md).

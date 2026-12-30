# Print flow and tool changes

> **Before a print starts there is no hotend mounted.** `START_PRINT` homes Z,
> runs QGL / Z tilt and builds the bed mesh using the Omron button, which sits
> above the nozzle tip. A mounted tool would hit the bed first. Park the tool
> with `PARK_TOOL` (or remove it and run `RESET_TOOL_STATE`) before calling
> `START_PRINT`; it refuses to run while a tool is mounted. `PROBE`,
> `PROBE_CALIBRATE` and `PROBE_ACCURACY` also refuse while a tool is mounted.

## How tool changes work

When you run `T1` (or any tool change):

1. The mounted tool is docked (while hot — its heater stays at target)
2. The new tool is picked up — its heater is already at slicer temperature (preheated just-in-time)
3. The nozzle wipes on its dock strip and the print continues

During a print or pause, each pickup leaves `variable_print_unretract_short`
(1.0 mm default) out of its closing gear move to reduce ooze. The close runs
while the tool is still in its dock, so the stopper catches any ooze. Unloads
and tool changes outside a print close fully. Set it to `0` to close fully
every time; keep it below `variable_extruder_close_dist`.

The shipped Hydra copy allows at most two heaters ramping at once (`variable_max_ramping: 2`, `variable_max_watts: 100`). If a third tool needs heat, it waits until an earlier one reaches temperature. The generated Micro 4 copy sets `variable_max_ramping: 4`, `variable_max_watts: 200` and `variable_hard_watts: 220`: two boards (four heaters) ramp together within the 200 W heater budget until all are running, with each board on its own fuse.

## OrcaSlicer automatic TOOLS_ORDER

Your slicer must send per-tool temperatures and a tool order. In OrcaSlicer:

1. Install `optional/orca_tools_order.py` as a post-processing script:
   ```
   "C:\Path\To\python.exe" "C:\Path\To\yudx-klipper\optional\orca_tools_order.py"
   ```
2. In Printer settings → Machine start G-code, use:
   ```
   START_PRINT BED_TEMP={bed_temperature_initial_layer} INITIAL_TOOL={initial_extruder} EXTRUDER_TEMP={first_layer_temperature[initial_extruder]}
   ```
3. The post-processor adds `TOOLS_ORDER=…` and per-tool `Tn_TEMP=…` to your exported G-code automatically. Do not add `TOOLS_ORDER` by hand.

Without the script, pass `TOOLS_ORDER=0,2,1` manually in `START_PRINT`.

## First print

Start with **two tools**, not eight. Slice a small object (~20 mm × 3 mm), paint one band to T1:

1. Watch the first layer — a step or scrape when T1 takes over means a nozzle-offset error; re-measure with `SAVE_TOOL_OFFSET`
2. Watch the tool swap — the docked tool goes in, the new one comes out hot, the head returns
3. Watch the prime — each tool primes on its wipe strip (`SET_WIPE_POS TOOL=n X=.. Y=..`); a tool with no wiper saved skips the wipe with a console message
4. Watch `END_PRINT` — the tool docks, heaters turn off

A failed mid-print change: `PAUSE`, put the tool back by hand, `CLEAR_PAUSE`.

## Spoolman (filament tracking)

Each tool can have a Spoolman spool assigned:

```ini
SET_TOOL_SPOOL TOOL=0 ID=12
SET_ACTIVE_SPOOL ID=12
```

Mainsail/Fluidd read `variable_spool_id` on each `Tn` macro. The ID is saved as
`T0__SPOOL_ID` and restored on restart. Without Spoolman, leave `spool_id` as
`None` and set `variable_color` by hand.

### HelixScreen per-tool filament

HelixScreen and KlipperScreen each have one active spool for the whole printer.
HelixScreen does not switch the active spool by itself — it reads
`SET_ACTIVE_SPOOL` in each `Tn` macro and leaves the active spool to the macros.
This means:

1. Assign a spool to each tool once:
   ```
   SET_TOOL_SPOOL TOOL=0 ID=<spool_id>
   SET_TOOL_SPOOL TOOL=1 ID=<spool_id>
   ...
   ```
2. Every `Tn` macro already contains `SET_ACTIVE_SPOOL ID={spool_id}`, so when
   you run `T1`, HelixScreen sees the active spool change and shows the correct
   spool colour/material for that tool.
3. The spool IDs persist in `variables.cfg` across restarts, so you only assign
   them once.

### Moonraker Spoolman config

Add this to your `moonraker.conf` (not `printer.cfg`):

```ini
[spoolman]
api_key: <your_api_key>
host: 127.0.0.1
port: 8091
```

The example file lives at `optional/spoolman_moonraker.conf.example`.

Do **not** install `klipper-toolchanger` — it registers its own `[tool]`
objects and `SELECT_TOOL`, which conflict with this package's `Tn` macros. The
toolchanger works without it.

## Links

- [Spoolman](https://github.com/Donkie/Spoolman)
- [HelixScreen](https://helixscreen.org/guide/filament-tracking/)
- [KlipperScreen](https://klipperscreen.readthedocs.io/)
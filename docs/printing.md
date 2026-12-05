# Print flow, slicer and Spoolman

## START_PRINT: idle staging and just-in-time preheat

`START_PRINT` works out which tools the print actually uses:

1. Per-tool slicer temperatures — `EXTRUDER_TEMP`, `EXTRUDER1_TEMP` … and
   `T0_TEMP`, `T1_TEMP` … — a tool counts as used when its value is > 0.
   These are recorded and reused for priming and JIT preheat, so every
   tool is heated to *its own* slicer temperature.
2. If none are supplied, `TOOLS=n`, `FILAMENTS=n` or `COLORS=n` is used
   (those tools then fall back to `STANDBY_TEMP`).
3. `TOOLS_ORDER=0,2,1,…` gives the real sequence so the next tool can be
   preheated ahead of its `T` command. The included OrcaSlicer script
   generates this automatically — see the next section.

### Heater state during a print

| Hotend state | Target |
|---|---|
| Not used in this print | Off |
| Used, waiting between passes | Its own `standby_temp`, else `idle_temp` (170 °C) |
| Next in `TOOLS_ORDER` | Its slicer print temperature |
| Currently mounted | Its slicer print temperature |

`START_PRINT` queues every used tool to its standby temperature, staggered
by the power scheduler, then brings the initial tool to its slicer
temperature. The standby temperature is the tool's own
`variable_standby_temp` in `_VARS_Tn` when it is above 0, otherwise
`idle_temp` (170 °C). Set one with `SET_STANDBY_TEMP TOOL=n TEMP=150` and
it is persisted; `TEMP=0` restores the global fallback. A lower standby
keeps a parked tool further from oozing (PLA at 150 °C), a higher one
shortens the next reheat. 170 °C is also `min_extrude_temp`, so the gear
E-moves on pickup stay legal even though the tool has been idle in its
dock.

After **every** tool change, `_TCH_PREHEAT_NEXT` promotes the next tool in
`TOOLS_ORDER` to its slicer temperature at the **front** of the heating
queue. It starts as soon as the previous change finishes, so the incoming
tool is ready when its `T` command arrives — no waiting at the swap. The
just-docked tool drops back to 170 °C (unless it is itself the next tool).
Unused tools remain off.

The scheduler (`_TCH_HEAT_TICK`) estimates live draw from each heater's
reported PWM and caps it at `max_watts` (100 W by default), with a hard
`max_ramping` cap of two. With all tools cold, two can ramp at once; once
several are holding at idle, typically only one ramps at a time. A ramp is
charged only for the extra it adds — a tool holding at standby is already
drawing part of its heater wattage. If holding draw alone leaves no room
under `max_watts`, the first ramp may still start while the total stays under
`hard_watts` (115 W, below the fuse limit), so a many-tool print never leaves
its preheat queue stuck. Check `_TCH_POWER_STATUS` to see the actual figures
on your machine.

`START_PRINT` heats the initial tool through the same scheduler
(`SCHEDULE_HEAT … PRIORITY=1`) rather than setting its target directly, so a
cold start cannot run three heaters at full power at once.

`STANDBY_ALL=1` is an opt-in override that heats every used tool to print
temperature from the start. WARNING: holding many hotends at print temp
can exceed the Hydra's 120 W aggregate limit — check with
`_TCH_POWER_STATUS` before using it.

Example machine start G-code (the post-processor appends `TOOLS_ORDER` and
per-tool temperatures):

```text
START_PRINT BED_TEMP={bed_temperature_initial_layer_single} INITIAL_TOOL={initial_extruder} EXTRUDER_TEMP={first_layer_temperature[initial_extruder]}
```

`END_PRINT` parks the mounted tool **first** — the gear E-moves need a
hot extruder — then cancels the heating queue and only then turns the
heaters and fans off.

## OrcaSlicer 2.5.3: automatic `TOOLS_ORDER`

OrcaSlicer has no placeholder for "the tool used N layers from now", and
`next_extruder` is only available in Change Filament G-code — at the swap
itself, too late to start heating. `optional/orca_tools_order.py` solves
this by reading the exported G-code:

1. It scans the `T` commands to recover the real tool sequence.
2. It reads the `M104`/`M109` lines around each change to recover that
   tool's slicer temperature.
3. It rewrites the `START_PRINT` line to add `TOOLS_ORDER=…` and
   `T<n>_TEMP=…`. Nothing else in the file is touched.

Setup:

1. In OrcaSlicer, go to **Print settings → Others → Post-processing scripts**
   (Advanced mode) and add one entry with both quoted paths:

   ```text
   "C:\Path\To\python.exe" "C:\Path\To\yudx-klipper\optional\orca_tools_order.py"
   ```

2. Put the `START_PRINT` line above in **Printer settings → Machine start
   G-code**. Do not type `TOOLS_ORDER` yourself — the script adds it.
3. Export the G-code. For non-Bambu printers the script runs on export, so
   the preview/3MF shows the unprocessed file but the exported `.gcode`
   contains the added parameters. Check the `START_PRINT` line near the
   top; it should end with `TOOLS_ORDER=0,2,1,… T0_TEMP=… …`.

Without the script you can pass `TOOLS_ORDER` by hand. If it is missing,
`_TCH_PREHEAT_NEXT` falls back to the first used tool that is not mounted,
which may preheat the wrong tool on prints with more than two tools.

### Preheat lead time

`TOOLS_ORDER` starts the next tool heating at the *previous* change, so
the tool gets only the duration of one pass to climb. From a 170 °C
standby to 230–260 °C that is roughly 30–55 s at 48 W, which a short pass
does not cover.

The script therefore also inserts a `PREHEAT_TOOL TOOL=n TEMP=…` line
ahead of each tool change. The lead is measured in estimated print
seconds: the script times every `G0`/`G1` from its length and feedrate,
adds dwells and a small per-command cost, then multiplies motion time by
`--time-scale` (default 1.6) to allow for acceleration. It never inserts
a line before `START_PRINT`, so the initial tool is still handled by
`START_PRINT` itself.

To change the lead, add the option before the file path in the
post-processing entry:

```text
"C:\Path\To\python.exe" "C:\Path\To\yudx-klipper\optional\orca_tools_order.py" --lead 60
```

`--lead 0` disables the inserted lines and leaves `TOOLS_ORDER` only. A
larger lead preheats earlier but holds the tool hot on its dock for
longer; a smaller lead risks arriving cold. 45–60 s covers the
170 → 250 °C range at 48 W.

## Spoolman: material and colour per hotend

Every `Tn` macro has a `variable_spool_id` and a `variable_color`. With
Spoolman enabled in `moonraker.conf` (see
`optional/spoolman_moonraker.conf.example`), Mainsail and Fluidd detect those
variables and offer a spool picker **per hotend**. The spool's filament name
(material) and colour are then shown on that tool's button — no hard-coded
colours needed.

- Selecting `Tn` calls `SET_ACTIVE_SPOOL ID=<spool_id>` so filament usage is
  tracked against the correct spool.
- Spool assignments are saved as `Tn__SPOOL_ID` and restored on startup.
- Spools can also be assigned from gcode or the slicer with
  `SET_TOOL_SPOOL TOOL=n ID=<spool_id>`.

When Spoolman is not used, leave `spool_id` as `None` — the tool-change
macros simply skip the Spoolman call. Set `variable_color` manually if
coloured tool buttons are desired.

## Spoolman and touch-screen choices

Spoolman is a small server that holds your spool inventory — material, colour,
brand and remaining weight. It runs on the Klipper host or another computer on
your network (default port **7912**). Moonraker is the bridge between Spoolman
and Klipper; enable it with the three lines in
[optional/spoolman_moonraker.conf.example](../optional/spoolman_moonraker.conf.example)
and restart Moonraker. Links to the Spoolman install docs are at the end.

### Using the Klipper console

**Mainsail and Fluidd both have a Console tab.** Commands typed there run
inside Klipper, so they call our macros. This works no matter which touch
screen you use — and you don't need a touch screen at all.

```text
SET_TOOL_SPOOL TOOL=2 ID=15     ; assign Spoolman spool 15 to T2
CLEAR_TOOL_SPOOL TOOL=2         ; remove the assignment
SET_ACTIVE_SPOOL ID=15          ; make spool 15 the active spool
CLEAR_ACTIVE_SPOOL              ; clear the active spool
_TCH_HELP                       ; list the available macros
```

Assignments are saved in `variables.cfg` and restored on startup. Every `Tn`
macro calls `SET_ACTIVE_SPOOL`, so the active spool changes with every tool
change and Spoolman charges the filament to the right spool.

### Touch-screen options (optional)

A browser-based Mainsail or Fluidd already gives you the console and spool
assignment. A local touch screen is a convenience, not a requirement.

| Screen | Spoolman support | Per-tool spool assignment in the screen UI | Notes |
|---|---|---|---|
| **HelixScreen** | Yes — deep integration. Connects from Settings → Devices → Spoolman and configures Moonraker for you. Inventory, weights, active spool, labels. | Its per-tool "filament mapping" panel only appears for toolchanger systems it recognises (the viesturz `[toolchanger]` object or MedusaHC). This package uses plain `T0`–`T7` macros, so that panel may not appear — use `SET_TOOL_SPOOL` from a console. Helix leaves active-spool switching to macros like ours, so there is no conflict. | Installer turns off other screen programs, e.g. KlipperScreen |
| **GuppyScreen** | Yes — Spoolman panel with inventory, set active, archive and reload. | No per-tool spool mapping (still an open feature request). Use `SET_TOOL_SPOOL`. | Installer changes init scripts and `printer.cfg` — back up first |
| **KlipperScreen** | Yes — dedicated Spoolman panel. | No per-tool spool support. Use `SET_TOOL_SPOOL`. | Install from KIAUH or the KlipperScreen docs |

#### Install commands

Run these on the host that drives the display:

```bash
# HelixScreen
curl -sSL https://releases.helixscreen.org/install.sh | sh
# update later: ... | sh -s -- --update

# GuppyScreen on a Raspberry Pi / Debian host
wget -O - https://raw.githubusercontent.com/ballaswag/guppyscreen/main/installer-deb.sh | bash

# KlipperScreen — install from KIAUH (Extensions / Screen), not a shell command here
```

Only one of these screen programs should drive a given display at a time. They
all talk to the same Moonraker, and Mainsail/Fluidd in a browser keep working
alongside them.

**What still works if Helix's per-tool panel doesn't appear:** the actual
tracking. Spoolman/Moonraker is the ledger; the touch screen is only a window
onto it. Our `Tn` macros still call `SET_ACTIVE_SPOOL`, so filament is charged
to the assigned spool at every tool change, and Helix's own docs say they leave
active-spool switching alone on printers whose macros do it. You lose a
convenience screen, not the function.

Links: [Spoolman](https://github.com/Donkie/Spoolman) ·
[HelixScreen](https://helixscreen.org/guide/filament-tracking/) ·
[GuppyScreen](https://github.com/ballaswag/guppyscreen) ·
[KlipperScreen docs](https://klipperscreen.readthedocs.io/)

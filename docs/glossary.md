# Glossary of names

Every board, section, file, command and setting in this package has a fixed name. This page says what each one is in real life. The names are the same in every build; only the pins and the IDs change. The tables follow the order you meet them.

## 1. Boards and parts

| Name | What it is | What it does |
|---|---|---|
| `Pulsar3D Hydra` | The rear heater board with eight heater outputs. | Heats the eight hotends and reads their thermistors. One shared fuse covers all eight heaters. |
| `Mellow Fly Tool-Lite CAN` | A small board on the moving toolhead, or at a dock with one hotend on it (that one has no LED output). | Carries the shared extruder stepper, the two fans and the Z probe, and talks to the host over CAN. |
| `Fly Tool-Lite KF CAN` | The same board with screw terminals instead of the XT30 plug. | Same job and same pins. |
| `Mellow Fly Micro 4` | An optional rear board, two hotends each. Four of them replace the one Hydra. | Heats two hotends and runs two dock fans and one RGB LED. It is an option, not the shipped build. |
| `Mellow FLY-UTOC-1` | A box that turns USB from the host into CAN, and can pass 24 V to the toolhead board. | Gives the Tool-Lite its CAN link, and its power over the harness. |
| `BTT U2C` | A USB-to-CAN adapter from another maker. | Same job as the UTOC-1 for the Tool-Lite, without the 24 V feed. |
| `Katapult` | A small bootloader that runs before Klipper on the boards. | Lets you flash Klipper over USB or CAN without a probe clip. |
| `Omron D2F-01` | A small microswitch on the bottom of the toolhead, button facing the bed. | It is the shipped Z probe: Z homing, bed leveling and bed mesh, with no hotend loaded. The button touches the bed; the nozzle sits below it, so never probe with a tool mounted. |
| `Cartographer V4` | An optional eddy-current Z probe on the shared extruder toolhead, in place of the Omron. | Measures the bed with a coil and needs no contact. 5 V only; its own CAN node with its own UUID on the Tool-Lite link. See [Cartographer V4](cartographer-v4.md). |
| `dock fan` (`dock_fan_tN`) | One 5 V two-wire fan at each dock. | Cools a parked hotend so it does not ooze. It starts when that tool's heater is above 50 °C. |
| `hotend fan` (`hotend_fan`) | One 24 V fan on the toolhead. | Cools the heatsink of the tool that is mounted now. |
| `part fan` (`[fan]`) | The print-cooling blower or blowers. | Cools the plastic as it is laid down. Two blowers can share one output. |
| `dock LED` (`dock_led_tN`) | One RGB LED at each dock. | Lights the dock of the active tool. |

## 2. Buses and software names

| Name | What it is | What it does |
|---|---|---|
| `CAN` | The two-wire link the Fly Tool-Lite talks over. | Carries commands and data between the host and the Tool-Lite, and to an optional Cartographer V4 on the same pair. The Tool-Lite is the only CAN device in the shipped package. |
| `direct wiring` | The stock YUDX wiring. | The extruder, both toolhead fans and the probe go straight to the printer mainboard, so there is no carriage board and no CAN device. |
| `UUID` | The unique ID of one board on a CAN link. The Fly Tool-Lite has one, and an optional Cartographer V4 has its own. | Tells Klipper which board is which. `configure.py` writes the Tool-Lite's into `[mcu toolhead]`. |
| `USB path` | The `/dev/serial/by-id/...` name of one USB board. | Every heater board has one, and so does the mainboard. `configure.py` writes it into the `[mcu]` block. |
| `can0` | The name Linux gives the CAN adapter, or the mainboard's own CAN port. | The interface Klipper and `canbus_query.py` use for the Tool-Lite and an optional Cartographer V4. |
| `Klipper`, `Klippy` | The firmware that reads the config and moves the machine; Klippy is its host process. | Loads the `toolchanger/` macros. The virtual tests ask "does Klippy load this?". |
| `Moonraker` | The service between Klipper and a browser UI. | Serves Mainsail and Fluidd and runs the optional Spoolman link. |
| `Mainsail`, `Fluidd` | Two browser interfaces for Klipper. | Show status, and let you pick a spool for a tool. |
| `OrcaSlicer` | A slicer. | Calls `START_PRINT` / `END_PRINT` and can pass `TOOLS_ORDER`. |
| `TOOLS_ORDER` | A slicer value that lists the tools in the order they print. | Lets the package preheat the next tool just in time. |
| `BUILD_SHEET.txt` | A text file that `configure.py` writes next to the configs. | Lists the machine, the dock row, the open placeholders and the install order. |
| `machine.json` | The file the converter writes to describe a converted printer. | Feeds `--from-config`. |
| `CONVERSION_REPORT.txt` | The converter's list of every change it made. | Shows what was removed or commented out, and why. |
| `variables.cfg` | The file `[save_variables]` keeps values in. | Remembers the current tool, the dock row, offsets and wiper points after a restart. |

## 3. MCU blocks and sections

| Name | What it is | What it does |
|---|---|---|
| `[mcu]` | The unnamed mainboard of the printer. | Runs the motion system, the bed and the original endstops. |
| `[mcu Hydra]` | The rear Hydra board. | Runs the heaters, thermistors and dock fans, and reaches the host by USB. `Hydra:` before a pin names this board. |
| `[mcu toolhead]` | The Fly Tool-Lite on the carriage. | Runs the extruder, the two fans and the probe, and reaches the host over CAN. `toolhead:` before a pin names this board. Delete it for direct wiring. |
| `[mcu cartographer]` | The optional Cartographer V4 on the same CAN link. | Its `canbus_uuid` is the probe's own UUID, not the Tool-Lite's. Only with the optional probe. |
| `extra_mcu` | The factory toolhead board of a prebuilt printer. | It is removed in a conversion. The name is an example: yours may differ. |
| `[extruder]` | The one shared extruder stepper and T0's heater and sensor. | Moves filament for all eight tools. |
| `extruderN` (`extruder1`..`extruder7`) | The heater and thermistor of tool N. | Heats tool N. It has no stepper of its own. |
| `[fan]` | The print-cooling fan. | Cools the print. |
| `[fan_generic hotend_fan]` | The mounted tool's heatsink fan. | Runs while the mounted tool is hot. |
| `[heater_fan dock_fan_tN]` | Dock N's cooling fan. | Starts from dock N's own heater. |
| `[neopixel dock_led_tN]` | Dock N's RGB LED. | Lit by `SET_TOOL_LED`. |
| `[controller_fan hydra_fan]` | The Hydra board's own cooling fan. | Runs while any heater is active. |
| `[filament_motion_sensor filament_tN]` | An optional runout sensor for tool N. | Stops a print when the filament stops moving. Not enabled by default. |
| `[gcode_button dock_hall_sensor_tN]` | An optional sensor for dock N. | Reports as a button. The macros do not use it for tool detection. |
| `[probe]` | The Omron switch (shipped). | Provides Z homing, leveling and mesh with no hotend loaded. Its `z_offset` is negative because the Omron sits above the T0 nozzle tip. Comment it out for a Cartographer V4. |
| `[cartographer]` | The optional Cartographer V4 probe section. | `mcu: cartographer`; `x_offset` and `y_offset` are the coil centre from the T0 nozzle tip. Replaces `[probe]`; see [Cartographer V4](cartographer-v4.md). |
| `[save_variables]` | The block that keeps values across restarts. | Only one may exist in a config. |
| `[delayed_gcode _TOOLCHANGER_CONFIG_CHECK]` | The startup check. | Runs 2 s after a restart and reports every missing section. |
| `[verify_heater extruderN]` | Klipper's heater safety check for one tool. | Stops the machine when a heater does not respond. |
| `[tmc2209 extruder]` | The stepper driver block for the shared extruder. | Sets current and mode. Shipped commented out. |
| `[virtual_sdcard]`, `[exclude_object]` | Klipper sections for file printing and object marking. | Kept from the printer's own config. |
| `[multi_pin part_fans]` | A block that drives two part-fan pins together. | Used only with two separate part-fan outputs. |

## 4. Files in the package

| Name | What it is | What it does |
|---|---|---|
| `00_config.cfg` | Shared settings and the `[mcu]` blocks. | Holds `_TOOLHEAD_CFG`, the probe, the fans and the gear moves. |
| `01_core.cfg` | The tool-change core. | Holds `CHANGE_TOOL`, `PARK_TOOL` and the startup check. |
| `02_setup.cfg` | Setup and heating commands. | Holds `SET_DOCK`, `SCHEDULE_HEAT` and `TOOLCHANGER_STATUS`. |
| `03_print.cfg` | Print start and end. | Holds `START_PRINT` and `END_PRINT`. |
| `04_nozzle.cfg` | Wiping and priming. | Holds the wiper and `PRIME_LINES` settings. |
| `05_test.cfg` | Test and demo commands. | Holds `TEST_DOCK`, `TEST_ALL_TOOLS`, `TEST_TOOL` and the alignment helpers. |
| `06_maintenance.cfg` | Per-tool settings, LEDs and filament. | Holds `SET_TOOL_PA`, offsets, spools and load/unload. |
| `07_recovery.cfg` | Pause and crash recovery. | Replaces `PAUSE` and `RESUME` so a mounted tool is docked. |
| `08_compat.cfg` | Name aliases. | Adds `PRINT_START` and `PRINT_END` for stock configs and slicers. |
| `09_guards.cfg` | Probe safety guards. | Wraps `PROBE`, `PROBE_CALIBRATE` and `PROBE_ACCURACY` so they refuse while a tool is mounted; points at the optional leveling and mesh guards. Comment out the `PROBE_CALIBRATE` wrapper for a Cartographer V4. |
| `tool_N.cfg` | One tool's config. | Holds `_VARS_Tn`, the `Tn` command, the heater, the dock fan and the LED. |
| `printer_snippet.cfg` | The lines to add to `printer.cfg`. | The include line and the notes for the optional parts. |
| `optional/*.example` | Opt-in files. | Each one ends in `.example` so the wildcard include ignores it. |
| `optional/cartographer_v4.cfg.example` | The optional Cartographer V4 template: `[mcu cartographer]`, `[cartographer]`, accelerometer and temperature sensor. | Copy it to a `.cfg` file and fill in the probe UUID; it also needs `[probe]` and the `PROBE_CALIBRATE` guard commented out. |
| `mcu/*.cfg.example` | The two `[mcu]` arrangements: `toolhead-can.cfg.example` and `direct.cfg.example`. | Copy one set of `[mcu]` blocks, or let `configure.py` write them. |

## 5. Commands and macros

| Name | What it is | What it does |
|---|---|---|
| `T0`..`T7` | One command per tool. | Changes to that tool, then applies its spool. |
| `TX` | The same command in the tool template. | You rename it to `T8` for a ninth tool. |
| `CHANGE_TOOL` | The tool-change command. | Docks the mounted tool, picks up the new one and applies its settings. |
| `PARK_TOOL` | The park command. | Docks the mounted tool and leaves no tool mounted. |
| `SET_CURRENT_TOOL` | A declaration command. | Says which tool you mounted by hand. It does not move. |
| `SET_DOCK_ROW` | The dock-row command. | Saves the T0 dock centre, the pitch and the height for all docks. |
| `SET_DOCK` | The one-dock command. | Saves one dock that is not on the regular row. |
| `SAVE_TOOL_OFFSET` | The offset command. | Saves the nozzle X/Y/Z offset of one tool against T0. |
| `TEST_DOCK` | A test command. | Runs one dock cycle, with `DRY=1` for no motion. |
| `TOOL_ALIGN_START`, `TOOL_ALIGN_DONE`, `TOOL_ALIGN_TEST` | The alignment set. | Move to a dock, save the point, then dry-run the path. |
| `CLEAN_NOZZLE` | A wipe command. | Wipes the mounted nozzle on its own dock wiper. |
| `PRIME_LINES` | The priming command. | Wipes and primes the used tools at their slicer temperatures. |
| `SET_WIPE_POS` | The wiper command. | Saves one tool's wiper point and wipe direction. |
| `SET_STANDBY_TEMP` | The standby command. | Saves the temperature a tool waits at. |
| `SET_TOOL_PA` | The pressure-advance command. | Saves one tool's pressure advance and applies it if mounted. |
| `SET_TOOL_Z_ADJUST` | The Z-trim command. | Adds a small Z value to one tool and saves it. |
| `SET_TOOL_LED` | The LED command. | Lights one dock LED, with an optional colour. The copy's `led_layout` says how they are wired: one LED on its own output per dock (`per_dock`), two LEDs in series on one output (`two_in_series`), or none. |
| `SET_TOOL_SPOOL`, `CLEAR_TOOL_SPOOL` | The spool commands. | Tie a Spoolman spool to one tool, or clear it. |
| `SET_ACTIVE_SPOOL`, `CLEAR_ACTIVE_SPOOL` | The loaded-spool commands. | Tell Spoolman which spool is in the extruder now. |
| `START_PRINT`, `END_PRINT` | Print start and end. | Stage the tools, heat the active one, and park safely at the end. |
| `PRINT_START`, `PRINT_END` | The alias pair. | Forward every parameter to `START_PRINT` / `END_PRINT`. |
| `SCHEDULE_HEAT` | The heating queue command. | Queues tools so the heater power stays under the fuse limit. |
| `PREHEAT_TOOL` | A just-in-time command. | Heats one tool before its turn. |
| `START_STANDBY`, `STOP_STANDBY` | The standby queue. | Queue the used tools at standby, or cancel the queue. |
| `HEAT_STATUS` | A report command. | Shows the heating queue and its state. |
| `STAGGER_HEAT`, `COOL_ALL` | Bulk heat and cool. | Heat every tool with a delay, or turn every heater off. |
| `OPEN_GEARS`, `CLOSE_GEARS` | The gear commands. | Open or close the extruder gears. They work on a cold tool. |
| `LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `FILAMENT_REMOVE`, `UNLOAD_ALL` | The filament commands. | Load, unload, or pull filament fully out of one tool; `UNLOAD_ALL` unloads every selected tool, switches the heaters off and parks the last tool. |
| `TOGGLE_FILAMENT_SENSORS` | An optional sensor command from the filament sensor file. | Turns all per-tool filament sensors on or off. |
| `RESET_TOOL_STATE` | A state command. | Says "no tool mounted" after you removed one by hand. |
| `TOOLCHANGER_STATUS` | A report command. | Shows the tool count, dock positions, offsets and current tool. |
| `QUERY_DOCK_SENSORS` | A report command from the optional sensor file. | Says that dock sensors can be read in the web interface. It does not detect tools. |
| `TEST_ALL_TOOLS` | A test command. | Picks up every tool in turn, then parks. |
| `TOOLCHANGE_DEMO` | A demo command. | Runs random tool changes. |
| `PAUSE`, `RESUME`, `CLEAR_PAUSE`, `CANCEL_PRINT` | The print-control set. | Dock the tool on pause, remount and wipe on resume, and clean up on cancel. |
| `_TCH_HELP` | A help command. | Lists the setup and test commands. |
| `_TCH_POWER_STATUS` | A read-only report. | Shows heater power and the estimated total watts. |
| `_TCH_*` | Internal helpers. | They start with an underscore because you never type them. |

## 6. Settings you can edit

| Name | What it is | What it does |
|---|---|---|
| `variable_tool_count` | The number of tools in `_TOOLHEAD_CFG`. | Sets how many `Tn`, `extruderN` and dock fans exist. |
| `variable_cmd_before_docking`, `variable_cmd_after_docking` | Hooks in `_TOOLHEAD_CFG` run before and after a change. | The default after hook is `_APPLY_TOOL_SETTINGS`; use the first for moves such as `MOVE_DOCKS`. |
| `variable_dock_mount` | Where the docks are bolted. | `flying_gantry`, `fixed_gantry` or `frame_front_top`. Only the first needs no dock height. |
| `variable_dock_position_z` | The dock height, one value for the row. | Used by the two frame-mounted options. |
| `variable_dock_origin`, `variable_dock_pitch` | The row's first point and the spacing. | Give every dock a place before you measure it. |
| `variable_dock_direction` | The direction the toolhead moves to enter a dock. | `Y+`, `Y-`, `X+` or `X-`. It is the push into the dock, not the way the docks are laid out. |
| `variable_dock_clearance`, `variable_push_distance` | Approach standoff and latch push in mm. | Stay clear of the docks on travel; push past the dock centre to latch. |
| `variable_extruder_open_dist`, `variable_extruder_close_dist`, `variable_extruder_speed` | Gear latch distances in E mm and their speed. | Open and close the one-way bearing through the shared extruder. |
| `variable_docking_speed`, `variable_travel_speed` | Speeds in mm/s. | Docking approach and travel between positions. |
| `variable_z_hop_before_travel`, `variable_z_hop_dist` | Z hop before travel. | Raise before moving; the default is on with a 5 mm hop. |
| `variable_retract_before_travel`, `variable_retract_dist` | Retract before travel. | Keep the retract shorter than the latch opening distance. |
| `variable_print_unretract_short` | E mm left out of the pickup close move during a print or pause, to reduce ooze. | 1.0 mm default; `0` closes fully. Must be less than `variable_extruder_close_dist`; unloads and changes outside a print close fully. |
| `variable_wipe_on_pickup` | Wipe after each pickup. | Default `True`; it is skipped until the tool's wiper is saved. |
| `variable_idle_temp` | Default standby temperature. | Used when a tool's own `standby_temp` is 0. |
| `variable_led_layout` | How the dock LEDs are wired. | `per_dock`, `two_in_series` or `none`. |
| `variable_led_white` | Whether the dock LEDs have a white chip. | `True` only in a copy whose LED sections use `color_order: GRBW` or `RGBW`; the Micro 4 board set sets it. |
| `variable_hotend_fan_on_temp`, `variable_hotend_fan_off_temp`, `variable_hotend_fan_poll` | Heatsink fan on/off temperatures and poll period. | Defaults: on above 50 °C, off below 45 °C, checked every 2 s. |
| `variable_park_x`, `variable_park_y`, `variable_park_z` | Default safe position for `END_PRINT`. | Explicit `X=`, `Y=`, `Z=` on `END_PRINT` win. |
| `variable_dock_position` (per tool) | One dock's X/Y, in `_VARS_Tn`. | Overrides the row for a dock that is not regular. |
| `variable_dock_set` (per tool) | "This dock is calibrated". | A tool change is refused until it is true. |
| `variable_nozzle_offset_x/y/z` (per tool) | One nozzle's offset against T0. | Corrects the height and position of each tool. |
| `variable_pa_tN` | One tool's pressure advance. | Applied after every pickup. |
| `variable_standby_temp` (per tool) | One tool's waiting temperature. | `0` means use the shared idle temperature. |
| `variable_led_r`, `_g`, `_b`, `_w` (per tool) | One tool's dock LED colour. | Set with `SET_TOOL_LED TOOL=n R=.. G=.. B=.. [W=..] SAVE=1`, kept in `variables.cfg`. `_w` is used only with an RGBW LED. |
| `variable_wipe_x`, `variable_wipe_y`, `variable_wipe_dir`, `variable_wipe_set` | One tool's wiper point and direction. | The wipe is skipped until the point is saved. |
| `variable_wipe_z`, `variable_wipe_dist`, `variable_wipe_times`, `variable_wipe_speed`, `variable_raise_z`, `variable_resume_purge` | Wipe settings in `_TCH_NOZZLE_CFG`. | Height, travel, passes, speed, raised Z and resume purge in mm/E. |
| `variable_prime_x`, `variable_prime_y`, `variable_prime_z`, `variable_move_z`, `variable_prime_length`, `variable_prime_lines`, `variable_prime_amount`, `variable_prime_speed`, `variable_move_speed`, `variable_wipe_speed_prime`, `variable_prime_retract`, `variable_wipe_after` | Prime-line settings in `_TCH_NOZZLE_CFG`. | Start point, height, line shape, purge, speeds, retract and wipe-off. |
| `variable_max_ramping`, `variable_max_watts`, `variable_hard_watts`, `variable_heater_watts`, `variable_poll`, `variable_ramp_band` | Heating scheduler settings in `_TCH_HEAT_STATE`. | Ramp cap, soft and hard watt budgets, heater watt estimate, poll period and the temperature band counted as ramping. Shipped Hydra: `max_ramping` 2, `max_watts` 100, `hard_watts` 115. Generated Micro 4 copy: 4, 200, 220. |
| `variable_spool_id`, `variable_color` | One tool's spool and fallback colour. | Spoolman's colour wins when a spool is set. |
| `variable_has_hall_sensor` | Whether a dock sensor exists for that tool. | The startup check then requires the matching section. |
| `variable_park_before_mesh` (optional `level_guards.cfg.example`, in `_TCH_LEVEL_GUARD`) | `True` parks a mounted tool before `BED_MESH_CALIBRATE`; `False` refuses while a tool is mounted. | Only present when the opt-in guard file is installed; parking needs homed axes. |
| `current_tool_id` | The number of the mounted tool. | `-1` means none. Saved in `variables.cfg`. |

## 7. Placeholders

| Name | What you put there |
|---|---|
| `__HYDRA_USB_ID__` | The Hydra's USB device path, from `ls /dev/serial/by-id/`. |
| `__HOTEND_1_2_USB_ID__` … `__HOTEND_7_8_USB_ID__` | The USB device path of each Micro 4 board, one per board. |
| `__TOOLHEAD_CAN_UUID__` | The Fly Tool-Lite's CAN UUID. |
| `__CARTOGRAPHER_CAN_UUID__` | The optional Cartographer V4's own CAN UUID (not the Tool-Lite's), from `canbus_query.py can0`. |
| `__PART_FAN_PIN__` | The part-cooling fan pin. |
| `__PART_FAN2_PIN__` | A second part-fan pin, for two separate outputs. |
| `__HOTEND_FAN_PIN__` | The heatsink fan pin. |
| `__PROBE_PIN__` | The probe signal pin. |
| `__E_STEP_PIN__`, `__E_DIR_PIN__`, `__E_ENABLE_PIN__` | The shared extruder stepper's pins. |
| `__E_UART_PIN__` | The extruder driver's UART pin. |
| `__DOCK_FAN_PIN_X__`, `__HEATER_PIN_X__`, `__SENSOR_PIN_X__` | Tool X's dock fan, heater and thermistor pins. |
| `__DOCK_SENSOR_T0_PIN__` .. `__DOCK_SENSOR_T7_PIN__` | The optional dock sensor pins, one per dock. They appear only in `optional/hall_sensors.cfg.example`, which no macro reads for tool detection. |
| `__SPOOLMAN_IP__` | The Moonraker address for Spoolman. |
| `__PLACEHOLDER__` | The general marker: nothing is left to guess. |

## 8. Wiring names

| Name | What it is |
|---|---|
| build A | Direct wiring: no toolhead board, so the seven signals are mainboard pins. No CAN device. |
| build B | The Fly Tool-Lite on the carriage, on CAN. |
| scheme A / B | The two physical layouts: direct wiring, and the Tool-Lite with a U2C or UTOC-1. |
| `none`, `tool-lite` | The `--toolhead-board` values: what sits on the carriage. `can`, `flylite` and `fly-lite` still work and mean `tool-lite`. |
| `toolhead:gpio22` | A pin on the Tool-Lite board. The part before `:` names the MCU. |
| bare pin (`PA0`, `io13`) | A pin on the unnamed `[mcu]`. |
| `^`, `!`, `~` | Klipper's marks before a pin: pull-up, invert, pull-down. |
| `ioNN`, `gpioNN`, `PAn` … `PEn` | Pin names: RP2040 as Mellow writes them (lower case from `gpio0`), STM32 as the Hydra writes them. |

## 9. Dock words

| Name | What it is |
|---|---|
| dock | The parking place of one tool, with its fan, LED and wiper. |
| dock row | All docks in one line, evenly spaced. |
| dock height | The Z where the dock sits. It is one value for the row. |
| pitch, `PITCH`, `PITCH_Y` | The spacing between two docks along X, and along Y when the row is angled. |
| `T0 dock centre` | The X/Y of the first dock, the point the whole row is built from. |
| wiper, wiper strip | The silicone strip at a dock, and the move that cleans the nozzle on it. |
| prime lines | The purge lines the package draws before a print. |

For the physical build steps see [Start here](getting-started.md). For the dock choices see [hardware](hardware.md). For the files see [files](files.md).

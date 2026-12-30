#!/usr/bin/env python3
"""Prepare a ready-to-run copy of toolchanger/ for one printer.

The repository's files are never modified: everything is written into a new
directory that you copy into ~/printer_data/config/ (or point [include] at).

    python configure.py --out ~/yudx-install \
        --hydra /dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00 \
        --toolhead 0a1b2c3d4e5f \
        --dock-x 10 --dock-y 200 --dock-z 200 --pitch 40 \
        --dock-mount frame_front_top

What it fills in
    * the [mcu] blocks: every heater board on USB (one Hydra, four Micro 4,
      or your own), and the carriage board on CAN when one is fitted. The
      heater boards come from --heater-board (hydra, micro4 or own)
    * every __PLACEHOLDER__ pin it is given with --pin NAME=VALUE; any pin you
      leave out is reported so you can search for it and fill it by hand
    * variable_tool_count when --tools is not 8
    * variable_dock_origin / variable_dock_pitch from --dock-x/--dock-y/--pitch
    * variable_dock_mount from --dock-mount (flying_gantry, fixed_gantry or
      frame_front_top) or --dock-style
    * variable_dock_position_z from --dock-z (one height for the whole row;
      not used when the docks ride the gantry)
    * the toolchanger variables from --hotend-fan-on-temp,
      --hotend-fan-off-temp, --hotend-fan-poll, --park-x, --park-y,
      --park-z and --ramp-band, --set NAME=VALUE, or a profile's optional
      toolchanger preset; values not given stay at the shipped defaults
    * the values your own config already set, when --from-config can read them
      (nozzle and filament diameter, microsteps, temperature and extrude
      limits); --set NAME=VALUE overrides any of them

What it deliberately does not decide
    clearance/push distances, nozzle offsets, PID values, wiper points. Those
    depend on the machine and are set on the printer (SET_DOCK_ROW,
    SET_WIPE_POS, ...) or in the copied files.

Exit status is 0 when the copy is complete, 2 when placeholders remain.
"""

import argparse
import difflib
import importlib.util
import json
import math
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "toolchanger"
# The rear-board table and the text it writes live in their own module so
# this file stays about the printer, not about three ways to heat eight
# hotends. Load it by path: configure.py also runs from a copied folder.
_SPEC = importlib.util.spec_from_file_location(
    "yudx_layout_boards", HERE / "layout_boards.py")
layouts = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(layouts)
PLACEHOLDER = re.compile(r"__[A-Z0-9_]+__")
TOOL_FILE = re.compile(r"^tool_(\d+)\.cfg$")
# One [verify_heater extruderN] block, numbered.
VERIFY_HEATER_BLOCK = re.compile(
    r"^\[verify_heater extruder(\d+)\]\n(?:.*\n)*?(?=^\[|\Z)",
    re.MULTILINE)

# Every heater board is a USB device: the Hydra, the four Micro 4 boards and
# a builder's own boards. The carriage board is the only CAN device, so it is
# the only block that names a bus.
TOOLHEAD_BLOCKS = """[mcu Hydra]
serial: {hydra}

[mcu toolhead]
canbus_uuid: {toolhead}
"""
# Direct wiring: no carriage board, so no second block.
DIRECT_BLOCKS = """[mcu Hydra]
serial: {hydra}
"""

MCU_BLOCK = re.compile(
    r"^\[mcu Hydra\][\s\S]*?(?=^\[|\Z)", re.MULTILINE
)
TOOLHEAD_OPTIONAL = re.compile(r"^\[mcu toolhead\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)


# The package supports three motion systems and three ways of mounting the docks.
# Every profile is one cell of that grid, so a printer is only ever a shortcut to
# a cell - never a special case.
KINEMATICS = ("corexy", "monolith")
# Two XY motors or four. The copy is identical either way; this is what a
# custom build states instead of a preset, and what the sheet records.
XY_DRIVES = ("ab", "awd")
DOCK_STYLES = {
    "gantry": "flying_gantry",   # docks ride on the gantry that moves in Z
    "fixed": "fixed_gantry",     # gantry fixed, bed moves in Z, docks on the frame
}
# frame_front_top is still a supported mounting, but it is a choice on a
# flying-gantry machine rather than a machine class, so it is not a catalogue cell.
DOCK_MOUNTS = ("flying_gantry", "fixed_gantry", "frame_front_top")

# Shape presets for open-source and adapted CoreXY and Monolith printers used
# to live in machines/printers.json; the catalogue was removed in R207. Users
# now set shape with --kinematics, --xy-drive, --size, --dock-style, --dock-mount
# or --from-config. Mainboard, wiring, IDs and dock positions are still stated
# by the builder.

# Toolchanger variables the installer can write. Each entry is (variable name,
# config file, shipped default, flag, help). A value not supplied stays at the
# shipped default in toolchanger/.
TOOLCHANGER_SETTINGS = (
    ("hotend_fan_on_temp", "00_config.cfg", 50.0, "--hotend-fan-on-temp",
     "deg C: hotend_fan starts above this (shipped default 50)"),
    ("hotend_fan_off_temp", "00_config.cfg", 45.0, "--hotend-fan-off-temp",
     "deg C: hotend_fan stops below this (shipped default 45)"),
    ("hotend_fan_poll", "00_config.cfg", 2.0, "--hotend-fan-poll",
     "seconds between hotend_fan checks (shipped default 2)"),
    ("park_x", "00_config.cfg", 0.0, "--park-x",
     "END_PRINT final X in mm (shipped default 0)"),
    ("park_y", "00_config.cfg", 0.0, "--park-y",
     "END_PRINT final Y in mm (shipped default 0)"),
    ("park_z", "00_config.cfg", 20.0, "--park-z",
     "END_PRINT final Z in mm (shipped default 20)"),
    ("ramp_band", "02_setup.cfg", 5.0, "--ramp-band",
     "deg C below target counted as still ramping (shipped default 5)"),
)
TOOLCHANGER_DEFAULTS = {
    name: default for name, _, default, _, _ in TOOLCHANGER_SETTINGS}
TOOLCHANGER_FLAGS = {
    name: flag for name, _, _, flag, _ in TOOLCHANGER_SETTINGS}




# Mainboard pin tables live in machines/boards.json: the changer's own pins are
# the same on every machine with that board, so they should not be looked up by
# hand. Every entry names where its pins come from.
BOARDS_PATH = Path(__file__).resolve().parent / "machines" / "boards.json"


def load_boards():
    try:
        return json.loads(BOARDS_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit("Cannot find {}".format(BOARDS_PATH))
    except ValueError as error:
        raise SystemExit("{} is not valid JSON: {}".format(BOARDS_PATH, error))


BOARDS = load_boards()


def board_key(name):
    """The table key for a board the builder names, however they write it.

    `--mainboard "Mellow TOOL-LITE"`, `tool-lite` and `TOOL_LITE` are one board.
    A name that is not in the table is not an error: it only means no pins come
    from a table, and the run says so.
    """
    key = re.sub(r"[^a-z0-9]+", "_", str(name or "").strip().lower()).strip("_")
    # The board table keeps the short name. Mellow's own name for the same
    # board, and the shorter spellings, resolve to it.
    return {
        "fly_lite": "tool_lite",
        "flylite": "tool_lite",
        "tool_lite_can": "tool_lite",
        "toollite": "tool_lite",
        "octopus": "btt_octopus",
        "octopus_v1_1": "btt_octopus",
        "manta_m8p_v1_1": "btt_manta_m8p_v1_1",
        "manta_m8p_v2_0": "btt_manta_m8p_v2_0",
    }.get(key, key)


def print_boards():
    print("Mainboard pin tables in {}".format(
        BOARDS_PATH.relative_to(Path(__file__).resolve().parent)))
    print("")
    for key, board in BOARDS.items():
        pins = board.get("pins") or {}
        print("  {}".format(key))
        print("    {}".format(board.get("label", "")))
        print("    fills: {}".format(
            ", ".join("{}={}".format(name, value)
                      for name, value in sorted(pins.items())) or "nothing"))
        print("    fans: {}".format(board.get("fans", "?")))
        if board.get("notes"):
            print("    note: {}".format(board["notes"]))
        print("    source: {}".format(board.get("source", "")))
    print("")
    print("Pass --mainboard <name> and every pin it fills is applied to the copy.")
    print("")
    print("Any other mainboard works too. A name that is not here is accepted, fills")
    print("nothing from a table, and says so; the run continues. Every machine asks")
    print("for the same seven pins, so the board decides only who fills them in.")
    print("")
    print("To add your board, copy one entry in machines/boards.json: label, role")
    print("(mainboard or carriage), fans, source and pins (the seven names above).")
    print("Take the pins from the board's own pinout diagram and name that document")
    print("in source; the tests check the entry's shape, not its wiring.")


def board_menu():
    """The boards with a pin table, one line each, for the wizard to print."""
    return "\n".join("  {:<20} {}".format(key, board.get("label", ""))
                     for key, board in BOARDS.items())


def build_mcu(board, hydra, toolhead):
    if board == "none":
        return DIRECT_BLOCKS.format(hydra=hydra)
    return TOOLHEAD_BLOCKS.format(hydra=hydra, toolhead=toolhead)



# The carriage has two answers: nothing, or the Mellow Fly Tool-Lite CAN. The
# Tool-Lite is the only CAN board this package supports, and it reaches the host
# through a USB-to-CAN adapter or the mainboard's own CAN port. Every heater
# board is on USB, so the Hydra is not a bus choice any more.
TOOLHEAD_BOARDS = {
    "none": "no board: the YUDX extruder is wired to the mainboard",
    "tool-lite": "the Mellow Fly Tool-Lite CAN on the carriage",
}

# One name is offered for Mellow's board: `tool-lite`, which is how Mellow
# writes it, so a builder following Mellow's own pages types what Mellow prints.
# The older spellings still work, because they are in older docs and in this
# package's files; they are not offered in the help, so there is one name to
# learn and one name in an error message.
CAN_CARRIAGE_NAMES = {
    "can",
    "tool-lite",
    "tool_lite",
    "toollite",
    "tool-lite-can",
    "tool_lite_can",
    "fly-lite",
    "flylite",
    "fly_lite",
    "fly-tool-lite",
}


def normalise_toolhead_board(board):
    """Every name for a CAN carriage board becomes `tool-lite`.

    `tool-lite` is the offered name and the one every comparison below uses.
    `can` stays as the generic name for an EBB, an SB2209 or anything else, and
    the old `flylite` spelling keeps working silently.
    """
    if board is None:
        return None
    key = re.sub(r"[^a-z0-9-]+", "-", str(board).strip().lower()).strip("-")
    key = key.replace("_", "-")
    return "tool-lite" if key in CAN_CARRIAGE_NAMES else key
BUILDS = {
    "a": ("none", "A - direct wiring, nothing on the carriage"),
    "b": ("tool-lite", "B - Fly Tool-Lite CAN on the carriage"),
}


def resolve_wiring(args):
    """The carriage answer: a build letter or --toolhead-board, else Tool-Lite."""
    if args.toolhead_board:
        return args.toolhead_board
    if args.build:
        return BUILDS[args.build][0]
    return "tool-lite"


def align_id_placeholders(args, board):
    """Name each untouched ID blank for the bus its board is on.

    The Hydra is a USB board, so it is reached by a /dev/serial/by-id/ path.
    The Tool-Lite is a CAN board, so it is reached by a CAN UUID.
    """
    if str(args.hydra).startswith("__"):
        args.hydra = "__HYDRA_USB_ID__"
    if board != "none" and str(args.toolhead).startswith("__"):
        args.toolhead = "__TOOLHEAD_CAN_UUID__"


def build_label(board, heater_board="hydra"):
    if heater_board != "hydra":
        return ("custom wiring - {} with the rear heater boards on USB"
                .format(board))
    for letter, (known_board, label) in BUILDS.items():
        if known_board == board:
            return label
    return "custom wiring - {} on the carriage".format(board)


def toolhead_description(board):
    return TOOLHEAD_BOARDS[board]


def adapter_note(board):
    if board == "none":
        return "none: no CAN device in this copy"
    return "one USB-to-CAN adapter (U2C or UTOC-1), or the mainboard's CAN port"


def firmware_count(board):
    return 2 if board == "none" else 3


def check_rear_ids(args, pins):
    """Refuse an ID that is not a USB path on a rear heater board."""
    if getattr(args, "heater_board", "hydra") == "hydra":
        return
    layout = layouts.layout_for(args.heater_board)
    for name in layouts.rear_id_names(layout):
        value = pins.get(name)
        if value and "/" not in value:
            raise SystemExit(
                "--pin {} expects the USB path of one board, got {!r}. What "
                "ls /dev/serial/by-id/ prints, for example "
                "/dev/serial/by-id/usb-Klipper_rp2040_1A2B-if00.".format(
                    name, value))


def check_ids(args, board):
    """Refuse an ID in the wrong form before it reaches the configs."""
    wanted = [("--hydra", args.hydra, "usb")]
    if board != "none":
        wanted.append(("--toolhead", args.toolhead, "can"))
    for flag, value, kind in wanted:
        if value.startswith("__"):
            continue
        if kind == "can" and not re.fullmatch(r"[0-9a-fA-F]{12}", value):
            raise SystemExit(
                "{} expects a 12-character CAN UUID, got {!r}. What "
                "canbus_query.py can0 prints, for example 1a2b3c4d5e6f.".format(
                    flag, value))
        if kind == "usb" and "/" not in value:
            raise SystemExit(
                "{} expects the USB path on this bus, got {!r}. What ls "
                "/dev/serial/by-id/ prints, for example "
                "/dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00.".format(
                    flag, value))


MULTI_PIN_OFF = "#[multi_pin part_fans]\n#pins: toolhead:__PART_FAN_PIN__, toolhead:__PART_FAN2_PIN__"
MULTI_PIN_ON = "[multi_pin part_fans]\npins: toolhead:__PART_FAN_PIN__, toolhead:__PART_FAN2_PIN__"


def set_part_fans(text, count):
    """One part-cooling output, or two that Klipper drives from one M106."""
    if int(count) < 2:
        return text
    # Klipper reads the [fan] pin when it creates that section, and the
    # [multi_pin] section registers the pin type it names. So the block has
    # to come before [fan] in the file, or Klipper stops with "Unknown pin
    # chip name 'multi_pin'".
    text = text.replace(MULTI_PIN_OFF, "")
    text = re.sub(r"^\[fan\]$", MULTI_PIN_ON + "\n\n[fan]", text, count=1,
                  flags=re.MULTILINE)
    return re.sub(r"^pin: toolhead:__PART_FAN_PIN__$", "pin: multi_pin:part_fans",
                  text, count=1, flags=re.MULTILINE)


def part_fan_note(args):
    """What to check about fan sockets for this board and fan count."""
    if int(getattr(args, "part_fans", 1)) < 2:
        return None
    if args.board == "tool-lite":
        return ("check how many controllable fan outputs your carriage board "
                "has: the Tool-Lite has two and one is the hotend heatsink fan, "
                "so wire the two part blowers in parallel on one output, or put "
                "the second part fan on another board")
    return (
        "no toolhead board: both part fans sit on the mainboard, so it needs "
        "two spare fan outputs (one PWM) plus one for the heatsink fan")


def apply_toolchanger_settings(text, filename, values):
    """Write the toolchanger variables supplied for this run; keep the rest."""
    for name, target, _, _, _ in TOOLCHANGER_SETTINGS:
        if target != filename or name not in values:
            continue
        number = write_number(values[name])
        pattern = re.compile(
            r"^(variable_{}:[ \t]*)\S+".format(re.escape(name)),
            re.MULTILINE)
        text, count = pattern.subn(
            lambda match: match.group(1) + number, text, count=1)
        if count != 1:
            raise SystemExit("{}: variable_{} is missing".format(
                filename, name))
    return text


def apply_config(text, args):
    """Rewrite 00_config.cfg: MCU blocks, tool count, dock row, part fans."""
    # Drop the template's toolhead block first: the new MCU text carries its own
    # [mcu toolhead] for CAN, USB and mixed, and keeping the original as well
    # produced a duplicate section that Klipper refuses to load.
    text = TOOLHEAD_OPTIONAL.sub("", text)
    heater_board = getattr(args, "heater_board", "hydra")
    if heater_board == "hydra":
        text = MCU_BLOCK.sub(
            build_mcu(args.board, args.hydra, args.toolhead),
            text, count=1)
    else:
        text = layouts.rewrite_rear_boards(
            text, args.board, args.toolhead, heater_board)
    text = re.sub(
        r"^variable_tool_count:\s*\d+",
        "variable_tool_count:              {}".format(args.tools),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    # The Hydra controller fan cools every hotend it lists. A 4-tool copy has
    # no extruder4..7, and Klipper refuses a fan that names a missing heater.
    heaters = ", ".join(
        "extruder" if n == 0 else "extruder{}".format(n)
        for n in range(args.tools))
    text = re.sub(r"^heater: extruder.*$", "heater: " + heaters, text,
                  count=1, flags=re.MULTILINE)
    # [verify_heater extruderN] for a tool the copy does not have is dead
    # weight; Klipper skips it, but the build sheet should describe this copy.
    text = VERIFY_HEATER_BLOCK.sub(
        lambda match: ("" if int(match.group(1)) >= args.tools
                       else match.group(0)), text)
    text = re.sub(
        r"^variable_dock_origin:\s*\{[^}]*\}",
        "variable_dock_origin:             {{'x': {x}, 'y': {y}}}".format(
            x=args.dock_x, y=args.dock_y),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"^variable_dock_pitch:\s*\{[^}]*\}",
        "variable_dock_pitch:              {{'x': {x}, 'y': {y}}}".format(
            x=args.pitch, y=args.pitch_y),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    text = set_part_fans(text, getattr(args, "part_fans", 1))
    mount = getattr(args, "dock_mount", "frame_front_top")
    text = re.sub(
        r"^variable_dock_mount:\s*'[^']*'",
        "variable_dock_mount:              '{}'".format(mount),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    direction = getattr(args, "dock_direction", None)
    if direction:
        text = re.sub(
            r"^variable_dock_direction:\s*'[^']*'",
            "variable_dock_direction:          '{}'".format(direction),
            text,
            count=1,
            flags=re.MULTILINE,
        )
    dock_z = getattr(args, "dock_z", None)
    if dock_z is not None and mount != "flying_gantry":
        text = re.sub(
            r"^variable_dock_position_z:\s*\S+",
            "variable_dock_position_z:         {}".format(dock_z),
            text,
            count=1,
            flags=re.MULTILINE,
        )
    return text


PIN_MARKERS = "!^~"

# The manifest schema this copy reads. The generator writes schema_version
# beside generator_version; a different number means its fields may have moved.
MANIFEST_SCHEMA = 1


def marker_before(text, at):
    """The !, ^ or ~ already written in front of a placeholder, if any."""
    head = re.sub(r"(toolhead:|Hydra:)$", "", text[:at])
    return head[-1:] if head[-1:] in PIN_MARKERS else ""


def pin_markers(value):
    """The !, ^ or ~ a pin value asks for, split off from the pin itself."""
    marks = ""
    while value[:1] and value[0] in PIN_MARKERS:
        marks, value = marks + value[0], value[1:]
    return marks, value


def fill_placeholders(text, pins, notes=None):
    """Substitute the pins, without ever writing two markers on one pin.

    The templates already carry the markers the wiring needs: the extruder
    direction and enable are inverted, the probe has a pull-up. A pin the
    intake recovered from the donor config brings its own markers along, so
    "!PA8" would land after the file's "!" and Klipper would refuse "!!PA8".

    The same markers twice mean the same thing, so one set is kept. Different
    markers mean the part itself changed: the donor's inductive probe with "~!"
    is not this changer's switch with "^". That cannot be settled here, so the
    placeholder is left open and a note names the pin that would work. The run
    then ends with that pin still asked for, instead of a wrong pin written.
    """
    for name, value in pins.items():
        token = "__{}__".format(name)
        marks, bare = pin_markers(value)
        at = text.find(token)
        while at >= 0:
            before = marker_before(text, at)
            keep = value
            if before and marks:
                if before != marks:
                    if notes is not None:
                        notes.append(
                            "{}={}: the file writes '{}' in front of this pin "
                            "for the changer's own part, and this pin asks for "
                            "'{}'. The pin is left open; pass it bare "
                            "(--pin {}={}) if that part is the one fitted."
                            .format(name, value, before, marks, name, bare))
                    at = text.find(token, at + len(token))
                    continue
                keep = bare
            text = text[:at] + keep + text[at + len(token):]
            at = text.find(token, at + len(keep))
    return text


PIN_HELP = {
    "PROBE_PIN": (
        "the Z probe on every YUDX toolhead (Omron D2F-01, normally closed)",
        "Z homing, bed leveling and the mesh all trigger on it, so this copy "
        "cannot home Z until it has a real pin",
        "the probe header on the toolhead loom. Direct build: a mainboard input "
        "that can pull up. on the Tool-Lite, io22, written ^...gpio22 for the "
        "pull-up",
        "wiring/README.md (toolhead header table) and docs/interfaces.md",
    ),
    "PART_FAN_PIN": (
        "the part-cooling blower output",
        "[fan] is what M106 drives; without a pin the copy has no part cooling",
        "one free PWM fan output on the board the blowers reach. on the Tool-Lite, io13. "
        "Direct build: a mainboard fan header, for example FAN0",
        "docs/interfaces.md (fan outputs) and wiring/README.md (board fan tables)",
    ),
    "PART_FAN2_PIN": (
        "the second part-cooling output, only asked for with --part-fans 2",
        "[multi_pin part_fans] drives both outputs from one M106 so the two "
        "blowers cannot run at different speeds",
        "a second PWM fan output on the same board as PART_FAN_PIN",
        "docs/interfaces.md, section on two part fans",
    ),
    "HOTEND_FAN_PIN": (
        "the heatsink fan output",
        "the hotend overheats and jams within minutes without it; "
        "[fan_generic hotend_fan] drives it",
        "a fan output on the board the heatsink fan reaches. on the Tool-Lite, io14. "
        "Direct build: a mainboard fan header such as FAN1",
        "docs/interfaces.md (fan outputs) and wiring/README.md",
    ),
    "E_STEP_PIN": (
        "the shared extruder motor's step pin",
        "all eight tools drive this one motor; without it nothing extrudes",
        "the E stepper driver's STEP pad: on the Tool-Lite, gpio24, or the mainboard's "
        "E-MOT header (silkscreen STEP). Reuse the pin your old toolhead used if "
        "it was wired to the mainboard - the intake lists those as suggestions",
        "wiring/README.md (extruder row) and your board's pinout",
    ),
    "E_DIR_PIN": (
        "the shared extruder motor's direction pin",
        "with STEP it sets which way the extruder turns. The file already writes "
        "'!', so give the bare pin and remove that '!' only if the motor runs "
        "backwards",
        "the E stepper driver's DIR pad: on a Fly Lite, gpio23, or the mainboard's "
        "E-MOT DIR pad",
        "wiring/README.md (extruder row) and your board's pinout",
    ),
    "E_ENABLE_PIN": (
        "the shared extruder driver's enable pin",
        "the driver stays disabled until this pin is driven; the file already "
        "writes '!' because almost every driver is active-low",
        "the E stepper driver's EN pad: on a Fly Lite, gpio29, or the mainboard's "
        "E-MOT EN pad",
        "wiring/README.md (extruder row) and your board's pinout",
    ),
    "E_UART_PIN": (
        "the extruder driver's UART pin, used only by the commented "
        "[tmc2209 extruder] block",
        "nothing runs on it as shipped; uncomment that block to set the motor "
        "current and microsteps from Klipper",
        "the E driver's UART pad when the driver is a TMC2209: on a Fly Lite, gpio25, "
        "or the mainboard's UART jumper",
        "docs/interfaces.md and wiring/README.md",
    ),
}

ID_HELP = {
    "TOOLHEAD_CAN_UUID": (
        "the Tool-Lite's CAN UUID",
        "the extruder, part fan, hotend fan and probe pins all live on it, so "
        "the copy has no extruder without it",
        "power only the Tool-Lite and run "
        "'python ~/klipper/scripts/canbus_query.py can0', with the adapter "
        "brought up or the mainboard's CAN port configured",
        "docs/getting-started.md step 3",
    ),
    "HYDRA_USB_ID": (
        "the Hydra's USB device path",
        "Klipper cannot talk to the tool docks' heaters, thermistors or fans "
        "without it",
        "plug the Hydra into the host and run 'ls /dev/serial/by-id/' - paste "
        "the whole path, /dev/serial/by-id/usb-Klipper_... included.",
        "docs/getting-started.md step 3",
    ),
}

GAP_HELP = {
    "dock style": (
        "which part moves in Z decides where the docks live",
        "look at the printer: does the whole gantry climb on four Z motors "
        "([quad_gantry_level], a flying-gantry kit) -> --dock-style gantry; does "
        "the bed rise while the gantry stays put ([z_tilt], a fixed-gantry kit) -> "
        "--dock-style fixed. A config with neither section cannot say, so pass it "
        "yourself",
        "docs/interfaces.md, 'Docks'",
    ),
    "travel": (
        "the dock row has to fit inside the machine's X and Y travel",
        "stock configs often comment out every position_max (one file ships "
        "250, 300 and 350 on one line), so read the size of your machine, or jog the "
        "carriage to both ends and read the difference, then pass --travel-x and "
        "--travel-y in mm",
        "docs/bring-your-own-config.md, 'When the intake stops, and why'",
    ),
    "dock height": (
        "a frame-mounted dock row needs one Z height, shared by every dock",
        "jog the carriage into dock 1 by hand until the toolhead sits in it, then "
        "run SET_DOCK_ROW X=.. Y=.. Z=.. PITCH=.. on the printer. Docks that ride "
        "the gantry need no height because they travel with it",
        "docs/getting-started.md step 7",
    ),
}

BOARD_GAP_READ = "docs/bring-your-own-config.md, 'Any mainboard, AB or AWD'"


def board_gap(args):
    """Why no pins came from a board table, when that is what happened."""
    name = getattr(args, "mainboard", None)
    if not name or not getattr(args, "board_unknown", False):
        return None
    return (
        "machines/boards.json has no table for '{}', so this run filled no pins "
        "from a board and every changer pin it still lists is one you "
        "supply".format(name),
        "pass --pin NAME=VALUE for each one, keep what the donor freed, or add "
        "a '{}' entry to machines/boards.json from the board's pinout diagram "
        "- label, role, fans, source, pins".format(name),
        BOARD_GAP_READ,
    )


def guide_for(token):
    """(what, why, how, read more) for one placeholder, or None."""
    name = token.strip("_")
    entry = PIN_HELP.get(name) or ID_HELP.get(name)
    if entry or not name.startswith("HOTEND_"):
        return entry
    # One rear heater board of the Micro 4 set: the blank is per board, so the
    # help is written once instead of four times.
    return (
        "the USB path of one rear heater board",
        "the heater, thermistor and dock fan of its two hotends live on it, so "
        "those two tools do not work without it",
        "the path from 'ls /dev/serial/by-id/' (usb-Klipper_rp2040_...-if00), "
        "never /dev/ttyACM0. Unplug one board and check that exactly one line "
        "goes away, so two boards cannot be swapped",
        "board-sets/mellow-micro4-x4/README.md ('USB: one hub, four paths')",
    )


def print_guide(tokens, prefix="  "):
    for token in sorted(tokens):
        entry = guide_for(token)
        if not entry:
            continue
        print("{}what:  {}".format(prefix, entry[0]))
        print("{}why:   {}".format(prefix, entry[1]))
        print("{}find:  {}".format(prefix, entry[2]))
        print("{}read:  {}".format(prefix, entry[3]))


def sheet_gaps(args, style):
    """The machine facts this run had to guess, with how to settle each."""
    gaps = []
    if not style:
        gaps.append(("dock style", GAP_HELP["dock style"]))
    if args.detected is None or args.detected.get("x_travel") is None:
        gaps.append(("travel", GAP_HELP["travel"]))
    if args.dock_z is None and args.dock_mount != "flying_gantry":
        gaps.append(("dock height", GAP_HELP["dock height"]))
    gap = board_gap(args)
    if gap:
        gaps.append(("mainboard table", gap))
    return gaps


PIN_PREFIX = re.compile(r"^(?P<mods>[!^]*)(?P<mcu>[A-Za-z0-9_]+):(?P<pin>.+)$")

# The four shared-extruder driver pins. On a mainboard whose AWD reuses the E
# socket for the second X and Y motors, these stay blank on a direct-wiring
# build: the socket is busy, so only the builder (a verified --pin) or a
# Tool-Lite carriage board can supply them.
E_PINS = ("E_STEP_PIN", "E_DIR_PIN", "E_ENABLE_PIN", "E_UART_PIN")


def clean_pin(value):
    """A pin value with any MCU prefix removed, keeping ! and ^ modifiers.

    The wiring decides the prefix, not the user: typing toolhead:gpio22 on a
    direct build used to produce ^toolhead:toolhead:gpio22, and on a direct build
    the prefix has to be absent because there is no toolhead MCU to name.
    """
    match = PIN_PREFIX.match(value)
    if not match:
        return value
    return match.group("mods") + match.group("pin")


def apply_pin_scope(text, board):
    """Point the toolhead pins at the mainboard when there is no toolhead board."""
    if board == "none":
        return text.replace("toolhead:", "")
    return text


# The values the copy keeps from the machine it replaces. The sections are the
# changer's; the numbers in them are the builder's, and a conversion that
# silently swapped "max_temp: 305" for 270, or 16 microsteps for 32, was losing
# a decision the printer's owner had already made and tested.
CARRIED_SETTINGS = (
    ("NOZZLE_DIAMETER", "nozzle_diameter", "tools"),
    ("FILAMENT_DIAMETER", "filament_diameter", "tools"),
    ("MAX_EXTRUDE_CROSS_SECTION", "max_extrude_cross_section", "tools"),
    ("MAX_EXTRUDE_ONLY_DISTANCE", "max_extrude_only_distance", "tools"),
    ("MIN_TEMP", "min_temp", "tools"),
    ("MAX_TEMP", "max_temp", "tools"),
    ("MICROSTEPS", "microsteps", "extruder"),
)
SETTING_OPTIONS = {option: (token, target)
                   for token, option, target in CARRIED_SETTINGS}
# Carrying a limit is only safe in the stricter direction: a lower max_temp or a
# higher min_temp still stops the heaters, a looser one would override the guard
# the builder wrote.
LIMIT_DIRECTION = {"max_temp": "lower", "min_temp": "higher"}
EXTRUDER_FILE = "tool_0.cfg"
# A value held back for a reason of its own, said in place of the limit sentence.
HELD_REASON = {
    "min_temp": "Klipper refuses a min_extrude_temp below min_temp, and this "
                "copy keeps it at 0 so the latch E-moves work cold",
}
SHEET_POLICY = {
    "retune": "not carried - measure it on the new toolhead",
    "changer": "not carried - it belonged to the old hardware",
}


def setting_option(name):
    """'MAX_TEMP', 'max_temp' or '__MAX_TEMP__' -> the option name, or None."""
    key = str(name).strip().strip("_").lower()
    if key in SETTING_OPTIONS:
        return key
    for option, (token, _) in SETTING_OPTIONS.items():
        if token.lower() == key:
            return option
    return None


def klipper_number(raw):
    head = str(raw).split("#", 1)[0].strip()
    try:
        return float(head)
    except ValueError:
        return None


def write_number(value):
    number = float(value)
    return str(int(number)) if number.is_integer() else repr(number)


def toolchanger_setting_option(name):
    """A --set name for one toolchanger variable, or None."""
    key = str(name).strip().lower()
    if key.startswith("variable_"):
        key = key[len("variable_"):]
    return key if key in TOOLCHANGER_DEFAULTS else None


def parse_settings(values):
    """--set NAME=VALUE, for the values that are not pins."""
    out = {}
    for item in values or []:
        if "=" not in item:
            raise SystemExit("--set expects NAME=VALUE, got {!r}".format(item))
        name, raw = item.split("=", 1)
        option = setting_option(name) or toolchanger_setting_option(name)
        if option is None:
            known = sorted(list(SETTING_OPTIONS) + list(TOOLCHANGER_DEFAULTS))
            raise SystemExit(
                "--set {}: known values are {}. Pins use --pin.".format(
                    name.strip(), ", ".join(known)))
        number = klipper_number(raw)
        if number is None:
            raise SystemExit("--set {}={}: give a number".format(option, raw.strip()))
        out[option] = number
    return out


def toolchanger_values(args, overrides=None):
    """Toolchanger values for this run: flag, then --set, then shipped default."""
    values = {}
    for name in TOOLCHANGER_DEFAULTS:
        if overrides and name in overrides:
            values[name] = float(overrides[name])
        flag = getattr(args, name, None)
        if flag is not None:
            values[name] = float(flag)
    if not values:
        return {}
    for name, value in values.items():
        if not math.isfinite(value):
            raise SystemExit("{} must be a finite number".format(
                TOOLCHANGER_FLAGS[name]))
    effective = dict(TOOLCHANGER_DEFAULTS)
    effective.update(values)
    if effective["hotend_fan_off_temp"] < 0:
        raise SystemExit("{} must be 0 or higher, got {}".format(
            TOOLCHANGER_FLAGS["hotend_fan_off_temp"],
            write_number(effective["hotend_fan_off_temp"])))
    if effective["hotend_fan_on_temp"] <= effective["hotend_fan_off_temp"]:
        raise SystemExit(
            "{} must be higher than {} (got {} and {})".format(
                TOOLCHANGER_FLAGS["hotend_fan_on_temp"],
                TOOLCHANGER_FLAGS["hotend_fan_off_temp"],
                write_number(effective["hotend_fan_on_temp"]),
                write_number(effective["hotend_fan_off_temp"])))
    if effective["hotend_fan_poll"] <= 0:
        raise SystemExit("{} must be greater than 0, got {}".format(
            TOOLCHANGER_FLAGS["hotend_fan_poll"],
            write_number(effective["hotend_fan_poll"])))
    if effective["ramp_band"] <= 0:
        raise SystemExit("{} must be greater than 0, got {}".format(
            TOOLCHANGER_FLAGS["ramp_band"],
            write_number(effective["ramp_band"])))
    return values


def carried_from(detection, overrides):
    """The values to keep, from the intake plus any --set, keyed by option."""
    values = {}
    for entry in ((detection or {}).get("settings") or {}).values():
        option = entry.get("option")
        if option not in SETTING_OPTIONS:
            continue
        if entry.get("policy") not in ("carry", "cap"):
            continue
        if entry.get("value") is None:
            continue
        values[option] = float(entry["value"])
    values.update({key: value for key, value in (overrides or {}).items()
                   if key in SETTING_OPTIONS})
    return values


def extrude_floor(text):
    """The copy's own min_extrude_temp: Klipper keeps it at or above min_temp."""
    match = re.search(r"^[ \t]*min_extrude_temp[ \t]*[:=][ \t]*([0-9.]+)", text,
                      re.MULTILINE)
    return klipper_number(match.group(1)) if match else None


def apply_carried(text, name, values, kept, held):
    """Put the machine's own values back on the lines the copy shares with it."""
    if not values:
        return text
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        for option, (_, target) in SETTING_OPTIONS.items():
            if option not in values:
                continue
            if target == "extruder" and name != EXTRUDER_FILE:
                continue
            if target == "tools" and not TOOL_FILE.match(name):
                continue
            match = re.fullmatch(
                r"([ \t]*" + re.escape(option) + r"[ \t]*[:=][ \t]*)"
                r"([^#\r\n]*?)([ \t]*(?:#[^\r\n]*)?)(\r?\n)?", line)
            if not match:
                continue
            new = values[option]
            current = klipper_number(match.group(2))
            if option == "min_temp":
                floor = extrude_floor(text)
                if floor is not None and new > floor:
                    # Klipper refuses a min_extrude_temp below min_temp, and this
                    # copy keeps it at 0 so the latch E-moves work cold. Raising
                    # both would change that decision without saying so.
                    held[option] = (new, floor)
                    continue
            direction = LIMIT_DIRECTION.get(option)
            if direction and current is not None and new != current:
                tighter = new < current if direction == "lower" else new > current
                if not tighter:
                    held[option] = (new, current)
                    continue
            kept[option] = new
            lines[index] = (match.group(1) + write_number(new) + match.group(3)
                            + (match.group(4) or ""))
    return "".join(lines)


def parse_size(text):
    """'350x350' or '350x350x330' -> (350.0, 350.0). Z is accepted, not used."""
    parts = [part for part in re.split(r"[xX×,]", str(text).strip()) if part.strip()]
    if len(parts) not in (2, 3):
        raise SystemExit("--size expects the build area as XxY, for example "
                         "--size 350x350; a third number for Z is accepted and "
                         "not used")
    try:
        numbers = [float(part) for part in parts]
    except ValueError:
        raise SystemExit("--size expects numbers, for example --size 350x350")
    if any(number <= 0 for number in numbers):
        raise SystemExit("--size needs positive numbers")
    return numbers[0], numbers[1]


def size_label(args):
    """The build area as the sheet and the summary state it, or None."""
    x, y = getattr(args, "travel_x", None), getattr(args, "travel_y", None)
    if not x or not y:
        return None
    return "{} x {} mm".format(write_number(x), write_number(y))


def parse_pins(values):
    pins = {}
    for item in values or []:
        if "=" not in item:
            raise SystemExit("--pin expects NAME=VALUE, got {!r}".format(item))
        name, value = item.split("=", 1)
        name = name.strip().strip("_").upper()
        value = value.strip()
        if not name:
            raise SystemExit("--pin needs a name, got {!r}".format(item))
        if not value:
            raise SystemExit("--pin {} has no value; give the pin, for example "
                             "--pin {}=toolhead:gpio22".format(name, name))
        if name in pins and pins[name] != value:
            raise SystemExit("--pin {} was given twice, as {!r} and {!r}; keep "
                             "one".format(name, pins[name], value))
        pins[name] = value
    return pins


def available_placeholders(heater_board="hydra"):
    """Every __NAME__ this copy can fill: the shipped files, and rear board IDs.

    The rear blocks are written by the builder, not shipped, so their four ID
    blanks come from the layout, not from the files.
    """
    names = set()
    for src in sorted(SOURCE.glob("*.cfg")):
        for match in PLACEHOLDER.finditer(src.read_text(encoding="utf-8")):
            names.add(match.group(0).strip("_"))
    if heater_board != "hydra":
        names.update(layouts.rear_id_names(layouts.layout_for(heater_board)))
    return names


def axis_problem(args, axis, travel):
    """One axis of the fit check; a diagonal row has to fit both."""
    if not travel:
        return None
    start = args.dock_x if axis == "x" else args.dock_y
    pitch = args.pitch if axis == "x" else args.pitch_y
    far = start + pitch * (args.tools - 1)
    low, high = min(start, far), max(start, far)
    if low < 0 or high > float(travel):
        return ("{}: the row spans {:.1f}..{:.1f} but the machine travels 0..{}"
                .format(axis.upper(), low, high, travel))
    return None


def travel_problem(args):
    """Say so when the row cannot fit on the machine, instead of letting it fail."""
    detected = getattr(args, "detected", None) or {}
    problems = [text for text in (
        axis_problem(args, "x", detected.get("x_travel")),
        axis_problem(args, "y", detected.get("y_travel"))) if text]
    if not problems:
        return None
    return ("{} tools at pitch X{} Y{} do not fit: {}. Use fewer tools or a "
            "shorter pitch.".format(args.tools, args.pitch, args.pitch_y,
                                    "; ".join(problems)))


def dock_z_label(args):
    """How the copy will treat the dock height, for the summary and the sheet."""
    if args.dock_mount == "flying_gantry":
        return "n/a"
    return "unset" if args.dock_z is None else args.dock_z


SHEET_NAME = "BUILD_SHEET.txt"
SNIPPET_NAME = "printer_snippet.txt"
WIRING_BOM_NAME = "WIRING_AND_BOM.md"
YUDX_WIRING_URL = "https://github.com/CNCTrix/yudx-klipper/blob/main/wiring/README.md"
YUDX_REPO_URL = "https://github.com/CNCTrix/yudx-klipper"
GENERATOR_REPO_URL = "https://github.com/CNCTrix/yudx-klipper-config-gen"
# The folder the finished copy is installed in, and named in the one include
# line printer.cfg gets. `--folder NAME` changes it, so a builder can keep the
# package in a folder called `yudx`. `toolchanger` stays the default.
FOLDER_NAME = "toolchanger"


def folder_name(text):
    """One plain folder name, so the include line stays valid."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", text or ""):
        raise argparse.ArgumentTypeError(
            "use one folder name with letters, digits, dot, dash or underscore, "
            "for example yudx")
    return text


def check_output(out, force):
    """Refuse an --out that would delete the repo, home or a non-build folder.

    main() replaces --out with --force, so a path equal to the repository (or an
    ancestor of it) would remove tracked files. --force only replaces a folder
    that is empty or already holds a BUILD_SHEET.txt from an earlier build.
    """
    out = Path(out).expanduser().resolve()
    repo = Path(__file__).resolve().parent
    source = repo / "toolchanger"
    for guarded in (source, repo, Path.cwd().resolve(),
                    Path.home().resolve()):
        if out == guarded or out in guarded.parents:
            raise SystemExit(
                "--out {} is or contains {}. Choose a new folder such as "
                "~/yudx-build.".format(out, guarded))
    try:
        out.relative_to(source)
    except ValueError:
        pass
    else:
        raise SystemExit(
            "--out {} is inside toolchanger/. Choose a new folder such as "
            "~/yudx-build.".format(out))
    if out.is_file():
        raise SystemExit("{} is a file; --out needs a directory".format(out))
    if out.exists() and force:
        entries = list(out.iterdir())
        if entries and not (out / SHEET_NAME).exists():
            raise SystemExit(
                "--force only replaces an empty folder or an earlier build "
                "(one with {}): {} holds other files. Choose a new folder or "
                "remove it yourself.".format(SHEET_NAME, out))
    return out


def load_detection(path):
    """The machine.json written by Printer Config Converter/inspect_config.py."""
    path = Path(path).expanduser()
    if path.is_dir():
        machine = path / "machine.json"
        if not machine.exists() and (path / "manifest.json").exists():
            machine = path / "manifest.json"
        path = machine
    if not path.exists():
        raise SystemExit(
            "--from-config: no machine.json at {}. That file is the inventory "
            "the builder reads (which sections the changer replaces, the dock "
            "style, the travel), and it is what --from-config needs. Make it "
            "with:\n"
            "  python \"Printer Config Converter/inspect_config.py\" "
            "<folder holding printer.cfg>\n"
            "then pass the machine.json it writes. The builder page is "
            "docs/bring-your-own-config.md.".format(path))
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise SystemExit("{} is not valid JSON: {}".format(path, error))
    return normalise_detection(data, path), path


def wiring_from_manifest(data):
    """The carriage wiring the manifest records: the board, or None.

    Two writers put this in two places. A hand-written donor description keeps
    the words under ``electronics`` ("traditional cable bundle", "CAN"); the
    sibling generator puts them under ``selection`` as ``wiring`` ("direct",
    "can") and ``connection``. Read both, or a machine with no carriage board
    would silently be built with one. Unrecognised text returns None and the
    command-line flags stay in charge.
    """
    selection = data.get("selection") or {}
    electronics = data.get("electronics") or {}
    words = (electronics.get("toolhead_wiring"), electronics.get("connection"),
             selection.get("connection"), selection.get("wiring"))
    text = " ".join(str(word).lower() for word in words if word)
    if not text:
        return None
    if "can" in text:
        return "tool-lite"
    if any(word in text for word in ("cable", "traditional", "direct", "none",
                                     "n/a")):
        return "none"
    return None


def style_from_manifest(selection):
    """The dock style the manifest's printer choice names, or (None, None)."""
    name = str(selection.get("printer") or "").lower()
    if not name:
        return None, None
    if "trident" in name or "moving_bed" in name or "fixed" in name:
        return "fixed", "fixed_gantry"
    if "gantry" in name:
        return "gantry", "flying_gantry"
    return None, None


def detected_folder(data):
    """The install folder the intake recorded, or None if it is missing.

    inspect_config.py writes `folder` and the include line into machine.json, so
    a run that reads that file builds into the same folder the intake named.
    """
    name = data.get("folder") if isinstance(data, dict) else None
    if not isinstance(name, str) or not name:
        return None
    try:
        return folder_name(name)
    except argparse.ArgumentTypeError:
        return None


def normalise_detection(data, path):
    """Our machine.json, or a bundle manifest.json from the sibling generator.

    The generator knows the same facts, so a generated machine can feed this
    intake without emitting printer.cfg first and having it re-parsed.
    """
    if "selection" not in data:
        return data
    selection = data.get("selection")
    if not isinstance(selection, dict):
        raise SystemExit(
            "manifest {} has no selection block. Regenerate the bundle.".format(path))
    if data.get("generator_version"):
        schema = data.get("schema_version")
        if schema != MANIFEST_SCHEMA:
            raise SystemExit(
                "manifest schema_version {!r} is not the one this copy reads "
                "({}). Regenerate the bundle or update this package; a moved "
                "field must not be mistaken for a machine fact.".format(
                    schema, MANIFEST_SCHEMA))
    area = selection.get("build_area_mm") or {}
    if not isinstance(area, dict):
        raise SystemExit(
            "manifest {} has a selection.build_area_mm that is not an object. "
            "Regenerate the bundle.".format(path))

    def number(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    raw_drive = selection.get("xy_drive")
    drive = str(raw_drive or "ab").strip().lower()
    if drive not in XY_DRIVES:
        raise SystemExit(
            "manifest {}: selection.xy_drive {!r} is not one of {}. Correct the "
            "manifest or regenerate the bundle.".format(
                path, raw_drive, ", ".join(XY_DRIVES)))
    raw_kinematics = selection.get("kinematics")
    kinematics = str(raw_kinematics or "corexy").strip().lower()
    if kinematics not in KINEMATICS:
        raise SystemExit(
            "manifest {}: selection.kinematics {!r} is not supported. This "
            "package adapts {} only; use a CoreXY or Monolith donor config."
            .format(path, raw_kinematics, " and ".join(KINEMATICS)))
    board = wiring_from_manifest(data)
    style, mount = style_from_manifest(selection)
    sibling_bom = path.parent / WIRING_BOM_NAME
    notes = []
    if drive == "awd":
        notes.append("AWD: the changer removes the toolhead board, so keep both "
                     "extra X/Y motors on the mainboard")
    return {
        "source": str(path),
        "files": [str(path)],
        "kind": "manifest",
        "kinematics": kinematics,
        "dock_style": style,
        "dock_mount": mount,
        "toolhead_board": board,
        "xy_drive": drive,
        "xy_motors": 2 if drive == "ab" else 4,
        "z_motors": selection.get("z_motors"),
        "x_travel": number(area.get("x")),
        "y_travel": number(area.get("y")),
        "removed": [],
        "verdict": "ready",
        "out_of_scope": None,
        "note": " ".join(notes) or None,
        "wiring_bom": str(sibling_bom) if sibling_bom.is_file() else None,
    }


def demote_headings(text, depth=1):
    """Push every Markdown heading down, so two documents share one title."""
    lines = []
    fenced = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"^#{1,6} ", line):
            line = "#" * depth + line
        lines.append(line)
    return "\n".join(lines)


def find_wiring_bom(path):
    """The WIRING_AND_BOM.md that a flag or a bundle manifest names."""
    candidate = Path(path).expanduser()
    if candidate.is_dir():
        candidate = candidate / WIRING_BOM_NAME
    elif candidate.name.lower() == "manifest.json":
        candidate = candidate.parent / WIRING_BOM_NAME
    if not candidate.is_file():
        raise SystemExit(
            "--wiring-and-bom: no {} at {}. Point it at the {} from a "
            "yudx-klipper-config-gen bundle, or at the bundle folder or its "
            "manifest.json.".format(WIRING_BOM_NAME, candidate, WIRING_BOM_NAME))
    return candidate


def toolchanger_wiring_lines(args):
    """The toolchanger and heater-board half of the combined wiring file."""
    choice = getattr(args, "heater_board", "hydra")
    layout = layouts.layout_for(choice)
    board = getattr(args, "board", None) or "none"
    tools = int(getattr(args, "tools", 8))
    num_boards = len(layout["boards"]) or 1
    page = YUDX_REPO_URL + "/blob/main/" + str(layout.get("page", ""))
    lines = [
        "# Toolchanger side (yudx-klipper)",
        "",
        "Heater boards: {}. Carriage: {}. Tools: {}.".format(
            layout["name"],
            "Fly Tool-Lite CAN" if board != "none"
            else "direct wiring (no carriage board)", tools),
        "",
        "## Mains and 24 V side: one plan for both parts",
        "",
        "- **Mains side:** inlet -> inlet fuse or breaker -> mains distribution "
        "block -> one fused branch per load: the 24 V printer PSU, the 48 V PSU "
        "(if fitted), the AC bed (if fitted), and the heater-board 24 V PSU "
        "(if it has its own supply). Add the heater-board PSU current to the "
        "inlet load and refit the inlet fuse and circuit check in the printer "
        "side section.",
        "- **24 V DC side:** each 24 V supply feeds its own 24 V distribution "
        "block or busbar (+24 V and -24 V, at least 40 A, 8-12 positions). "
        "Fused branches from it: mainboard, Tool-Lite (3 A), each heater board "
        "(Hydra 5 A; each Micro 4 7.5 A or 10 A). Star topology; no daisy "
        "chain from board to board.",
        "- **Heater-board PSU:** the printer-side 24 V PSU in the generator "
        "section covers the mainboard side only. Size the heater-board PSU "
        "from the fuse and scheduler ceiling, not the 445 W nameplate: add "
        "240 W / 10 A at 24 V for one Hydra (5 A shared heater fuse), or "
        "360 W / 15 A for four Micro 4 boards (two boards, four heaters, at "
        "a time; max_ramping 4, 200 W soft / 220 W hard). The printer PSU "
        "keeps the bed, motors and electronics. Bond the negatives at one "
        "star point only. Never join the positive outputs of two supplies.",
        "- **Ground:** one star point at the PSU negative. Ground cable "
        "shields at one end only. Earth the frame and every PSU chassis at the "
        "mains inlet earth.",
        "- **Bed:** the printer side section covers the AC bed (SSR, mains "
        "branch fuse) and the DC bed (24 V fuse, MOSFET or SSR). The heater "
        "boards stay on 24 V either way.",
        "- **48 V rail:** feeds the mainboard HV driver inputs only. Do not "
        "tap any 24 V branch from it.",
        "",
        "## Toolchanger bill of materials",
        "",
        "| Qty | Part | Specification | Notes |",
        "| --- | --- | --- | --- |",
    ]

    def row(qty, part, spec, note):
        return "| {} | {} | {} | {} |".format(qty, part, spec, note)

    if choice == "hydra":
        lines.append(row("1", "Pulsar3D Hydra heater board (STM32F446)",
                         "USB; eight heater outputs, thermistors and dock fans",
                         "One USB path to the host"))
    elif layout.get("own"):
        lines.append(row(str(num_boards), "Own heater boards",
                         "USB; named in the boards file",
                         "One USB path per board"))
    else:
        lines.append(row(str(num_boards),
                         "Mellow Fly Micro 4 heater board (RP2040)",
                         "USB; two heater outputs each",
                         "One per pair of hotends; one USB path per board"))
    if num_boards > 1:
        lines.append(row("1", "USB 2.0 hub",
                         "Powered recommended, one host port",
                         "One USB cable per heater board to the hub"))
    lines.append(row(str(num_boards + (1 if num_boards > 1 else 0)),
                     "USB cable, data",
                     "USB-A to USB-C, 0.5-1.5 m, not charge-only",
                     "Heater board to the host" if num_boards == 1
                     else "One per heater board plus one to the host"))
    if choice == "hydra":
        lines.append(row("1", "Fuse, 5 A time-delay",
                         "Heater board 24 V branch",
                         "Factory fuse on the Hydra; 14-16 AWG wire"))
    elif layout.get("own"):
        lines.append(row("As needed", "Fuse, per board",
                         "Own heater board 24 V branch",
                         "Size for your board and heaters"))
    else:
        lines.append(row(str(num_boards), "Fuse, 7.5 A or 10 A",
                         "One 24 V branch per Micro 4 board",
                         "16 AWG wire; fuse close to the 24 V busbar"))
    lines.append(row("1 set",
                     "24 V distribution block or busbar (+24 V and -24 V)",
                     "At least 40 A, 8-12 positions",
                     "One fused branch per heater board; ground star point "
                     "at the PSU negative"))
    lines.append(row("1",
                     "24 V PSU for the heater boards, or a larger shared 24 V "
                     "PSU",
                     "240 W / 10 A (Hydra) or 360 W / 15 A (four Micro 4 "
                     "boards, two boards at a time); main fuse 10 A or 15 A",
                     "Sized from the fuse and scheduler ceiling, not the "
                     "445 W nameplate. Printer-side PSU in the generator "
                     "section does not include this load"))
    lines.append(row(str(tools), "Dock axial fan, 24 V",
                     "About 0.08 A each",
                     "Heater board FAN outputs (Hydra: 5 V or 24 V selector; "
                     "Micro 4: 24 V on FAN0/FAN1)"))
    lines.append(row("1 each", "SK6812 dock LED",
                     "5 V logic, heater board LED outputs",
                     "One per Hydra output; 2-4 per Micro 4 board"))
    if board != "none":
        lines.append(row("1", "Mellow Fly Tool-Lite CAN board (RP2040)",
                         "CAN carriage board, 12-24 V input",
                         "24 V from a fused 3 A branch or a UTOC-1; two "
                         "120 ohm terminators (see printer side section)"))
    lines.extend([
        "",
        "## Heater-board wiring",
        "",
        "- 24 V: each heater board 24 V input from its own fused branch on "
        "the 24 V busbar. Do not daisy chain boards.",
        "- USB: one data cable per heater board to the host{}. Each board is "
        "a USB device; there is no CAN on the heater boards.".format(
            " through the USB 2.0 hub" if num_boards > 1 else ""),
        "- Hotend heaters and tool thermistors: wire the eight heater and "
        "thermistor outputs from the board pin map ({}).".format(page),
        "- Dock fans: heater board FAN outputs. Dock LEDs: heater board LED "
        "outputs on the 5 V logic side.",
    ])
    if board != "none":
        lines.append(
            "- Carriage (Tool-Lite): CANH/CANL to the USB-to-CAN adapter or "
            "the mainboard's native CAN port; 24 V from its own fused 3 A "
            "branch (18-20 AWG) or from a UTOC-1. Two 120 ohm terminators, "
            "one at each end of the link.")
    else:
        lines.append(
            "- Carriage (direct wiring): the extruder stepper, toolhead fans "
            "and Z probe run to mainboard pins. The pins are in the generated "
            "printer.cfg and the printer side pinout above.")
    lines.extend([
        "",
        "## References",
        "",
        "- [yudx-klipper Wiring and power]({})".format(YUDX_WIRING_URL),
        "- [Heater board pin map and fuse]({})".format(page),
        "- [YUDX Klipper Config Gen (printer side)]({})".format(
            GENERATOR_REPO_URL),
    ])
    return lines


def write_wiring_bom(out, args):
    """Write the combined WIRING_AND_BOM.md: printer side + toolchanger side."""
    parts = [
        "# Wiring and Bill of Materials",
        "",
        "YUDX toolchanger build. This file has two parts:",
        "",
        "- **Printer side** from yudx-klipper-config-gen: mainboard pinout, "
        "24 V and 48 V supplies, bed, fuses and mains AC distribution.",
        "- **Toolchanger side** from yudx-klipper: heater boards, their 24 V "
        "fuses and branches, dock fans and the PSU and grounding rules.",
        "",
    ]
    printer = getattr(args, "wiring_bom", None)
    if printer:
        parts.extend([
            "Printer side source: `{}`.".format(printer),
            "",
            "# Printer side (yudx-klipper-config-gen)",
            "",
            demote_headings(printer.read_text(encoding="utf-8").strip()),
            "",
        ])
    else:
        parts.extend([
            "**Printer side not included yet.** Generate the bundle with "
            "yudx-klipper-config-gen, then run this script again with "
            "`--from-config <bundle>/manifest.json` or "
            "`--wiring-and-bom <bundle>/WIRING_AND_BOM.md` so the printer "
            "side (mainboard, bed, supplies, mains distribution) is added "
            "here.",
            "",
        ])
    parts.extend(toolchanger_wiring_lines(args))
    path = out / WIRING_BOM_NAME
    path.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")
    return path


def write_snippet(out, folder):
    """The one include line, named for this copy's folder.

    A .txt on purpose: a .cfg here would be matched by the wildcard in the very
    line it holds, and Klipper would stop on a recursive include.
    """
    text = (
        "# Add this line to printer.cfg, or to a file printer.cfg includes.\n"
        "# The [mcu] sections are already in {0}/00_config.cfg: do not add them again.\n"
        "\n"
        "[include {0}/*.cfg]\n"
        "\n"
        "# If printer.cfg already has [save_variables], delete the one in\n"
        "# {0}/00_config.cfg instead of keeping two.\n"
        "#\n"
        "# Optional files live in optional/ and are not matched by the wildcard.\n"
        "# Copy one into {0}/ with a .cfg extension to turn it on, for example\n"
        "# 07_recovery.cfg. Enable only one of 07_recovery.cfg and pause_resume.cfg.\n"
        "#\n"
        "# For a Z probe on the bed: [stepper_z] endstop_pin: probe:z_virtual_endstop\n"
    ).format(folder)
    (out / SNIPPET_NAME).write_text(text, encoding="utf-8")


def write_build_sheet(out, args, style, remaining, argv):
    """One ordered page for the builder, generated from what this run wrote."""
    missing = sorted({name for _, _, name in remaining})
    board = args.board
    lines = []
    add = lines.append
    title = "YUDX {}-tool changer - build sheet".format(args.tools)
    add(title)
    add("=" * len(title))
    add("")
    add("Generated for this copy. Everything below refers to the files in this folder.")
    add("")
    add("Machine")
    add("  printer: {}".format(getattr(args, "machine_name", args.printer) or "custom"))
    if getattr(args, "dock_direction", None):
        add("  dock direction: {}".format(args.dock_direction))
    toolchanger = getattr(args, "toolchanger", None) or {}
    if toolchanger:
        add("  toolchanger settings: " + ", ".join(
            "{} {}".format(name, write_number(value))
            for name, value in sorted(toolchanger.items())))
    add("  kinematics: {}   dock style: {}   dock mount: {}".format(
        args.kinematics or "corexy", style or "not set", args.dock_mount))
    add("  XY drive: {} ({} motors)   build area: {}".format(
        args.xy_drive.upper(), 4 if args.xy_drive == "awd" else 2,
        size_label(args) or "not given"))
    hydra = getattr(args, "heater_board", "hydra") == "hydra"
    add("  build: {}".format(build_label(board, getattr(
        args, "heater_board", "hydra"))))
    add("  carriage: {}".format(board))
    add("  toolhead board: {}   heater boards: USB".format(
        toolhead_description(board)))
    layout = layouts.layout_for(getattr(args, "heater_board", "hydra"))
    add("  rear heater boards: {} - {}".format(layout["name"], layout["page"]))
    add("  wiring and BOM: {}{}".format(
        WIRING_BOM_NAME,
        " (printer side from yudx-klipper-config-gen)"
        if getattr(args, "wiring_bom", None)
        else " (toolchanger side only; add a yudx-klipper-config-gen bundle "
             "for the printer side)"))
    if not hydra:
        add("    on USB through one hub: one cable per board to the "
            "hub, one short cable to the host")
        add("    each path from 'ls /dev/serial/by-id/' "
            "(usb-Klipper_rp2040_...-if00); never /dev/ttyACM0, whose "
            "number changes when a board is plugged in")
        add("    one [mcu] block per board, each with its own ID blank:")
        for name, blank in zip(layout["boards"],
                               layouts.rear_id_names(layout)):
            add("      {}: __{}__".format(name, blank))
    add("  tools: {}   firmware builds: {}   CAN adapter: {}".format(
        args.tools, firmware_count(board), adapter_note(board)))
    add("  XY layout: AB and AWD take the same copy; nothing here changes the "
        "X/Y motors, drivers, carriages or endstops")
    if getattr(args, "wiring_note", None):
        add("  wiring: {}".format(args.wiring_note))
    fans = int(getattr(args, "part_fans", 1))
    add("  part cooling: {}".format(
        "two outputs, same speed (multi_pin part_fans)" if fans >= 2
        else "one output - wire the two blowers in parallel"))
    note = part_fan_note(args)
    if note:
        add("    check: " + note)
    detected = getattr(args, "detected", None)
    if detected:
        add("")
        add("Detected from your config")
        add("  read: {} ({} file(s)){}".format(
            detected.get("source", "?"), len(detected.get("files", [])),
            " - bundle manifest" if detected.get("kind") == "manifest" else ""))
        if detected.get("note"):
            add("  note: {}".format(detected["note"]))
        add("  XY drive: {} ({} motors)   Z motors: {}".format(
            detected.get("xy_drive", "?"), detected.get("xy_motors", "?"),
            detected.get("z_motors", "?")))
        removed = detected.get("removed") or []
        add("  replaced by the changer: {}".format(
            ", ".join("[{}]".format(name) for name in removed)
            if removed else "nothing (no stock toolhead board found)"))
        useful = detected.get("toolhead_pins") or {}
        if useful:
            add("  pins that name another board: {}".format(
                ", ".join("{}={}".format(key, value)
                          for key, value in sorted(useful.items()))))
        add("  kept as it is: every stepper, carriage and endstop")
        suggested = detected.get("suggested_pins") or {}
        if suggested:
            add("")
            add("Pins this machine already uses, now free (check them before use)")
            for name, value in sorted(suggested.items()):
                add("  --pin {}={}".format(name, value))
        settings = detected.get("settings") or {}
        kept = getattr(args, "kept", None) or {}
        held = getattr(args, "held", None) or {}
        if settings or kept:
            add("")
            add("Values your config already set")
            if kept:
                add("  kept in this copy: " + ", ".join(
                    "{} {}".format(option, write_number(value))
                    for option, value in sorted(kept.items())))
            for option, (wanted, have) in sorted(held.items()):
                if option in HELD_REASON:
                    add("  {} {} stayed {} - {}".format(
                        option, write_number(wanted), write_number(have),
                        HELD_REASON[option]))
                    continue
                add("  {} {} stayed {} - a looser limit is not carried; use "
                    "--set {}={} if the toolhead is rated for it".format(
                        option, write_number(wanted), write_number(have),
                        option, write_number(wanted)))
            for entry in sorted(settings.values(), key=lambda item: item["option"]):
                if entry["policy"] in ("carry", "cap"):
                    continue
                add("  {} {} - {} ({})".format(
                    entry["option"], entry["text"],
                    SHEET_POLICY.get(entry["policy"], "not carried"),
                    entry["section"]))
    add("")
    add("Dock row")
    add("  T0 centre: X{} Y{}   pitch: X{} Y{}   mount: {}".format(
        args.dock_x, args.dock_y, args.pitch, args.pitch_y, args.dock_mount))
    if getattr(args, "fit", None):
        add("  fit: " + args.fit)
    elif (getattr(args, "detected", None) or {}).get("x_travel"):
        add("  fit: inside this machine's X travel ({} mm)".format(
            (getattr(args, "detected", None) or {})["x_travel"]))
    else:
        add("  fit: not checked - no X travel in the source config; pass "
            "--travel-x <mm> or measure the dock row by hand")
    if args.dock_mount == "flying_gantry":
        add("  height: not used, the docks ride the gantry and travel with it in Z")
    elif args.dock_z is None:
        add("  height: unset, and this mount needs one: SET_DOCK_ROW Z=.. sets it")
    else:
        add("  height: {}".format(args.dock_z))
    add("")
    add("Power and fusing")
    board_choice = getattr(args, "heater_board", "hydra")
    hydra = board_choice == "hydra"
    micro4 = board_choice == "micro4"
    if hydra:
        add("  Board: Pulsar3D Hydra (STM32F446) - one board, all 8 heaters")
        add("  Fuse: 5A time-delay (factory, factory-installed) shared by all 8 heaters")
        add("  Max simultaneous heaters: 2 at once (scheduler-enforced, ~96W)")
        add("  Max all-at-once: 8 heaters = ~384W (16A at 24V) - exceeds fuse, do not attempt")
        add("  Heater budget: 120W shared across all heaters (_TCH_HEAT_TICK scheduler)")
        add("  Board input limit: 20.5A at 24V per Pulsar3D spec")
        add("  CAN header: EMPTY - do not wire anything to it")
        add("")
    else:
        layout = layouts.layout_for(getattr(args, "heater_board", "hydra"))
        num_boards = len(layout["boards"])
        if layout.get("own"):
            add("  Boards: {} own heater board(s), USB, named in your --own-boards file".format(num_boards))
            add("  Fuse: size each board's 24V branch fuse for your board and heaters (not set by this package)")
            add("  Max simultaneous heaters: 2 at once across ALL boards (scheduler-enforced)")
            add("  Max per board: check your board's heater output rating against its branch fuse")
            add("  Max all-at-once: 8 heaters = ~384W (16A at 24V) - never run all 8 outside the scheduler")
            add("  Heater budget: 100W soft / 115W hard across all heaters (_TCH_HEAT_TICK scheduler)")
        else:
            add("  Boards: {} Fly Micro-4 (RP2040), USB, one per pair of hotends".format(num_boards))
            add("  Fuse: 7.5A or 10A per board branch (one fuse per board, not shared)")
            add("  Max simultaneous heaters: 4 - two Micro 4 boards (four heaters) at a time (scheduler max_ramping 4)")
            add("  Max per board: 2 heaters = ~96W (4A at 24V) - within 7.5A/10A fuse")
            add("  Heater ceiling: four heaters ramping = ~192W (8A at 24V); do not run all 8 outside the scheduler")
            add("  Heater budget: 200W soft / 220W hard for all heaters (_TCH_HEAT_TICK scheduler)")
        add("  USB: one path per board{}".format(
            ", one USB 2.0 hub recommended" if num_boards > 1 else ""))
        add("")
    board = getattr(args, "board", "tool-lite")
    if board != "none":
        add("  Carriage board: Fly Tool-Lite CAN (RP2040)")
        add("  Fuse: 3A (18-20 AWG)")
        add("  Communication: CAN bus, RX gpio1 / TX gpio0, 1000000 baud")
        add("  Termination: 120Ω at BOTH physical ends (adapter + Tool-Lite)")
        add("  Power: 12-24V input on VIN+/VIN-")
        add("  Power source: UTOC-1 KF128 #1 or separate fused 24V branch")
        add("")
    add("Heater nameplate (all 8 hotends at once): ~384W (16A at 24V) - reference only, not the PSU size")
    if micro4:
        add("Typical concurrent draw (two boards at a time, max_ramping 4):")
        add("  up to ~192W heater draw (8A at 24V); ~280W total with fans and Tool-Lite (11.7A)")
    else:
        add("Typical concurrent draw (scheduler limits to 2 heaters ramping): ~96W (4A at 24V)")
    add("Bounded YUDX draw at 24V{}: ~182W (Hydra) or ~280W (Micro 4, two boards at a time)".format(
        " with Tool-Lite" if board != "none" else ""))
    add("")
    add("PSU sizing guide (size from the fuse and scheduler ceiling, not the nameplate):")
    add("  Hydra: add 240W / 10A at 24V for the YUDX heater board (5A shared heater fuse)")
    add("  Four Micro 4 boards (two boards at a time): add 360W / 15A at 24V")
    add("  New build with one shared 24V PSU: add mainboard, motors and frame fans (~50-100W);")
    add("  add the bed heater (200-300W) if the bed is on 24V")
    add("  Retrofit: feed from existing PSU if spare 24V capacity (10A Hydra / 15A Micro 4),")
    add("          otherwise add the dedicated 24V PSU for the heater boards")
    add("  Mains circuit: 15A at 120V; 360W DC is about 3.5A at 120V AC. Use 20A for a")
    add("  1000W AC bed plus a 600W chamber heater. At 230V, a 10A/16A circuit is enough.")
    add("")
    if getattr(args, "reused", None) or getattr(args, "from_board", None):
        add("Filled for you, check them once")
        if args.reused:
            add("  from your old config ({})".format(
                (getattr(args, "detected", None) or {}).get("source", "your config")))
            for name, value in sorted(args.reused.items()):
                add("    {}={}".format(name, value))
            add("    these are the pins the stock toolhead used; the sections that "
                "used them are the ones the changer replaces")
        if args.from_board:
            table = args.mainboard or (
                "tool_lite" if args.board == "tool-lite" else args.board)
            add("  from the {} pin table (machines/boards.json)".format(table))
            for name, value in sorted(args.from_board.items()):
                add("    {}={}".format(name, value))
            add("    {}".format((BOARDS.get(table) or {}).get("source", "")))
        add("")
    if (getattr(args, "board", None) == "none"
            and getattr(args, "xy_drive", None) == "awd"
            and (BOARDS.get(args.mainboard or "") or {}).get("awd_reuses_e")):
        add("")
        add("AWD direct wiring on this board reuses the E socket for the second X")
        add("and Y motors, so the four E pins ({}) were left blank: the socket is")
        add("busy. Fit a Fly Tool-Lite carriage board (--build b) to drive the")
        add("extruder, or pass --pin E_STEP_PIN=<pin> --pin E_DIR_PIN=<pin> --pin")
        add("E_ENABLE_PIN=<pin> --pin E_UART_PIN=<pin> with pins you have verified")
        add("against this board's pinout. Explicit --pin values still win."
              .format(", ".join(E_PINS)))
    add("Fill these in before starting Klipper")
    if missing:
        for name in missing:
            add("  " + name)
        add("")
        add("  Then run the same command again with --force and one --pin per placeholder:")
        add("    --pin NAME=<value>   for each name above")
    else:
        add("  nothing left: this copy has no placeholders")
    # `missing` already holds the full __NAME__ token, so wrapping it again
    # printed ____NAME____ in every build sheet.
    tokens = [name if name.startswith("__") else "__{}__".format(name)
              for name in missing]
    if tokens:
        add("")
        add("What each blank is, and how to find it")
        for token in sorted(tokens):
            entry = guide_for(token)
            if not entry:
                continue
            add("  {}".format(token))
            add("    what:  {}".format(entry[0]))
            add("    why:   {}".format(entry[1]))
            add("    find:  {}".format(entry[2]))
            add("    read:  {}".format(entry[3]))
    gaps = sheet_gaps(args, style)
    if gaps:
        add("")
        add("Facts this run had to guess, and how to settle each")
        for label, entry in gaps:
            add("  {}: {}".format(label, entry[0]))
            add("    find:  {}".format(entry[1]))
            add("    read:  {}".format(entry[2]))
    folder = getattr(args, "folder", None) or FOLDER_NAME
    add("")
    add("Then, in this order")
    add("  1. Copy this folder to ~/printer_data/config/{}/ on the host.".format(folder))
    add("  2. In the converted copy (or your printer.cfg for a new build) keep")
    add("     [include {}/*.cfg]. convert_config.py already adds it to a converted".format(folder))
    add("     copy; add it by hand only for a new build.")
    add("  3. FIRMWARE_RESTART. Fix every 'Toolchanger: Error:' line before going on.")
    add("  4. Measure and save the row: SET_DOCK_ROW X=.. Y=.. PITCH=..")
    add("     (add Z=.. for frame-mounted docks; skip it for flying_gantry)")
    add("     (Start here step 7: https://github.com/CNCTrix/yudx-klipper/blob/main/"
        "docs/getting-started-step-07.md)")
    add("      - the numbers come off your machine, not this file)")
    add("  5. TEST_DOCK TOOL=0 DRY=1, then CHANGE_TOOL TOOL=1 with cold hotends")
    add("     (Start here step 9).")
    add("  6. Calibrate nozzle offsets and wipers (Start here step 7 and")
    add("     docs/offset-calibration.md), verify the values (step 8), then the")
    add("     heating check (Start here step 10).")
    add("")
    # Echo the run that wrote the sheet, with the carriage board under the one
    # name this package offers, so the sheet never shows a second spelling.
    shown = list(argv or [])
    for i, item in enumerate(shown[:-1]):
        if item == "--toolhead-board":
            shown[i + 1] = normalise_toolhead_board(shown[i + 1])
    add("The run that wrote this sheet:")
    add("  python configure.py " + " ".join(shown) if shown
        else "  (called with defaults)")
    path = Path(out) / SHEET_NAME
    path.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
    return path


def print_builds():
    print("The two builds from docs/start.md")
    print("")
    for letter in ("a", "b"):
        board, label = BUILDS[letter]
        print("  {}   toolhead board: {:<9}  {}".format(
            letter.upper(), board, label))
    print("")
    print("--toolhead-board none|tool-lite picks the same two answers directly.")
    print("Every heater board is on USB: one Hydra, four Micro 4, or your own.")
    print("`tool-lite` is Mellow's Fly Tool-Lite CAN; the older names can and")
    print("flylite mean the same board. A Tool-Lite needs one USB-to-CAN adapter")
    print("(U2C or UTOC-1), or the mainboard's own CAN port.")


def run_wizard(args):
    """Ask the build questions. Enter keeps the value in brackets."""
    if not sys.stdin.isatty():
        raise SystemExit("--wizard needs an interactive terminal; pass the flags "
                         "instead (python configure.py --help)")

    def ask(prompt, default):
        # flush: a prompt with no newline sits in the buffer, so the terminal
        # shows nothing until the answer arrives and the user types blind.
        print("{} [{}]: ".format(prompt, default), end="", flush=True)
        reply = sys.stdin.readline().strip()
        return reply or str(default)

    print("YUDX build wizard - a few answers, then one folder.")
    print("")
    args.machine_name = args.printer or "custom"
    if not args.kinematics:
        motion = ask("motion: corexy or monolith", "corexy").lower()
        if motion not in KINEMATICS:
            raise SystemExit("Motion must be corexy or monolith, got {!r}"
                             .format(motion))
        args.kinematics = motion
    drive = ask("XY motors: ab (two) or awd (four)",
                args.xy_drive or "ab").lower()
    if drive not in XY_DRIVES:
        raise SystemExit("XY motors must be ab or awd, got {!r}".format(drive))
    args.xy_drive = drive
    if not (args.travel_x and args.travel_y):
        args.travel_x, args.travel_y = parse_size(
            ask("build area XxY in mm", "350x350"))
    style = ask("docks: gantry (ride the Z gantry) or fixed (moving Z bed)",
                args.dock_style or "gantry").lower()
    if style not in DOCK_STYLES:
        raise SystemExit("Dock style must be gantry or fixed, got {!r}"
                         .format(style))
    args.dock_style = style
    print("")
    print("Mainboards with a pin table (for direct wiring; leave blank for none;")
    print("build B fills the Tool-Lite pins automatically):")
    print(board_menu())
    board_name = ask("mainboard", args.mainboard or "leave blank")
    if board_name.lower() in ("", "none", "no", "blank", "leave blank", "-"):
        args.mainboard = None
    else:
        args.mainboard = board_key(board_name)
    args.board_unknown = bool(args.mainboard) and args.mainboard not in BOARDS
    # The board decides what the default answer to the wiring question is: the
    # changer's own pins sit on a mainboard (build A) or on the carriage board
    # (build B), so Enter twice on a listed shape and a table board is a
    # finished copy.
    default_build = args.build or (
        "a" if (BOARDS.get(args.mainboard) or {}).get("role") == "mainboard"
        else "b")
    build = ask("wiring: A direct (nothing on the carriage), B Fly Tool-Lite "
                "CAN on the carriage", default_build).lower()
    if build not in BUILDS:
        raise SystemExit("Build must be one of {}, got {!r}".format(
            ", ".join(letter.upper() for letter in BUILDS), build))
    args.build = build
    board = BUILDS[build][0]
    wanted = [("Hydra", "USB path (ls /dev/serial/by-id/)")]
    if board != "none":
        wanted.append(("toolhead board", "CAN UUID (canbus_query.py can0)"))
    for name, description in wanted:
        current = args.hydra if name == "Hydra" else args.toolhead
        value = ask("{} {}".format(name, description),
                    "leave blank" if str(current).startswith("__") else current)
        if value != "leave blank":
            if name == "Hydra":
                args.hydra = value
            else:
                args.toolhead = value
    if args.out is None:
        args.out = Path(ask("output folder", "~/yudx-build")).expanduser()
    print("")
    return args


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path,
                        help="directory to write the finished copy into")
    parser.add_argument("--folder", metavar="NAME", default=None,
                        type=folder_name,
                        help="the folder the finished copy is installed in, and the "
                             "name in the one include line printer.cfg gets. "
                             "Default: toolchanger, or the folder the intake "
                             "recorded in machine.json for --from-config. Use yudx "
                             "to keep the package in ~/printer_data/config/yudx/; "
                             "pass the same NAME to convert_config.py and "
                             "inspect_config.py")
    parser.add_argument(
        "--heater-board", choices=layouts.HEATER_BOARDS, default="hydra",
        help="what heats the eight hotends: hydra (default, one board), "
             "micro4 (four boards), own (your own boards, named in "
             "--own-boards)")
    parser.add_argument("--own-boards", metavar="PATH", default=None,
                        help="with --heater-board own: a JSON file naming your "
                             "heater boards and the heater, thermistor and dock "
                             "fan pin of each tool on them. "
                             "mcu/own-example.json is a working example")
    parser.add_argument("--hydra", default="__HYDRA_USB_ID__",
                        help="the Hydra's USB path, from ls /dev/serial/by-id/ "
                             "(the whole path: never /dev/ttyACM0)")
    parser.add_argument("--toolhead", default="__TOOLHEAD_CAN_UUID__",
                        help="the Fly Tool-Lite's 12-character CAN UUID, from "
                             "canbus_query.py can0")
    parser.add_argument("--tools", type=int, default=8,
                        help="number of tools, 1..8 (default 8). Tool files above "
                             "the count are not copied, so a 3-tool machine gets no "
                             "[extruder3..7] and no T3..T7")
    parser.add_argument("--dock-x", type=float, default=10.0,
                        help="X of the T0 dock centre (default 10)")
    parser.add_argument("--dock-y", type=float, default=0.0,
                        help="Y of the T0 dock centre (default 0)")
    parser.add_argument("--printer", default=None, metavar="NAME",
                        help="a name for your machine, written on the build sheet "
                             "only (default: 'custom'). It "
                             "chooses nothing: motion, XY motors and build area come "
                             "from --kinematics, --xy-drive, --size, "
                             "--from-config or --wizard")
    parser.add_argument("--mainboard", metavar="NAME",
                        help="a mainboard with a pin table (19 boards from "
                             "yudx-klipper-config-gen, including Octopus, Manta "
                             "M8P, Spider, Kraken, Leviathan, Monster8, Super8, "
                             "Flyboard and Octopus Max EZ) or tool-lite. "
                             "On direct wiring it fills the seven changer pins; "
                             "build B fills the Tool-Lite pins automatically. Any "
                             "name is accepted; one without a table fills nothing "
                             "and says so. Tables: " + ", ".join(BOARDS))
    parser.add_argument("--list-mainboards", action="store_true",
                        help="print the board pin tables and where they come from")
    parser.add_argument("--kinematics", choices=KINEMATICS,
                        help="corexy (AB, two XY motors, or AWD, four) or "
                             "monolith (Monolith Gantry family; your own printer.cfg "
                             "keeps its Klipper kinematics). Those are the motions "
                             "this package adapts")
    parser.add_argument("--dock-style", choices=tuple(DOCK_STYLES),
                        help="gantry (docks ride the gantry that moves in Z) or "
                             "fixed (fixed gantry, bed moves in Z). --dock-mount "
                             "wins when both are given")
    parser.add_argument("--dock-mount", default=None,
                        choices=("flying_gantry", "fixed_gantry", "frame_front_top"),
                        help="where the docks are bolted: flying_gantry rides on the "
                             "moving gantry, fixed_gantry is a fixed-gantry printer "
                             "with a moving Z bed, frame_front_top hangs them on the "
                             "front of the frame. Omitted: from --dock-style, "
                             "else frame_front_top")
    parser.add_argument("--dock-z", type=float, default=None,
                        help="dock height (Z) in mm; one value for the row. "
                             "Ignored for --dock-mount flying_gantry. Without it "
                             "a frame-mounted copy loads but tool changes are "
                             "refused until SET_DOCK_ROW Z=... is run")
    parser.add_argument("--part-fans", type=int, choices=(1, 2), default=1,
                        help="part-cooling outputs: 1 (default) for two blowers "
                             "wired in parallel to one output, or 2 for two "
                             "outputs driven at the same speed by [multi_pin]. "
                             "Two outputs need two free fan sockets on the same board")
    parser.add_argument("--pitch", type=float, default=40.0,
                        help="dock spacing along X (default 40; measure your row)")
    parser.add_argument("--pitch-y", type=float, default=0.0,
                        help="dock spacing along Y (default 0)")
    parser.add_argument("--dock-direction", type=str.upper,
                        choices=("X+", "X-", "Y+", "Y-"), default=None,
                        help="the direction the toolhead moves to enter a dock: "
                             "X+, X-, Y+ or Y- (sets variable_dock_direction). It "
                             "is the push into the dock, not the way the docks "
                             "are laid out: set the row with --dock-x, --dock-y, "
                             "--pitch and --pitch-y. Omitted: leaves the shipped Y+")
    for name, _, _, flag, help_text in TOOLCHANGER_SETTINGS:
        parser.add_argument(
            flag, dest=name, type=float, default=None, metavar="VALUE",
            help=help_text + "; sets variable_{}. Omitted: keeps the shipped "
                 "default. Explicit flags win over --set and profile presets"
                 .format(name))
    parser.add_argument("--pin", action="append", metavar="NAME=VALUE",
                        help="fill __NAME__ with VALUE, e.g. --pin PROBE_PIN=PA3. "
                             "Give the pin without an MCU prefix: the wiring adds "
                             "it (toolhead board) or drops it (direct wiring, "
                             "where the pin is a mainboard pin)")
    parser.add_argument("--set", action="append", metavar="NAME=VALUE",
                        default=None,
                        help="set a value the copy shares with your own config, "
                             "for example --set max_temp=300, "
                             "--set nozzle_diameter=0.6 or "
                             "--set hotend_fan_on_temp=55. Known: "
                             + ", ".join(sorted(
                                 list(SETTING_OPTIONS) + list(TOOLCHANGER_DEFAULTS)))
                             + ". Pins use --pin")
    parser.add_argument("--force", action="store_true",
                        help="overwrite --out if it already exists")
    parser.add_argument("--build", type=str.lower, choices=tuple(BUILDS),
                        help="a wiring build from docs/start.md: a (nothing on "
                             "the carriage: the extruder, fans and probe go to "
                             "the mainboard), b (the Fly Tool-Lite CAN on the "
                             "carriage). Every heater board is on USB either way")
    parser.add_argument("--toolhead-board", type=normalise_toolhead_board,
                        choices=tuple(TOOLHEAD_BOARDS),
                        help="what sits on the carriage: none (the extruder, "
                             "fans and probe wired to the mainboard) or tool-lite "
                             "(the Mellow Fly Tool-Lite CAN, the only CAN board "
                             "this package supports, reached through a "
                             "USB-to-CAN adapter or the mainboard's CAN port). "
                             "Wins over --build")
    parser.add_argument("--list-builds", action="store_true",
                        help="print the two builds and what each one needs, "
                             "then exit")
    parser.add_argument("--wizard", action="store_true",
                        help="ask the build questions on this terminal, then run")
    parser.add_argument("--travel-x", type=float, metavar="MM",
                        help="X travel in mm. Stock configs often comment out every "
                             "position_max, so without this the dock-row fit is skipped")
    parser.add_argument("--travel-y", type=float, metavar="MM",
                        help="Y travel in mm, for the same reason as --travel-x")
    parser.add_argument("--size", metavar="XxY",
                        help="the build area as two numbers, e.g. --size 350x350. "
                             "Sets the travel used to check the dock row; a third "
                             "number for Z is accepted and not used")
    parser.add_argument("--xy-drive", choices=XY_DRIVES, default=None,
                        help="ab (two XY motors) or awd (four). It changes nothing "
                             "in the copy - both take the same package - and it is "
                             "recorded on the build sheet, which is what a custom "
                             "build has instead of a preset")
    parser.add_argument("--from-config", metavar="PATH",
                        help="machine.json (or the folder holding it) written by "
                             "Printer Config Converter/inspect_config.py: fills "
                             "kinematics and dock style from the printer's own "
                             "config. A bundle manifest.json (or a generator "
                             "bundle folder) also fills the carriage wiring and "
                             "brings its WIRING_AND_BOM.md. Explicit flags win")
    parser.add_argument("--wiring-and-bom", metavar="PATH",
                        help="WIRING_AND_BOM.md from a yudx-klipper-config-gen "
                             "bundle (or its folder or manifest.json): writes one "
                             "combined WIRING_AND_BOM.md with the printer side "
                             "and the toolchanger side into --out. A bundle "
                             "passed to --from-config is found automatically")
    args = parser.parse_args(argv)
    if args.heater_board != "own":
        # One run must not reuse the board list of the run before it.
        layouts.reset_own_layout()
    if args.heater_board == "own":
        if not args.own_boards:
            print("--heater-board own: this installer cannot write your heater "
                  "pins, because it does not know your boards. Copy the "
                  "toolchanger/ folder, follow mcu/README.md for the [mcu] "
                  "blocks, and set each extruder heater_pin, sensor_pin and dock "
                  "fan pin yourself. For one of the two documented layouts "
                  "pass hydra or micro4. Name your boards and pins in a file "
                  "and pass --own-boards FILE; mcu/own-example.json is one.",
                  file=sys.stderr)
            return 2
        try:
            layouts.use_own_layout(
                layouts.load_own_layout(args.own_boards, args.tools))
        except ValueError as exc:
            print("--own-boards {}: {}".format(args.own_boards, exc),
                  file=sys.stderr)
            return 2
    args.toolhead_board = normalise_toolhead_board(args.toolhead_board)
    extra_args = list(sys.argv[1:] if argv is None else argv)

    if args.list_builds:
        print_builds()
        return 0
    if args.list_mainboards:
        print_boards()
        return 0
    args.mainboard = board_key(args.mainboard) or None
    if args.size:
        size = parse_size(args.size)
        args.travel_x = args.travel_x or size[0]
        args.travel_y = args.travel_y or size[1]
    if args.wizard:
        run_wizard(args)
    # After the wizard: --wizard sets the board itself, so whether the table has
    # it is only known once that question is answered.
    args.board_unknown = bool(args.mainboard) and args.mainboard not in BOARDS
    if args.out is None:
        parser.error("--out is required")

    args.detected = None
    if args.from_config:
        detection, detection_path = load_detection(args.from_config)
        if str(detection.get("verdict", "")).startswith("stop"):
            raise SystemExit("--from-config: {} ({}). Deal with that first, then run "
                             "this again.".format(detection["verdict"], detection_path))
        if detection.get("out_of_scope"):
            raise SystemExit("--from-config: {} ({}).".format(
                detection["out_of_scope"], detection_path))
        args.detected = detection
        # The intake names the folder the copy will be installed in (R135), so a
        # run that reads its machine.json builds under the same name. A --folder
        # given on this run wins.
        if not args.folder:
            args.folder = detected_folder(detection)
        if not args.kinematics and detection.get("kinematics") in KINEMATICS:
            args.kinematics = detection["kinematics"]
        if not args.dock_style and detection.get("dock_style") in DOCK_STYLES:
            args.dock_style = detection["dock_style"]
        if not args.dock_mount and detection.get("dock_mount") in DOCK_MOUNTS:
            args.dock_mount = detection["dock_mount"]
        # The build area decides the dock-row fit, so take it from the config or
        # the manifest too. A flag or --size given on this run still wins.
        for axis in ("x", "y"):
            value = detection.get("{}_travel".format(axis))
            flag = "travel_{}".format(axis)
            if not getattr(args, flag, None) and value:
                try:
                    setattr(args, flag, float(value))
                except (TypeError, ValueError):
                    pass
        # A manifest that states the wiring decides the build; a flag wins.
        if not (args.build or args.toolhead_board):
            if detection.get("toolhead_board") in TOOLHEAD_BOARDS:
                args.toolhead_board = normalise_toolhead_board(
                    detection["toolhead_board"])

    # The printer-side wiring and BOM comes from the generator bundle: a flag
    # wins, else the bundle passed to --from-config brings its sibling file.
    if getattr(args, "wiring_and_bom", None):
        args.wiring_bom = find_wiring_bom(args.wiring_and_bom)
    else:
        bundle_bom = (args.detected or {}).get("wiring_bom")
        args.wiring_bom = find_wiring_bom(bundle_bom) if bundle_bom else None

    # What sat on the carriage decides the build. A donor whose extruder, fans
    # and probe were wired straight to the mainboard is a direct-wiring machine:
    # there is no carriage board left to talk to.
    args.xy_drive = (args.xy_drive or (args.detected or {}).get("xy_drive"))
    args.xy_drive = args.xy_drive or "ab"
    args.folder = args.folder or FOLDER_NAME
    # The name is a label for the build sheet. The catalogue holds shape presets
    # only, never a complete machine config: motion, XY motors and build area
    # come from the flags, a profile, --from-config or the wizard.
    args.machine_name = args.printer or "custom"
    args.wiring_note = None
    reasons = (args.detected or {}).get("removed_reasons") or {}
    board_wired = sorted({text for text in reasons.values()
                          if "stock toolhead" in text})
    named = sorted((args.detected or {}).get("toolhead_pins") or {})
    suggested = set((args.detected or {}).get("suggested_pins") or {})
    mainboard_functions = {"E_STEP_PIN", "PART_FAN_PIN", "HOTEND_FAN_PIN"}
    if not (args.build or args.toolhead_board):
        if mainboard_functions <= suggested and not board_wired and not named:
            args.build = "a"
            args.wiring_note = (
                "the donor's extruder, part fan and hotend fan were wired straight "
                "to the mainboard and no pin names another board, so this is build "
                "A, direct wiring. Fitting a Fly Tool-Lite instead? Pass --build b")
        elif board_wired or named:
            boards = [name for name in (args.detected or {}).get("mcus") or []
                      if name != "mcu"]
            args.wiring_note = (
                "this machine keeps a carriage board ({}), so the copy is build B. "
                "If that board comes off and the extruder is wired to the "
                "mainboard, pass --build a".format(
                    ", ".join(boards) if boards
                    else "pins name a board defined elsewhere"))

    # Stock kit files list 250/300/350 and comment all three out, so the fit
    # check has nothing to read; the builder can state the size instead.
    for axis in ("x", "y"):
        given = getattr(args, "travel_" + axis, None)
        if given:
            args.detected = dict(args.detected or {})
            args.detected["{}_travel".format(axis)] = float(given)

    selected = BOARDS.get(args.mainboard) if args.mainboard else None
    if args.board_unknown:
        print("note: machines/boards.json has no table for {!r}, so no pin is "
              "filled from a board and the run continues. The changer asks for "
              "the same seven pins on every board; pass --pin for the ones the "
              "donor did not free, or add a table entry (docs/"
              "bring-your-own-config.md#any-mainboard-ab-or-awd)."
              .format(args.mainboard), file=sys.stderr)
        close = difflib.get_close_matches(args.mainboard, sorted(BOARDS), n=1)
        if close:
            print("      did you mean --mainboard {}? --list-mainboards prints "
                  "every table.".format(close[0]), file=sys.stderr)
    if selected and not (args.build or args.toolhead_board):
        # The table says what the board is: a mainboard means no carriage board.
        args.build = "a" if selected.get("role") == "mainboard" else "b"

    board = resolve_wiring(args)
    # Build B uses one known carriage board, so its seven pins come from the
    # Tool-Lite table without also naming it as the mainboard.
    if selected is None and not args.mainboard and board == "tool-lite":
        selected = BOARDS.get("tool_lite")
    align_id_placeholders(args, board)
    args.board = board

    if args.dock_style and args.dock_mount and DOCK_STYLES[args.dock_style] != args.dock_mount:
        print("note: --dock-mount {} overrides --dock-style {}".format(
            args.dock_mount, args.dock_style), file=sys.stderr)
    if args.dock_mount is None:
        args.dock_mount = (DOCK_STYLES.get(args.dock_style)
                           or "frame_front_top")

    print("machine: {} - {} XY motors, {} kinematics, dock mount {}".format(
        args.machine_name, args.xy_drive.upper(), args.kinematics or "corexy",
        args.dock_mount))
    if size_label(args):
        print("  build area: {}".format(size_label(args)))

    if not SOURCE.is_dir():
        raise SystemExit("Cannot find toolchanger/ next to configure.py")
    tool_files = len(sorted(SOURCE.glob("tool_*.cfg")))
    if args.tools < 1 or args.tools > tool_files:
        raise SystemExit("--tools must be 1..{}: this copy has {} tool files "
                         "(tool_0..tool_{})".format(
                             tool_files, tool_files, tool_files - 1))
    if args.pitch <= 0:
        raise SystemExit("--pitch is the spacing between docks and must be "
                         "greater than 0; got {}".format(args.pitch))

    # Everything is checked before --force replaces an existing copy, so a typo
    # cannot cost the builder the copy they already filled in.
    pins = {name: clean_pin(value) for name, value in parse_pins(args.pin).items()}
    known = available_placeholders(getattr(args, "heater_board", "hydra"))
    unknown = sorted(set(pins) - known)
    if unknown:
        raise SystemExit("Unknown --pin name(s): {}. Known names: {}".format(
            ", ".join(unknown), ", ".join(sorted(known))))
    known_now = set(known)
    args.reused, args.from_board = {}, {}
    # AWD on a board whose E socket is reused for the second X and Y motors:
    # the four shared-extruder pins must stay blank on direct wiring, because
    # that socket is busy with X1/Y1. Only a verified --pin or a Tool-Lite
    # carriage board can supply them.
    skip_e_pins = (
        board == "none"
        and args.xy_drive == "awd"
        and selected is not None
        and selected.get("awd_reuses_e")
    )
    # Donor suggested pins are unprefixed mainboard pins. They belong to
    # direct wiring only: a Tool-Lite copy must take its seven pins from the
    # tool_lite table, not put mainboard pins under the toolhead MCU.
    detected_pins = (args.detected or {}).get("suggested_pins") or {}
    if board == "none":
        for name, value in detected_pins.items():
            if skip_e_pins and name in E_PINS:
                continue
            if name in known_now and name not in pins and value:
                pins[name] = clean_pin(value)
                args.reused[name] = pins[name]
    # A board table fills the seven pins only for the board that carries
    # them: a mainboard table's pins are not valid on a carriage board, and
    # a carriage table's pins are not valid on the mainboard. Klipper stops
    # on the first such pin, so the table is skipped with a note instead.
    role = (selected or {}).get("role")
    table_fits = role == ("mainboard" if board == "none" else "carriage")
    if selected and not table_fits:
        print("note: the {} table lists {} pins, and this copy has {}. No pin "
              "was filled from it; pass --pin for the seven pins on that "
              "board, or change the wiring.".format(
                  args.mainboard, role or "board",
                  "no carriage board" if board == "none"
                  else "a carriage board"), file=sys.stderr)
    for name, value in ((selected or {}).get("pins") or {}).items():
        if skip_e_pins and name in E_PINS:
            continue
        if table_fits and name in known_now and name not in pins:
            pins[name] = clean_pin(value)
            args.from_board[name] = pins[name]
    if skip_e_pins:
        print(
            "warning: AWD direct wiring reuses this board's E socket for the "
            "second X and Y motors, so the four E pins ({}) stay blank on this "
            "copy. Fit a Fly Tool-Lite carriage board (--build b) to drive the "
            "extruder, or pass --pin E_STEP_PIN=<pin> etc. with pins you have "
            "verified against the board's pinout."
            .format(", ".join(E_PINS)), file=sys.stderr)
    parsed_settings = parse_settings(args.set)
    args.carried = carried_from(args.detected, parsed_settings)
    args.toolchanger = toolchanger_values(args, parsed_settings)
    args.kept, args.held = {}, {}
    check_ids(args, board)
    check_rear_ids(args, pins)

    # A layout with rear heater boards has no Hydra, so its ID blank is not
    # part of the copy and must not be reported as missing from it.
    rear = ["Hydra"] if getattr(args, "heater_board", "hydra") == "hydra" else []
    boards = rear if args.board == "none" else rear + ["toolhead"]
    stale = [name for name, value in
             (("Hydra", args.hydra), ("toolhead", args.toolhead))
             if name in boards and value.startswith("__")]
    if stale:
        print("warning: the {} ID placeholder is still in the copy; fill it in "
              "before starting Klipper".format("/".join(stale)), file=sys.stderr)

    out = check_output(args.out, args.force)
    if out.exists():
        if not args.force:
            raise SystemExit("{} already exists; pass --force to replace it".format(out))
        shutil.rmtree(out)
    out.mkdir(parents=True)

    remaining = []
    skipped = []
    pin_notes = []
    for src in sorted(SOURCE.glob("*.cfg")):
        match = TOOL_FILE.match(src.name)
        if match and int(match.group(1)) >= args.tools:
            # A 4-tool machine must not receive [extruder4..7] and T4..T7: they
            # heat Hydra outputs that have nothing on them and fail at start.
            skipped.append(src.name)
            continue
        text = src.read_text(encoding="utf-8")
        if src.name == "00_config.cfg":
            text = apply_config(text, args)
        text = apply_toolchanger_settings(
            text, src.name, getattr(args, "toolchanger", {}))
        if match:
            text = layouts.apply_tool_pins(
                text, getattr(args, "heater_board", "hydra"),
                int(match.group(1)))
        # The heater budget and the LED shape belong to the rear boards, so
        # every file is worded for the layout this copy is built for.
        text = layouts.relayout_heat(text, getattr(args, "heater_board", "hydra"))
        text = fill_placeholders(text, pins, pin_notes)
        text = apply_pin_scope(text, args.board)
        text = apply_carried(text, src.name, args.carried, args.kept, args.held)
        for line_no, line in enumerate(text.splitlines(), 1):
            for match in PLACEHOLDER.finditer(line.split("#", 1)[0]):
                remaining.append((src.name, line_no, match.group(0)))
        (out / src.name).write_text(text, encoding="utf-8")

    # The line printer.cfg needs, named for the folder this copy becomes.
    write_snippet(out, args.folder)
    # The combined wiring and bill of materials: printer side + toolchanger.
    wiring_path = write_wiring_bom(out, args)

    for note in pin_notes:
        print("warning: {}".format(note))
    print("Wrote {} files to {}".format(len(list(out.glob('*.cfg'))), out))
    if skipped:
        print("  not copied: {} (above --tools {})".format(
            ", ".join(skipped), args.tools))
    print("  printer: {}   carriage: {}   tools: {}   dock mount: {}   "
          "dock T0: X{} Y{} Z{}   pitch: X{} Y{}".format(
              getattr(args, "machine_name", args.printer), args.board,
              args.tools, args.dock_mount,
              args.dock_x, args.dock_y, dock_z_label(args),
              args.pitch, args.pitch_y))
    layout = layouts.layout_for(args.heater_board)
    print("  rear heater boards: {} on USB - {}".format(
        layout["name"], layout["page"]))
    print("  build: {}; toolhead board: {}; firmware builds: {}; CAN adapter: {}"
          .format(build_label(board, getattr(args, "heater_board", "hydra")),
                  toolhead_description(board),
                  firmware_count(board),
                  adapter_note(board)))
    if getattr(args, "wiring_note", None):
        print("  wiring: {}".format(args.wiring_note))
    args.fit = travel_problem(args)
    args.part_fan_note = part_fan_note(args)
    sheet = write_build_sheet(out, args, args.dock_style, remaining, extra_args)
    if args.part_fan_note:
        print("note: {}".format(args.part_fan_note), file=sys.stderr)
    print("  build sheet: {}".format(sheet))
    print("  wiring and BOM: {}".format(wiring_path))
    if args.kept:
        print("  kept from your config: {}".format(
            ", ".join("{} {}".format(option, write_number(value))
                      for option, value in sorted(args.kept.items()))))
    for option, (wanted, have) in sorted(args.held.items()):
        if option in HELD_REASON:
            print("  not carried: {} {} stays {} - {}".format(
                option, write_number(wanted), write_number(have),
                HELD_REASON[option]))
            continue
        print("  not carried: {} {} stays {} - a looser limit is not carried; "
              "--set {}={} if your toolhead is rated for it".format(
                  option, write_number(wanted), write_number(have),
                  option, write_number(wanted)), file=sys.stderr)
    if args.reused:
        print("  filled from your config: {}".format(
            ", ".join("{}={}".format(name, value)
                      for name, value in sorted(args.reused.items()))))
    if args.from_board:
        table = args.mainboard or (
            "tool_lite" if args.board == "tool-lite" else args.board)
        print("  filled from {}: {}".format(
            table,
            ", ".join("{}={}".format(name, value)
                      for name, value in sorted(args.from_board.items()))))
    if args.fit:
        print("warning: {}".format(args.fit), file=sys.stderr)
    if (args.detected or {}).get("source"):
        print("  detected: {} kinematics, dock style {}, XY {} ({} motors) from {}"
              .format(args.detected.get("kinematics"),
                      args.detected.get("dock_style") or "unknown",
                      args.detected.get("xy_drive"),
                      args.detected.get("xy_motors"),
                      args.detected.get("source")))
        if args.detected.get("note"):
            print("  note: {}".format(args.detected["note"]), file=sys.stderr)

    gaps = sheet_gaps(args, args.dock_style)
    if gaps:
        print("")
        print("Where this run had to guess (each one has a way to settle it):")
        for label, entry in gaps:
            print("  {}: {}".format(label, entry[0]))
            print("    find:  {}".format(entry[1]))
            print("    read:  {}".format(entry[2]))
    if remaining:
        print("")
        print("Still to fill by hand ({}):".format(len(remaining)))
        for name, line_no, token in remaining[:20]:
            print("  {:<16} line {:<4} {}".format(name, line_no, token))
        if len(remaining) > 20:
            print("  ... and {} more".format(len(remaining) - 20))
        print("")
        print("What each blank is, and how to find it:")
        for token in sorted({token for _, _, token in remaining}):
            entry = guide_for(token)
            if not entry:
                continue
            print("  {}".format(token))
            print_guide([token], prefix="    ")
        print("")
        print("Re-run with --pin NAME=VALUE for each one, then install.")
        print("The board IDs also have their own flags: --hydra <path> and "
              "--toolhead <uuid>.")
        return 2
    print("\nNo placeholders left. Copy this folder to "
          "~/printer_data/config/{0}/. A converted copy already has "
          "[include {0}/*.cfg]; add it to printer.cfg only for a new "
          "build.".format(args.folder))
    return 0


if __name__ == "__main__":
    sys.exit(main())

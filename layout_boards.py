"""The documented ways to heat the eight hotends, as data.

`hydra` is the shipped build: its pins are already written in toolchanger/,
so there is nothing to change. `micro4` names its four rear boards and, for
each tool, the heater, thermistor and dock fan pin. configure.py calls this
module and never guesses a pin.

The third answer, `own`, has no table in this file: the builder names the
boards and pins in a JSON file, and `load_own_layout` reads it.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEATER_BOARDS = ("hydra", "micro4", "own")

# One row per tool: board, heater pin, thermistor pin, dock fan pin. The
# Micro 4 boards take two hotends each with the same two pins, on four
# boards in one CAN daisy chain.
MICRO4_PINS = [
    ("HOTEND_1_2", "gpio20", "gpio28", "gpio16"),
    ("HOTEND_1_2", "gpio21", "gpio29", "gpio17"),
    ("HOTEND_3_4", "gpio20", "gpio28", "gpio16"),
    ("HOTEND_3_4", "gpio21", "gpio29", "gpio17"),
    ("HOTEND_5_6", "gpio20", "gpio28", "gpio16"),
    ("HOTEND_5_6", "gpio21", "gpio29", "gpio17"),
    ("HOTEND_7_8", "gpio20", "gpio28", "gpio16"),
    ("HOTEND_7_8", "gpio21", "gpio29", "gpio17"),
]

LAYOUTS = {
    "hydra": {
        "name": "one Pulsar3D Hydra",
        "boards": [],
        "tools": None,
        "controller_fan": True,
        "leds": "keep",
        "led_layout": "per_dock",
        "heat": (),
        "page": ("https://github.com/CNCTrix/yudx-klipper/blob/main/"
                 "wiring/README.md"),
    },
    "micro4": {
        "name": "four Mellow Fly Micro 4 boards",
        "boards": ["HOTEND_1_2", "HOTEND_3_4", "HOTEND_5_6", "HOTEND_7_8"],
        "tools": MICRO4_PINS,
        "controller_fan": False,
        "leds": "board-sets/mellow-micro4-x4/00_leds.cfg.example",
        "led_layout": "two_in_series",
        "heat": (
            # 96 W is two heaters on one board, not two on a shared fuse.
            (r"inside the Hydra's 120 W\s+#\s+limit",
             "inside the 120 W one Micro 4\n    # shares between its two hotends"),
            (r"The Hydra's eight heater outputs share one 120 W \(5 A @ 24 V\)"
             r"\s+#\s+aggregate limit\.",
             "Each Micro 4 shares one 120 W (5 A @ 24 V) heater limit\n"
             "#  between its two hotends."),
            (r"W budget \(~120 W fuse limit\)",
             "W budget (one 5 A fuse per board, ~120 W)"),
            (r"120 W fuse limit", "120 W board limit"),
            (r"headroom under the 120 W limit",
             "headroom under the board's 120 W limit"),
            (r"Hydra's 120 W heater budget", "rear boards' 120 W heater budget"),
            (r"the Hydra's 120 W aggregate limit is respected",
             "the 120 W limit each board has is respected"),
            (r"the Hydra's 120 W\s+#\s+aggregate limit is respected",
             "the 120 W limit each board has is respected"),
            (r"Hydra dock LEDs \(8 Neopixel outputs\)\. Lights only the active dock\.",
             "Dock LEDs: four board outputs, two LEDs in series on each. Lights\n"
             "#  the active dock only, at its place on the output."),
        ),
        "page": ("https://github.com/CNCTrix/yudx-klipper/blob/main/"
                 "board-sets/mellow-micro4-x4/README.md"),
    },
}

HYDRA_BLOCK = re.compile(r"^\[mcu Hydra\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)
CONTROLLER_FAN_BLOCK = re.compile(
    r"^\[controller_fan hydra_fan\][\s\S]*?(?=^\[|\Z)", re.MULTILINE
)
NEOPIXEL_BLOCK = re.compile(r"^\[neopixel [^\]]+\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)


# The builder's own boards, once load_own_layout has read them.
OWN = None


def use_own_layout(layout):
    """Remember the layout read from --own-boards for this run."""
    global OWN
    OWN = layout


def reset_own_layout():
    """Forget an earlier --own-boards, so one run cannot reuse another."""
    global OWN
    OWN = None


def layout_for(name):
    """The layout for this answer, or the shipped one when it is unknown."""
    if name == "own" and OWN is not None:
        return OWN
    return LAYOUTS.get(name, LAYOUTS["hydra"])


def toolhead_block(interface, toolhead):
    """The carriage board's block, or nothing on direct wiring."""
    if interface in ("can", "mixed"):
        return "[mcu toolhead]\ncanbus_uuid: {}\n".format(toolhead)
    if interface in ("usb", "split"):
        return "[mcu toolhead]\nserial: {}\n".format(toolhead)
    return ""


USB_NOTE = (
    "# Rear boards on USB: each block names a path from ls /dev/serial/by-id/\n"
    "# (usb-Klipper_rp2040_...-if00), one per board. The same firmware file runs\n"
    "# on all four; only the path differs. Never write /dev/ttyACM0 here.\n"
)


def rear_id_names(layout, bus="can"):
    """The ID blank of each rear board, in board order."""
    keys = layout.get("id_keys") or {}
    suffix = "CAN_UUID" if bus == "can" else "USB_ID"
    return [keys.get(name) or "{}_{}".format(name, suffix)
            for name in layout["boards"]]


def rear_blocks(layout, bus="can"):
    """One [mcu] block per rear board, with a placeholder for its own ID.

    A builder's own file may name that blank anything, so id_keys wins when it
    is present. The documented sets keep the <BOARD>_CAN_UUID shape, or
    <BOARD>_USB_ID for the boards Mellow's USB firmware reports a path for.
    """
    field = "canbus_uuid" if bus == "can" else "serial"
    blocks = "\n".join(
        "[mcu {}]\n{}: __{}__\n".format(name, field, blank)
        for name, blank in zip(layout["boards"], rear_id_names(layout, bus))
    )
    return USB_NOTE + "\n" + blocks if bus == "usb" else blocks


def rewrite_rear_boards(text, interface, toolhead, heater_board, heater_bus="can"):
    """Replace the single Hydra with the rear boards this layout needs."""
    layout = layout_for(heater_board)
    blocks = rear_blocks(layout, heater_bus)
    tool = toolhead_block(interface, toolhead)
    text = HYDRA_BLOCK.sub("{}\n{}".format(blocks, tool) if tool else blocks,
                           text, count=1)
    if not layout["controller_fan"]:
        text = CONTROLLER_FAN_BLOCK.sub("", text)
    text = relayout_comments(text, layout)
    if heater_bus == "usb":
        # The shared header describes a CAN copy; this one is not one.
        text = text.replace(
            "#  MCU interface: the [mcu] blocks below are CAN (the default). For USB or a\n"
            "#  mixed setup, copy the blocks from ../mcu/ over these ones:\n"
            "#    ../mcu/canbus.cfg.example   CAN only\n"
            "#    ../mcu/usb.cfg.example      USB only\n"
            "#    ../mcu/mixed.cfg.example    one board on each interface\n",
            "#  MCU interface: the four rear boards are on USB, one path each,\n"
            "#  through one hub (data only: each board runs from its 24 V input).\n"
            "#  The carriage board keeps its own cable\n"
            "#  (CAN in this copy); for a USB carriage board, copy\n"
            "#  ../mcu/usb.cfg.example over its block.\n")
    text = apply_leds(text, layout)
    return re.sub(r"\n{3,}", "\n\n", text)


def leds_note(layout):
    """The comment that stands where the Hydra LED description was."""
    if layout["leds"] == "keep":
        return []
    if layout["leds"]:
        return [
            "# ---------------------------------------------------------------------",
            "#  Dock LEDs - four board outputs, two LEDs in series on each.",
            "#  The blocks at the end of this file come from",
            "#  ../board-sets/mellow-micro4-x4/00_leds.cfg.example.",
            "#  SET_TOOL_LED lights only the active dock.",
            "# ---------------------------------------------------------------------",
        ]
    if layout.get("own"):
        return [
            "# Dock LEDs: these are your own heater boards, so no addressable",
            "# output is set up. SET_TOOL_LED only says so until you add one.",
            "# The shape is in board-sets/mellow-micro4-x4/00_leds.cfg.example:",
            "# one [neopixel dock_led_tN] per dock, on a free output of your board",
            "# (two LEDs in series if your strip has two). Then set",
            "# variable_led_layout to 'per_dock' or 'two_in_series' in this file.",
        ]
    return [
        "# Dock LEDs: this wiring has no addressable LED output, so this",
        "# copy keeps no [neopixel] section and SET_TOOL_LED only says so.",
    ]


def relayout_comments(text, layout):
    """Take the Hydra-only sentences out of the shared file's comments."""
    lines = text.split("\n")
    out = []
    index = 0
    while index < len(lines):
        line = lines[index]
        if "Hydra dock LEDs" in line:
            while out and out[-1].startswith("# ---"):
                out.pop()
            while index < len(lines) and "never backfeed the 5 V rail" not in lines[index]:
                index += 1
            out.extend(leds_note(layout))
            index += 2  # the closing rule under the old block
            continue
        out.append(line)
        index += 1
    text = "\n".join(out)
    text = text.replace(
        "#  Hydra pins below come from Pulsar3D's Hydra_example.cfg (rev 1.2).\n",
        "#  Rear boards: {} - {}\n".format(layout["name"], layout["page"]))
    text = text.replace(
        "#  Keep exactly one [mcu Hydra], and one [mcu toolhead] unless the extruder,\n"
        "#  fans and probe are wired direct to the mainboard (build A / --interface direct).\n",
        "#  Keep every rear board above, and one [mcu toolhead] unless the extruder,\n"
        "#  fans and probe are wired direct to the mainboard (build A / --interface direct).\n")
    return text.replace("# Hydra board cooling fan (9th Hydra fan output)\n", "")


def apply_leds(text, layout):
    """Keep the shipped blocks, copy the Micro 4 LED sections, or drop them."""
    if layout["leds"] == "keep":
        return text
    text = NEOPIXEL_BLOCK.sub("", text)
    if not layout["leds"]:
        return text
    example = (HERE / layout["leds"]).read_text(encoding="utf-8")
    blocks = NEOPIXEL_BLOCK.findall(example)
    return text.rstrip() + "\n\n" + "".join(
        block if block.endswith("\n") else block + "\n" for block in blocks)


LED_LAYOUT_LINE = re.compile(r"^variable_led_layout:.*$", re.MULTILINE)
LED_WHITE_LINE = re.compile(r"^variable_led_white:.*$", re.MULTILINE)


def relayout_heat(text, heater_board):
    """Word the heater budget for the boards that carry the heaters.

    The numbers stay the same: every layout has a 120 W (5 A at 24 V) heater
    limit. What changes is who shares it - eight hotends on one Hydra, two
    on each Micro 4, or none on the Tool-Lite CAN - so the copy does not tell
    a builder to check a Hydra they do not own.
    """
    layout = layout_for(heater_board)
    for pattern, replacement in layout["heat"]:
        text = re.sub(pattern, replacement, text)
    if layout["led_layout"] != "per_dock":
        text = LED_LAYOUT_LINE.sub(
            "variable_led_layout:              '{}'".format(
                layout["led_layout"]), text, count=1)
    if layout.get("leds") and layout["leds"] != "keep":
        # The board set's LED file uses color_order GRBW, so this copy has a
        # white channel to send and to save.
        text = LED_WHITE_LINE.sub(
            "variable_led_white:              True", text, count=1)
    return text


def apply_tool_pins(text, heater_board, tool_index):
    """Move one tool's heater, thermistor and dock fan to its own board."""
    layout = layout_for(heater_board)
    tools = layout["tools"]
    if not tools or not isinstance(tool_index, int) or tool_index >= len(tools):
        return text
    board, heater, sensor, fan = tools[tool_index]
    text = re.sub(
        r"^heater_pin:.*$", "heater_pin: {}:{}".format(board, heater),
        text, count=1, flags=re.MULTILINE)
    text = re.sub(
        r"^sensor_pin:.*$", "sensor_pin: {}:{}".format(board, sensor),
        text, count=1, flags=re.MULTILINE)
    text = re.sub(
        r"^pin:.*$", "pin: {}:{}".format(board, fan),
        text, count=1, flags=re.MULTILINE)
    text = re.sub(
        r"Hydra: heater \S+ / thermistor \S+ / dock fan \S+",
        "{}: heater {} / thermistor {} / dock fan {}".format(
            board, heater, sensor, fan),
        text, count=1)
    text = text.replace("Hydra aggregate limit is 120 W (5 A):",
                        "the board's heater output rating:")
    text = text.replace("Set the Hydra fan-output voltage selector to 5 V.",
                        "Set the board's fan-output voltage selector to 5 V.")
    return text.replace("# pin: Hydra:", "# pin: {}:".format(board))


# Wording for the builder's own boards: the copy must not quote a Hydra limit
# the builder does not have.
OWN_HEAT = (
    (r"Hydra aggregate limit is 120 W \(5 A\)", "check the board's own limit:"),
    (r"The Hydra's eight heater outputs share one 120 W \(5 A @ 24 V\)"
     r"\s+#\s+aggregate limit\.",
     "Each heater board has its own heater limit. Check the rating of the\n"
     "#  board you named before you raise max_power."),
    (r"inside the Hydra's 120 W\s+#\s+limit",
     "inside the limit your board states"),
    (r"headroom under the 120 W limit",
     "headroom under the board's own limit"),
    (r"Hydra's 120 W heater budget", "rear boards' heater budget"),
    (r"the Hydra's 120 W aggregate limit is respected",
     "each board's own limit is respected"),
    (r"~120 W fuse limit", "the board's own limit"),
    (r"Hydra dock LEDs \(8 Neopixel outputs\)\. Lights only the active dock\.",
     "Dock LEDs: no addressable output is set up on your boards."),
)

MCU_NAME = re.compile(r"^[A-Za-z0-9_]+$")
RESERVED_NAMES = {"hydra", "toolhead", "none"}


def _own_pin(value, label, board):
    """One pin from the builder's file, checked before it reaches a copy."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("board {} needs a {} pin for every tool".format(
            board, label))
    pin = value.strip()
    if any(char.isspace() for char in pin):
        raise ValueError("board {} has a {} pin with a space in it: {}".format(
            board, label, pin))
    return pin


def load_own_layout(path, tool_count=8):
    """Read and check the builder's own board list, or say what is wrong.

    The file is JSON: one entry per heater board, and inside it the heater,
    thermistor and dock fan pin of each tool that board drives::

        {"boards": [{"name": "REAR_A", "id_key": "REAR_A_CAN_UUID",
                      "tools": [{"tool": 0, "heater": "gpio4",
                                 "sensor": "gpio29", "fan": "gpio10"}]}]}

    The result has the same shape as one LAYOUTS entry, so every other step
    (rear blocks, tool pins, wording) treats it like the two documented sets.
    """
    file = Path(path).expanduser()
    if not file.is_file():
        raise ValueError("no such file")
    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("not valid JSON (line {})".format(exc.lineno))
    except OSError as exc:
        raise ValueError("cannot be read ({})".format(exc.strerror))
    if not isinstance(data, dict) or not isinstance(data.get("boards"), list):
        raise ValueError('expected an object with a "boards" list')
    if not data["boards"]:
        raise ValueError('the "boards" list is empty')

    boards = []
    id_keys = {}
    rows = {}
    for number, entry in enumerate(data["boards"], 1):
        if not isinstance(entry, dict):
            raise ValueError("board {} is not an object".format(number))
        name = entry.get("name")
        if not isinstance(name, str) or not MCU_NAME.match(name):
            raise ValueError(
                "board {} needs a name of letters, digits and underscores"
                .format(number))
        if name.lower() in RESERVED_NAMES:
            raise ValueError(
                "board {} is called {}, a name this package already uses"
                .format(name, name))
        if name in id_keys:
            raise ValueError("board {} is listed twice".format(name))
        key = entry.get("id_key") or "{}_CAN_UUID".format(name)
        if not isinstance(key, str) or not MCU_NAME.match(key):
            raise ValueError(
                "board {} needs an id_key of letters, digits and underscores"
                .format(name))
        tools = entry.get("tools")
        if not isinstance(tools, list) or not tools:
            raise ValueError("board {} lists no tools".format(name))
        for row in tools:
            if not isinstance(row, dict):
                raise ValueError("board {} has a tool that is not an object"
                                 .format(name))
            index = row.get("tool")
            if isinstance(index, bool) or not isinstance(index, int):
                raise ValueError("board {} has a tool without a number"
                                 .format(name))
            if index < 0 or index >= tool_count:
                raise ValueError(
                    "tool {} is outside 0..{} on board {}".format(
                        index, tool_count - 1, name))
            if index in rows:
                raise ValueError("tool {} is listed twice".format(index))
            rows[index] = (
                name,
                _own_pin(row.get("heater"), "heater", name),
                _own_pin(row.get("sensor"), "thermistor", name),
                _own_pin(row.get("fan"), "dock fan", name),
            )
        boards.append(name)
        id_keys[name] = key

    missing = [index for index in range(tool_count) if index not in rows]
    if missing:
        raise ValueError("tool {} has no heater pins in this file".format(
            missing[0]))

    keep_leds = data.get("leds") == "hydra"
    return {
        "name": "your own heater boards",
        "page": ("https://github.com/CNCTrix/yudx-klipper/blob/main/"
                 "mcu/README.md#your-own-heater-boards"),
        "boards": boards,
        "tools": [rows[index] for index in range(tool_count)],
        "controller_fan": False,
        "leds": "keep" if keep_leds else "",
        "led_layout": "per_dock" if keep_leds else "none",
        "heat": OWN_HEAT,
        "id_keys": id_keys,
        "own": True,
    }

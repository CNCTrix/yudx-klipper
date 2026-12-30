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
# Micro 4 boards take two hotends each with the same two pins, on four USB
# boards through one USB 2.0 hub.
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
            # Each Micro 4 board has its own fuse. Two boards (four heaters) ramp
            # at a time, so one 360 W / 15 A 24 V supply covers the whole set.
            (r"(?s)# The eight heater outputs share 120 W \(5 A at 24 V\).*?"
             r"# the first ramp may still start under hard_watts \(115 W, below the fuse\)\.",
             "# Each Micro 4 board has its own fuse and two heaters; max_power is per heater\n"
             "# and cannot enforce a shared budget. The generated copy lets two boards\n"
             "# (four heaters) ramp together: max_ramping 4, max_watts 200 W, hard_watts\n"
             "# 220 W. This estimates live draw from each heater's PWM, counts heaters\n"
             "# ramping (target > 0, temperature below target - ramp_band), and starts a\n"
             "# queued tool while both the ramp cap (max_ramping) and the watt budget allow\n"
             "# it. A ramp is charged only for what it adds; standby draw is already counted."),
            (r"(?m)^variable_max_ramping:.*$",
             "variable_max_ramping: 4         # two boards (four heaters) ramp together"),
            (r"(?m)^variable_max_watts:.*$",
             "variable_max_watts: 200         # 200 W heater budget (4 x 48 W = 192 W)"),
            (r"(?m)^variable_hard_watts:.*$",
             "variable_hard_watts: 220        # ceiling for the first ramp when holds leave no room under max_watts"),
            (r"W budget \(~120 W fuse limit\)",
             "W budget (two boards at a time, 7.5 A or 10 A fuse per board)"),
            (r"Hydra's 120 W heater budget",
             "Micro 4 copy's 200 W heater budget (two boards at a time)"),
            (r"# Heat the initial tool through the scheduler\. A direct\n  # SET_HEATER_TEMPERATURE here would ramp a third heater alongside the two\n  # the scheduler allows \(3 x 48 W = 144 W against a ~120 W budget\)\. Queue\n  # the next tool first, then the initial one with PRIORITY so it lands at\n  # the front and starts on the first tick; TEMPERATURE_WAIT below blocks\n  # until it is actually hot\.",
             "# Heat the initial tool through the scheduler so it follows the copy's\n"
             "  # budget and preheat order. Queue the next tool first, then the initial one\n"
             "  # with PRIORITY so it lands at the front and starts on the first tick;\n"
             "  # TEMPERATURE_WAIT below blocks until it is actually hot."),
            (r"check the 120 W budget",
             "check the 200 W heater budget and PSU capacity"),
            (r"Restore the other targets through the scheduler, inside the 120 W limit\.",
             "Restore the other targets through the scheduler, within the Micro 4 copy's heater budget."),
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


def toolhead_block(board, toolhead):
    """The Mellow Fly Tool-Lite's block, or nothing on direct wiring."""
    if board == "none":
        return ""
    return "[mcu toolhead]\ncanbus_uuid: {}\n".format(toolhead)


USB_NOTE = (
    "# Rear boards on USB: each block names a path from ls /dev/serial/by-id/\n"
    "# (usb-Klipper_rp2040_...-if00), one per board. The same firmware file runs\n"
    "# on all four; only the path differs. Never write /dev/ttyACM0 here.\n"
)

# The header 00_config.cfg ships with, and what a rear-board copy says instead.
SHARED_HEADER = (
    "#  MCU interface: every heater board is a USB device, and the Mellow Fly\n"
    "#  Tool-Lite CAN is the only CAN device here. The Tool-Lite reaches the\n"
    "#  host through a USB-to-CAN adapter (U2C or UTOC-1) or the mainboard's\n"
    "#  own CAN port. For direct wiring, delete [mcu toolhead]: the pins then\n"
    "#  carry no prefix (build A / --toolhead-board none).\n"
)
REAR_HEADER = (
    "#  MCU interface: the rear heater boards are on USB, one path each,\n"
    "#  through one hub (data only: each board runs from its 24 V input).\n"
    "#  The Mellow Fly Tool-Lite CAN is the only CAN device here, reached\n"
    "#  through a USB-to-CAN adapter or the mainboard's own CAN port. Delete\n"
    "#  [mcu toolhead] for direct wiring (build A / --toolhead-board none).\n"
)


def rear_id_names(layout):
    """The ID blank of each rear board, in board order."""
    keys = layout.get("id_keys") or {}
    return [keys.get(name) or "{}_USB_ID".format(name)
            for name in layout["boards"]]


def rear_blocks(layout):
    """One [mcu] block per rear board, with a placeholder for its own USB path.

    A builder's own file may name that blank anything, so id_keys wins when it
    is present. The documented sets keep the <BOARD>_USB_ID shape.
    """
    blocks = "\n".join(
        "[mcu {}]\nserial: __{}__\n".format(name, blank)
        for name, blank in zip(layout["boards"], rear_id_names(layout))
    )
    return USB_NOTE + "\n" + blocks


def rewrite_rear_boards(text, board, toolhead, heater_board):
    """Replace the single Hydra with the rear boards this layout needs."""
    layout = layout_for(heater_board)
    blocks = rear_blocks(layout)
    tool = toolhead_block(board, toolhead)
    text = HYDRA_BLOCK.sub("{}\n{}".format(blocks, tool) if tool else blocks,
                           text, count=1)
    if not layout["controller_fan"]:
        text = CONTROLLER_FAN_BLOCK.sub("", text)
    text = relayout_comments(text, layout)
    # The shared header describes the shipped Hydra copy; this one has rear
    # boards on USB instead.
    text = text.replace(SHARED_HEADER, REAR_HEADER)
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
        "#  Keep exactly one [mcu Hydra] and, unless the wiring is direct, one\n"
        "#  [mcu toolhead].\n",
        "#  Keep every rear board above and, unless the wiring is direct, one\n"
        "#  [mcu toolhead].\n")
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

    The shipped Hydra copy keeps the shared 120 W (5 A at 24 V) limit and
    two-ramp cap. The generated Micro 4 copy sets one fuse per board and lets
    two boards (four heaters) ramp together (max_ramping 4, max_watts 200,
    hard_watts 220), so the copy says so and does not name a Hydra the builder lacks.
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
    if heater_board == "micro4":
        text = text.replace(MICRO4_TOOL_HEAT, MICRO4_TOOL_HEAT_NEW)
        text = text.replace(MICRO4_TOOL_FAN, MICRO4_TOOL_FAN_NEW)
    else:
        text = text.replace("Hydra aggregate limit is 120 W (5 A):",
                            "the board's heater output rating:")
        text = text.replace("Set the Hydra fan-output voltage selector to 5 V.",
                            "Set the board's fan-output voltage selector to 5 V.")
    return text.replace("# pin: Hydra:", "# pin: {}:".format(board))


MICRO4_TOOL_HEAT = (
    "max_power: 1.0                 # 48 W heater at full PWM. "
    "Hydra aggregate limit is 120 W (5 A):\n"
    "                               # the heating scheduler "
    "(_TCH_HEAT_TICK) allows at most TWO\n"
    "                               # heaters ramping at once "
    "(2 x 48 W = 96 W). Three ramping\n"
    "                               # heaters would draw 144 W "
    "and exceed the limit."
)
MICRO4_TOOL_HEAT_NEW = (
    "max_power: 1.0                 # 48 W heater at full PWM. "
    "Each Micro 4 board has its own fuse:\n"
    "                               # the pair on one board draws "
    "2 x 48 W = 96 W (~4 A), inside\n"
    "                               # its 7.5 A or 10 A fuse. The scheduler "
    "ramps two boards\n"
    "                               # (four heaters) at a time (max_ramping 4)."
)
MICRO4_TOOL_FAN = (
    "# 2-wire 5 V fan: no tachometer. JST-XH 3-pos housing, 2 contacts\n"
    "# populated. Set the Hydra fan-output voltage selector to 5 V."
)
MICRO4_TOOL_FAN_NEW = (
    "# 2-wire 24 V fan: no tachometer. JST-XH 3-pos housing, 2 contacts\n"
    "# populated. Micro 4 dock fans are 24 V only."
)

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

        {"boards": [{"name": "REAR_A", "id_key": "REAR_A_USB_ID",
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
        key = entry.get("id_key") or "{}_USB_ID".format(name)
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

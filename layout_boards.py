"""The three documented ways to heat the eight hotends, as data.

`hydra` is the shipped build: its pins are already written in toolchanger/,
so there is nothing to change. The other two layouts name their rear boards
and, for each tool, the heater, thermistor and dock fan pin. configure.py
calls this module and never guesses a pin.

A fourth answer, `own`, cannot be written by an installer: it has no table.
"""

from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEATER_BOARDS = ("hydra", "micro4", "tool-lite-x9", "own")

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

# One Tool-Lite CAN per tool. No addressable LED output.
X9_PINS = [("HOTEND_{}".format(n), "gpio6", "gpio28", "gpio13") for n in range(1, 9)]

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
    "tool-lite-x9": {
        "name": "nine Mellow Fly Tool-Lite CAN boards",
        "boards": ["HOTEND_{}".format(n) for n in range(1, 9)],
        "tools": X9_PINS,
        "controller_fan": False,
        "leds": None,
        "led_layout": "none",
        "heat": (
            (r"inside the Hydra's 120 W\s+#\s+limit",
             "inside the 120 W the Tool-Lite CAN has"),
            (r"The Hydra's eight heater outputs share one 120 W \(5 A @ 24 V\)"
             r"\s+#\s+aggregate limit\.",
             "Each Tool-Lite CAN heater output has its own 120 W (5 A @ 24 V)\n"
             "#  limit: one hotend each, so no heater waits for another."),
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
             "Dock LEDs: the Tool-Lite CAN has no addressable LED output, so\n"
             "#  SET_TOOL_LED only reports that on this layout."),
        ),
        "page": ("https://github.com/CNCTrix/yudx-klipper/blob/main/"
                 "board-sets/mellow-tool-lite-x9/README.md"),
    },
}

HYDRA_BLOCK = re.compile(r"^\[mcu Hydra\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)
CONTROLLER_FAN_BLOCK = re.compile(
    r"^\[controller_fan hydra_fan\][\s\S]*?(?=^\[|\Z)", re.MULTILINE
)
NEOPIXEL_BLOCK = re.compile(r"^\[neopixel [^\]]+\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)


def layout_for(name):
    """The layout for this answer, or the shipped one when it is unknown."""
    return LAYOUTS.get(name, LAYOUTS["hydra"])


def toolhead_block(interface, toolhead):
    """The carriage board's block, or nothing on direct wiring."""
    if interface in ("can", "mixed"):
        return "[mcu toolhead]\ncanbus_uuid: {}\n".format(toolhead)
    if interface in ("usb", "split"):
        return "[mcu toolhead]\nserial: {}\n".format(toolhead)
    return ""


def rear_blocks(layout):
    """One [mcu] block per rear board, with a placeholder for its CAN ID."""
    return "\n".join(
        "[mcu {}]\ncanbus_uuid: __{}_CAN_UUID__\n".format(name, name)
        for name in layout["boards"]
    )


def rewrite_rear_boards(text, interface, toolhead, heater_board):
    """Replace the single Hydra with the rear boards this layout needs."""
    layout = layout_for(heater_board)
    blocks = rear_blocks(layout)
    tool = toolhead_block(interface, toolhead)
    text = HYDRA_BLOCK.sub("{}\n{}".format(blocks, tool) if tool else blocks,
                           text, count=1)
    if not layout["controller_fan"]:
        text = CONTROLLER_FAN_BLOCK.sub("", text)
    text = relayout_comments(text, layout)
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
    return [
        "# Dock LEDs: the Tool-Lite CAN has no addressable LED output, so this",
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

#!/usr/bin/env python3
"""Build a virtual-Klipper check for this board set.

The package is checked in `Virtual Testing/` against a Hydra. This script makes
the same kind of test copy, but with the four Micro 4 boards and the Tool-Lite,
so the layout in this folder is loaded by Klipper without hardware.

    python board-sets/mellow-micro4-x4/prepare_virtual.py

It reads `toolchanger/`, the two `.example` files beside this script, and
`Virtual Testing/printer.cfg`, and writes:

    board-sets/mellow-micro4-x4/generated/*.cfg      test copies, never shipped
    board-sets/mellow-micro4-x4/printer_micro4.cfg   the pretend machine
    board-sets/mellow-micro4-x4/micro4.test          the batch test script

Nothing outside this folder is written, and no shipped file is touched.

The two `.example` files are used as they stand, so a pin or an option Klipper
rejects fails this check. That is the point of it.
"""

from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SOURCE = REPO / "toolchanger"
DEST = HERE / "generated"
BASE_PRINTER = REPO / "Virtual Testing" / "printer.cfg"

# tool index -> (board, heater gpio, thermistor gpio, dock fan gpio)
MICRO4 = [
    ("HOTEND_1_2", 20, 28, 16),
    ("HOTEND_1_2", 21, 29, 17),
    ("HOTEND_3_4", 20, 28, 16),
    ("HOTEND_3_4", 21, 29, 17),
    ("HOTEND_5_6", 20, 28, 16),
    ("HOTEND_5_6", 21, 29, 17),
    ("HOTEND_7_8", 20, 28, 16),
    ("HOTEND_7_8", 21, 29, 17),
]

# Test-only pin substitutions, as in `Virtual Testing/prepare.py`.
TOOLHEAD_PINS = {
    "toolhead:__PART_FAN_PIN__": "toolhead:gpio13",
    "toolhead:__HOTEND_FAN_PIN__": "toolhead:gpio14",
    "toolhead:__PROBE_PIN__": "toolhead:gpio22",
    "~/printer_data/config/variables.cfg": "/tmp/yudx_micro4_variables.cfg",
}

TOOL0_PINS = {
    "toolhead:__E_STEP_PIN__": "toolhead:gpio24",
    "!toolhead:__E_DIR_PIN__": "!toolhead:gpio23",
    "!toolhead:__E_ENABLE_PIN__": "!toolhead:gpio29",
    "toolhead:__E_UART_PIN__": "toolhead:gpio25",
}

DELAYED_TO_CALLABLE = re.compile(
    r"\[delayed_gcode (_TCH_HEAT_TICK|_TCH_RESTORE_STATE|_TCH_HOTEND_FAN_TICK)\]"
)


def split(text):
    """Split a Klipper config into [[header, body_lines], ...].

    Text before the first section header is kept in a block whose header is "".
    """
    blocks = [["", []]]
    for line in text.splitlines(keepends=True):
        if line.startswith("["):
            blocks.append([line, []])
        else:
            blocks[-1][1].append(line)
    return blocks


def join(blocks):
    return "".join(head + "".join(body) for head, body in blocks)


def drop(blocks, name):
    """Remove the `[name]` section from a block list."""
    return [b for b in blocks if not b[0].strip().startswith("[{}]".format(name))]


def set_pin(body, value, label):
    """Replace the first `pin:` line of a section body."""
    for i, line in enumerate(body):
        if line.lstrip().startswith("pin:"):
            body[i] = "pin: {}\n".format(value)
            return True
    print("WARNING: no pin: line in {}".format(label))
    return False


def live_lines(path):
    """Return the non-comment lines of a file as one block of text."""
    out = [line for line in path.read_text(encoding="utf-8").splitlines()
           if line.strip() and not line.lstrip().startswith("#")]
    return "\n".join(out) + "\n"


def main():
    if not SOURCE.is_dir():
        raise SystemExit("Cannot find toolchanger/: {}".format(SOURCE))
    DEST.mkdir(exist_ok=True)

    boards = live_lines(HERE / "00_boards.cfg.example")
    for name in ("1_2", "3_4", "5_6", "7_8"):
        boards = boards.replace(
            "canbus_uuid: __HOTEND_{}_CAN_UUID__".format(name), "serial: /dev/null"
        )
    leds = live_lines(HERE / "00_leds.cfg.example")

    for src in sorted(SOURCE.glob("*.cfg")):
        text = src.read_text(encoding="utf-8")
        blocks = split(text)

        if src.name == "00_config.cfg":
            # The one Hydra MCU becomes the four rear boards.
            blocks = drop(blocks, "mcu Hydra")
            blocks.insert(1, [boards + "\n", []])
            blocks = drop(blocks, "controller_fan hydra_fan")
            for i in range(8):
                blocks = drop(blocks, "neopixel dock_led_t{}".format(i))
            text = join(blocks).rstrip("\n") + "\n\n" + leds

        elif src.name.startswith("tool_") and src.name.endswith(".cfg"):
            tool = int(src.stem.split("_")[1])
            board, heater, sensor, fan = MICRO4[tool]
            for head, body in blocks:
                name = head.strip().strip("[]")
                if name == "extruder" or name.startswith("extruder"):
                    for i, line in enumerate(body):
                        if line.startswith("heater_pin:"):
                            body[i] = "heater_pin: {}:gpio{}\n".format(board, heater)
                        elif line.startswith("sensor_pin:"):
                            body[i] = "sensor_pin: {}:gpio{}\n".format(board, sensor)
                elif name == "heater_fan dock_fan_t{}".format(tool):
                    set_pin(body, "{}:gpio{}".format(board, fan), name)
            text = join(blocks)

        else:
            text = join(blocks)

        pins = TOOL0_PINS if src.name == "tool_0.cfg" else {}
        for old, new in list(TOOLHEAD_PINS.items()) + list(pins.items()):
            text = text.replace(old, new)
        text = text.replace("canbus_uuid: __TOOLHEAD_CAN_UUID__", "serial: /dev/null")

        text = DELAYED_TO_CALLABLE.sub(r"[gcode_macro \1]", text)
        if "initial_duration:" in text:
            text = re.sub(r"^\s*initial_duration:.*\n", "", text, flags=re.MULTILINE)
        text = re.sub(
            r"^\s*UPDATE_DELAYED_GCODE.*$",
            '  RESPOND MSG="test copy: reschedule disabled"',
            text,
            flags=re.MULTILINE,
        )

        left = [
            line.strip()
            for line in text.splitlines()
            if not line.lstrip().startswith("#")
            and re.search(r"__[A-Z][A-Z0-9_]*__", line)
        ]
        if left:
            print("WARNING: {} still has placeholders: {}".format(src.name, left[:2]))

        (DEST / src.name).write_text(text, encoding="utf-8")
        print("generated generated/{}".format(src.name))

    (HERE / "printer_micro4.cfg").write_text(
        BASE_PRINTER.read_text(encoding="utf-8"), encoding="utf-8"
    )
    print("generated printer_micro4.cfg")

    test = """# Virtual check of the 4 x Mellow Fly Micro 4 board set.
#
# Built by prepare_virtual.py. Run it from the Klipper source tree:
#   ~/klippy-env/bin/python scripts/test_klippy.py \\
#       -d "<repo>/Virtual Testing/dict" \\
#       "<repo>/board-sets/mellow-micro4-x4/micro4.test" -v
#
# stm32f103 is the unnamed [mcu], a pretend prebuilt mainboard. The four rear
# boards and the Tool-Lite are all RP2040, but they are built with their own
# CAN pins: RX 4 / TX 5 on the Micro 4, RX 1 / TX 0 on the Tool-Lite.

DICTIONARY stm32f103.dict HOTEND_1_2=rp2040.dict HOTEND_3_4=rp2040.dict HOTEND_5_6=rp2040.dict HOTEND_7_8=rp2040.dict toolhead=rp2040.dict
CONFIG printer_micro4.cfg

SET_KINEMATIC_POSITION X=0 Y=0 Z=0
SET_DOCK_ROW X=10 Y=100 Z=200 PITCH=40

TEST_DOCK TOOL=0 DRY=1
CHANGE_TOOL TOOL=1
CHANGE_TOOL TOOL=0
PAUSE
RESUME
CANCEL_PRINT
HEAT_STATUS
_TCH_POWER_STATUS
"""
    (HERE / "micro4.test").write_text(test, encoding="utf-8")
    print("generated micro4.test")


if __name__ == "__main__":
    main()

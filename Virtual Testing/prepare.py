#!/usr/bin/env python3
"""Prepare test-only copies of the toolchanger config for virtual testing.

Run from anywhere:

    python "Virtual Testing/prepare.py"

It copies every toolchanger/*.cfg into "Virtual Testing/generated/" and applies
test-only substitutions:

  * CAN MCUs become /dev/null serial MCUs (batch mode uses data dictionaries)
  * toolhead pin placeholders become real Fly Lite RP2040 pin names
  * save_variables goes to /tmp
  * min_extrude_temp becomes 0 so CHANGE_TOOL does not block on a real heater

The real config files are never modified. Regenerate after changing anything
in toolchanger/.
"""

from pathlib import Path
import re

PLACEHOLDER = re.compile(r"__[A-Z][A-Z0-9_]*__")

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "toolchanger"
DEST = HERE / "generated"

CONFIG_REPLACEMENTS = {
    "canbus_uuid: __HYDRA_CAN_UUID__": "serial: /dev/null",
    "canbus_uuid: __TOOLHEAD_CAN_UUID__": "serial: /dev/null",
    "toolhead:__PART_FAN_PIN__": "toolhead:gpio13",
    "toolhead:__HOTEND_FAN_PIN__": "toolhead:gpio14",
    "toolhead:__PROBE_PIN__": "toolhead:gpio22",
    "~/printer_data/config/variables.cfg": "/tmp/yudx_test_variables.cfg",
}

TOOL0_REPLACEMENTS = {
    "toolhead:__E_STEP_PIN__": "toolhead:gpio24",
    "!toolhead:__E_DIR_PIN__": "!toolhead:gpio23",
    "!toolhead:__E_ENABLE_PIN__": "!toolhead:gpio29",
    "toolhead:__E_UART_PIN__": "toolhead:gpio25",
}


def apply(text, replacements, label):
    for old, new in replacements.items():
        if old not in text:
            print("WARNING: {} not found in {}".format(old, label))
        text = text.replace(old, new)
    return text


def main():
    if not SOURCE.is_dir():
        raise SystemExit("Cannot find toolchanger directory: {}".format(SOURCE))
    DEST.mkdir(parents=True, exist_ok=True)

    for src in sorted(SOURCE.glob("*.cfg")):
        text = src.read_text(encoding="utf-8")
        if src.name == "00_config.cfg":
            text = apply(text, CONFIG_REPLACEMENTS, src.name)
        elif src.name == "tool_0.cfg":
            text = apply(text, TOOL0_REPLACEMENTS, src.name)
        # All tools: avoid TEMPERATURE_WAIT in _TCH_ENSURE_GEAR_TEMP.
        text = text.replace("min_extrude_temp: 170", "min_extrude_temp: 0")
        code_lines = [line.split("#", 1)[0] for line in text.splitlines()]
        leftover = [
            line.strip()
            for line in code_lines
            if PLACEHOLDER.search(line)
        ]
        if leftover:
            print("WARNING: {} still has placeholders: {}".format(
                src.name, leftover[:3]))
        (DEST / src.name).write_text(text, encoding="utf-8")
        print("generated {}".format(DEST / src.name))


if __name__ == "__main__":
    main()

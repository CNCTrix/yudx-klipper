#!/usr/bin/env python3
"""Prepare test-only copies of the toolchanger config for virtual testing.

Run from anywhere:

    python "Virtual Testing/prepare.py"

It copies every toolchanger/*.cfg into "Virtual Testing/generated/" and applies
test-only substitutions:

  * CAN MCUs become /dev/null serial MCUs (batch mode uses data dictionaries)
  * toolhead pin placeholders become real Tool-Lite RP2040 pin names
  * save_variables goes to /tmp
  * delayed_gcode blocks become plain macros, so a test can call the heater
    scheduler and the state restore directly (the harness never advances the
    clock, so delayed gcode would otherwise never run)

The real config files are never modified. Regenerate after changing anything
in toolchanger/.
"""

from pathlib import Path
import re

PLACEHOLDER = re.compile(r"__[A-Z][A-Z0-9_]*__")
# [delayed_gcode X] -> [gcode_macro X] (kept as a group so the name survives)
DELAYED_TO_CALLABLE = re.compile(
    r"\[delayed_gcode (_TCH_HEAT_TICK|_TCH_RESTORE_STATE)\]")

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


def test_copy(text, name, config_replacements=None, tool_replacements=None):
    """The test-only substitutions for one config file.

    A caller can pass its own maps; direct wiring has no `toolhead:` prefix,
    so prepare_layouts.py sends empty ones there.
    """
    if config_replacements is None:
        config_replacements = CONFIG_REPLACEMENTS
    if tool_replacements is None:
        tool_replacements = TOOL0_REPLACEMENTS
    if name == "00_config.cfg":
        text = apply(text, config_replacements, name)
    elif name == "tool_0.cfg":
        text = apply(text, tool_replacements, name)
    # A real CAN ID would make klippy look for a bus. The batch harness
    # gives every MCU a data dictionary, so each one opens /dev/null.
    text = re.sub(r"^canbus_uuid: .*$", "serial: /dev/null", text,
                  flags=re.MULTILINE)
    # A Micro 4 on USB names its path instead. The harness has no board, so the
    # placeholder becomes /dev/null, the same as the CAN UUIDs above.
    text = re.sub(r"^serial: __[A-Z0-9_]+__$", "serial: /dev/null", text,
                  flags=re.MULTILINE)
    # Delayed gcode never fires in the batch harness: expose those bodies
    # as ordinary macros so the tests can invoke them, and drop the
    # scheduling that would otherwise be dead code.
    text = DELAYED_TO_CALLABLE.sub(r"[gcode_macro \1]", text)
    if "[gcode_macro _TCH_HEAT_TICK]" in text or "[gcode_macro _TCH_RESTORE_STATE]" in text:
        text = re.sub(r"^\s*initial_duration:.*\n", "", text,
                      flags=re.MULTILINE)
    return re.sub(
        r"^\s*UPDATE_DELAYED_GCODE.*$",
        "  RESPOND MSG=\"test copy: reschedule disabled\"",
        text,
        flags=re.MULTILINE,
    )

def main():
    if not SOURCE.is_dir():
        raise SystemExit("Cannot find toolchanger directory: {}".format(SOURCE))
    DEST.mkdir(parents=True, exist_ok=True)

    for src in sorted(SOURCE.glob("*.cfg")):
        text = test_copy(src.read_text(encoding="utf-8"), src.name)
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

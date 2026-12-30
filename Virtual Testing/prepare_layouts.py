#!/usr/bin/env python3
"""Write one virtual-test copy per `--heater-board` layout.

    python "Virtual Testing/prepare_layouts.py"

Each layout gets its own folder with `generated/` from configure.py, a copy of
`printer.cfg` that includes it, and `run.test` with the board-to-dictionary
map. The copy also gets its own variables file, so a run never reads another
layout's saved state.

Run them from the Klipper source folder:

    cd ~/klipper
    ~/klippy-env/bin/python scripts/test_klippy.py \
        -d "<repo>/Virtual Testing/dict" /tmp/yudx-layouts/micro4/run.test -v

The copies go to the system temp folder. Nothing in the repository is written
except this script.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

MAIN_DICT = "stm32f103.dict"
HYDRA_ID = "/dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00"
TOOLHEAD_ID = "89abcdef0123"
DICTIONARY_LINE = "DICTIONARY "

# On direct wiring the carriage has no board of its own, so configure.py
# leaves these as bare placeholders. The test mainboard is an STM32F103; these
# are free pins on it, and none of them appears in Virtual Testing/printer.cfg.
DIRECT_PINS = {
    "__PART_FAN_PIN__": "PB0",
    "__PART_FAN2_PIN__": "PB10",
    "__HOTEND_FAN_PIN__": "PB1",
    "__PROBE_PIN__": "PC6",
    "__E_STEP_PIN__": "PC7",
    "__E_DIR_PIN__": "PC8",
    "__E_ENABLE_PIN__": "PC9",
    "__E_UART_PIN__": "PC10",
}
CARRIAGES = ("tool-lite", "none")


TOOL_COUNTS = (4, 5, 6, 7, 8)

# heat.test is written for the Hydra's two-ramp cap. A Micro 4 copy has a
# fuse per board and max_ramping 4 (two boards at a time), so its third heater
# starts at once and a fifth waits.
HYDRA_WAIT = """# Two heaters are already ramping (max_ramping = 2), so a third has to wait
# rather than blow the Hydra's shared heater budget.
SCHEDULE_HEAT TOOLS=2 TEMP=200
_TCH_HEAT_TICK
_TCH_TEST_ASSERT_TEMP TOOL=2 TARGET=0
_TCH_TEST_ASSERT_QUEUE EXPECTED=1

# When the first two finish, the queued tool is released.
SET_HEATER_TEMPERATURE HEATER=extruder TARGET=0
SET_HEATER_TEMPERATURE HEATER=extruder1 TARGET=0
_TCH_HEAT_TICK
_TCH_TEST_ASSERT_TEMP TOOL=2 TARGET=200
_TCH_TEST_ASSERT_QUEUE EXPECTED=0
"""
MICRO4_HEAT = """# Micro 4 boards have a fuse per pair and max_ramping = 4 (two boards at a
# time), so a third heater starts without waiting.
SCHEDULE_HEAT TOOLS=2 TEMP=200
_TCH_HEAT_TICK
_TCH_TEST_ASSERT_TEMP TOOL=2 TARGET=200
_TCH_TEST_ASSERT_QUEUE EXPECTED=0

# Three heaters are ramping (tools 0, 1, 2). Two boards (four heaters) are
# allowed, so tool 4 starts and tool 5 waits.
SCHEDULE_HEAT TOOLS=4,5 TEMP=205
_TCH_HEAT_TICK
_TCH_TEST_ASSERT_TEMP TOOL=4 TARGET=205
_TCH_TEST_ASSERT_TEMP TOOL=5 TARGET=0
_TCH_TEST_ASSERT_QUEUE EXPECTED=1

# When one heater finishes, the queued tool is released.
SET_HEATER_TEMPERATURE HEATER=extruder TARGET=0
_TCH_HEAT_TICK
_TCH_TEST_ASSERT_TEMP TOOL=5 TARGET=205
_TCH_TEST_ASSERT_QUEUE EXPECTED=0
"""

# The rear boards of each layout and the firmware dictionary that describes
# them. Every rear board in the Micro 4 set is an RP2040.
LAYOUT_DICTS = {
    "hydra": {"Hydra": "stm32f446.dict"},
    "micro4": {
        "HOTEND_1_2": "rp2040.dict",
        "HOTEND_3_4": "rp2040.dict",
        "HOTEND_5_6": "rp2040.dict",
        "HOTEND_7_8": "rp2040.dict",
    },
}


def load(module_name, path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prepare = load("yudx_prepare", HERE / "prepare.py")
scenarios = load("yudx_scenarios", HERE / "scenarios.py")
# configure.py already writes a real ID for every board, so the two
# placeholder swaps in prepare.py would only print a warning here.
prepare.CONFIG_REPLACEMENTS = {
    key: value for key, value in prepare.CONFIG_REPLACEMENTS.items()
    if key.startswith("~/") or key.startswith("toolhead:")}
configure = load("yudx_configure", ROOT / "configure.py")


def option(extra, name):
    """The value of one option in the extra argument list, or None."""
    extra = list(extra)
    if name in extra:
        return extra[extra.index(name) + 1]
    return None


def carriage(extra):
    """The carriage answer these flags build: the Tool-Lite unless stated."""
    return option(extra, "--toolhead-board") or "tool-lite"


def board_ids(extra):
    """IDs that fit the wiring: the Hydra is on USB, the Tool-Lite on CAN."""
    return "/dev/serial/by-id/usb-Klipper_test_hydra", TOOLHEAD_ID


def write_layout(layout, dest, extra=(), label=None, machine=None):
    """Build one layout's test copy and return its run.test path.

    `machine` is one shape from variants.py: the case then carries that
    printer.cfg, so AB or AWD and the leveling section change with the case.
    """
    folder = dest / (label or layout)
    generated = folder / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    direct = carriage(extra) == "none"
    hydra, toolhead = board_ids(extra)
    quiet_out, quiet_err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(quiet_out),             contextlib.redirect_stderr(quiet_err):
        configure.main(["--out", str(generated), "--heater-board", layout,
                        "--hydra", hydra, "--toolhead", toolhead,
                        "--force"] + list(extra))
    # A Linux temp path: klippy runs in WSL and cannot open a Windows path.
    variables = "/tmp/yudx_{}_variables.cfg".format(label or layout)
    for cfg in sorted(generated.glob("*.cfg")):
        text = cfg.read_text(encoding="utf-8")
        if direct:
            # Keep the variables-file swap; drop the `toolhead:` pin swaps.
            config_map = {
                key: value
                for key, value in prepare.CONFIG_REPLACEMENTS.items()
                if key.startswith("~/printer_data")
            }
            text = prepare.test_copy(text, cfg.name, config_map, {})
            for pin, real in DIRECT_PINS.items():
                text = text.replace(pin, real)
        else:
            text = prepare.test_copy(text, cfg.name)
            # --part-fans 2 asks for a second part-fan pin, which no board
            # table here fills: the test copy takes a free RP2040 pin.
            text = text.replace("toolhead:__PART_FAN2_PIN__", "toolhead:gpio15")
        text = text.replace("/tmp/yudx_test_variables.cfg", variables)
        cfg.write_text(text, encoding="utf-8")
    printer = (scenarios.machine_text(machine) if machine
               else (HERE / "printer.cfg").read_text(encoding="utf-8"))
    (folder / "printer.cfg").write_text(printer, encoding="utf-8")
    boards = dict(LAYOUT_DICTS[layout])
    boards["toolhead"] = "rp2040.dict"
    mapping = " ".join(
        "{}={}".format(name, dictionary) for name, dictionary in boards.items())
    test = (HERE / "yudx.test").read_text(encoding="utf-8")
    cases = [
        DICTIONARY_LINE + MAIN_DICT + " " + mapping
        if line.startswith(DICTIONARY_LINE) else line
        for line in test.splitlines()
    ]
    run_test = folder / "run.test"
    run_test.write_text("\n".join(cases) + "\n",
                       encoding="utf-8")
    # The heater scheduler has its own script. It gets the same boards, so a
    # layout is checked for its macros and for its heat queue in one case.
    heat = (HERE / "heat.test").read_text(encoding="utf-8")
    if layout == "micro4":
        if HYDRA_WAIT not in heat:
            raise RuntimeError("heat.test no longer holds the Hydra wait block")
        heat = heat.replace(HYDRA_WAIT, MICRO4_HEAT)
    heat_cases = [
        DICTIONARY_LINE + MAIN_DICT + " " + mapping
        if line.startswith(DICTIONARY_LINE) else line
        for line in heat.splitlines()
    ]
    (folder / "heat.test").write_text("\n".join(heat_cases) + "\n",
                                      encoding="utf-8")
    return run_test

def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=None,
                        help="folder for the copies (default: a new temp folder)")
    parser.add_argument("--tools", default=None,
                        help="tool count to generate (default: 8)")
    parser.add_argument("--toolhead-board", default=None,
                        choices=CARRIAGES,
                        help="carriage wiring to generate: tool-lite (default, "
                             "the Fly Tool-Lite CAN) or none (direct wiring)")
    parser.add_argument("--matrix", action="store_true",
                        help="one copy per layout, carriage and tool count "
                             "({} x {} x {} = {} cases)".format(
                                 len(LAYOUT_DICTS), len(CARRIAGES),
                                 len(TOOL_COUNTS),
                                 len(LAYOUT_DICTS) * len(CARRIAGES) *
                                 len(TOOL_COUNTS)))
    parser.add_argument("--scenarios", action="store_true",
                        help="one copy per case of scenarios.py: every answer "
                             "configure.py reads, as a covering array")
    args = parser.parse_args()
    extra = []
    if args.tools:
        extra += ["--tools", args.tools]
    if args.toolhead_board:
        extra += ["--toolhead-board", args.toolhead_board]
    dest = args.out or Path(tempfile.mkdtemp(prefix="yudx-layouts-"))
    dest.mkdir(parents=True, exist_ok=True)
    if args.scenarios:
        for number, case in enumerate(scenarios.cases(), 1):
            name = scenarios.label(number, case)
            print("{}: {}".format(name, write_layout(
                case["heater"], dest, scenarios.configure_args(case), name,
                machine=case["machine"])))
        return
    if args.matrix:
        for layout in LAYOUT_DICTS:
            for carriage in CARRIAGES:
                for tools in TOOL_COUNTS:
                    label = "{}-{}-t{}".format(layout, carriage, tools)
                    case = ["--toolhead-board", carriage,
                            "--tools", str(tools)]
                    print("{}: {}".format(
                        label, write_layout(layout, dest, case, label)))
        return
    for layout in LAYOUT_DICTS:
        print("{}: {}".format(layout, write_layout(layout, dest, extra, layout)))


if __name__ == "__main__":
    main()

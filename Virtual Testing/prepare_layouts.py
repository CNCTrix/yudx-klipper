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
HYDRA_ID = "0123456789ab"
TOOLHEAD_ID = "89abcdef0123"
DICTIONARY_LINE = "DICTIONARY "

# The rear boards of each layout and the firmware dictionary that describes
# them. Every rear board in the two multi-board sets is an RP2040.
LAYOUT_DICTS = {
    "hydra": {"Hydra": "stm32f446.dict"},
    "micro4": {
        "HOTEND_1_2": "rp2040.dict",
        "HOTEND_3_4": "rp2040.dict",
        "HOTEND_5_6": "rp2040.dict",
        "HOTEND_7_8": "rp2040.dict",
    },
    "tool-lite-x9": {
        "HOTEND_{}".format(n): "rp2040.dict" for n in range(1, 9)
    },
}


def load(module_name, path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prepare = load("yudx_prepare", HERE / "prepare.py")
# configure.py already writes a real ID for every board, so the two
# placeholder swaps in prepare.py would only print a warning here.
prepare.CONFIG_REPLACEMENTS = {
    key: value for key, value in prepare.CONFIG_REPLACEMENTS.items()
    if not key.startswith("canbus_uuid:")}
configure = load("yudx_configure", ROOT / "configure.py")


def board_ids(extra):
    """IDs that fit the wiring: a USB board wants a serial path, not a UUID."""
    interface = "can"
    if "--interface" in extra:
        interface = extra[list(extra).index("--interface") + 1]
    hydra = HYDRA_ID
    toolhead = TOOLHEAD_ID
    if interface in ("usb", "mixed"):
        hydra = "/dev/serial/by-id/usb-Klipper_test_hydra"
    if interface == "usb":
        toolhead = "/dev/serial/by-id/usb-Klipper_test_toolhead"
    return hydra, toolhead


def write_layout(layout, dest, extra=()):
    """Build one layout's test copy and return its run.test path."""
    folder = dest / layout
    generated = folder / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        hydra, toolhead = board_ids(extra)
        configure.main(["--out", str(generated), "--heater-board", layout,
                        "--hydra", hydra, "--toolhead", toolhead,
                        "--force"] + list(extra))
    # A Linux temp path: klippy runs in WSL and cannot open a Windows path.
    variables = "/tmp/yudx_{}_variables.cfg".format(layout)
    for cfg in sorted(generated.glob("*.cfg")):
        text = prepare.test_copy(cfg.read_text(encoding="utf-8"), cfg.name)
        text = text.replace("/tmp/yudx_test_variables.cfg", variables)
        cfg.write_text(text, encoding="utf-8")
    (folder / "printer.cfg").write_text(
        (HERE / "printer.cfg").read_text(encoding="utf-8"), encoding="utf-8")
    boards = dict(LAYOUT_DICTS[layout])
    boards["toolhead"] = "rp2040.dict"   # the carriage board in every layout
    mapping = " ".join(
        "{}={}".format(name, dictionary) for name, dictionary in boards.items())
    test = (HERE / "yudx.test").read_text(encoding="utf-8")
    lines = [
        DICTIONARY_LINE + MAIN_DICT + " " + mapping
        if line.startswith(DICTIONARY_LINE) else line
        for line in test.splitlines()
    ]
    run_test = folder / "run.test"
    run_test.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return run_test


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=None,
                        help="folder for the copies (default: a new temp folder)")
    parser.add_argument("--tools", default=None,
                        help="tool count to generate (default: 8)")
    parser.add_argument("--interface", default=None,
                        choices=("can", "usb", "mixed", "direct"),
                        help="carriage wiring to generate (default: CAN)")
    args = parser.parse_args()
    extra = []
    if args.tools:
        extra += ["--tools", args.tools]
    if args.interface:
        extra += ["--interface", args.interface]
    dest = args.out or Path(tempfile.mkdtemp(prefix="yudx-layouts-"))
    dest.mkdir(parents=True, exist_ok=True)
    for layout, _ in LAYOUT_DICTS.items():
        print("{}: {}".format(layout, write_layout(layout, dest, extra)))


if __name__ == "__main__":
    main()

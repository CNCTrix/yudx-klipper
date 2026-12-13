#!/usr/bin/env python3
"""Every answer `configure.py` reads, as one covering array.

`configure.py` reads nine answers that each change the finished copy: the
heater layout, the carriage wiring, the tool count, the part-fan count, the
mainboard table, the dock mounting, the build area, the motion, and the shape
of the machine. A full cross product is 57,600 copies. That is more than
anyone can load, and most of the pairs cannot affect each other.

So this module keeps every PAIR of answers instead: each value meets every
other value in at least one case. A fault that needs two answers at once is
still found, and the list stays short enough to load in Klipper's batch
harness. `prepare_layouts.py --scenarios` writes the copies:

    python "Virtual Testing/scenarios.py"

The list is fixed: the same answers give the same cases on every machine.
"""

import importlib.util
import itertools
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(module_name, path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The eight machine shapes the package is written to fit: AB or AWD XY motors,
# on a flying gantry or a fixed gantry with one of four leveling sections.
variants = _load("yudx_variants", HERE / "variants.py")

# One entry per answer: the flag name, then every value it can take.
AXES = (
    ("heater", ("hydra", "micro4", "tool-lite-x9")),
    ("wiring", ("can", "usb", "mixed", "direct", "direct_usb", "usb_can")),
    ("tools", ("4", "5", "6", "7", "8")),
    ("fans", ("1", "2")),
    ("board", ("btt_octopus", "spider_v2_2", "tool_lite", "none")),
    ("dock", ("gantry", "fixed", "front")),
    ("size", ("350x350", "none")),
    ("motion", ("corexy", "monolith")),
    ("machine", tuple(name for name, _, _ in variants.VARIANTS)),
)
NAMES = tuple(name for name, _ in AXES)
VALUES = dict(AXES)

# The wiring answers as configure.py flags. The four builds leave two
# combinations out; both are supported, so both are here.
WIRING = {
    "can": ("--interface", "can"),
    "usb": ("--interface", "usb"),
    "mixed": ("--interface", "mixed"),
    "direct": ("--interface", "direct"),
    "direct_usb": ("--toolhead-board", "none", "--hydra-bus", "usb"),
    "usb_can": ("--toolhead-board", "usb", "--hydra-bus", "can"),
}

DOCK_MOUNTS = {
    "gantry": "flying_gantry",
    "fixed": "fixed_gantry",
    "front": "frame_front_top",
}


def case_pairs(case):
    """Every pair of answers this case carries, in a fixed order."""
    pairs = []
    for index, first in enumerate(NAMES):
        for second in NAMES[index + 1:]:
            pairs.append((first, case[first], second, case[second]))
    return pairs


def cases():
    """A covering array: every pair of values in at least one case."""
    uncovered = set()
    for index, first in enumerate(NAMES):
        for second in NAMES[index + 1:]:
            for one in VALUES[first]:
                for two in VALUES[second]:
                    uncovered.add((first, one, second, two))
    chosen = []
    while uncovered:
        # Take the pair that the fewest cases carry, which is a pair of the
        # two longest lists: the search under it is then the shortest, and
        # sorted() keeps the run the same on every machine.
        first, one, second, two = min(
            sorted(uncovered),
            key=lambda item: -(len(VALUES[item[0]]) * len(VALUES[item[2]])))
        rest = [name for name in NAMES if name not in (first, second)]
        best = None
        for combo in itertools.product(*[VALUES[name] for name in rest]):
            case = dict(zip(rest, combo))
            case[first], case[second] = one, two
            cover = [item for item in case_pairs(case) if item in uncovered]
            if best is None or len(cover) > len(best[1]):
                best = (case, cover)
        uncovered.difference_update(best[1])
        chosen.append({name: best[0][name] for name in NAMES})
    return chosen


def configure_args(case):
    """The configure.py flags for one case."""
    args = ["--heater-board", case["heater"], "--tools", case["tools"],
            "--part-fans", case["fans"],
            "--kinematics", case["motion"],
            "--dock-mount", DOCK_MOUNTS[case["dock"]]]
    args += ["--xy-drive", "awd" if case["machine"].startswith("awd") else "ab"]
    if case["board"] != "none":
        args += ["--mainboard", case["board"]]
    if case["size"] != "none":
        args += ["--size", case["size"]]
    return args + list(WIRING[case["wiring"]])


def machine_text(name):
    """`printer.cfg` for one machine shape, as variants.py builds it."""
    shapes = {entry: (drive, leveling)
              for entry, drive, leveling in variants.VARIANTS}
    drive, leveling = shapes[name]
    text = variants.BASE.read_text(encoding="utf-8")
    if drive == "AWD":
        text = variants.with_awd(text)
    return variants.with_leveling(text, leveling)


def label(number, case):
    """A folder name that states every answer in the case."""
    return "{:02d}_{}".format(number, "_".join(case[name] for name in NAMES))


def main():
    rows = cases()
    print("{} cases, {} values, every pair covered".format(
        len(rows), sum(len(values) for values in VALUES.values())))
    for number, case in enumerate(rows, 1):
        print(label(number, case))
        print("   " + " ".join(configure_args(case)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

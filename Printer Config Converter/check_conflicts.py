#!/usr/bin/env python3
"""Report possible conflicts between an existing printer config and this package.

This is advisory, not automatic: it never edits your files. Point it at your
existing printer.cfg, or at a directory containing your config files:

    python "Printer Config Converter/check_conflicts.py" /path/to/printer.cfg
    python "Printer Config Converter/check_conflicts.py" /path/to/config/

It lists section names and Tn/gcode macro names that both your config and the
toolchanger/ files define. Those are the things to remove or merge before
[include toolchanger/*.cfg] is added.
"""

import argparse
import re
from pathlib import Path

SECTION = re.compile(r"^\s*\[([^\]]+)\]")
INCLUDE = re.compile(r"^\s*\[include\s+([^\]]+)\]", re.IGNORECASE)

HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parent / "toolchanger"


def collect(files):
    found = {}
    includes = []
    for path in files:
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            match = SECTION.match(line)
            if match:
                name = match.group(1).strip()
                found.setdefault(name, []).append(path.name)
            inc = INCLUDE.match(line)
            if inc:
                includes.append((path.name, inc.group(1).strip()))
    return found, includes


def config_files(path):
    if path.is_dir():
        return sorted(path.rglob("*.cfg"))
    return [path]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="printer.cfg or config directory")
    parser.add_argument("--folder", metavar="NAME", default="toolchanger",
                        help="the folder the package is installed in, named in the "
                             "include line it suggests (default: toolchanger). "
                             "Use the same NAME as configure.py")
    args = parser.parse_args()
    marker = "[include {}/*.cfg]".format(args.folder)

    if not args.config.exists():
        raise SystemExit("Not found: {}".format(args.config))
    if not PACKAGE.is_dir():
        raise SystemExit("Cannot find toolchanger/: {}".format(PACKAGE))

    ours, _ = collect(sorted(PACKAGE.glob("*.cfg")))
    theirs, includes = collect(config_files(args.config))

    section_clashes = sorted(
        name for name in set(ours) & set(theirs)
        if not name.startswith("gcode_macro ")
    )
    print("Sections defined by both your config and this package:")
    if not section_clashes:
        print("  none")
    for name in section_clashes:
        print("  [{}]  yours: {}  package: {}".format(
            name, ", ".join(theirs[name]), ", ".join(ours[name])))

    macro_clashes = sorted(
        name for name in set(ours) & set(theirs)
        if name.startswith("gcode_macro ")
    )
    print("\nMacros defined by both:")
    if not macro_clashes:
        print("  none")
    for name in macro_clashes:
        print("  {}  yours: {}  package: {}".format(
            name, ", ".join(theirs[name]), ", ".join(ours[name])))

    print("\nInclude lines found in your config:")
    if not includes:
        print("  none")
    for filename, line in includes:
        print("  {}: [include {}]".format(filename, line))
        if "generated" in line:
            print("     -> this points at the VIRTUAL TEST copy; an install")
            print("        uses {}".format(marker))
    if not any(args.folder in line for _, line in includes):
        print("  -> add {} after removing clashes".format(marker))

    print("\nThis is advisory only. Review each item before editing.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build the virtual test install under a folder of the builder's choosing.

    python "Virtual Testing/prepare_folder_test.py" --folder yudx --out /tmp/yudx-folder

Run `python "Virtual Testing/prepare.py"` first: this copies what it wrote.

On a printer the package sits in a folder of its own (for example
`~/printer_data/config/yudx/`), and `printer.cfg` carries one line,
`[include yudx/*.cfg]`. The default tests use the name `toolchanger`. This
script writes the same install under `--folder NAME`, with the include naming
that folder, so `test_klippy.py` loads it and proves the line resolves from the
folder holding `printer.cfg`.

It writes only into `--out`. Nothing in the repository changes.
"""

import argparse
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENERATED = HERE / "generated"
PRINTER = HERE / "printer.cfg"
TESTS = ("yudx.test", "heat.test")
INCLUDE = "[include generated/*.cfg]"


def folder_name(text):
    """One plain folder name, so the include line stays valid."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", text or ""):
        raise argparse.ArgumentTypeError(
            "use one folder name with letters, digits, dot, dash or underscore, "
            "for example yudx")
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--folder", metavar="NAME", default="toolchanger",
                        type=folder_name,
                        help="the folder the copy is installed in (default: "
                             "toolchanger)")
    parser.add_argument("--out", type=Path, required=True,
                        help="where to write the test install")
    args = parser.parse_args(argv)

    if not GENERATED.is_dir():
        raise SystemExit('No generated copy: run python "Virtual Testing/prepare.py" '
                         'first.')
    text = PRINTER.read_text(encoding="utf-8")
    if INCLUDE not in text:
        raise SystemExit("{} does not carry {}: the test printer.cfg moved"
                         .format(PRINTER, INCLUDE))

    out = args.out.expanduser().resolve()
    if out.exists():
        shutil.rmtree(out)
    (out / args.folder).mkdir(parents=True)
    for src in sorted(GENERATED.glob("*.cfg")):
        shutil.copy(src, out / args.folder / src.name)
    (out / "printer.cfg").write_text(
        text.replace(INCLUDE, "[include {}/*.cfg]".format(args.folder)),
        encoding="utf-8")
    for name in TESTS:
        shutil.copy(HERE / name, out / name)

    print("Wrote {} with [include {}/*.cfg]".format(out, args.folder))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

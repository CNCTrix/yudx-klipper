#!/usr/bin/env python3
"""Create a YUDX-ready COPY of an existing Klipper config.

The original files are never touched. Conflicting sections are commented out
rather than deleted, so everything can be restored. A report lists every change.

Usage:
    python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"

Output:
    Printer Config Converter/converted/        (generated, ignored by Git)
    Printer Config Converter/converted/CONVERSION_REPORT.txt
"""

import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PACKAGE = ROOT / "toolchanger"
OUTPUT = HERE / "converted"

SECTION = re.compile(r"^\s*\[([^\]]+)\]")

# Stock names this package covers with aliases in toolchanger/08_compat.cfg,
# so disabling them here leaves a working PRINT_START / PRINT_END behind.
EXTRA_TARGETS = {
    "gcode_macro PRINT_START",
    "gcode_macro PRINT_END",
}

# The include the finished install needs. The old value pointed at
# Virtual Testing/generated/ (the simulated copy), which does not exist on
# a real printer and made Klipper fail on the first start.
INCLUDE_MARKER = "[include toolchanger/*.cfg]"


def our_section_names():
    names = set()
    for path in sorted(PACKAGE.glob("*.cfg")):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            match = SECTION.match(line)
            if match:
                names.add(match.group(1).strip())
    return names


def split_blocks(lines):
    """Return (preamble, [(section_name, [lines]), ...])."""
    preamble = []
    blocks = []
    current_name = None
    current_lines = []
    for line in lines:
        match = SECTION.match(line)
        if match:
            if current_name is not None:
                blocks.append((current_name, current_lines))
            current_name = match.group(1).strip()
            current_lines = [line]
        elif current_name is None:
            preamble.append(line)
        else:
            current_lines.append(line)
    if current_name is not None:
        blocks.append((current_name, current_lines))
    return preamble, blocks


def collect_stock_mcus(files):
    """Stock toolhead MCUs declared anywhere in the given files.

    The section that declares `[mcu EBBCan]` and the sections that use its pins
    are often in different files (printer.cfg and macros.cfg), so the names are
    gathered across the whole set before any file is converted.
    """
    names = set()
    for src in files:
        text = src.read_text(encoding="utf-8", errors="replace")
        _, blocks = split_blocks(text.splitlines(keepends=True))
        names |= stock_mcu_names(blocks)
    return names


def stock_mcu_names(blocks):
    """Every MCU that is not the printer's own mainboard.

    A donor printer keeps its mainboard as the unnamed [mcu] section. Any other
    MCU is a stock toolhead board (EBB, SB2209, extra_mcu, ...), and the YUDX
    changer replaces the toolhead it serves, so it is removed with it.
    """
    names = set()
    for name, _ in blocks:
        parts = name.split()
        if len(parts) == 2 and parts[0].lower() == "mcu":
            names.add(parts[1])
    return names


def shown(path):
    """Report paths relative to the repo when possible, absolute otherwise."""
    try:
        return path.relative_to(ROOT)
    except ValueError:
        return path


def comment_block(block_lines):
    result = []
    for line in block_lines:
        if not line.strip():
            result.append(line)
        elif line.lstrip().startswith("#"):
            result.append(line)
        else:
            result.append("# " + line.rstrip("\n") + "\n")
    return result


def convert_file(src, dest, targets, stock, report):
    text = src.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines(keepends=True)
    preamble, blocks = split_blocks(lines)
    out = list(preamble)

    pin_ref = None
    if stock:
        pin_ref = re.compile(r"\b(?:{}):".format("|".join(re.escape(n) for n in sorted(stock))))

    for name, block in blocks:
        # Only live lines count: a commented-out pin cannot break Klipper, and
        # matching comments once disabled a mainboard [mcu] block that merely
        # mentioned the stock board by name.
        body = "".join(line for line in block
                       if not line.lstrip().startswith("#"))
        parts = name.split()
        is_stock_mcu = len(parts) == 2 and parts[0].lower() == "mcu"
        hit = pin_ref.search(body) if pin_ref else None
        disable = name in targets or is_stock_mcu or bool(hit)
        if disable:
            reason = []
            if name in targets:
                reason.append("defined by YUDX")
            if is_stock_mcu:
                reason.append("stock toolhead MCU, removed with the stock toolhead")
            elif hit:
                reason.append("uses {} pins of the removed stock toolhead MCU".format(
                    hit.group(0)[:-1]))
            report.append("{}: [{}] disabled ({})".format(
                shown(dest), name, ", ".join(reason)))
            out.append("# YUDX converter: disabled [{}]\n".format(name))
            out.extend(comment_block(block))
        else:
            out.extend(block)

    # Comment out any include of a toolchanger folder or of a Virtual Testing
    # "generated" copy: that path does not exist on a printer, and leaving it
    # in made Klipper fail on the first start.
    cleaned = []
    for line in out:
        if re.match(r"^\s*\[include\s+[^\]]*(toolchanger|generated)", line, re.IGNORECASE):
            cleaned.append("# YUDX converter: replaced include\n")
            cleaned.append("# " + line.rstrip("\n") + "\n")
        else:
            cleaned.append(line)
    out = cleaned

    if dest.name == "printer.cfg":
        if not any(INCLUDE_MARKER in line for line in out):
            out.append("\n" + INCLUDE_MARKER + "\n")
            report.append("{}: added {}".format(shown(dest), INCLUDE_MARKER))

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("".join(out), encoding="utf-8")


def main():
    if len(sys.argv) < 2:
        raise SystemExit(
            'Usage: python "Printer Config Converter/convert_config.py" <config-directory-or-file>'
        )
    source = Path(sys.argv[1]).resolve()
    if not source.exists():
        raise SystemExit("Not found: {}".format(source))

    targets = our_section_names() | EXTRA_TARGETS
    files = sorted(source.rglob("*.cfg")) if source.is_dir() else [source]
    if not files:
        raise SystemExit("No .cfg files found in {}".format(source))
    stock = collect_stock_mcus(files)

    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir(parents=True)

    report = []
    for src in files:
        # A single-file source has no path relative to itself, so name the
        # copy after the file instead of writing onto the output folder.
        dest = OUTPUT / (src.name if source.is_file() else src.relative_to(source))
        convert_file(src, dest, targets, stock, report)

    report_path = OUTPUT / "CONVERSION_REPORT.txt"
    report.insert(0, "YUDX automatic conversion report")
    report.insert(1, "================================")
    report.insert(2, "Original files were not modified. Review every change below.")
    report.insert(3, "The converted copy is NOT finished: set pins, dock positions,")
    report.insert(4, "offsets, wipers and park coordinates before testing.")
    report.append("")
    report.append('Next: python "Printer Config Converter/check_conflicts.py" "Printer Config Converter/converted"')
    report.append("Then: follow Virtual Testing/REAL_PRINTER.md")
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("Converted {} file(s) into {}".format(len(files), OUTPUT))
    print("Report: {}".format(report_path))
    for line in report[5:]:
        print("  " + line)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Create a YUDX-ready COPY of an existing Klipper config.

The original files are never touched. Conflicting sections are commented out
rather than deleted, so everything can be restored. A report lists every change.

Usage:
    python "Printer Config Converter/convert_config.py" "Printer Config Converter/my_printer"
    python "Printer Config Converter/convert_config.py" ~/printer_data/config --out ~/yudx-copy
    python "Printer Config Converter/convert_config.py" ~/printer_data/config --dry-run

Output:
    Printer Config Converter/converted/        (default; ignored by Git)
    <--out>/CONVERSION_REPORT.txt

The conversion is refused when it would disable a motion section - a stepper,
a carriage or its TMC block - because losing a motor is not something a report
can fix. Pass --allow-motion-removal only after checking that by hand.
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

# Stock hotend fans are replaced by [fan_generic hotend_fan] in the package.
# Both common stock section names must go with the stock toolhead.
STOCK_TOOLHEAD_FANS = {
    "heater_fan",
    "heater_fan hotend_fan",
}

# The YUDX defines its own [extruder], so the donor's extruder driver block
# goes with it. That block often sits on the mainboard, where no pin names the
# removed board, so it used to survive: an early conversion kept a
# [tmc2209 extruder] whose run_current belonged to the old motor. The YUDX
# block is in tool_0.cfg, commented until the builder sets a pin and current.
STOCK_EXTRUDER_DRIVER = re.compile(r"^tmc\d{3,4}\s+extruder\d*$")

# Sections that only exist for another section, and cannot load without it.
# A resonance tester whose accelerometer left with the stock toolhead is not
# a warning: Klipper refuses a config it cannot resolve.
DEPENDENT_ON = {
    "resonance_tester": ("accel_chip",),
}

# Sections the machine needs to move. If removing the stock toolhead MCU would
# also remove one of these, the printer would look fine and drive half its axes,
# so main() refuses before writing anything.
MOTION = re.compile(
    r"^(?:stepper[ _]|carriage[ _]|tmc2209\s+stepper[ _]|extruder_stepper)")

# A motion section only loses an axis when the removed board carried one of
# these. Some kits put the X endstop on the EBB and the driver on the
# mainboard, so deleting [stepper_x] there would drop an axis that still works.
DRIVER_PINS = ("step_pin", "dir_pin", "enable_pin")


def driver_lost(block, hit):
    """True when a live step/dir/enable line names the removed MCU."""
    for line in block:
        if line.lstrip().startswith("#"):
            continue
        match = re.match(r"\s*([A-Za-z0-9_]+)\s*[:=]\s*(.*)", line)
        if match and match.group(1) in DRIVER_PINS and hit.group(0) in match.group(2):
            return True
    return False

# The include the finished install needs. The old value pointed at
# Virtual Testing/generated/ (the simulated copy), which does not exist on
# a real printer and made Klipper fail on the first start.
#
# `--folder NAME` names the folder the finished copy is installed in, so a
# builder who keeps the package in a folder called `yudx` gets
# `[include yudx/*.cfg]`. `toolchanger` stays the default: every page and test
# names it.
FOLDER = "toolchanger"


def include_marker():
    return "[include {}/*.cfg]".format(FOLDER)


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


def include_target(files, texts):
    """The file the include belongs in: the one that holds [printer].

    A printer's main file is not always called printer.cfg, and looking only for
    that name left the copy without the include and without a word in the report.
    """
    for src in files:
        if re.search(r"^\s*\[printer\]", texts[src], re.MULTILINE):
            return src
    return files[0]


def pin_key(block, hit):
    """Which key of the section carries the removed MCU's pin."""
    for line in block:
        if line.lstrip().startswith("#") or hit.group(0) not in line:
            continue
        match = re.match(r"\s*([A-Za-z0-9_]+)\s*[:=]", line)
        if match:
            return match.group(1)
    return None


def chip_ref(stock):
    """A line that names a removed board instead of a pin on it.

    `[temperature_sensor Toolhead_Temp]` carries `sensor_mcu: extra_mcu`. The
    section belonged to the stock toolhead but names no pin, so the pin search
    never saw it, it stayed live in the copy, and Klipper stopped at start with
    'Unknown pin chip name'. It is the same removal, by its other key name.
    """
    names = "|".join(re.escape(name) for name in sorted(stock))
    return re.compile(
        r"^\s*(?:sensor_)?mcu\s*[:=]\s*({})(?![A-Za-z0-9_])".format(names),
        re.MULTILINE | re.IGNORECASE)


def convert_text(text, dest, targets, stock, report, add_include=False, reasons=None,
                 relocated=None):
    """The converted text and the section names it disabled.

    Nothing is written here: main() plans every file first, so a conversion that
    would remove a motor is refused before it reaches disk.
    """
    lines = text.splitlines(keepends=True)
    preamble, blocks = split_blocks(lines)
    out = list(preamble)
    disabled = []
    reasons = {} if reasons is None else reasons

    pin_ref = None
    if stock:
        pin_ref = re.compile(r"\b(?:{}):".format("|".join(re.escape(n) for n in sorted(stock))))
    chip = chip_ref(stock) if stock else None

    for name, block in blocks:
        # Only live lines count: a commented-out pin cannot break Klipper, and
        # matching comments once disabled a mainboard [mcu] block that merely
        # mentioned the stock board by name.
        body = "".join(line for line in block
                       if not line.lstrip().startswith("#"))
        parts = name.split()
        is_stock_mcu = len(parts) == 2 and parts[0].lower() == "mcu"
        hit = pin_ref.search(body) if pin_ref else None
        chip_hit = chip.search(body) if chip else None
        is_extruder_driver = bool(STOCK_EXTRUDER_DRIVER.match(name))
        disable = (name in targets or is_stock_mcu or bool(hit) or bool(chip_hit)
                   or is_extruder_driver)
        if disable and hit and MOTION.match(name) and not driver_lost(block, hit):
            # Keep the section: its driver is on the mainboard and only another
            # pin - usually the endstop - was on the stock toolhead board.
            key = pin_key(block, hit) or "pin"
            moved = hit.group(0)[:-1]
            out.append("# YUDX converter: [{}] keeps its mainboard driver.\n".format(name))
            out.append("# {}: {} was on the removed stock toolhead board. Wire it to the\n"
                       .format(key, moved))
            out.append("# Tool-Lite or the mainboard, set the pin, then uncomment the line.\n")
            for line in block:
                if hit.group(0) in line and not line.lstrip().startswith("#"):
                    out.append("#" + line)
                else:
                    out.append(line)
            if relocated is not None:
                relocated.append((name, key, moved))
            report.append("{}: [{}] kept; {} was on {} and needs a new pin".format(
                shown(dest), name, key, moved))
            continue
        if disable:
            disabled.append(name)
            reason = []
            if name in STOCK_TOOLHEAD_FANS:
                reason.append("stock hotend fan; replaced by [fan_generic hotend_fan]")
            elif name in targets:
                reason.append("defined by YUDX")
            elif is_extruder_driver:
                reason.append("driver block for the stock extruder; the "
                              "YUDX [extruder] carries its own in tool_0.cfg")
            key = pin_key(block, hit) if hit else None
            if is_stock_mcu:
                reason.append("stock toolhead MCU, removed with the stock toolhead")
            elif hit:
                reason.append("uses {} on the removed stock toolhead MCU {}".format(
                    key or "a pin", hit.group(0)[:-1]))
            elif chip_hit:
                reason.append("its {} line names the removed stock toolhead MCU "
                              "{}".format(key or "sensor_mcu", chip_hit.group(1)))
            reasons[name] = "; ".join(reason)
            report.append("{}: [{}] disabled ({})".format(
                shown(dest), name, ", ".join(reason)))
            out.append("# YUDX converter: disabled [{}]\n".format(name))
            out.extend(comment_block(block))
        else:
            out.extend(block)

    here, extra = drop_dependents("".join(out), disabled, report, dest, reasons)
    disabled.extend(extra)

    # Comment out any include of a toolchanger folder or of a Virtual Testing
    # "generated" copy: that path does not exist on a printer, and leaving it
    # in made Klipper fail on the first start. This package's own include is
    # the exception: a bundle from a machine generator already carries it, so keep
    # that line in place instead of commenting it and adding nothing back.
    cleaned = []
    kept_include = False
    names = "|".join(re.escape(name) for name in ("toolchanger", "generated", FOLDER))
    for line in here.splitlines(keepends=True):
        if re.match(r"^\s*\[include\s+[^\]]*(" + names + ")", line, re.IGNORECASE):
            if line.strip().lower() == include_marker().lower():
                kept_include = True
                cleaned.append(line)
                continue
            cleaned.append("# YUDX converter: replaced include\n")
            cleaned.append("# " + line.rstrip("\n") + "\n")
        else:
            cleaned.append(line)
    out = cleaned

    if add_include and not kept_include:
        if not any(
            line.strip().lower() == include_marker().lower()
            for line in out
            if not line.lstrip().startswith("#")
        ):
            out.append("\n" + include_marker() + "\n")
            report.append("{}: added {}".format(shown(dest), include_marker()))

    return "".join(out), disabled


def drop_dependents(text, disabled, report, dest, reasons):
    """Disable sections whose reason to exist was just removed.

    Runs until the caller's set of removed sections stops changing: a resonance
    tester loses its accelerometer with the stock toolhead, and a TMC block
    cannot outlive the stepper it drives.
    """
    lines = text.splitlines(keepends=True)
    preamble, blocks = split_blocks(lines)
    out = list(preamble)
    gone = set(disabled)
    newly = []
    for name, block in blocks:
        live = "".join(line for line in block
                       if not line.lstrip().startswith("#"))
        parts = name.split()
        head = parts[0].lower() if parts else ""
        target = None
        if head.startswith("tmc") and len(parts) == 2 and parts[1] in gone:
            target = parts[1]
        for key in DEPENDENT_ON.get(head, ()):
            if target:
                break
            match = re.search(r"^\s*" + re.escape(key) + r"\s*[:=]\s*(\S+)",
                              live, re.MULTILINE)
            if not match:
                continue
            for candidate in (match.group(1), match.group(1).split()[0]):
                if candidate in gone:
                    target = candidate
                    break
        if target is None:
            out.extend(block)
            continue
        newly.append(name)
        reasons[name] = "depends on the removed [{}]".format(target)
        report.append("{}: [{}] disabled (depends on the removed [{}])".format(
            shown(dest), name, target))
        out.append("# YUDX converter: disabled [{}]\n".format(name))
        out.extend(comment_block(block))
    return "".join(out), newly


def verify_copy(plans, stock, targets):
    """Problems and warnings in the finished copy, before anything is written.

    A conversion that leaves a live section the YUDX also defines, or a live pin
    on the board that was removed, produces a config that looks converted and
    will not load. Both are hard errors here, on every config, not only on the
    fixtures the tests use.
    """
    problems = []
    warnings = []
    pin_ref = None
    if stock:
        pin_ref = re.compile(r"\b(?:{}):".format(
            "|".join(re.escape(name) for name in sorted(stock))))
    chip = chip_ref(stock) if stock else None
    for dest, text in plans:
        _, blocks = split_blocks(text.splitlines(keepends=True))
        for name, block in blocks:
            if name in targets:
                problems.append("{}: [{}] is still live; the YUDX defines it"
                                .format(shown(dest), name))
            if not pin_ref and not chip:
                continue
            for line in block:
                if line.lstrip().startswith("#"):
                    continue
                if not ((pin_ref and pin_ref.search(line))
                        or (chip and chip.search(line))):
                    continue
                message = "{}: [{}] still names a removed board: {}".format(
                    shown(dest), name, line.strip())
                if name.startswith("gcode_macro") or name.startswith("delayed_gcode"):
                    warnings.append(message + " (it will fail when it runs)")
                else:
                    problems.append(message)
    return problems, warnings


def convert_file(src, dest, targets, stock, report, add_include=None, reasons=None):
    """Convert one file to disk and return what was disabled.

    add_include=None decides it from the file itself, for callers that hand over
    a single config; main() passes the file it chose across the whole set.
    """
    raw = src.read_text(encoding="utf-8", errors="replace")
    if add_include is None:
        add_include = bool(re.search(r"^\s*\[printer\]", raw, re.MULTILINE))
    text, disabled = convert_text(raw, dest, targets, stock, report,
                                  add_include=add_include, reasons=reasons)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    return disabled


USAGE = 'Usage: python "Printer Config Converter/convert_config.py" <config-directory-or-file> ' \
        '[--out DIR] [--folder NAME] [--dry-run] [--allow-motion-removal]'


def folder_name(name):
    """One plain folder name, so the include line stays valid."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name or ""):
        raise SystemExit(
            "--folder {}: use one folder name with letters, digits, dot, dash or "
            "underscore, for example yudx".format(name))
    return name


def parse_arguments(argv):
    source = None
    out = OUTPUT
    folder = FOLDER
    dry = False
    allow_motion = False
    index = 0
    while index < len(argv):
        item = argv[index]
        if item == "--folder":
            index += 1
            if index >= len(argv):
                raise SystemExit("--folder needs a name, for example yudx")
            folder = folder_name(argv[index])
        elif item.startswith("--folder="):
            folder = folder_name(item.split("=", 1)[1])
        elif item == "--out":
            index += 1
            if index >= len(argv):
                raise SystemExit("--out needs a directory")
            out = Path(argv[index]).expanduser().resolve()
        elif item.startswith("--out="):
            out = Path(item.split("=", 1)[1]).expanduser().resolve()
        elif item == "--dry-run":
            dry = True
        elif item == "--allow-motion-removal":
            allow_motion = True
        elif item in ("-h", "--help"):
            raise SystemExit(USAGE)
        elif item.startswith("-"):
            raise SystemExit("Unknown option {}; {}".format(item, USAGE))
        elif source is None:
            source = Path(item).expanduser().resolve()
        else:
            raise SystemExit("One source at a time; got {} and {}; {}".format(
                source, item, USAGE))
        index += 1
    if source is None:
        raise SystemExit(USAGE)
    return source, out, dry, allow_motion, folder


def refuse_unsafe_output(output, source):
    """Refuse an --out that would delete the source, the repo or home.

    main() replaces an existing --out folder, so an output equal to the source,
    its parent, the repository or an ancestor would remove the original files.
    """
    output = Path(output).resolve()
    source = Path(source).resolve()
    repo = HERE.resolve().parent
    for guarded in (source, repo, Path.home().resolve()):
        if output == guarded or output in guarded.parents:
            raise SystemExit(
                "--out {} is or contains {}. Choose an empty or new folder such "
                "as ~/yudx-copy.".format(output, guarded))
    if source.is_dir():
        try:
            output.relative_to(source)
        except ValueError:
            pass
        else:
            raise SystemExit("--out {} is inside {}. A converted copy in the source "
                             "folder would be converted again next run; write it "
                             "somewhere else.".format(output, source))


def main(argv=None):
    global FOLDER
    source, output, dry, allow_motion, FOLDER = parse_arguments(
        sys.argv[1:] if argv is None else argv)
    if not source.exists():
        raise SystemExit("Not found: {}".format(source))
    refuse_unsafe_output(output, source)

    targets = our_section_names() | EXTRA_TARGETS | STOCK_TOOLHEAD_FANS
    files = sorted(source.rglob("*.cfg")) if source.is_dir() else [source]
    if not files:
        raise SystemExit("No .cfg files found in {}".format(source))
    stock = collect_stock_mcus(files)
    texts = {src: src.read_text(encoding="utf-8", errors="replace") for src in files}
    include_file = include_target(files, texts)

    report = []
    plans = []
    disabled = []
    relocated = []
    reasons = {}
    for src in files:
        # A single-file source has no path relative to itself, so name the
        # copy after the file instead of writing onto the output folder.
        dest = output / (src.name if source.is_file() else src.relative_to(source))
        text, removed = convert_text(
            texts[src], dest, targets, stock, report,
            add_include=(src == include_file), reasons=reasons, relocated=relocated)
        plans.append((dest, text))
        disabled.extend(removed)

    motion = sorted(name for name in disabled if MOTION.match(name))
    if motion and not allow_motion:
        detail = "\n".join("  [{}] - {}".format(name, reasons.get(name, "motion section"))
                           for name in motion)
        raise SystemExit(
            "Refusing: this conversion would disable sections the machine needs "
            "to move:\n{}\nThe stock toolhead MCU carries a motor or an endstop as "
            "well as the hotend, so removing it would leave a printer that loads "
            "and drives half its axes.\nRewire whatever that board holds to the "
            "mainboard (or move the motor there), then run this again. If you "
            "have already checked the copy by hand, add --allow-motion-removal."
            .format(detail))

    # A section whose support lived in another file is caught here, after
    # every file has been planned, so the order of the folder does not matter.
    for _ in range(4):
        changed = False
        for index, (dest, text) in enumerate(plans):
            text, newly = drop_dependents(text, disabled, report, dest, reasons)
            if newly:
                disabled.extend(newly)
                changed = True
            plans[index] = (dest, text)
        if not changed:
            break

    problems, warnings = verify_copy(plans, stock, targets)
    if problems:
        raise SystemExit(
            "Refusing: the converted copy would not load, so nothing was "
            "written:\n{}\nEvery section the stock toolhead used has to go "
            "before the YUDX include is added. Run with --dry-run to see the "
            "plan.".format("\n".join("  " + item for item in problems)))

    if relocated:
        print("Kept, with a pin to move off the stock toolhead board:")
        for name, key, mcu in relocated:
            print("  [{}] {} (was {}:...)".format(name, key, mcu))

    if dry:
        print("Dry run on {}: {} file(s), nothing written".format(source, len(files)))
        for line in report:
            print("  " + line)
        if motion:
            print("  motion sections that would go (allowed by flag): {}".format(
                ", ".join(motion)))
        return 0

    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    for dest, text in plans:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")

    report_path = output / "CONVERSION_REPORT.txt"
    removed_names = sorted(set(disabled))
    header = [
        "YUDX automatic conversion report",
        "================================",
        "Original files were not modified. This is only a converted copy.",
        "To use a disabled block again, remove '# ' from every line of that block.",
        "Do not restore the stock toolhead MCU, extruder, probe or fans: YUDX",
        "supplies the new toolhead design and its own sections.",
        "Plugin sections and non-clashing macros are copied unchanged.",
        "Removed {} section(s): {}".format(
            len(removed_names),
            ", ".join("[{}]".format(name) for name in removed_names) or "none"),
        "Everything else - motion, endstops, bed, leveling and plugins - is copied unchanged.",
        "",
        "The converted copy is NOT finished: set pins, dock positions, offsets,",
        "wipers and park coordinates before testing. The package supplies all eight",
        "hotend files (tool_0.cfg through tool_7.cfg) by default.",
        "",
    ]
    report = header + report + [""]
    if relocated:
        report.append("Sections kept, with one pin to move off the stock toolhead board:")
        for name, key, mcu in relocated:
            report.append("  [{}] {} - was {}. Now needs a mainboard or Tool-Lite pin;"
                          " the line is commented out.".format(name, key, mcu))
        report.append("")
    if warnings:
        report.append("Left in the copy, still naming a removed board:")
        for item in warnings:
            report.append("  " + item)
        report.append("")
    if motion:
        report.append("Motion sections disabled on request (--allow-motion-removal):")
        for name in motion:
            report.append("  [{}] - {}".format(name, reasons.get(name, "motion section")))
        report.append("")
    report.extend([
        'Next: python "Printer Config Converter/check_conflicts.py" "{}"'.format(output),
        'Then: python configure.py --from-config "Printer Config Converter/inspection/machine.json" --out <folder>',
        "Then: review the build's BUILD_SHEET.txt and follow docs/bring-your-own-config.md",
        "Then: follow docs/getting-started.md for install and first test",
    ])
    report_path.write_text("\n".join(report) + "\n", encoding="utf-8")

    print("Converted {} file(s) into {}".format(len(files), output))
    print("Report: {}".format(report_path))
    for line in report:
        print("  " + line)
    return 0


if __name__ == "__main__":
    main()

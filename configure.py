#!/usr/bin/env python3
"""Prepare a ready-to-run copy of toolchanger/ for one printer.

The repository's files are never modified: everything is written into a new
directory that you copy into ~/printer_data/config/ (or point [include] at).

    python configure.py --out ~/yudx-install \
        --hydra 1a2b3c4d5e6f --toolhead 0a1b2c3d4e5f \
        --dock-x 10 --dock-y 200 --dock-z 200 --pitch 40 \
        --dock-mount frame_front_top

What it fills in
    * the [mcu] blocks (CAN UUIDs, USB paths, mixed, or direct/no toolhead)
    * every __PLACEHOLDER__ pin it is given with --pin NAME=VALUE; any pin you
      leave out is reported so you can search for it and fill it by hand
    * variable_tool_count when --tools is not 8
    * variable_dock_origin / variable_dock_pitch from --dock-x/--dock-y/--pitch
    * variable_dock_mount from --dock-mount (flying_gantry, fixed_gantry or
      frame_front_top), --dock-style, or a --printer preset
    * variable_dock_position_z from --dock-z (one height for the whole row;
      not used when the docks ride the gantry)

What it deliberately does not decide
    dock direction, clearance/push distances, nozzle offsets, PID values,
    wiper points, park coordinates. Those depend on the machine and are set on
    the printer (SET_DOCK_ROW, SET_WIPE_POS, ...) or in the copied files.

Exit status is 0 when the copy is complete, 2 when placeholders remain.
"""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "toolchanger"
PLACEHOLDER = re.compile(r"__[A-Z0-9_]+__")

CAN_BLOCKS = """[mcu Hydra]
canbus_uuid: {hydra}

[mcu toolhead]
canbus_uuid: {toolhead}
"""
USB_BLOCKS = """[mcu Hydra]
serial: {hydra}

[mcu toolhead]
serial: {toolhead}
"""
MIXED_BLOCKS = """[mcu Hydra]
serial: {hydra}

[mcu toolhead]
canbus_uuid: {toolhead}
"""
DIRECT_BLOCKS = """[mcu Hydra]
canbus_uuid: {hydra}
"""

MCU_BLOCK = re.compile(
    r"^\[mcu Hydra\][\s\S]*?(?=^\[|\Z)", re.MULTILINE
)
TOOLHEAD_OPTIONAL = re.compile(r"^\[mcu toolhead\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)


# Machine profiles live in machines/printers.json so a new printer is one entry,
# not a code change. A profile only pre-fills the dock mount and style, the choices
# follows from the machine's kinematics rather than from a measurement.
MACHINES_PATH = Path(__file__).resolve().parent / "machines" / "printers.json"


def load_machines():
    try:
        return json.loads(MACHINES_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit("Cannot find {}".format(MACHINES_PATH))
    except ValueError as error:
        raise SystemExit("{} is not valid JSON: {}".format(MACHINES_PATH, error))


# The package supports three motion systems and three ways of mounting the docks.
# Every profile is one cell of that grid, so a printer is only ever a shortcut to
# a cell - never a special case.
KINEMATICS = ("corexy", "monolith")
DOCK_STYLES = {
    "gantry": "flying_gantry",   # docks ride on the gantry that moves in Z
    "fixed": "fixed_gantry",     # gantry fixed, bed moves in Z, docks on the frame
}
# frame_front_top is still a supported mounting, but it is a choice on a
# flying-gantry machine rather than a machine class, so it is not a catalogue cell.
DOCK_MOUNTS = ("flying_gantry", "fixed_gantry", "frame_front_top")


def validate_machines(machines):
    problems = []
    for key, machine in machines.items():
        kinematics = machine.get("kinematics")
        style = machine.get("style")
        if kinematics not in KINEMATICS and kinematics != "any":
            problems.append("{}: kinematics must be one of {}".format(
                key, ", ".join(KINEMATICS)))
        if style is not None and style not in DOCK_STYLES:
            problems.append("{}: style must be one of {} or null".format(
                key, ", ".join(DOCK_STYLES)))
        if style in DOCK_STYLES and machine.get("dock_mount") != DOCK_STYLES[style]:
            problems.append("{}: style {} needs dock_mount {}".format(
                key, style, DOCK_STYLES[style]))
    if problems:
        raise SystemExit("{}: {}".format(MACHINES_PATH.name, "; ".join(problems)))


MACHINES = load_machines()
validate_machines(MACHINES)


def print_machines():
    print("Machine profiles in {}".format(MACHINES_PATH.relative_to(
        Path(__file__).resolve().parent)))
    print("Kinematics: {}   Dock styles: {}".format(
        ", ".join(KINEMATICS), ", ".join(DOCK_STYLES)))
    print("")
    for key, machine in MACHINES.items():
        style = machine.get("style")
        print("  {:16} {}".format(key, machine.get("label", "")))
        print("  {:16} kinematics: {:<10} dock style: {:<12} mount: {}".format(
            "", machine.get("kinematics", "?"),
            style or "you choose", machine.get("dock_mount") or "you choose"))
        if machine.get("note"):
            print("  {:16} {}".format("", machine["note"]))
        print("")


def build_mcu(interface, hydra, toolhead):
    if interface == "can":
        return CAN_BLOCKS.format(hydra=hydra, toolhead=toolhead)
    if interface == "usb":
        return USB_BLOCKS.format(hydra=hydra, toolhead=toolhead)
    if interface == "mixed":
        return MIXED_BLOCKS.format(hydra=hydra, toolhead=toolhead)
    return DIRECT_BLOCKS.format(hydra=hydra)


def apply_config(text, args):
    """Rewrite 00_config.cfg: MCU blocks, tool count, dock row."""
    # Drop the template's toolhead block first: the new MCU text carries its own
    # [mcu toolhead] for CAN, USB and mixed, and keeping the original as well
    # produced a duplicate section that Klipper refuses to load.
    text = TOOLHEAD_OPTIONAL.sub("", text)
    text = MCU_BLOCK.sub(build_mcu(args.interface, args.hydra, args.toolhead), text, count=1)
    text = re.sub(
        r"^variable_tool_count:\s*\d+",
        "variable_tool_count:              {}".format(args.tools),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"^variable_dock_origin:\s*\{[^}]*\}",
        "variable_dock_origin:             {{'x': {x}, 'y': {y}}}".format(
            x=args.dock_x, y=args.dock_y),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    text = re.sub(
        r"^variable_dock_pitch:\s*\{[^}]*\}",
        "variable_dock_pitch:              {{'x': {x}, 'y': {y}}}".format(
            x=args.pitch, y=args.pitch_y),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    mount = getattr(args, "dock_mount", "frame_front_top")
    text = re.sub(
        r"^variable_dock_mount:\s*'[^']*'",
        "variable_dock_mount:              '{}'".format(mount),
        text,
        count=1,
        flags=re.MULTILINE,
    )
    dock_z = getattr(args, "dock_z", None)
    if dock_z is not None and mount != "flying_gantry":
        text = re.sub(
            r"^variable_dock_position_z:\s*\S+",
            "variable_dock_position_z:         {}".format(dock_z),
            text,
            count=1,
            flags=re.MULTILINE,
        )
    return text


def fill_placeholders(text, pins):
    for name, value in pins.items():
        text = text.replace("__{}__".format(name), value)
    return text


def parse_pins(values):
    pins = {}
    for item in values or []:
        if "=" not in item:
            raise SystemExit("--pin expects NAME=VALUE, got {!r}".format(item))
        name, value = item.split("=", 1)
        name = name.strip().strip("_").upper()
        value = value.strip()
        if not name:
            raise SystemExit("--pin needs a name, got {!r}".format(item))
        if not value:
            raise SystemExit("--pin {} has no value; give the pin, for example "
                             "--pin {}=toolhead:gpio22".format(name, name))
        if name in pins and pins[name] != value:
            raise SystemExit("--pin {} was given twice, as {!r} and {!r}; keep "
                             "one".format(name, pins[name], value))
        pins[name] = value
    return pins


def available_placeholders():
    """Every __NAME__ the shipped toolchanger/ files contain."""
    names = set()
    for src in sorted(SOURCE.glob("*.cfg")):
        for match in PLACEHOLDER.finditer(src.read_text(encoding="utf-8")):
            names.add(match.group(0).strip("_"))
    return names


def dock_z_label(args):
    """How the copy will treat the dock height, for the summary and the sheet."""
    if args.dock_mount == "flying_gantry":
        return "n/a"
    return "unset" if args.dock_z is None else args.dock_z


SHEET_NAME = "BUILD_SHEET.txt"


def write_build_sheet(out, args, style, remaining, argv):
    """One ordered page for the builder, generated from what this run wrote."""
    missing = sorted({name for _, _, name in remaining})
    toolhead = "none, direct wiring" if args.interface == "direct" else "Mellow Fly Lite"
    builds = 2 if args.interface == "direct" else 3
    adapter = ("none" if args.interface in ("usb", "direct")
               else "UTOC-1 or U2C (the host has no CAN)")
    lines = []
    add = lines.append
    title = "YUDX {}-tool changer - build sheet".format(args.tools)
    add(title)
    add("=" * len(title))
    add("")
    add("Generated for this copy. Everything below refers to the files in this folder.")
    add("")
    add("Machine")
    add("  kinematics: {}   dock style: {}   dock mount: {}".format(
        args.kinematics or "corexy", style or "not set", args.dock_mount))
    add("  tools: {}   interface: {}   toolhead board: {}".format(
        args.tools, args.interface, toolhead))
    add("  firmware builds: {}   CAN adapter: {}".format(builds, adapter))
    add("")
    add("Dock row")
    add("  T0 centre: X{} Y{}   pitch: X{} Y{}   mount: {}".format(
        args.dock_x, args.dock_y, args.pitch, args.pitch_y, args.dock_mount))
    if args.dock_mount == "flying_gantry":
        add("  height: not used, the docks ride the gantry and travel with it in Z")
    elif args.dock_z is None:
        add("  height: unset, and this mount needs one: SET_DOCK_ROW Z=.. sets it")
    else:
        add("  height: {}".format(args.dock_z))
    add("")
    add("Fill these in before starting Klipper")
    if missing:
        for name in missing:
            add("  " + name)
        add("")
        add("  Then run the same command again with --force and one --pin per placeholder:")
        add("    --pin NAME=<value>   for each name above")
    else:
        add("  nothing left: this copy has no placeholders")
    add("")
    add("Then, in this order")
    add("  1. Copy this folder to ~/printer_data/config/toolchanger/ on the host.")
    add("  2. Add [include toolchanger/*.cfg] to printer.cfg.")
    add("  3. FIRMWARE_RESTART. Fix every 'Toolchanger: Error:' line before going on.")
    add("  4. Measure and save the row: SET_DOCK_ROW X=.. Y=.. Z=.. PITCH=..")
    add("     (docs/testers.md step 8; the numbers come off your machine, not this file)")
    add("  5. TEST_DOCK TOOL=0 DRY=1, then CHANGE_TOOL TOOL=1 with cold hotends.")
    add("  6. Calibrate nozzle offsets and the wiper (step 9), then the heating check")
    add("     (step 11) and report with the hardware validation form (step 12).")
    add("")
    add("The run that wrote this sheet:")
    add("  python configure.py " + " ".join(argv) if argv
        else "  (called with defaults)")
    path = Path(out) / SHEET_NAME
    path.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path,
                        help="directory to write the finished copy into (required "
                             "unless --list-printers)")
    parser.add_argument("--interface", default="can",
                        choices=("can", "usb", "mixed", "direct"),
                        help="CAN (default), USB, mixed, or direct wiring")
    parser.add_argument("--hydra", default="__HYDRA_CAN_UUID__",
                        help="Hydra CAN UUID, or its USB path for --interface usb")
    parser.add_argument("--toolhead", default="__TOOLHEAD_CAN_UUID__",
                        help="toolhead board CAN UUID, or its USB path")
    parser.add_argument("--tools", type=int, default=8,
                        help="number of tools (default 8)")
    parser.add_argument("--dock-x", type=float, default=10.0,
                        help="X of the T0 dock centre (default 10)")
    parser.add_argument("--dock-y", type=float, default=0.0,
                        help="Y of the T0 dock centre (default 0)")
    parser.add_argument("--printer", default="custom",
                        help="the machine you are adding the changer to: any key in "
                             "machines/printers.json (default custom). It only "
                             "pre-fills the dock mount and style; see --list-printers")
    parser.add_argument("--list-printers", action="store_true",
                        help="print the machine profiles and exit")
    parser.add_argument("--kinematics", choices=KINEMATICS,
                        help="with --printer custom: corexy or monolith")
    parser.add_argument("--dock-style", choices=tuple(DOCK_STYLES),
                        help="gantry (docks ride the gantry that moves in Z) or "
                             "fixed (fixed gantry, bed moves in Z). Overrides the "
                             "profile's style; --dock-mount still wins")
    parser.add_argument("--dock-mount", default=None,
                        choices=("flying_gantry", "fixed_gantry", "frame_front_top"),
                        help="where the docks are bolted: flying_gantry rides on the "
                             "moving gantry, fixed_gantry is a fixed-gantry printer "
                             "with a moving Z bed, frame_front_top hangs them on the "
                             "front of the frame. Omitted: the --printer preset, "
                             "else frame_front_top")
    parser.add_argument("--dock-z", type=float, default=None,
                        help="dock height (Z) in mm; one value for the row. "
                             "Ignored for --dock-mount flying_gantry. Without it "
                             "a frame-mounted copy loads but tool changes are "
                             "refused until SET_DOCK_ROW Z=... is run")
    parser.add_argument("--pitch", type=float, default=40.0,
                        help="dock spacing along X (default 40; measure your row)")
    parser.add_argument("--pitch-y", type=float, default=0.0,
                        help="dock spacing along Y (default 0)")
    parser.add_argument("--pin", action="append", metavar="NAME=VALUE",
                        help="fill __NAME__ with VALUE, e.g. --pin PROBE_PIN=toolhead:gpio22")
    parser.add_argument("--force", action="store_true",
                        help="overwrite --out if it already exists")
    args = parser.parse_args(argv)
    extra_args = list(sys.argv[1:] if argv is None else argv)

    if args.list_printers:
        print_machines()
        return 0
    if args.out is None:
        parser.error("--out is required")
    if args.printer not in MACHINES:
        raise SystemExit("Unknown printer {!r}. Known profiles: {}. Run --list-printers "
                         "to see them.".format(args.printer, ", ".join(MACHINES)))

    machine = MACHINES[args.printer]
    style = args.dock_style or machine.get("style")
    if args.dock_style and args.dock_mount and DOCK_STYLES[args.dock_style] != args.dock_mount:
        print("note: --dock-mount {} overrides --dock-style {}".format(
            args.dock_mount, args.dock_style), file=sys.stderr)
    if args.dock_mount is None:
        args.dock_mount = (DOCK_STYLES.get(style) or machine.get("dock_mount")
                           or "frame_front_top")

    if args.printer == "custom":
        print("machine: custom build - {} kinematics, dock style {}, mount {}".format(
            args.kinematics or "corexy", style or "not set", args.dock_mount))
    elif machine.get("dock_mount") and args.dock_mount == machine["dock_mount"]:
        print("machine: {} - dock mount preset to {} ({})".format(
            machine.get("label", args.printer), args.dock_mount,
            machine.get("note", "")))
    else:
        print("machine: {} - dock mount {}".format(
            machine.get("label", args.printer), args.dock_mount))

    if not SOURCE.is_dir():
        raise SystemExit("Cannot find toolchanger/ next to configure.py")
    tool_files = len(sorted(SOURCE.glob("tool_*.cfg")))
    if args.tools < 1 or args.tools > tool_files:
        raise SystemExit("--tools must be 1..{}: this copy has {} tool files "
                         "(tool_0..tool_{})".format(
                             tool_files, tool_files, tool_files - 1))
    if args.pitch <= 0:
        raise SystemExit("--pitch is the spacing between docks and must be "
                         "greater than 0; got {}".format(args.pitch))

    # Everything is checked before --force replaces an existing copy, so a typo
    # cannot cost the builder the copy they already filled in.
    pins = parse_pins(args.pin)
    known = available_placeholders()
    unknown = sorted(set(pins) - known)
    if unknown:
        raise SystemExit("Unknown --pin name(s): {}. Known names: {}".format(
            ", ".join(unknown), ", ".join(sorted(known))))

    boards = ["Hydra"] if args.interface == "direct" else ["Hydra", "toolhead"]
    stale = [name for name, value in
             (("Hydra", args.hydra), ("toolhead", args.toolhead))
             if name in boards and value.startswith("__")]
    if stale:
        print("warning: the {} ID placeholder is still in the copy; fill it in "
              "before starting Klipper".format("/".join(stale)), file=sys.stderr)

    out = args.out.expanduser().resolve()
    if out.is_file():
        raise SystemExit("{} is a file; --out needs a directory".format(out))
    if out.exists():
        if not args.force:
            raise SystemExit("{} already exists; pass --force to replace it".format(out))
        shutil.rmtree(out)
    out.mkdir(parents=True)

    remaining = []
    for src in sorted(SOURCE.glob("*.cfg")):
        text = src.read_text(encoding="utf-8")
        if src.name == "00_config.cfg":
            text = apply_config(text, args)
        text = fill_placeholders(text, pins)
        for line_no, line in enumerate(text.splitlines(), 1):
            for match in PLACEHOLDER.finditer(line.split("#", 1)[0]):
                remaining.append((src.name, line_no, match.group(0)))
        (out / src.name).write_text(text, encoding="utf-8")

    print("Wrote {} files to {}".format(len(list(out.glob('*.cfg'))), out))
    print("  printer: {}   interface: {}   tools: {}   dock mount: {}   "
          "dock T0: X{} Y{} Z{}   pitch: X{} Y{}".format(
              args.printer, args.interface, args.tools, args.dock_mount,
              args.dock_x, args.dock_y, dock_z_label(args),
              args.pitch, args.pitch_y))
    toolhead_board = "none, direct wiring" if args.interface == "direct" else "Mellow Fly Lite"
    adapter = ("none" if args.interface in ("usb", "direct")
               else "UTOC-1 or U2C (the host has no CAN)")
    print("  build: toolhead board: {}; firmware builds: {}; CAN adapter: {}".format(
        toolhead_board, 2 if args.interface == "direct" else 3, adapter))
    sheet = write_build_sheet(out, args, style, remaining, extra_args)
    print("  build sheet: {}".format(sheet))

    if args.dock_z is None and args.dock_mount != "flying_gantry":
        print("warning: no --dock-z, so the copy has no dock height; run "
              "SET_DOCK_ROW X=.. Y=.. Z=.. on the printer before a tool change",
              file=sys.stderr)
    if remaining:
        print("\nStill to fill by hand ({}):".format(len(remaining)))
        for name, line_no, token in remaining[:20]:
            print("  {:<16} line {:<4} {}".format(name, line_no, token))
        if len(remaining) > 20:
            print("  ... and {} more".format(len(remaining) - 20))
        print("\nRe-run with --pin NAME=VALUE for each one, then install.")
        return 2
    print("\nNo placeholders left. Copy this folder to "
          "~/printer_data/config/toolchanger/ and add "
          "[include toolchanger/*.cfg] to printer.cfg.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

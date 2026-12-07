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
      frame_front_top), or from the --printer preset (voron-24, voron-trident,
      sv08, custom) when --dock-mount is omitted
    * variable_dock_position_z from --dock-z (one height for the whole row;
      not used when the docks ride the gantry)

What it deliberately does not decide
    dock direction, clearance/push distances, nozzle offsets, PID values,
    wiper points, park coordinates. Those depend on the machine and are set on
    the printer (SET_DOCK_ROW, SET_WIPE_POS, ...) or in the copied files.

Exit status is 0 when the copy is complete, 2 when placeholders remain.
"""

import argparse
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
canbus_uuid: {hydra}

[mcu toolhead]
serial: {toolhead}
"""
DIRECT_BLOCKS = """[mcu Hydra]
canbus_uuid: {hydra}
"""

MCU_BLOCK = re.compile(
    r"^\[mcu Hydra\][\s\S]*?(?=^\[|\Z)", re.MULTILINE
)
TOOLHEAD_OPTIONAL = re.compile(r"^\[mcu toolhead\][\s\S]*?(?=^\[|\Z)", re.MULTILINE)


# Machines people actually convert. The preset only pre-fills --dock-mount, the
# one choice that follows from the machine's kinematics rather than from a
# measurement; the dock row, offsets and pins are always the builder's.
PRESETS = {
    "custom": {
        "dock_mount": None,
        "note": "your own build, or a converted printer; pass --dock-mount yourself",
    },
    "voron-24": {
        "dock_mount": "flying_gantry",
        "note": "Voron 2.4 / Formbot 2.4 kit: the gantry moves in Z",
    },
    "voron-trident": {
        "dock_mount": "fixed_gantry",
        "note": "Voron Trident: the bed moves in Z, the gantry is fixed",
    },
    "sv08": {
        "dock_mount": "flying_gantry",
        "note": "Sovol SV08: the gantry moves in Z",
    },
}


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
    if dock_z is not None:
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
        pins[name.strip().upper()] = value.strip()
    return pins


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True, type=Path,
                        help="directory to write the finished copy into")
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
    parser.add_argument("--printer", default="custom", choices=tuple(PRESETS),
                        help="the machine you are adding the changer to: "
                             + ", ".join(PRESETS)
                             + " (default custom). It only pre-fills --dock-mount")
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

    preset = PRESETS[args.printer]
    if args.dock_mount is None:
        args.dock_mount = preset["dock_mount"] or "frame_front_top"
    if args.printer != "custom" and args.dock_mount == preset["dock_mount"]:
        print("printer: {} - dock mount preset to {} ({})".format(
            args.printer, args.dock_mount, preset["note"]))

    if not SOURCE.is_dir():
        raise SystemExit("Cannot find toolchanger/ next to configure.py")
    if args.tools < 1 or args.tools > 32:
        raise SystemExit("--tools must be 1..32")
    if args.interface != "direct" and (
            args.hydra.startswith("__") or args.toolhead.startswith("__")):
        print("warning: the Hydra/toolhead ID placeholders are still in the "
              "copy; fill them in before starting Klipper", file=sys.stderr)

    out = args.out.expanduser().resolve()
    if out.exists():
        if not args.force:
            raise SystemExit("{} already exists; pass --force to replace it".format(out))
        shutil.rmtree(out)
    out.mkdir(parents=True)

    pins = parse_pins(args.pin)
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
              args.dock_x, args.dock_y,
              "unset" if args.dock_z is None else args.dock_z,
              args.pitch, args.pitch_y))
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

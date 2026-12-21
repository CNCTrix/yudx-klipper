#!/usr/bin/env python3
"""Run one real stock config through the whole chain, then build a test install.

    python "Virtual Testing/prepare_chain_test.py" --out /tmp/yudx-chain
    cd ~/klipper
    ~/klippy-env/bin/python scripts/test_klippy.py \\
        -d "<repo>/Virtual Testing/dict" /tmp/yudx-chain/install/chain.test -v

The steps are the ones a builder follows, in order:

    1. inspect_config.py  --folder NAME   read the machine, write machine.json
    2. convert_config.py  --folder NAME   comment out the stock toolhead
    3. configure.py --from-config         build the package for that machine
    4. install the build as NAME/ beside the converted printer.cfg

Both test files then load: `chain.test` runs the changer macros and `heat.test`
runs the heating queue. This is the check that found two faults the generated
copies never show, because those copies are not converted from a real file.

The sample is `Virtual Testing/examples/sv08` unless `--sample` names another
folder. That snapshot comes from a vendor fork, so four things in it belong to
the fork and not to Klipper: the `[z_offset_calibration]` and `[probe_pressure]`
plugins, two `[gcode_shell_command]` sections, and a start-up
`BED_MESH_PROFILE LOAD=default` for a saved mesh that does not exist here. The
install drops or comments those, and says so, because mainline Klipper has no
such plugins and the run has no saved profile. A real printer keeps its own
fork and its mesh, so none of that is a package fault.

Nothing in the repository changes: every copy goes to `--out`.
"""

import argparse
import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DEFAULT_SAMPLE = HERE / "examples" / "sv08"
DEFAULT_FOLDER = "yudx"

# Mainline Klipper has none of these; a vendor fork does.
VENDOR_SECTIONS = {"z_offset_calibration", "probe_pressure"}
# A vendor fork's own macro files that make no sense outside it.
VENDOR_FILES = {"get_ip.cfg"}
TOOLHEAD_ID = "89abcdef0123"
HYDRA_ID = "/dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00"

_spec = importlib.util.spec_from_file_location(
    "yudx_prepare", HERE / "prepare.py")
prepare = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepare)


def split_blocks(text):
    """Split a config into [[header, body_lines], ...]; the preamble has ""."""
    blocks = [["", []]]
    for line in text.splitlines(keepends=True):
        if line.startswith("["):
            blocks.append([line, []])
        else:
            blocks[-1][1].append(line)
    return blocks


def run(args):
    """Run one step of the chain and return its exit code, allowing a 2."""
    result = subprocess.run([sys.executable] + args, cwd=str(REPO),
                            capture_output=True, text=True)
    if result.returncode not in (0, 2):
        raise SystemExit(
            "{}\n{}".format(" ".join(args), (result.stderr or result.stdout)[-2000:]))
    return result.returncode


def strip_vendor(text):
    """Drop the sections mainline Klipper does not have; keep everything else."""
    kept, dropped = [], []
    for head, body in split_blocks(text):
        name = head.strip().strip("[]")
        if name in VENDOR_SECTIONS or name.lower().startswith("gcode_shell_command"):
            dropped.append(name)
            continue
        if name == "mcu":
            body = [re.sub(r"^serial:.*$", "serial: /dev/null", line) for line in body]
        kept.append([head, body])
    return "".join(head + "".join(body) for head, body in kept), dropped


def build_install(build, copy, install, folder):
    """The install: the package as `folder/`, the converted machine beside it."""
    if install.exists():
        shutil.rmtree(install)
    (install / folder).mkdir(parents=True)

    # The changer half, with the substitutions prepare.py makes for the
    # harness: CAN ids that open /dev/null, delayed gcode as callable macros,
    # and the saved variables in the temp folder.
    for src in sorted(build.glob("*.cfg")):
        (install / folder / src.name).write_text(
            prepare.test_copy(src.read_text(encoding="utf-8"), src.name),
            encoding="utf-8")

    dropped = []
    for src in sorted(copy.glob("*.cfg")):
        if src.name in VENDOR_FILES:
            continue
        text, names = strip_vendor(src.read_text(encoding="utf-8"))
        dropped += names
        # A fork's own macro file that is not copied must not be included.
        for name in VENDOR_FILES:
            text = re.sub(
                r"^[ \t]*\[include[ \t]+" + re.escape(name) + r"\][ \t]*\r?\n",
                "", text, flags=re.MULTILINE)
        if src.name == "printer.cfg":
            text = text.replace("cycle_time: 5", "cycle_time: 1")
            text = re.sub(r"^max_accel_to_decel:.*\n", "", text, flags=re.MULTILINE)
            text = text.rstrip("\n") + (
                "\n\n[respond]\n[force_move]\nenable_force_move: True\n")
        # The donor loads its saved "default" mesh at start; this run has none.
        text = text.replace(
            "BED_MESH_PROFILE LOAD=default",
            "# BED_MESH_PROFILE LOAD=default (harness: no saved profile)")
        (install / src.name).write_text(text, encoding="utf-8")
    return dropped


def write_tests(install, folder):
    """The two test files, as prepared for the default folder."""
    test = (
        "# The whole chain: a converted stock config with the package as {}/\n"
        "DICTIONARY stm32f103.dict Hydra=stm32f446.dict toolhead=rp2040.dict\n"
        "CONFIG printer.cfg\n"
        "\n"
        "SET_KINEMATIC_POSITION X=0 Y=0 Z=0\n"
        "SET_DOCK_ROW X=10 Y=100 Z=200 PITCH=40\n"
        "SET_DOCK TOOL=1 X=50 Y=100\n"
        "TEST_DOCK TOOL=0 DRY=1\n"
        "CHANGE_TOOL TOOL=1\n"
        "CHANGE_TOOL TOOL=0\n"
        "SET_TOOL_LED TOOL=0 SAVE=1 R=1.0 G=0.4 B=0.0\n"
        "SET_TOOL_LED TOOL=0\n"
        "PAUSE\n"
        "RESUME\n"
        "CANCEL_PRINT\n"
        "HEAT_STATUS\n"
        "_TCH_POWER_STATUS\n"
    )
    (install / "chain.test").write_text(test.format(folder), encoding="utf-8")
    shutil.copy(HERE / "heat.test", install / "heat.test")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sample", type=Path, default=DEFAULT_SAMPLE,
                        help="the stock config folder (default: the SV08 snapshot)")
    parser.add_argument("--folder", default=DEFAULT_FOLDER,
                        help="the folder the package is installed in (default: yudx)")
    parser.add_argument("--out", type=Path, required=True,
                        help="where to write the copies")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.folder or ""):
        raise SystemExit("--folder {}: use one folder name, for example yudx"
                         .format(args.folder))

    sample = args.sample.expanduser().resolve()
    if not (sample / "printer.cfg").exists():
        raise SystemExit("No printer.cfg in {}: --sample takes a stock config folder"
                         .format(sample))
    out = args.out.expanduser().resolve()
    if out.exists():
        shutil.rmtree(out)
    source = out / "src"
    out.mkdir(parents=True)
    shutil.copytree(sample, source)

    print("1. inspect  - read {} and name the folder {}".format(sample.name, args.folder))
    run(["Printer Config Converter/inspect_config.py", str(source),
         "--folder", args.folder, "--out", str(out / "scan")])
    machine = out / "scan" / "machine.json"
    if not machine.exists():
        raise SystemExit("The intake wrote no machine.json: read {}/scan.log"
                         .format(out))

    print("2. convert  - comment out the stock toolhead")
    run(["Printer Config Converter/convert_config.py", str(source),
         "--out", str(out / "copy"), "--folder", args.folder])

    print("3. configure - build the package for that machine")
    run(["configure.py", "--from-config", str(machine), "--out", str(out / "build"),
         "--toolhead-board", "tool-lite", "--hydra", HYDRA_ID,
         "--toolhead", TOOLHEAD_ID,
         "--printer", sample.name])

    print("4. install  - the build as {}/ beside the converted config".format(args.folder))
    dropped = build_install(out / "build", out / "copy", out / "install", args.folder)
    write_tests(out / "install", args.folder)

    print("")
    print("install: {}".format(out / "install"))
    print("fork-only sections dropped from the installed copy: {}"
          .format(", ".join(sorted(set(dropped))) or "none"))
    print("run: cd ~/klipper && ~/klippy-env/bin/python scripts/test_klippy.py \\")
    print("       -d \"{}/Virtual Testing/dict\" \"{}/chain.test\" -v"
          .format(REPO, out / "install"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

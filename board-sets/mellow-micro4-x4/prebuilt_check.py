#!/usr/bin/env python3
"""Load this board set into a stock prebuilt-printer config, on a computer.

This is Test 3 in `Virtual Testing/REAL_PRINTER.md`, done by script: the bundled
snapshot of a prebuilt printer in `Virtual Testing/examples/`, with the Micro 4
boards in place of the Hydra and the Tool-Lite on the carriage. Nothing is
heated or moved; it answers one question:

    Will the package load into a real stock config that was not written for it?

    python board-sets/mellow-micro4-x4/prepare_virtual.py   # first
    python board-sets/mellow-micro4-x4/prebuilt_check.py
    cd ~/klipper
    ~/klippy-env/bin/python scripts/test_klippy.py \\
        -d "<repo>/Virtual Testing/dict" \\
        "<repo>/board-sets/mellow-micro4-x4/generated/prebuilt/prebuilt_micro4.test" -v

The copy is written to `generated/prebuilt/`; nothing else is touched. The
snapshot is one sample: its vendor fork adds settings that mainline Klipper does
not have, as every vendor fork does.

The snapshot does not load on mainline Klipper as it stands. Four things in it
belong to the vendor's fork, and this script deals with them so the test shows
the package and not the fork:

  * `[output_pin main_led]` has `cycle_time: 5`; mainline caps it at 3.0.
  * `max_accel_to_decel` in `[printer]` was removed in 2022.
  * `[z_offset_calibration]` and `[gcode_shell_command get_ip]` are plugins that
    mainline Klipper does not have.
  * The stock toolhead MCU `extra_mcu`, and the sections that used it
    (`[adxl345]`, `[resonance_tester]`, `[probe]`, `[extruder]`, its `[fan]`),
    are replaced by the package.

A real conversion keeps the machine's own motion, bed and leveling and takes the
package's `[extruder]`, `[fan]`, `[probe]` and LED sections instead, which is
what this script reproduces.
"""

from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SRC = REPO / "Virtual Testing" / "examples" / "sv08"
GEN = HERE / "generated"
OUT = GEN / "prebuilt"

# Sections the package owns, or that only worked because of `extra_mcu`.
DROP = {
    "mcu extra_mcu",
    "adxl345",
    "resonance_tester",
    "temperature_sensor Toolhead_Temp",
    "probe",
    "probe_pressure",
    "thermistor my_thermistor_e",
    "extruder",
    "tmc2209 extruder",
    "verify_heater extruder",
    "multi_pin fan_pins",
    "fan",
    "heater_fan hotend_fan",
    "save_variables",
    "z_offset_calibration",
}


def split(text):
    """Split a config into [[header, body_lines], ...]; preamble has header ""."""
    blocks = [["", []]]
    for line in text.splitlines(keepends=True):
        if line.startswith("["):
            blocks.append([line, []])
        else:
            blocks[-1][1].append(line)
    return blocks


def main():
    if not GEN.is_dir():
        raise SystemExit("Run prepare_virtual.py first: {}".format(GEN))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "toolchanger").mkdir(exist_ok=True)

    # [gcode_shell_command] is a Moonraker plugin, so get_ip.cfg stays out.
    (OUT / "timelapse.cfg").write_text(
        (SRC / "timelapse.cfg").read_text(encoding="utf-8"), encoding="utf-8"
    )
    for f in sorted(GEN.glob("*.cfg")):
        (OUT / "toolchanger" / f.name).write_text(
            f.read_text(encoding="utf-8"), encoding="utf-8"
        )

    text = (SRC / "printer.cfg").read_text(encoding="utf-8")
    text = text.replace("[include Macro.cfg]\n", "")
    text = text.replace("[include get_ip.cfg]\n", "")

    kept, dropped = [], []
    for head, body in split(text):
        name = head.strip().strip("[]")
        blob = head + "".join(body)
        if name in DROP or "extra_mcu" in blob:
            dropped.append(name)
            continue
        if name == "mcu":
            body = [re.sub(r"^serial:.*$", "serial: /dev/null", line) for line in body]
        kept.append([head, body])

    text = "".join(h + "".join(b) for h, b in kept).rstrip("\n")
    text = text.replace("cycle_time: 5", "cycle_time: 1")
    text = re.sub(r"^max_accel_to_decel:.*\n", "", text, flags=re.MULTILINE)
    # The batch harness has no console, and the test copies turn
    # UPDATE_DELAYED_GCODE into RESPOND. SET_KINEMATIC_POSITION needs
    # force_move enabled to mark the machine homed without moving it.
    text += "\n\n[respond]\n[force_move]\nenable_force_move: True\n"
    text += "\n\n[include toolchanger/*.cfg]\n"
    (OUT / "printer.cfg").write_text(text, encoding="utf-8")

    test = """# Stock prebuilt config + the 4 x Micro 4 board set, virtual only.
# Built by board-sets/mellow-micro4-x4/prebuilt_check.py.
DICTIONARY stm32f103.dict HOTEND_1_2=rp2040.dict HOTEND_3_4=rp2040.dict HOTEND_5_6=rp2040.dict HOTEND_7_8=rp2040.dict toolhead=rp2040.dict
CONFIG printer.cfg

SET_KINEMATIC_POSITION X=0 Y=0 Z=0
SET_DOCK_ROW X=10 Y=100 Z=200 PITCH=40
TEST_DOCK TOOL=0 DRY=1
CHANGE_TOOL TOOL=1
CHANGE_TOOL TOOL=0
PAUSE
RESUME
CANCEL_PRINT
HEAT_STATUS
_TCH_POWER_STATUS
"""
    (OUT / "prebuilt_micro4.test").write_text(test, encoding="utf-8")

    print("wrote {}".format(OUT / "printer.cfg"))
    print("removed from the stock file: {}".format(", ".join(dropped)))


if __name__ == "__main__":
    main()

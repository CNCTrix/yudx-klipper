#!/usr/bin/env python3
"""Pre-flight check for YUDX config compatibility.

Run this BEFORE convert_config.py. It reads your printer.cfg and tells you
what will pass, warn, or fail so you can fix issues before converting.

Usage:
    python "Printer Config Converter/preflight_check.py" \
        "Printer Config Converter/my_printer/printer.cfg"
"""

import argparse
import configparser
import sys
from pathlib import Path


def check_config(cfg_path):
    """Run pre-flight checks on a Klipper printer.cfg for YUDX compatibility.

    Returns (errors, warnings, infos) as lists of strings.
    """
    errors = []
    warnings = []
    infos = []

    try:
        config = configparser.ConfigParser()
        config.read(cfg_path)
    except Exception as exc:
        return [f"Cannot read config file: {exc}"], [], []

    # --- Kinematics ---------------------------------------------------------
    kinematics = config.get("printer", "kinematics", fallback="").lower()
    if kinematics not in ("corexy", "monolith"):
        errors.append(
            f"Kinematics '{kinematics}' not supported. "
            "YUDX supports CoreXY and Monolith only."
        )
    else:
        infos.append(f"Kinematics: {kinematics}")

    # --- Steppers -----------------------------------------------------------
    for stepper in ("stepper_x", "stepper_y", "stepper_z"):
        if stepper not in config:
            errors.append(f"Missing [{stepper}] section")
        else:
            infos.append(f"[{stepper}] found")
            if not config.has_option(stepper, "position_endstop"):
                warnings.append(f"[{stepper}] missing position_endstop")
            if not config.has_option(stepper, "position_max"):
                warnings.append(f"[{stepper}] missing position_max")
            if not config.has_option(stepper, "position_min"):
                if stepper == "stepper_z":
                    warnings.append(
                        f"[{stepper}] missing position_min "
                        "(needed for negative z_offset)"
                    )

    # --- Probe --------------------------------------------------------------
    if "probe" not in config:
        errors.append("Missing [probe] section")
    else:
        infos.append("[probe] found")
        if not config.has_option("probe", "pin"):
            warnings.append("[probe] missing pin")

    # --- Bed heater sensor type ---------------------------------------------
    if "heater_bed" in config:
        if not config.has_option("heater_bed", "sensor_type"):
            warnings.append(
                "[heater_bed] missing sensor_type "
                "(add sensor_type: temperature_mcu or your thermistor type)"
            )

    # --- Extruder -----------------------------------------------------------
    if "extruder" not in config:
        errors.append("Missing [extruder] section")
    else:
        infos.append("[extruder] found")

    # --- Invalid G-code patterns --------------------------------------------
    try:
        with open(cfg_path, "r", encoding="utf-8") as fh:
            content = fh.read()
    except Exception as exc:
        errors.append(f"Cannot read config file for content scan: {exc}")
        content = ""

    if content:
        import re

        # Find G0/G1/G2/G3 with equals parameters (e.g. Y=200)
        if re.search(r"\bG[0-3]\b[^\n`]*\b[A-Za-z]=", content):
            warnings.append(
                "Found G-code with equals parameters (e.g. Y=200). "
                "Klipper uses spaces: Y200"
            )

        # Find SET_GCODE_OFFSET with TOOL argument
        if re.search(r"\bSET_GCODE_OFFSET\b[^\n`]*\bTOOL\b", content, re.IGNORECASE):
            warnings.append(
                "Found SET_GCODE_OFFSET with TOOL argument. "
                "Klipper has no TOOL argument."
            )

    # --- Print results ------------------------------------------------------
    print("=== YUDX Pre-flight Check ===")
    print()

    if errors:
        print("❌ CRITICAL ERRORS (fix before converting):")
        for e in errors:
            print(f"   {e}")
        print()

    if warnings:
        print("⚠️  WARNINGS (fix before converting):")
        for w in warnings:
            print(f"   {w}")
        print()

    if infos:
        print("ℹ️  INFO:")
        for i in infos:
            print(f"   {i}")
        print()

    if errors:
        print("RESULT: ❌ Cannot convert until errors are fixed.")
        return 1
    elif warnings:
        print("RESULT: ⚠️  Can proceed but fix warnings first.")
        return 0
    else:
        print("RESULT: ✅ Ready to convert.")
        return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Pre-flight check for YUDX config compatibility"
    )
    parser.add_argument(
        "config",
        help="Path to printer.cfg to check",
    )
    args = parser.parse_args()
    sys.exit(check_config(args.config))

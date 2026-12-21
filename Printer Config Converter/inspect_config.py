#!/usr/bin/env python3
"""Read an existing Klipper config and say what the YUDX changer adds or replaces.

This is the intake step. It does not modify your files and it does not write a
converted copy; it reads the config, works out what the machine is, and prints
the exact next commands. Run it on a prebuilt printer's `printer_data/config`
or on a folder produced by a custom-build generator.

    python "Printer Config Converter/inspect_config.py" ~/printer_data/config
    python "Printer Config Converter/inspect_config.py" my_printer/printer.cfg

Output:
    Printer Config Converter/inspection/MACHINE_INVENTORY.txt   (for you)
    Printer Config Converter/inspection/machine.json            (for configure.py)

Nothing secret is written or printed: MCU identifiers are reported as set or
placeholder, never as a value.
"""

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import convert_config as cc

# Same rule as the converter, imported rather than copied: it decides both the
# refusal and the inventory verdict, and the two drifting apart is how a real
# kit config lost its [stepper_x].
MOTION = cc.MOTION
GENERIC_XY = re.compile(r"^stepper\s+([ab])(\d+)$")
INCLUDE = re.compile(r"^\s*\[include\s+([^\]]+)\]", re.IGNORECASE)
PLACEHOLDER_WORDS = ("REPLACE", "YOUR_", "CHANGEME", "TODO", "__")
# Donor sections the package needs but does not add for you.
REQUIRED_SECTIONS = ("pause_resume", "bed_mesh")

OUT = HERE / "inspection"
# The folder the finished copy is installed in. `--folder NAME` names it, so a
# builder who keeps the package in a folder called `yudx` sees
# `[include yudx/*.cfg]`. `toolchanger` stays the default.
FOLDER = "toolchanger"


def include_marker():
    return "[include {}/*.cfg]".format(FOLDER)


def value(text, key):
    """Klipper accepts both `key: value` and `key = value`."""
    match = re.search(r"^\s*" + re.escape(key) + r"\s*[:=]\s*(.+?)\s*$", text,
                      re.MULTILINE)
    return match.group(1) if match else None


def state(text, key):
    """set, placeholder or missing - never the value itself."""
    found = value(text, key)
    if found is None:
        return "missing"
    upper = found.upper()
    if any(word in upper for word in PLACEHOLDER_WORDS):
        return "placeholder"
    return "set"


def resolve_includes(path, base, missing=None):
    """Files an [include] line points at, inside this config only."""
    found = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        match = INCLUDE.match(line)
        if not match:
            continue
        pattern = match.group(1).strip().strip('"')
        if pattern.startswith("config/"):
            pattern = pattern[len("config/"):]
        try:
            candidates = sorted(base.glob(pattern)) if any(
                char in pattern for char in "*?") else [base / pattern]
        except (ValueError, OSError):
            continue
        gone = True
        for candidate in candidates:
            try:
                resolved = candidate.resolve()
                resolved.relative_to(base.resolve())
            except (ValueError, OSError):
                continue
            if resolved.suffix.lower() == ".cfg" and resolved.is_file():
                found.append(resolved)
                gone = False
        if gone and missing is not None and pattern not in missing:
            missing.append(pattern)
    return found


def read_sections(source):
    base = source if source.is_dir() else source.parent
    roots = sorted(base.rglob("*.cfg")) if source.is_dir() else [source]
    files = []
    queue = list(roots)
    seen = set()
    missing = []
    while queue and len(files) < 200:
        path = queue.pop(0)
        key = path.resolve()
        if key in seen:
            continue
        seen.add(key)
        files.append(path)
        queue.extend(resolve_includes(path, base, missing))
    sections = {}
    order = []
    includes = []
    duplicates = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        for line in text.splitlines():
            match = INCLUDE.match(line)
            if match:
                includes.append(match.group(1).strip())
        _, blocks = cc.split_blocks(text.splitlines(keepends=True))
        for name, block in blocks:
            live = "".join(line for line in block
                           if not line.lstrip().startswith("#"))
            if name in sections:
                duplicates.append(name)
            sections[name] = live
            if name not in order:
                order.append(name)
    return {
        "files": files,
        "base": base,
        "sections": sections,
        "order": order,
        "includes": includes,
        "missing_includes": missing,
        "duplicates": sorted(set(duplicates)),
    }


def xy_drive(sections):
    """AB (two motors) or AWD (four), from either Klipper layout."""
    generic = {}
    for name in sections:
        match = GENERIC_XY.match(name)
        if match:
            generic.setdefault(match.group(1), []).append(name)
    if generic:
        count = len(generic.get("a", [])) + len(generic.get("b", []))
        return ("awd" if count >= 4 else "ab"), count, "[stepper a*/b*] carriages"
    legacy = [name for name in ("stepper_x", "stepper_x1", "stepper_x2",
                                "stepper_y", "stepper_y1", "stepper_y2")
              if name in sections]
    if legacy:
        label = ("stepper_x/stepper_y with x1/y1" if len(legacy) >= 4
                 else "stepper_x/stepper_y")
        return ("awd" if len(legacy) >= 4 else "ab"), len(legacy), label
    return "unknown", 0, "no XY steppers found"


def z_motors(sections):
    """Z motors in either spelling: [stepper_z] or [stepper z] (carriage style)."""
    return len([name for name in sections
                if re.fullmatch(r"stepper_z[0-9]?", name)
                or re.fullmatch(r"stepper z[0-9]?", name)])


def all_mcus(sections):
    """Every [mcu] block: the unnamed mainboard first, then the named ones."""
    names = ["mcu"] if "mcu" in sections else []
    names += [name.split()[1] for name in sections
              if len(name.split()) == 2 and name.split()[0].lower() == "mcu"]
    return names


def stock_mcus(sections):
    """Named MCUs only: the stock toolhead boards the changer replaces."""
    return [name.split()[1] for name in sections
            if len(name.split()) == 2 and name.split()[0].lower() == "mcu"]


# The pins the changer has to fill, and where a machine's own config keeps the
# value that frees them. Used to suggest, never to apply: a pin can be shared.
PIN_ROLES = (
    ("extruder", "step_pin", "E_STEP_PIN"),
    ("extruder", "dir_pin", "E_DIR_PIN"),
    ("extruder", "enable_pin", "E_ENABLE_PIN"),
    ("tmc2209 extruder", "uart_pin", "E_UART_PIN"),
    ("fan", "pin", "PART_FAN_PIN"),
    ("heater_fan hotend_fan", "pin", "HOTEND_FAN_PIN"),
    ("heater_fan", "pin", "HOTEND_FAN_PIN"),
    ("probe", "pin", "PROBE_PIN"),
)


def toolhead_pins(sections):
    """Role pins that name an MCU other than the mainboard.

    A config can name a board it does not define here - an EBB whose [mcu] block
    lives in another file - and that is still a carriage board: the pin carries
    a prefix. Knowing this is what keeps a machine with an unseen toolhead board
    off a direct-wiring build.
    """
    found = {}
    for section, key, name in PIN_ROLES:
        raw = value(sections.get(section, ""), key)
        if raw and ":" in raw and "__" not in raw:
            found[name] = raw
    return found


def suggested_pins(sections):
    """Mainboard pins the stock toolhead used, which the changer can reuse.

    Only unprefixed pins are offered: a pin on the toolhead board leaves with the
    board, so suggesting it would be wrong. The modifier (! or ^) is kept, since
    an inverted endstop has to stay inverted.
    """
    found = {}
    for section, key, name in PIN_ROLES:
        raw = value(sections.get(section, ""), key)
        if not raw or ":" in raw or "__" in raw:
            continue
        found[name] = raw
    return found


# Values the machine states and the copy also needs. The changer replaces the
# sections, not the builder's decisions: a config that says `max_temp: 305`,
# `microsteps: 16` or a 0.6 nozzle should come out the other side saying the
# same. A config that says `rotation_distance: 22.67` or a Bondtech `gear_ratio`
# described the extruder that is being removed, so copying it over the YUDX
# extruder would be wrong - those are listed, never carried.
SETTING_FIELDS = (
    ("NOZZLE_DIAMETER", "extruder", "nozzle_diameter", "carry"),
    ("FILAMENT_DIAMETER", "extruder", "filament_diameter", "carry"),
    ("MICROSTEPS", "extruder", "microsteps", "carry"),
    ("MIN_TEMP", "extruder", "min_temp", "carry"),
    ("MAX_TEMP", "extruder", "max_temp", "cap"),
    ("MAX_EXTRUDE_ONLY_DISTANCE", "extruder", "max_extrude_only_distance", "carry"),
    ("MAX_EXTRUDE_CROSS_SECTION", "extruder", "max_extrude_cross_section", "carry"),
    ("ROTATION_DISTANCE", "extruder", "rotation_distance", "retune"),
    ("GEAR_RATIO", "extruder", "gear_ratio", "retune"),
    ("PRESSURE_ADVANCE", "extruder", "pressure_advance", "retune"),
    ("SENSOR_TYPE", "extruder", "sensor_type", "changer"),
    ("PID_KP", "extruder", "pid_kp", "retune"),
    ("PID_KI", "extruder", "pid_ki", "retune"),
    ("PID_KD", "extruder", "pid_kd", "retune"),
    ("RUN_CURRENT", "tmc extruder", "run_current", "changer"),
)

SETTING_POLICY = {
    "carry": "carried into the copy",
    "cap": "carried when it is the stricter of the two",
    "retune": "left out: it described the old toolhead, so measure it again",
    "changer": "left out: it belongs to the changer's own hardware",
}


def number(raw):
    """A Klipper value as a number: '0.400  # 0.4 nozzle' -> 0.4, '50:10' -> None."""
    if not raw:
        return None
    head = raw.split("#", 1)[0].strip()
    try:
        return float(head)
    except ValueError:
        return None


def driver_section(sections):
    """The stock extruder's TMC block, whichever TMC drives it."""
    for name in sections:
        parts = name.split()
        if len(parts) == 2 and parts[0].startswith("tmc") and parts[1] == "extruder":
            return name
    return None


def carried_settings(sections):
    """Every value these sections state, with what the conversion does with it."""
    found = {}
    for token, section, key, policy in SETTING_FIELDS:
        name = section
        if name == "tmc extruder":
            name = driver_section(sections)
        raw = value(sections.get(name) or "", key) if name else None
        if not raw:
            continue
        entry = {"section": name, "option": key, "policy": policy,
                 "text": raw.split("#", 1)[0].strip()}
        if policy in ("carry", "cap"):
            entry["value"] = number(raw)
            if entry["value"] is None:
                continue
        found[token] = entry
    return found


def travel(sections, axis):
    """Axis travel in mm, in either spelling, when the config states it."""
    for key in ("stepper_" + axis, "stepper " + axis,
                "carriage carriage_" + axis):
        found = value(sections.get(key, ""), "position_max")
        if found:
            try:
                return float(found)
            except ValueError:
                continue
    return None


PROBES = ("probe", "bltouch", "smart_effector", "beacon", "cartographer",
          "scanner", "eddy")


def probe_name(sections):
    """Any z probe, including the eddy-current ones by their real section names."""
    for name in sections:
        head = name.split()[0].lower()
        if head in PROBES or head.startswith("probe_"):
            return name
    return None


def bundle_facts(base):
    """What a sibling manifest.json says the machine generator chose.

    A machine generator writes manifest.json beside printer.cfg. Reading it turns the
    intake into the hand-off the user asked for: what the bundle already covers,
    what this package adds, and what to remove or buy next.
    """
    path = Path(base) / "manifest.json"
    if not path.is_file():
        return None
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    selection = document.get("selection")
    if not isinstance(selection, dict):
        return None
    changer = selection.get("changer") if isinstance(selection.get("changer"), dict) else None
    return {
        "generator": str(document.get("generator_version") or "unknown"),
        "klipper": (document.get("provenance") or {}).get("klipper"),
        "machine": (
            selection.get("machine_id")
            if isinstance(selection.get("machine_id"), str)
            else selection.get("machine")
            if isinstance(selection.get("machine"), str)
            else None
        ),
        "printer": selection.get("printer"),
        "xy_drive": selection.get("xy_drive"),
        "z_motors": selection.get("z_motors"),
        "board": selection.get("board"),
        "build_area_mm": selection.get("build_area_mm") or {},
        "changer": changer,
        "changer_dock_row": (changer or {}).get("dock_row") or {},
    }


def analyse(source):
    data = read_sections(source)
    sections = data["sections"]
    missing_sections = [name for name in REQUIRED_SECTIONS if name not in sections]
    printer = sections.get("printer", "")
    # CoreXY is the only motion adapted here, with two XY motors (AB) or four
    # (AWD). A missing line is reported as missing rather than assumed to be
    # Cartesian: guessing "cartesian" told a CoreXY owner their machine was a
    # bed-slinger.
    stated = value(printer, "kinematics")
    kinematics = (stated or "unspecified").lower()
    klipper_name = kinematics
    # A four-motor CoreXY is written with [carriage] sections, and Klipper then
    # calls its kinematics generic_cartesian. It is still a CoreXY machine, so
    # read the steppers rather than trusting the label.
    if kinematics == "generic_cartesian" and any(
            "carriages:" in body and "carriage_x" in body
            for name, body in sections.items() if name.startswith("stepper")):
        kinematics = "corexy"
    drive, motors, drive_from = xy_drive(sections)
    zs = z_motors(sections)

    leveling = None
    for name in ("quad_gantry_level", "z_tilt", "bed_mesh", "screws_tilt_adjust"):
        if name in sections:
            leveling = leveling or name
    style = None
    if "quad_gantry_level" in sections:
        style = "gantry"
    elif "z_tilt" in sections:
        style = "fixed"

    mcus = all_mcus(sections)
    stock = stock_mcus(sections)
    reasons = {}
    for mcu in stock:
        pattern = re.compile(r"\b" + re.escape(mcu) + r":")
        for name, body in sections.items():
            if name in ("mcu " + mcu,) or pattern.search(body):
                reasons.setdefault(name, "on the stock toolhead board")
    ours = cc.our_section_names() | cc.EXTRA_TARGETS | cc.STOCK_TOOLHEAD_FANS
    clashes = sorted(name for name in sections if name in ours)
    for name in clashes:
        # The converter replaces these whatever MCU they use, so the inventory
        # has to say so: a mainboard wired hotend is still replaced.
        if name in cc.STOCK_TOOLHEAD_FANS:
            reasons.setdefault(
                name, "stock hotend fan; replaced by [fan_generic hotend_fan]")
        else:
            reasons.setdefault(name, "the changer defines it")
    # A motion section is only at risk when the removed board carried its driver.
    # Some kits keep step/dir/enable on the mainboard and put only the X
    # endstop on the EBB, and deleting [stepper_x] there would drop a live axis.
    relocations = []
    for name in list(reasons):
        if name in ours or not MOTION.match(name):
            continue
        body = sections.get(name, "")
        hit = None
        for mcu in stock:
            hit = re.search(r"\b" + re.escape(mcu) + r":", body)
            if hit:
                break
        if not hit:
            continue
        block = body.splitlines(keepends=True)
        if cc.driver_lost(block, hit):
            continue
        relocations.append({"section": name,
                            "pin": cc.pin_key(block, hit) or "pin",
                            "mcu": hit.group(0)[:-1]})
        del reasons[name]
    removed = sorted(reasons)
    motion_risk = sorted(name for name in removed if MOTION.match(name))

    names = ("toolchanger", "yudx", FOLDER)
    changer = [line for line in data["includes"]
               if any(name.lower() in line.lower() for name in names)]
    changer += [name for name, body in sections.items()
                if "SET_DOCK_ROW" in body or "CHANGE_TOOL" in body][:1]

    heater = len([name for name in sections
                  if name == "extruder" or re.fullmatch(r"extruder[0-9]+", name)])
    if "heater_bed" in sections:
        heater += 1
    fans = len([name for name in sections
                if "fan" in name.split()[0].lower()])
    ids = {mcu: {"serial": state(sections.get(section, ""), "serial"),
                 "canbus_uuid": state(sections.get(section, ""), "canbus_uuid")}
           for mcu, section in ((name, "mcu" if name == "mcu" else "mcu " + name)
                                for name in mcus)}

    out_of_scope = None
    if kinematics not in ("corexy", "monolith"):
        if stated is None:
            out_of_scope = ("no [printer] kinematics line: this package adapts "
                            "CoreXY only - AB (2 XY motors) or AWD (4), Monolith "
                            "included. Add 'kinematics: corexy' if that is what "
                            "this frame is")
        else:
            out_of_scope = ("CoreXY is the only motion adapted here: AB (2 XY "
                            "motors) or AWD (4), Monolith included. This config "
                            "says kinematics: {}".format(kinematics))
    verdict = "ready"
    if out_of_scope:
        verdict = "out of scope"
    elif movement := motion_risk:
        verdict = "stop: motion sections would be disabled"
    elif changer:
        verdict = "stop: a changer include or its macros are already there"
    elif data["missing_includes"]:
        # Part of the config was never read, so anything below is a guess: an
        # include can hold the very macro, probe or driver section this run
        # says is absent. Reading it is the fix, not a note.
        verdict = "stop: an include file is missing"

    return {
        "source": str(source),
        "base": str(data["base"]),
        "bundle": bundle_facts(data["base"]),
        "files": [str(path) for path in data["files"]],
        "folder": FOLDER,
        "include": include_marker(),
        "kinematics": kinematics,
        "kinematics_klipper": klipper_name,
        "kinematics_set": value(printer, "kinematics"),
        "dock_style": style,
        "dock_mount": {"gantry": "flying_gantry",
                       "fixed": "fixed_gantry"}.get(style),
        "leveling": leveling,
        "xy_drive": drive,
        "xy_motors": motors,
        "xy_drive_from": drive_from,
        "z_motors": zs,
        "x_travel": travel(sections, "x"),
        "y_travel": travel(sections, "y"),
        "mcus": mcus,
        "probe": probe_name(sections),
        "heaters": heater,
        "fans": fans,
        "removed": removed,
        "removed_reasons": reasons,
        "settings": carried_settings(sections),
        "suggested_pins": suggested_pins(sections),
        "toolhead_pins": toolhead_pins(sections),
        "motion_risk": motion_risk,
        "relocations": relocations,
        "clashes": clashes,
        "changer_found": changer,
        "duplicates": data["duplicates"],
        "includes": data["includes"],
        "missing_includes": data["missing_includes"],
        "missing_sections": missing_sections,
        "ids": ids,
        "out_of_scope": out_of_scope,
        "verdict": verdict,
        "next": next_steps(data, style, verdict,
                          relocations=relocations),
    }


def next_steps(data, style, verdict, out_dir=None, relocations=()):
    """The commands that follow, in order, for the state this config is in."""
    inventory = (Path(out_dir) / "machine.json") if out_dir else (OUT / "machine.json")
    convert = ('python "Printer Config Converter/convert_config.py" "{}"'
               .format(data["base"]))
    configure = "python configure.py --from-config \"{}\" --out <folder>".format(
        inventory)
    steps = [convert, configure,
             "review the copy's CONVERSION_REPORT.txt and BUILD_SHEET.txt, then "
             "follow docs/bring-your-own-config.md"]
    if relocations:
        steps.insert(0, "move {} off the stock toolhead board before converting: "
                        "the section is kept, the pin is not".format(
                            ", ".join("[{}] {}".format(item["section"], item["pin"])
                                      for item in relocations)))
    if verdict.startswith("stop: motion"):
        steps.insert(0, "decide where the extra X/Y motors live before converting "
                        "(see motion_risk)")
    if verdict.startswith("stop: a changer"):
        steps = ["this config already has a toolchanger: do not convert it again"]
    if verdict.startswith("stop: an include"):
        steps.insert(0, "copy {} beside this config, then run this again: the "
                        "config includes them and they were not read".format(
                            ", ".join(data["missing_includes"])))
    if style is None:
        steps.insert(0, "pass --dock-style gantry or fixed to configure.py: this "
                        "config has no gantry-leveling section to read it from")
    return steps


def folder_name(text):
    """One plain folder name, so the include line stays valid."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", text or ""):
        raise argparse.ArgumentTypeError(
            "use one folder name with letters, digits, dot, dash or underscore, "
            "for example yudx")
    return text


def sheet_line(value_, ok, warn, bad):
    return ok if value_ else warn


def write_report(data):
    lines = []
    add = lines.append
    add("MACHINE INVENTORY")
    add("=================")
    add("")
    add("Read from: {}".format(data["base"]))
    add("Files read: {}".format(len(data["files"])))
    add("")
    add("Machine")
    add("  kinematics:     {}{}".format(
        data["kinematics"],
        "" if data["kinematics_set"] else " (no [printer] kinematics line)"))
    add("  XY drive:       {} ({} motors, from {})".format(
        data["xy_drive"], data["xy_motors"], data["xy_drive_from"]))
    if data["xy_drive"] in ("ab", "awd"):
        add("                  AB and AWD take the same changer: the XY "
            "motors, drivers and endstops stay in your config")
    add("  Z motors:       {}".format(data["z_motors"]))
    add("  travel:         X{} Y{}".format(
        data["x_travel"] if data["x_travel"] is not None else "?",
        data["y_travel"] if data["y_travel"] is not None else "?"))
    add("  leveling:       {}".format(data["leveling"] or "none found"))
    add("  dock style:     {}".format(
        data["dock_style"] or "not detectable: pass --dock-style"))
    add("  dock mount:     {}".format(data["dock_mount"] or "not detectable"))
    add("  probe:          {}".format(data["probe"] or "none found"))
    add("  heaters:        {}   fans: {}".format(data["heaters"], data["fans"]))
    add("")
    add("MCUs")
    for mcu in data["mcus"]:
        ids = data["ids"].get(mcu, {})
        add("  [{}]  serial {}   canbus_uuid {}".format(
            "mcu" if mcu == "mcu" else "mcu " + mcu,
            ids.get("serial", "n/a"), ids.get("canbus_uuid", "n/a")))
    add("  (identifiers are reported as set or placeholder, never by value)")
    bundle = data.get("bundle")
    if bundle:
        area = bundle.get("build_area_mm") or {}
        row = bundle.get("changer_dock_row") or {}
        add("")
        add("From the machine generator (bundle handoff)")
        add("  generator:      {}  (Klipper {})".format(
            bundle.get("generator"), (bundle.get("klipper") or "not recorded")[:12]))
        add("  printer:        {}".format(bundle.get("machine") or "custom build"))
        add("  shape:          {} {}, {} Z motors".format(
            bundle.get("printer") or "?",
            (bundle.get("xy_drive") or "ab").upper(),
            bundle.get("z_motors") or "?"))
        add("  build area:     {} x {} x {} mm".format(
            area.get("x"), area.get("y"), area.get("z")))
        add("  mainboard:      {}".format(bundle.get("board") or "not recorded"))
        if bundle.get("changer"):
            add("  changer:        included: {} hotends at {:g} mm pitch, {:g} mm row".format(
                row.get("tools"), float(row.get("pitch_mm") or 0),
                float(row.get("row_mm") or 0)))
        else:
            add("  changer:        not included: this is a single-toolhead bundle")
        add("  bundle covers:  mainboard, X/Y/Z motors, endstops, bed, frame geometry")
        add("  package adds:   the extruder, the hotends, the probe, the part and "
            "hotend fans, the docks and the tool macros")
        if data["changer_found"]:
            add("  remove:         nothing: keep the include, do not convert this copy")
        else:
            add("  remove:         the {} section(s) listed below, with "
                "convert_config.py, which adds the include".format(len(data["removed"])))
        add("  dock mounting:  {}".format(
            "docks ride the Z-moving gantry (flying_gantry)"
            if data["dock_style"] == "gantry" else
            "docks bolt to the fixed frame (frame front top)"
            if data["dock_style"] == "fixed" else
            "not detectable: pass --dock-style gantry or fixed"))
    add("")
    add("What the changer replaces")
    if data["removed"]:
        for name in data["removed"]:
            add("  [{}]  ({})".format(
                name, data.get("removed_reasons", {}).get(name, "replaced")))
    else:
        add("  nothing: this config has no section the changer defines")
    add("")
    add("Values your config already sets")
    settings = data.get("settings") or {}
    if settings:
        for entry in sorted(settings.values(), key=lambda item: item["option"]):
            add("  {:<26} {:<16} [{}]  {}".format(
                entry["option"], entry["text"], entry["section"],
                SETTING_POLICY[entry["policy"]]))
        add("  the changer replaces the sections; these are the decisions it keeps")
    else:
        add("  nothing: these sections state none of the values the copy needs")
    add("")
    add("What it keeps")
    add("  every stepper, carriage, endstop and motor section")
    add("  dock row and offsets: yours to measure (SET_DOCK_ROW)")
    add("  the one line printer.cfg gets: {}".format(
        data.get("include") or include_marker()))
    if bundle:
        add("")
        add("Still to get for the changer")
        add("  rear heater board:  one Pulsar3D Hydra, or four Mellow Fly Micro 4 boards")
        add("  carriage board:     one Mellow Fly Tool-Lite, or none with direct wiring")
        add("  with the hotends:   the hotends, their fans, and the Omron probe on each")
        add("  docks:              eight docks and their fans, in the mounting above")
        add("  wiring and fuses:   see wiring/README.md")
        add("  (the kit or the upstream bill of materials lists these; no prices here)")
    add("")
    add("Problems")
    if data["out_of_scope"]:
        add("  out of scope: {}".format(data["out_of_scope"]))
    for name in data["motion_risk"]:
        add("  motion risk: [{}] would be disabled with the stock toolhead MCU"
            .format(name))
    for item in data.get("relocations") or []:
        add("  pin to move: [{}] {} is on the stock toolhead MCU {}; the section "
            "is kept, so give that pin a home on the Tool-Lite or the mainboard"
            .format(item["section"], item["pin"], item["mcu"]))
    for name in data["duplicates"]:
        add("  duplicate section: [{}] (Klipper refuses to load)".format(name))
    if data["changer_found"]:
        add("  a changer is already installed: {}".format(
            ", ".join(data["changer_found"])))
    if data.get("missing_includes"):
        add("  not read: {} - copy those files beside this config, or macros "
            "and sections in them are invisible to this analysis".format(
                ", ".join(data["missing_includes"])))
    if data["x_travel"] is None:
        add("  X travel not stated (position_max missing or commented out), so "
            "the dock-row fit is not checked")
    if not (data["out_of_scope"] or data["motion_risk"] or data.get("relocations")
            or data["duplicates"]
            or data["changer_found"] or data.get("missing_includes")
            or data["x_travel"] is None):
        add("  none found")
    gaps = missing_hints(data)
    if gaps:
        add("")
        add("What this config does not say, and how to supply it")
        for label, hint in gaps:
            add("  {}: {}".format(label, hint))
    add("")
    add("Verdict: {}".format(data["verdict"]))
    add("")
    add("Next")
    for index, step in enumerate(data["next"], 1):
        add("  {}. {}".format(index, step))
    add("")
    return "\n".join(lines)


def missing_hints(data):
    """The facts this config cannot state, and where the builder supplies each."""
    gaps = []
    if not data["dock_style"]:
        gaps.append(("dock style", "no [quad_gantry_level] or [z_tilt] to read it "
                     "from: does the gantry climb on its Z motors, or does the bed "
                     "rise? Pass --dock-style gantry|fixed to configure.py "
                     "(docs/interfaces.md, 'Docks')"))
    if data["x_travel"] is None or data["y_travel"] is None:
        gaps.append(("travel", "position_max is missing or commented out: read the "
                     "machine's size or jog to both ends, then pass --travel-x and "
                     "--travel-y in mm so the dock row can be checked against it"))
    if not data["probe"]:
        gaps.append(("probe", "no [probe] here: each YUDX toolhead carries the "
                     "Omron, which becomes this section, so the build asks for "
                     "__PROBE_PIN__ and the sheet says how to find it"))
    for mcu, ids in sorted(data["ids"].items()):
        if "placeholder" in ids.values() or "missing" in ids.values():
            gaps.append(("MCU {}".format(mcu), "its identifier is not set here: "
                         "power that board alone and run "
                         "'python ~/klipper/scripts/canbus_query.py can0', or read "
                         "'ls /dev/serial/by-id/' for a USB board"))
    missing = data.get("missing_sections") or []
    if "pause_resume" in missing:
        gaps.append(("missing [pause_resume]",
                     "add [pause_resume] to printer.cfg (or its converted copy): "
                     "07_recovery.cfg renames PAUSE and RESUME, so Klipper stops "
                     "with 'Existing command PAUSE not found' without it"))
    if "bed_mesh" in missing:
        gaps.append(("missing [bed_mesh]",
                     "the package does not add it: add [bed_mesh] to printer.cfg "
                     "(or its converted copy) with mesh_min, mesh_max and "
                     "probe_count for this bed to use BED_MESH_CALIBRATE and saved "
                     "meshes"))
    named = data.get("toolhead_pins") or {}
    if named:
        gaps.append(("carriage wiring", "these pins name a board this config does "
                     "not define ({}), so configure.py keeps a carriage board "
                     "(build B); pass --build a only if that board comes off"
                     .format(", ".join("{}={}".format(k, v)
                                      for k, v in sorted(named.items())))))
    elif not data["removed"] or all(
            "stock toolhead" not in reason
            for reason in (data.get("removed_reasons") or {}).values()):
        gaps.append(("carriage wiring", "nothing here sits on a carriage board, so "
                     "configure.py builds direct wiring (build A) and the copy uses "
                     "mainboard pins"))
    return gaps


def main(argv=None):
    global FOLDER
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="a printer.cfg, or the folder holding it")
    parser.add_argument("--out", type=Path, default=OUT,
                        help="where to write the inventory (default: {})".format(OUT))
    parser.add_argument("--json", action="store_true",
                        help="print the machine description instead of the summary")
    parser.add_argument("--folder", metavar="NAME", default=FOLDER,
                        type=folder_name,
                        help="the folder the finished copy goes in, named in the "
                             "include line this inventory reports (default: "
                             "toolchanger). Use the same NAME on configure.py "
                             "and convert_config.py")
    args = parser.parse_args(argv)
    FOLDER = args.folder

    source = Path(args.source).expanduser()
    if not source.exists():
        raise SystemExit("Not found: {}".format(source))
    out = args.out.expanduser()
    data = analyse(source)
    data["next"] = next_steps(data, data["dock_style"], data["verdict"], out)

    out.mkdir(parents=True, exist_ok=True)
    (out / "MACHINE_INVENTORY.txt").write_text(write_report(data), encoding="utf-8")
    (out / "machine.json").write_text(json.dumps(data, indent=2) + "\n",
                                     encoding="utf-8")

    if args.json:
        print(json.dumps(data, indent=2))
        return 0

    print(write_report(data))
    print("Written to {}".format(out))
    if data["verdict"] != "ready":
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

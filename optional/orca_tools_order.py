#!/usr/bin/env python3
"""OrcaSlicer post-processing script for the YUDX Klipper toolchanger.

OrcaSlicer passes the exported G-code file path as the last argument to
post-processing scripts (the same convention PrusaSlicer uses). The script
edits that file in place and does three things:

  1. Recovers the real tool sequence from the T commands in the export.
  2. Recovers each used tool's slicer temperature from the M104/M109 lines
     that Orca emits in its tool-change block.
  3. Inserts a PREHEAT_TOOL command ahead of each tool change, far enough
     before it that the incoming hotend is already at printing temperature
     when it is picked up.

It then rewrites the START_PRINT line to carry:

  TOOLS_ORDER=0,2,1,0,...   T0_TEMP=215   T2_TEMP=225   ...

TOOLS_ORDER still drives the firmware's one-change-ahead preheat; the
inserted PREHEAT_TOOL lines give the longer look-ahead that a swap from a
170 C standby temperature actually needs (about 40-50 s at 48 W).

Lead time
---------
The lead is measured in estimated print seconds, not lines. The script
estimates the duration of every move from its length and feedrate (G0/G1),
adds dwells (G4) and a small fixed cost per command, then multiplies the
motion time by --time-scale (default 1.6) to allow for acceleration and
for moves that run slower than their nominal feedrate. A larger
--time-scale preheats earlier; a smaller one preheats later. Preheat lines
are never inserted before START_PRINT, so the initial tool is still heated
by START_PRINT itself.

Setup in OrcaSlicer 2.5.3:
  Print settings -> Others (Advanced) -> Post-processing scripts -> Add script
  "C:\\Path\\To\\python.exe" "C:\\Path\\To\\optional\\orca_tools_order.py"

Optional arguments go before the file path (the path must stay last):

  "C:\\Path\\To\\python.exe" "C:\\Path\\To\\orca_tools_order.py" --lead 60
  "C:\\Path\\To\\python.exe" "C:\\Path\\To\\orca_tools_order.py" --lead 45 --time-scale 2.0

  --lead SECONDS        lead time before each change (default 45; 0 = off)
  --time-scale FACTOR   multiply estimated motion time (default 1.6)

The script only changes the START_PRINT line and inserts PREHEAT_TOOL
lines before tool changes. It never touches motion or temperature commands.
"""

import bisect
import re
import sys

T_CMD = re.compile(r"^\s*T(\d+)\b")
M_TEMP = re.compile(r"^\s*M(?:104|109)\b")
S_PARAM = re.compile(r"\bS(-?\d+(?:\.\d+)?)")
T_PARAM = re.compile(r"\bT(\d+)\b")
START_LINE = re.compile(r"^\s*(?:START_PRINT|PRINT_START)\b")
EXISTING_PARAM = re.compile(r"\b(?:TOOLS_ORDER|T\d+_TEMP)=[^\s;]*")

# Axis parameters in a move. Accepts "X10", "X-2.5", "X.5" and "X10.0".
AXIS_PARAM = re.compile(r"([XYZEF])(-?(?:\d+(?:\.\d*)?|\.\d+))")
G92_CMD = re.compile(r"^\s*G92\b")
DWELL_P = re.compile(r"\bP(\d+(?:\.\d+)?)")
DWELL_S = re.compile(r"\bS(\d+(?:\.\d+)?)")

MOVE_WORDS = ("G0", "G1", "G00", "G01")
DEFAULT_FEED = 3000.0  # mm/min
LINE_OVERHEAD = 0.005  # seconds per non-motion command
MAX_ORDER = 200  # cap on TOOLS_ORDER entries written to START_PRINT


def strip_comment(line):
    return line.split(";", 1)[0]


def scan_export(text):
    """Return (ordered tool ids, {tool: temperature}) from the export."""
    order = []
    temps = {}
    recent = []
    for raw in text.splitlines():
        code = strip_comment(raw).strip()
        if not code:
            continue

        # M104/M109 with an explicit T parameter (e.g. "M104 S225 T2").
        if M_TEMP.match(code):
            s = S_PARAM.search(code)
            t = T_PARAM.search(code)
            if s and t:
                tool = int(t.group(1))
                value = float(s.group(1))
                if value > 0:
                    temps[tool] = value

        # A T command selects a tool. Look back a few lines for the M104/M109
        # that Orca places just before it; that is the slicer print temp.
        match = T_CMD.match(code)
        if match:
            tool = int(match.group(1))
            # Keep every occurrence: TOOLS_ORDER is a sequence, not a set.
            # De-duplicating made a print that revisits a tool (0,1,2,1)
            # promote the wrong hotend for the one-ahead preheat.
            if len(order) < MAX_ORDER:
                order.append(tool)
            if tool not in temps:
                for previous in reversed(recent[-4:]):
                    if M_TEMP.match(previous):
                        s = S_PARAM.search(previous)
                        if s and float(s.group(1)) > 0:
                            temps[tool] = float(s.group(1))
                        break

        recent.append(code)
    return order, temps


def rewrite_start_print(text, order, temps):
    """Append TOOLS_ORDER and Tn_TEMP to the START_PRINT line."""
    if not order:
        return text, False

    lines = text.splitlines(keepends=True)
    initial = None
    target_index = None
    for idx, line in enumerate(lines):
        if START_LINE.match(line):
            target_index = idx
            found = re.search(r"\bINITIAL_TOOL=(\d+)", line)
            if found:
                initial = int(found.group(1))
            break

    if target_index is None:
        return text, False

    sequence = list(order)
    if initial is not None and initial not in sequence:
        sequence.insert(0, initial)
    elif initial is not None and sequence and sequence[0] != initial:
        sequence.remove(initial)
        sequence.insert(0, initial)

    params = ["TOOLS_ORDER=" + ",".join(str(t) for t in sequence)]
    for tool in sequence:
        if tool in temps:
            params.append("T{}_TEMP={:g}".format(tool, temps[tool]))

    original = lines[target_index]
    newline = "\r\n" if original.endswith("\r\n") else "\n"
    body = original.rstrip("\r\n")
    comment = ""
    if ";" in body:
        body, comment = body.split(";", 1)
        comment = " ;" + comment
    body = EXISTING_PARAM.sub("", body).rstrip()
    lines[target_index] = body + " " + " ".join(params) + comment + newline
    return "".join(lines), True


def find_start_index(lines):
    for idx, line in enumerate(lines):
        if START_LINE.match(line):
            return idx
    return None


def estimate_times(lines, time_scale):
    """Estimated print time (s) at the START of every line.

    The estimate only needs to be good enough to place a preheat ahead of a
    swap; it is not a print-time prediction. Moves are taken at their
    nominal feedrate, then scaled by time_scale to account for acceleration
    and for slow segments.
    """
    times = []
    elapsed = 0.0
    abs_xyz = True
    abs_e = True
    pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}
    feed = DEFAULT_FEED

    for raw in lines:
        times.append(elapsed)
        code = strip_comment(raw).strip()
        if not code:
            continue
        word = code.split(None, 1)[0].upper()

        if word in MOVE_WORDS:
            params = {
                m.group(1): float(m.group(2)) for m in AXIS_PARAM.finditer(code)
            }
            if params.get("F", 0.0) > 0:
                feed = params["F"]
            target = dict(pos)
            for axis in ("X", "Y", "Z"):
                if axis in params:
                    target[axis] = (
                        params[axis] if abs_xyz else pos[axis] + params[axis]
                    )
            if "E" in params:
                target["E"] = params["E"] if abs_e else pos["E"] + params["E"]

            dx = target["X"] - pos["X"]
            dy = target["Y"] - pos["Y"]
            dz = target["Z"] - pos["Z"]
            de = target["E"] - pos["E"]
            rate = feed / 60.0
            move = 0.0
            if rate > 0:
                distance = (dx * dx + dy * dy + dz * dz) ** 0.5
                if distance > 0:
                    move = distance / rate
                if de:
                    move = max(move, abs(de) / rate)
            elapsed += move * time_scale
            pos = target

        elif word in ("G90", "G91"):
            abs_xyz = word == "G90"

        elif word in ("M82", "M83"):
            abs_e = word == "M82"

        elif G92_CMD.match(code):
            params = {
                m.group(1): float(m.group(2)) for m in AXIS_PARAM.finditer(code)
            }
            if not params:
                pos = {"X": 0.0, "Y": 0.0, "Z": 0.0, "E": 0.0}
            else:
                for axis in ("X", "Y", "Z", "E"):
                    if axis in params:
                        pos[axis] = params[axis]

        elif word == "G4":
            p = DWELL_P.search(code)
            s = DWELL_S.search(code)
            if p:
                elapsed += float(p.group(1)) / 1000.0
            elif s:
                elapsed += float(s.group(1))

        else:
            elapsed += LINE_OVERHEAD

    return times


def plan_preheats(lines, times, temps, lead, start_index):
    """Map line index -> PREHEAT_TOOL commands to insert before that line."""
    inserts = {}
    if lead <= 0:
        return inserts

    last = start_index + 1
    for idx in range(start_index + 1, len(lines)):
        code = strip_comment(lines[idx]).strip()
        match = T_CMD.match(code)
        if not match:
            continue
        tool = int(match.group(1))
        if tool not in temps:
            continue

        target_time = times[idx] - lead
        # No lead available (the first tool is heated by START_PRINT), or
        # this change is too close after the previous one to place a line.
        if target_time <= times[start_index]:
            continue

        pos = bisect.bisect_right(times, target_time) - 1
        pos = max(start_index + 1, min(pos, idx - 1), last)
        if pos > idx - 1:
            continue

        inserts.setdefault(pos, []).append(
            "PREHEAT_TOOL TOOL={} TEMP={:g}".format(tool, temps[tool])
        )
        last = pos

    return inserts


def apply_inserts(lines, inserts):
    if not inserts:
        return lines
    out = []
    for idx, line in enumerate(lines):
        if idx in inserts:
            newline = "\r\n" if line.endswith("\r\n") else "\n"
            for command in inserts[idx]:
                out.append(command + newline)
        out.append(line)
    return out


def parse_args(argv):
    """Return (lead, time_scale, path). The path must be the last argument."""
    lead = 45.0
    time_scale = 1.6
    path = None
    i = 0
    while i < len(argv):
        arg = argv[i]
        try:
            if arg == "--lead" and i + 1 < len(argv):
                lead = float(argv[i + 1])
                i += 2
                continue
            if arg.startswith("--lead="):
                lead = float(arg.split("=", 1)[1])
                i += 1
                continue
            if arg == "--time-scale" and i + 1 < len(argv):
                time_scale = float(argv[i + 1])
                i += 2
                continue
            if arg.startswith("--time-scale="):
                time_scale = float(arg.split("=", 1)[1])
                i += 1
                continue
        except ValueError:
            sys.stderr.write(
                "orca_tools_order.py: {} expects a number\n".format(arg)
            )
            return None
        if arg in ("-h", "--help"):
            sys.stdout.write(__doc__ or "")
            return None
        path = arg
        i += 1
    return lead, time_scale, path


def main():
    parsed = parse_args(sys.argv[1:])
    if parsed is None:
        return 0
    lead, time_scale, path = parsed
    if not path:
        sys.stderr.write(
            "orca_tools_order.py: expected the exported G-code path as an argument\n"
        )
        return 1

    try:
        with open(path, "r", encoding="utf-8", errors="replace", newline="") as handle:
            text = handle.read()
    except OSError as exc:
        sys.stderr.write("orca_tools_order.py: cannot read {}: {}\n".format(path, exc))
        return 1

    order, temps = scan_export(text)
    updated, changed = rewrite_start_print(text, order, temps)
    if not changed:
        sys.stderr.write(
            "orca_tools_order.py: no START_PRINT line or no T commands found; "
            "G-code left unchanged\n"
        )
        return 0

    lines = updated.splitlines(keepends=True)
    start_index = find_start_index(lines)
    preheat_count = 0
    if start_index is not None:
        times = estimate_times(lines, max(time_scale, 0.1))
        inserts = plan_preheats(lines, times, temps, lead, start_index)
        preheat_count = sum(len(commands) for commands in inserts.values())
        lines = apply_inserts(lines, inserts)
    updated = "".join(lines)

    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(updated)
    except OSError as exc:
        sys.stderr.write("orca_tools_order.py: cannot write {}: {}\n".format(path, exc))
        return 1

    print(
        "orca_tools_order.py: TOOLS_ORDER={} ; temperatures found for {} tool(s) ; "
        "{} preheat command(s) with a {:.0f} s lead".format(
            ",".join(str(t) for t in order), len(temps), preheat_count, lead
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

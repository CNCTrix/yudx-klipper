#!/usr/bin/env python3
"""OrcaSlicer post-processing script for the YUDX Klipper toolchanger.

OrcaSlicer passes the exported G-code file path as the last argument to
post-processing scripts (the same convention PrusaSlicer uses). The script
edits that file in place and does two things:

  1. Recovers the real tool sequence from the T commands in the export.
  2. Recovers each used tool's slicer temperature from the M104/M109 lines
     that Orca emits in its tool-change block.

It then rewrites the START_PRINT line to carry:

  TOOLS_ORDER=0,2,1,0,...   T0_TEMP=215   T2_TEMP=225   ...

Klipper uses TOOLS_ORDER to start heating the NEXT tool immediately after
each change, so that tool is already at printing temperature when it is
picked up. Tools used by the print are held at an idle temperature between
uses; tools that are never used stay off.

Setup in OrcaSlicer 2.5.3:
  Print settings -> Others (Advanced) -> Post-processing scripts -> Add script
  "C:\\Path\\To\\python.exe" "C:\\Path\\To\\optional\\orca_tools_order.py"

The script only changes the START_PRINT line. It never touches motion or
temperature commands in the body of the print.
"""

import re
import sys

T_CMD = re.compile(r"^\s*T(\d+)\b")
M_TEMP = re.compile(r"^\s*M(?:104|109)\b")
S_PARAM = re.compile(r"\bS(-?\d+(?:\.\d+)?)")
T_PARAM = re.compile(r"\bT(\d+)\b")
START_LINE = re.compile(r"^\s*(?:START_PRINT|PRINT_START)\b")
EXISTING_PARAM = re.compile(r"\b(?:TOOLS_ORDER|T\d+_TEMP)=[^\s;]*")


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
            if tool not in order:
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


def main():
    if len(sys.argv) < 2:
        sys.stderr.write(
            "orca_tools_order.py: expected the exported G-code path as an argument\n"
        )
        return 1

    path = sys.argv[-1]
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

    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(updated)
    except OSError as exc:
        sys.stderr.write("orca_tools_order.py: cannot write {}: {}\n".format(path, exc))
        return 1

    print(
        "orca_tools_order.py: TOOLS_ORDER={} ; temperatures found for {} tool(s)".format(
            ",".join(str(t) for t in order), len(temps)
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

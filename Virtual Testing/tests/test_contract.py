"""Guard the pages against the files they describe.

Three things drift on their own: a macro's `description:` gets an argument name
the macro does not read, a page states a default the cfg no longer ships, and
the front-page flag table states a default that `configure.py --help` changed.
Each test here reads the real file and compares it with the page.
"""

import glob
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CFG_GLOBS = ("toolchanger/*.cfg", "optional/*.example")

# a documented value that is an example rather than a default
SKIP_VALUES = {"", "\u2026", "...", ".."}


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def macro_sections():
    """Yield (name, body) for every gcode_macro in the package."""
    for pattern in CFG_GLOBS:
        for path in sorted(glob.glob(str(ROOT / pattern))):
            text = Path(path).read_text(encoding="utf-8").replace("\r\n", "\n")
            for section in re.split(r"^\[", text, flags=re.M):
                section = section.strip()
                if not section:
                    continue
                head, _, body = section.partition("]")
                match = re.match(r"gcode_macro\s+(\S+)", head.strip())
                if match:
                    yield match.group(1), body


def balanced_after(text, index):
    """The text inside the parentheses that start at or after `index`."""
    start = text.find("(", index)
    if start < 0:
        return ""
    depth = 0
    for pos in range(start, len(text)):
        if text[pos] == "(":
            depth += 1
        elif text[pos] == ")":
            depth -= 1
            if depth == 0:
                return text[start + 1:pos]
    return text[start + 1:]


def literals(expr):
    """The literal values an argument default can take, as strings."""
    found = {token.strip("'\"") for token in re.findall(r"'[^']*'|\"[^\"]*\"", expr)}
    found |= {token for token in re.findall(r"-?\d+(?:\.\d+)?", expr)}
    return found


def same(expected, actual):
    try:
        return abs(float(expected) - float(actual)) < 1e-9
    except ValueError:
        return expected.strip("'\"").lower() == actual.strip("'\"").lower()


class ConfigView:
    """What the cfg files say: parameters, defaults and variables."""

    def __init__(self):
        self.params = {}
        self.defaults = {}
        self.variables = {}
        for name, body in macro_sections():
            self.params.setdefault(name, set())
            self.params[name] |= set(re.findall(r"params\.([A-Za-z_][A-Za-z0-9_]*)", body))
            for match in re.finditer(r"params\.([A-Za-z_][A-Za-z0-9_]*)\|default\(", body):
                arg = match.group(1)
                expr = balanced_after(body, match.end() - 1)
                self.defaults.setdefault((name, arg), set())
                self.defaults[(name, arg)] |= literals(expr)
            for var, value in re.findall(r"^variable_([A-Za-z0-9_]+)\s*:\s*(.+)$", body, re.M):
                self.variables.setdefault(var, set()).add(value.split("#")[0].strip())

    def resolve(self, expr):
        """Literals for `cfg.park_x`, `cfg.dock_pitch.x` and friends."""
        out = set()
        for var, key in re.findall(r"\bcfg\.([A-Za-z0-9_]+)(?:\.([A-Za-z0-9_]+))?", expr):
            for value in self.variables.get(var, set()):
                if key:
                    found = re.search(r"['\"]?" + key + r"['\"]?\s*:\s*(-?\d+(?:\.\d+)?)", value)
                    if found:
                        out.add(found.group(1))
                else:
                    out |= literals(value)
        return out

    def allowed(self, macro, arg):
        """Literal values the macro can default to, or empty when it has none."""
        known = set(self.defaults.get((macro, arg), set()))
        known |= self.resolve(" ".join(known))
        return known


class MacroDescriptionsNameRealArguments(unittest.TestCase):
    def test_every_description_token_is_an_argument_the_macro_reads(self):
        bad = []
        for name, body in macro_sections():
            description = re.search(r"^description:\s*(.+)$", body, re.M)
            if not description:
                continue
            tokens = {token.lower() for token in re.findall(r"\{([A-Za-z_]+)\}", description.group(1))}
            params = {param.lower() for param in re.findall(r"params\.([A-Za-z_][A-Za-z0-9_]*)", body)}
            for token in sorted(tokens - params):
                bad.append("{} names {{{}}} but reads {}".format(name, token, sorted(params)))
        self.assertEqual(bad, [], "a macro description names an argument the macro does not read")


class DocumentedDefaultsMatchTheCfg(unittest.TestCase):
    """`[TEMP=220]` on a page must be the default the macro ships."""

    PAGES = ("docs/macros.md",)

    def test_every_documented_argument_default_is_the_shipped_one(self):
        view = ConfigView()
        bad = []
        for page in self.PAGES:
            text = read(page)
            for span in re.findall(r"`([^`\n]+)`", text):
                match = re.match(r"^([A-Z][A-Z0-9_]{1,})\s+(\S.*)$", span.strip())
                if not match or "[" not in span:
                    continue          # only a signature with optional arguments states defaults
                macro, rest = match.group(1), match.group(2)
                if macro not in view.params:
                    continue
                for arg, value in re.findall(r"\b([A-Z][A-Z0-9_]*)=([^\]\s]+)", rest):
                    value = value.strip()
                    if value in SKIP_VALUES or arg not in view.params[macro]:
                        continue
                    if any(mark in value for mark in (",", "|", "\\", "/")):
                        continue          # a list or a choice, not one default
                    if re.fullmatch(r"[a-z]", value):
                        continue          # `TOOL=n`: a placeholder, not a default
                    allowed = view.allowed(macro, arg)
                    if not allowed:
                        continue          # the macro requires it: the page shows an example
                    if not any(same(value, one) for one in allowed):
                        bad.append("{}: {} {}={} but the cfg defaults to {}".format(
                            page, macro, arg, value, sorted(allowed)))
        self.assertEqual(bad, [], "a page states a default the cfg does not ship")

    def test_every_usage_line_in_a_cfg_description_is_the_shipped_one(self):
        """The usage text a macro prints in the macro list is documentation too."""
        view = ConfigView()
        bad = []
        for name, body in macro_sections():
            description = re.search(r"^description:\s*(.+)$", body, re.M)
            if not description:
                continue
            bracketed = " ".join(re.findall(r"\[([^\]]*)\]", description.group(1)))
            for arg, value in re.findall(r"\b([A-Z][A-Z0-9_]*)=([^\]\s]+)", bracketed):
                value = value.strip().rstrip(",;")
                if value in SKIP_VALUES or arg not in view.params.get(name, set()):
                    continue
                if any(mark in value for mark in (",", "|", "\\", "/")):
                    continue
                if re.fullmatch(r"[a-z]", value):
                    continue
                allowed = view.allowed(name, arg)
                if not allowed:
                    continue
                if not any(same(value, one) for one in allowed):
                    bad.append("{} description: {}={} but the cfg defaults to {}".format(
                        name, arg, value, sorted(allowed)))
        self.assertEqual(bad, [], "a macro description states a default the cfg does not ship")


def help_blocks():
    """`configure.py --help`, split into one text block per long flag."""
    text = subprocess.run([sys.executable, str(ROOT / "configure.py"), "--help"],
                          capture_output=True, text=True).stdout.replace("\r\n", "\n")
    section = text.split("options:", 1)[1]
    blocks = {}
    current = None
    for line in section.split("\n"):
        match = re.match(r"^  (--[a-z-]+)(?: \S+)?(?:\s{2,}(.*))?$", line)
        if match:
            current = match.group(1)
            blocks[current] = [match.group(2) or ""]
        elif current and line.strip():
            blocks[current].append(line.strip())
    return {flag: " ".join(parts) for flag, parts in blocks.items()}


def readme_flag_rows():
    """(flags, default cell) for every row of the front-page flag table."""
    page = read("README.md")
    section = page.split("## Every choice on the command line")[1]
    section = section.split("## Reference guides")[0]
    rows = []
    for line in section.split("\n"):
        if not line.startswith("| `--"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        rows.append((re.findall(r"`(--[a-z-]+)", cells[0]), cells[1]))
    return rows


class FrontPageDefaultsMatchHelp(unittest.TestCase):
    NOT_A_VALUE = {"required", "unset", "none", "off", "placeholder"}

    def test_every_flag_default_on_the_front_page_is_the_one_help_prints(self):
        blocks = help_blocks()
        bad = []
        for flags, cell in readme_flag_rows():
            value = cell.replace("`", "").strip()
            if value.lower() in self.NOT_A_VALUE or "from" in value.lower():
                continue
            parts = [part.strip() for part in value.split(",")]
            if len(parts) != len(flags):
                bad.append("README row {} has {} values for {} flags".format(flags, len(parts), len(flags)))
                continue
            for flag, default in zip(flags, parts):
                block = blocks.get(flag, "").lower()
                if not block:
                    bad.append("{} is not in --help".format(flag))
                elif default.lower() not in block:
                    bad.append("{}: README says {} but --help says {}".format(
                        flag, default, block[:120]))
        self.assertEqual(bad, [], "the front-page flag table and --help disagree")


class TheDirectionFlagSaysWhatItDoes(unittest.TestCase):
    """`--dock-direction` is the push into a dock, not the way the docks sit.

    Read as a row direction it tells a builder to set X+ for a left-to-right
    row along the front, when the head may enter every dock from the front.
    """

    PHRASE = "toolhead moves to enter a dock"

    def test_the_front_page_row_says_the_toolhead_push(self):
        rows = [line for line in read("README.md").split("\n")
                if line.startswith("| `--dock-direction")]
        self.assertEqual(len(rows), 1, "the front page has no --dock-direction row")
        self.assertIn(self.PHRASE, rows[0])
        self.assertNotIn("row runs", rows[0])

    def test_help_says_the_toolhead_push(self):
        block = help_blocks().get("--dock-direction", "")
        self.assertIn(self.PHRASE, block)
        self.assertNotIn("row runs", block)

    def test_the_glossary_says_the_toolhead_push(self):
        lines = [line for line in read("docs/glossary.md").split("\n")
                 if line.startswith("| `variable_dock_direction`")]
        self.assertEqual(len(lines), 1, "the glossary has no variable_dock_direction row")
        self.assertIn(self.PHRASE, lines[0])
        self.assertNotIn("row runs", lines[0])


if __name__ == "__main__":
    unittest.main()

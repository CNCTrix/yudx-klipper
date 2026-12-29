"""Guard the pages that must name every choice.

A trim once removed the Micro 4 rows from the start page while every page still
linked to it, and a reader on that build had no steps to follow. These tests fail
when a page that picks a build stops naming one of the choices, when a link stops
resolving, or when the front page and the installer disagree about a flag.
"""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]

PAGES_THAT_PICK_A_BUILD = [
    "README.md",
    "docs/start.md",
    "docs/getting-started-step-02-wire-the-boards.md",
    "docs/getting-started-step-06.md",
    "docs/parts.md",
    "wiring/README.md",
    "mcu/README.md",
    "conversion/README.md",
    "docs/interfaces.md",
]

HEATER_BOARDS = ["Hydra", "Micro 4", "own"]

CARRIAGE_ANSWERS = ["--toolhead-board none", "--toolhead-board tool-lite"]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def slug(heading):
    heading = heading.lower().strip()
    heading = re.sub(r"[^\w\s-]", "", heading)
    return re.sub(r"\s", "-", heading)


class EveryChoiceIsNamed(unittest.TestCase):
    def test_each_page_that_picks_a_build_names_the_three_heater_boards(self):
        for page in PAGES_THAT_PICK_A_BUILD:
            text = read(page)
            for name in HEATER_BOARDS:
                self.assertIn(name, text, "{} does not name the {} heater board".format(page, name))

    def test_the_step_7_page_lists_every_combination(self):
        text = read("docs/getting-started-step-06.md")
        for flags in ("--build a", "--build b"):
            self.assertIn(flags, text, "step 7 does not list " + flags)
        for heater in ("own", "micro4"):
            for answer in CARRIAGE_ANSWERS:
                line = "--heater-board {} {}".format(heater, answer)
                self.assertIn(line, text, "step 7 does not list " + line)

    def test_the_step_pages_carry_the_four_boards_on_usb(self):
        wire = read("docs/getting-started-step-02-wire-the-boards.md")
        for phrase in ("USB", "hub", "USB 2.0"):
            self.assertIn(phrase, wire, "step 2 does not mention " + phrase)
        flash = read("docs/getting-started-step-03-flash-the-boards.md")
        for phrase in ("serial/by-id", "HOTEND_1_2", "HOTEND_7_8"):
            self.assertIn(phrase, flash, "step 3 does not mention " + phrase)

    def test_the_front_page_lists_every_installer_flag(self):
        text = read("README.md")
        section = text.split("## Every choice on the command line")[1].split("## Reference guides")[0]
        listed = set(re.findall(r"`(--[a-z-]+)", section))
        help_text = subprocess.run([sys.executable, str(ROOT / "configure.py"), "--help"],
                                   capture_output=True, text=True).stdout
        real = set(re.findall(r"^\s+(--[a-z-]+)", help_text, re.M))
        self.assertEqual(sorted(real - listed), [], "flags missing from README.md")
        self.assertEqual(sorted(listed - real), [], "README.md names a flag that does not exist")


def combination_rows(page, heading):
    """The nine flag strings in a page's combination table."""
    section = read(page).split(heading)[1].split("\n## ")[0]
    rows = re.findall(r"^\| (\d) \| [^|]+ \| [^|]+ \| ([^|]+) \|$", section, re.M)
    return {number: flags.strip() for number, flags in rows}


class TheTablesAgree(unittest.TestCase):
    def test_the_front_page_lists_every_combination(self):
        front = combination_rows("README.md", "## The six combinations")
        self.assertEqual(len(front), 6,
                         "the front page does not have six rows")

    def test_the_pick_page_points_at_the_one_table(self):
        """One table, one home. A second copy is what drifted before."""
        text = read("docs/start.md")
        self.assertIn("README.md#the-six-combinations", text,
                      "docs/start.md does not point at the front-page table")
        self.assertNotIn("| # | Heater board |", text,
                         "docs/start.md keeps a second copy of the six rows")

    def test_both_heater_pages_are_linked_from_the_choice_pages(self):
        for page in ("README.md", "docs/start.md"):
            text = read(page)
            for name in ("board-sets/pulsar3d-hydra/README.md",
                         "board-sets/mellow-micro4-x4/README.md"):
                self.assertIn(name, text, "{} does not link {}".format(page, name))

    def test_the_front_page_says_why_for_the_two_board_choices(self):
        """A reader must be able to choose a board, not just see a list."""
        page = read("README.md")
        for heading in ("## 1. What heats the eight hotends",
                        "## 2. What sits on the carriage"):
            section = page.split(heading)[1].split("\n## ")[0]
            self.assertIn("Choose it if", section,
                          "{} has no reason to choose each option".format(heading))

    def test_the_two_pages_number_their_steps_the_same(self):
        front = re.findall(r"^\| (\d+) \| ", read("README.md").split("## Order of operations")[1], re.M)
        start = re.findall(r"^\| (\d+) \| ", read("docs/getting-started.md").split("## The ten steps")[1], re.M)
        self.assertEqual(front, [str(n) for n in range(1, 11)], "the order table is not steps 1-10")
        self.assertEqual(start, [str(n) for n in range(1, 11)], "the start page is not steps 1-10")


class LinksResolve(unittest.TestCase):
    def test_every_relative_link_and_anchor_resolves(self):
        pages = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts]
        anchors = {}
        for page in pages:
            anchors[page.resolve()] = {
                slug(h) for h in re.findall(r"^#{1,4} (.+)$", page.read_text(encoding="utf-8"), re.M)
            }
        bad = []
        for page in pages:
            for target in re.findall(r"\]\(([^)\s]+)\)", page.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                path, _, anchor = target.partition("#")
                dest = (page.parent / unquote(path)).resolve() if path else page.resolve()
                if not dest.exists():
                    bad.append("{} -> {}".format(page.relative_to(ROOT), target))
                elif anchor and dest.suffix == ".md" and anchors.get(dest) and anchor not in anchors[dest]:
                    bad.append("{} -> {}".format(page.relative_to(ROOT), target))
        self.assertEqual(bad, [], "links or anchors that do not resolve")


class TheRecordIsWhole(unittest.TestCase):
    def test_every_revision_in_the_table_has_its_entry(self):
        table = read("CHANGELOG.md")
        numbers = re.findall(r"^\| R(\d+) \|", table, re.M)
        self.assertGreater(len(numbers), 140, "the revision table looks short")
        entries = set(re.findall(r"^## R(\d+) ", table, re.M))
        entries |= set(re.findall(r"^## R(\d+) ", read("CHANGELOG-archive.md"), re.M))
        self.assertEqual(sorted(set(numbers) - entries), [],
                         "a revision is in the table but has no entry")

    def test_the_upstream_side_is_stated_and_linked(self):
        """The machine comes from another repository; a reader must be able to find it.

        Without this page a builder cannot tell which files are the hardware and
        which are the settings, and the two pages that start a build never say.
        """
        page = read("docs/upstream.md")
        self.assertIn("dumplinglab/YUDX-tool-changer", page)
        for machine in ("Voron 2.4", "Voron Trident"):
            self.assertIn(machine, page, "the source printers are not named")
        for variable in ("variable_dock_fixed_to_gantry", "variable_push_distance",
                         "variable_extruder_open_dist"):
            self.assertIn(variable, page, "the name map lost an upstream variable")
        # The reason this repository exists: upstream's G-code is for another firmware.
        for name in ("RepRapFirmware", "tfree0", "tpost0", "offest"):
            self.assertIn(name, page, "the page does not say what upstream G-code targets")
        for entry in ("README.md", "docs/start.md", "docs/parts.md", "docs/getting-started.md"):
            self.assertIn("upstream.md", read(entry), "{} does not link the upstream page".format(entry))

    def test_the_archive_says_what_it_holds(self):
        archive = read("CHANGELOG-archive.md")
        self.assertIn("R1-R139", archive.splitlines()[0])
        self.assertIn("R140 onward", read("CHANGELOG.md"))

    def test_removed_download_validation_and_issue_material_stays_gone(self):
        pages = [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md"))
        for page in pages:
            text = page.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel = page.relative_to(ROOT).as_posix()
            self.assertNotIn("github.com/CNCTrix/yudx-klipper/issues", text,
                             rel + " links the repository issue tracker")
            self.assertNotIn("hardware-validation.yml", text,
                             rel + " links the hardware validation issue form")
        for rel in ("Virtual Testing/GETTING_HELP.md",
                    "Virtual Testing/KNOWN_LIMITS_ISSUES.md",
                    "Virtual Testing/tests/test_release.py",
                    "docs/getting-started-step-11.md",
                    "maintainers/invite.md",
                    "maintainers/verify_release_zip.py",
                    ".github/ISSUE_TEMPLATE/hardware-validation.yml"):
            self.assertFalse((ROOT / rel).exists(), rel + " should be removed")

    def test_micro4_pages_state_the_same_wiring_and_all_pair_heating(self):
        for entry in ("README.md", "board-sets/mellow-micro4-x4/README.md",
                      "board-sets/pulsar3d-hydra/README.md"):
            page = read(entry)
            self.assertNotIn("four boards to build", page)
            self.assertNotIn("Why not", page)
            self.assertIn("the same eight", page)
        readme = read("README.md")
        self.assertIn("all four pairs can heat together", readme)
        self.assertIn("one USB image for all four boards", readme)
        self.assertIn("variable_max_ramping: 8", read("docs/printing.md"))
        self.assertIn("400W heater budget", read("docs/verify.md"))
        self.assertIn("`variable_max_ramping` is 8", read("docs/validation.md"))


class TheScreenFindsTheTools(unittest.TestCase):
    """HelixScreen counts extruder heaters and names them T0 to T7.

    The per-dock filament panel depends on this shape, so a renamed section or a
    dropped heater must fail here, not on a screen that then shows nothing.
    """

    def test_the_eight_extruders_each_carry_a_heater_and_a_thermistor(self):
        names = ["extruder"] + ["extruder{}".format(n) for n in range(1, 8)]
        for tool, name in enumerate(names):
            text = read("toolchanger/tool_{}.cfg".format(tool)).replace("\r\n", "\n")
            self.assertIn("\n[{}]\n".format(name), text,
                          "tool_{}.cfg has no [{}] section".format(tool, name))
            block = text.split("\n[{}]\n".format(name))[1].split("\n[")[0]
            for key in ("heater_pin:", "sensor_pin:"):
                self.assertIn(key, block, "{} has no {}".format(name, key))


class TheScreenChoiceIsStated(unittest.TestCase):
    def test_the_print_page_offers_two_screens_and_the_spool_commands(self):
        page = read("docs/printing.md")
        for name in ("KlipperScreen", "HelixScreen"):
            self.assertIn(name, page, "the print page does not name " + name)
        for phrase in ("SET_TOOL_SPOOL", "SET_ACTIVE_SPOOL", "klipper-toolchanger",
                       "variable_spool_id"):
            self.assertIn(phrase, page, "the print page does not mention " + phrase)
        self.assertNotIn("only appears for changers it recognises", page,
                         "the print page still says the panel cannot appear")

    def test_the_print_page_does_not_promise_spool_switching(self):
        page = read("docs/printing.md")
        self.assertNotIn("HelixScreen switches it", page,
                         "the print page says HelixScreen switches the spool")
        self.assertIn("does not switch the active spool", page,
                      "the print page must say HelixScreen leaves the spool to the macros")
        self.assertNotIn("GuppyScreen", page,
                         "the print page still offers GuppyScreen")

    def test_no_page_offers_guppyscreen(self):
        pages = ["README.md"]
        pages += sorted(p.name for p in (ROOT / "docs").glob("*.md"))
        for page in pages:
            path = page if page == "README.md" else "docs/" + page
            self.assertNotIn("GuppyScreen", read(path),
                             path + " still names GuppyScreen")


class TheRelatedProjectsAreCredited(unittest.TestCase):
    def test_the_references_page_lists_the_matching_toolchanger_projects(self):
        page = read("docs/references.md")
        for repo in ("viesturz/klipper-toolchanger",
                     "DraftShift/klipper-toolchanger",
                     "sakitume/BBox-Launchpad", "dw-0/kiauh",
                     "CNCTrix/yudx-klipper-config-gen",
                     "PrintStructor/klipper-toolchanger-extended",
                     "jwellman80/klipper-toolchanger-easy",
                     "Contomo/klipper-toolchanger-hard", "TypQxQ/KTC",
                     "VoronDesign/Voron-2", "VoronDesign/Voron-Trident",
                     "Sovol3d/SV08", "SnakeOilXY/SnakeOil-XY",
                     "MirageC79/HevORT", "PrintersForAnts/Micron",
                     "PrintersForAnts/Salad_Fork", "Rat-Rig/V-core-3",
                     "VzBoT3D/VzBoT-Vz330", "railcore/configs",
                     "Monolith3D/Monolith_Gantry", "ZeroGDesign/MercuryOne",
                     "Annex-Engineering/Denali", "BenBlv/blvprojects",
                     "souptik-samanta/ChaosCompiler",
                     "printables.com/model/1662747-cr-10s-ng-v12-corexy-conversion",
                     "thingiverse.com/thing:6246205",
                     "Icarus3D/Dynasty-3D-Printer", "martinbudden/MaybeCube",
                     "my-machines.com/my-corexy-3d-printer",
                     "ShaneHooper/SolidCore-CoreXY", "Sovol3d/SV08MAX",
                     "SnakeOilXY/SnakeOilXY-LFR", "majekw/vn-corexy",
                     "CrealityOfficial/K1_Series_Klipper",
                     "CrealityOfficial/K2_Series_Klipper",
                     "QIDITECH/QIDI_Q1_Pro", "QIDITECH/QIDI_PLUS4",
                     "FlashForge/AD5M_Series_Klipper",
                     "xblax/flashforge_ad5m_klipper_mod", "ghzserg/zmod",
                     "OpenCentauri/cosmos",
                     "ChazLayyd/Bambu-Lab-Klipper-Conversion",
                     "packerlschupfer/coreone-firmware",
                     "racoutlaw/KlipperXL", "Snapmaker/u1-klipper",
                     "ANYCUBIC-3D/Klipper-go", "rinkhals-community/Rinkhals",
                     "RH3D/E3NG",
                     "printer-tronxy-x5sa-v6-2019.cfg",
                     "printer-twotrees-sapphire-pro-sp-3-2020.cfg"):
            self.assertIn(repo, page, "references.md lost " + repo)
        for phrase in ("UNLOAD_ALL", "TOGGLE_FILAMENT_SENSORS",
                       "CALIBRATE_TOOL_OFFSETS", "CALIBRATE_ALL_OFFSETS",
                       "NUDGE_CALIBRATE_ALL_TOOLS_XY",
                       "BEACON_CALIBRATE_ALL_TOOLS_Z"):
            self.assertIn(phrase, page, "references.md lost the credit for " + phrase)

    def test_the_macro_reference_names_the_new_commands_and_sources(self):
        page = read("docs/macros.md")
        for phrase in ("UNLOAD_ALL", "TOGGLE_FILAMENT_SENSORS",
                       "CALIBRATE_TOOL_OFFSETS", "BEACON_CALIBRATE_ALL_TOOLS_Z"):
            self.assertIn(phrase, page, "macros.md lost " + phrase)


class EveryToolchangerSettingIsDocumented(unittest.TestCase):
    def test_every_toolchanger_setting_is_in_the_glossary(self):
        glossary = read("docs/glossary.md")
        settings = glossary.split("## 6. Settings you can edit", 1)[1]
        settings = settings.split("\n## ", 1)[0]
        internal = {"queue", "targets", "active"}
        for path, section in (
                ("toolchanger/00_config.cfg", "_TOOLHEAD_CFG"),
                ("toolchanger/04_nozzle.cfg", "_TCH_NOZZLE_CFG"),
                ("toolchanger/02_setup.cfg", "_TCH_HEAT_STATE")):
            part = read(path).split("[gcode_macro " + section + "]", 1)[1]
            part = part.split("gcode:", 1)[0]
            for name in re.findall(r"^variable_([a-z0-9_]+):", part,
                                   re.MULTILINE):
                if name in internal:
                    continue
                self.assertIn("variable_" + name, settings,
                              "{} variable_{} is missing from the glossary"
                              .format(path, name))




class TheOmronCalibrationAndWarningsStayConsistent(unittest.TestCase):
    def test_the_old_unsafe_instructions_are_gone(self):
        paths = [ROOT / "README.md", ROOT / "printer_snippet.cfg"]
        paths += sorted((ROOT / "docs").glob("*.md"))
        paths += sorted((ROOT / "conversion").glob("*.md"))
        paths += sorted((ROOT / "toolchanger").glob("*.cfg"))
        for path in paths:
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel = path.relative_to(ROOT).as_posix()
            for phrase in ("SET_GCODE_OFFSET TOOL=", "G0 X10 Y=200 Z=200",
                           "steps 9-12", "add wiring, add"):
                self.assertNotIn(phrase, text, rel + " still says " + phrase)

    def test_the_calibration_page_keeps_the_two_layers_apart(self):
        text = read("docs/offset-calibration.md")
        for phrase in ("Machine Z reference", "Per-hotend offsets",
                       "**negative**", "position_min: -5",
                       "new_z_offset = old_z_offset - Z_touch",
                       "SAVE_TOOL_OFFSET", "SAVE_CONFIG", "SET_GCODE_OFFSET",
                       "variables.cfg"):
            self.assertIn(phrase, text,
                          "offset-calibration.md lost " + phrase)
        self.assertNotIn("SET_GCODE_OFFSET TOOL", text)
        self.assertNotIn("G0 X10 Y=200 Z=200", text)

    def test_every_entry_page_and_config_carries_the_no_hotend_warning(self):
        pages = ("README.md", "docs/getting-started.md", "docs/hardware.md",
                 "docs/offset-calibration.md", "docs/validation.md",
                 "docs/printing.md", "docs/first-change.md",
                 "docs/macros.md")
        for page in pages:
            text = read(page)
            self.assertIn("START_PRINT", text,
                          page + " does not mention the START_PRINT guard")
            self.assertIn("PARK_TOOL", text,
                          page + " does not tell the reader to park the tool")
        for rel in ("printer_snippet.cfg", "toolchanger/00_config.cfg"):
            text = read(rel)
            self.assertIn("position_min", text, rel + " lost position_min guidance")
            self.assertIn("PARK_TOOL", text, rel + " lost PARK_TOOL")
            self.assertIn("negative", text.lower(), rel + " lost the negative z_offset warning")
        self.assertIn("position_min: -5", read("printer_snippet.cfg"))
        for rel in ("conversion/prebuilt-printer.md",
                    "conversion/single-board-printer.md",
                    "conversion/README.md"):
            text = read(rel)
            self.assertIn("position_min", text, rel + " lost position_min")
            self.assertIn("PARK_TOOL", text, rel + " lost PARK_TOOL")
            self.assertIn("negative", text.lower(), rel + " lost the negative z_offset warning")


class ProseCommandsAndStepReferencesStayValid(unittest.TestCase):
    def _pages(self):
        paths = [ROOT / "README.md", ROOT / "printer_snippet.cfg"]
        paths += sorted((ROOT / "docs").glob("*.md"))
        paths += sorted((ROOT / "conversion").glob("*.md"))
        paths += sorted((ROOT / "toolchanger").glob("*.cfg"))
        return paths

    def test_set_gcode_offset_never_documents_a_tool_argument(self):
        bad = re.compile(r"\bSET_GCODE_OFFSET[ \t]+[^\n`]*\bTOOL\b")
        for path in self._pages():
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel = path.relative_to(ROOT).as_posix()
            for i, line in enumerate(text.splitlines(), 1):
                self.assertIsNone(
                    bad.search(line),
                    "{}:{} documents an invalid SET_GCODE_OFFSET TOOL argument: {}".format(
                        rel, i, line.strip()),
                )

    def test_motion_gcode_examples_do_not_use_equals_parameters(self):
        bad = re.compile(r"\bG(?:0|1|2|3|28|29|30|90|91|92)\b[^\n`]*\b[A-Za-z]=")
        for path in self._pages():
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel = path.relative_to(ROOT).as_posix()
            for i, line in enumerate(text.splitlines(), 1):
                self.assertIsNone(
                    bad.search(line),
                    "{}:{} has a malformed G-code parameter (use spaces, not =): {}".format(
                        rel, i, line.strip()),
                )

    def test_step_references_stay_within_the_ten_steps(self):
        ref = re.compile(r"\bsteps?\s+(\d+)(?:\s*(?:-|\u2013|to)\s*(\d+))?",
                         re.IGNORECASE)
        pages = [ROOT / "README.md"] + sorted((ROOT / "docs").glob("*.md"))
        for path in pages:
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            rel = path.relative_to(ROOT).as_posix()
            for match in ref.finditer(text):
                numbers = [int(n) for n in match.groups() if n is not None]
                for number in numbers:
                    self.assertIn(
                        number, range(1, 11),
                        "{} refers to step {} outside 1-10: {}".format(
                            rel, number, match.group(0)),
                    )

    def test_new_hardware_points_at_all_ten_steps(self):
        for rel in ("README.md", "docs/getting-started.md"):
            text = read(rel)
            self.assertIn("follow the ten steps starting at step 1", text,
                          rel + " does not point new hardware at step 1")
            self.assertNotIn("steps 9-12", text)


class TheConversionBranchIsClear(unittest.TestCase):
    def test_the_start_page_has_the_existing_printer_branch(self):
        text = read("docs/getting-started.md")
        self.assertIn("## Choose your path", text)
        self.assertIn("## The ten steps", text)
        branch = text.split("## Choose your path", 1)[1]
        for phrase in ("Existing Klipper printer", "~/Desktop/yudx-printer-backup",
                       "bring-your-own-config.md", "convert_config.py",
                       "configure.py --from-config", "tool_0.cfg", "tool_7.cfg",
                       "separate copy", "Plugin sections"):
            self.assertIn(phrase, branch, "the conversion branch lost " + phrase)

    def test_step_4_path_1_offers_own_config_or_config_gen(self):
        text = read("docs/getting-started-step-04.md").replace("\r\n", "\n")
        path1 = text.split("## Path 1 — New build", 1)[1].split("\n## Path 2 — Have a printer already?", 1)[0]
        for heading in ("### Option A — Supply your own config",
                        "### Option B — Generate a machine printer.cfg with YUDX Klipper Config Gen"):
            self.assertIn(heading, path1, "Step 4 Path 1 lost " + heading)
        for phrase in ("dumplinglab/YUDX-tool-changer",
                       "CNCTrix/yudx-klipper-config-gen",
                       "https://cnctrix.github.io/yudx-klipper-config-gen/",
                       "python generate.py --printer yudx_corexy",
                       "Printer Config Converter/my_printer/",
                       "essential_macros.cfg"):
            self.assertIn(phrase, path1, "Step 4 Path 1 lost " + phrase)
        self.assertNotIn("`\\bash", text, "Step 4 has a broken code fence")
        self.assertNotIn("Path 2's conversion steps", text,
                         "Step 4 Path 1 uses the old conversion wording")

    def test_step_5_offers_manual_include_or_conversion_copy(self):
        text = read("docs/getting-started-step-05.md").replace("\r\n", "\n")
        for heading in ("## Option A — Add the include line by hand",
                        "## Option B — Let the conversion steps add it",
                        "## Check before starting Klipper"):
            self.assertIn(heading, text, "Step 5 lost " + heading)
        for phrase in ("[include toolchanger/*.cfg]",
                       "[include NAME/*.cfg]",
                       "convert_config.py",
                       "configure.py",
                       "printer_snippet.txt",
                       "BUILD_SHEET.txt",
                       "bring-your-own-config.md"):
            self.assertIn(phrase, text, "Step 5 lost " + phrase)
        self.assertNotIn("`\\bash", text, "Step 5 has a broken code fence")

    def test_step_4_explains_how_to_add_a_macro_package(self):
        text = read("docs/getting-started-step-04.md").replace("\r\n", "\n")
        self.assertIn("### Macro packages (optional)", text,
                      "Step 4 lost the macro package section")
        self.assertNotIn("](#", text,
                         "Step 4 has an in-page anchor jump")
        self.assertLess(
            text.index("## Path 2 — Have a printer already?"),
            text.index("### Macro packages (optional)"),
            "Step 4 macro package section is not after both entry paths")
        order = ["### Macro packages (optional)",
                 "### Read the config with `inspect_config.py`",
                 "### Convert a separate copy with `convert_config.py`",
                 "### Check the converted copy with `check_conflicts.py`",
                 "### Build the filled YUDX folder in Step 6"]
        positions = [text.index(heading) for heading in order]
        self.assertEqual(positions, sorted(positions),
                         "Step 4 conversion operations are not in order")
        for phrase in ("Demon Klipper Essentials",
                       "jschuh/klipper-macros",
                       "Ellis Print Tuning Guide",
                       "Printer Config Converter/my_printer/",
                       "[include ...]",
                       "inspect_config.py",
                       "convert_config.py",
                       "CONVERSION_REPORT.txt",
                       "START_PRINT",
                       "PRINT_START",
                       "remove the comment marker",
                       "bring-your-own-config.md#macro-packages-from-other-printers"):
            self.assertIn(phrase, text, "Step 4 lost " + phrase)
        self.assertEqual(text.count('python "Printer Config Converter/inspect_config.py"'), 1,
                         "Step 4 repeats the inspect command")
        self.assertEqual(text.count('python "Printer Config Converter/convert_config.py"'), 1,
                         "Step 4 repeats the convert command")
        self.assertEqual(text.count('python "Printer Config Converter/check_conflicts.py"'), 1,
                         "Step 4 repeats the conflict check command")
        start = read("docs/getting-started.md")
        self.assertIn("getting-started-step-04.md#macro-packages-optional", start,
                      "the start page does not point macro packages at Step 4")

    def test_step_4_names_the_channel_for_each_operation(self):
        text = read("docs/getting-started-step-04.md").replace("\r\n", "\n")
        for phrase in ("PC terminal", "Printer host",
                       "Mainsail/Fluidd Configuration files", "Klipper console",
                       "**Where:**", "PC file manager"):
            self.assertIn(phrase, text, "Step 4 lost the channel " + phrase)
        self.assertNotIn("Step A", text, "Step 4 still uses nested Step A labels")
        self.assertNotIn("Step B", text, "Step 4 still uses nested Step B labels")
        self.assertNotIn("Step D", text, "Step 4 still uses nested Step D labels")

    def test_conversion_pages_share_backup_and_flow(self):
        pages = ("docs/getting-started.md", "docs/bring-your-own-config.md",
                 "Printer Config Converter/README.md",
                 "Printer Config Converter/my_printer/README.md")
        for page in pages:
            text = read(page)
            self.assertIn("Desktop/yudx-printer-backup", text,
                          page + " does not name the backup folder example")
            self.assertIn("outside", text.lower(),
                          page + " does not say the backup is outside the repo")
            self.assertIn("convert_config.py", text)
            self.assertIn("configure.py --from-config", text)
        for page in pages[1:]:
            text = read(page)
            self.assertIn("separate", text.lower(), page + " does not say copy only")
            self.assertIn("plugin", text.lower(), page + " does not mention plugins")
            self.assertIn("all eight", text.lower(), page + " does not name all eight hotends")

    def test_the_existing_printer_path_starts_at_step_4(self):
        front = read("README.md").split("## The two choices", 1)[0]
        self.assertNotIn("Have a printer already", front,
                         "the README front page bypasses Start here")
        self.assertNotIn("bring-your-own-config.md", front,
                         "the README front page offers the conversion shortcut")
        step4 = read("docs/getting-started-step-04.md")
        self.assertIn("## Path 2 — Have a printer already?", step4)
        self.assertIn("bring-your-own-config.md", step4)
        self.assertIn("separate", step4.lower())
        self.assertIn("plugin", step4.lower())

    def test_the_conversion_guide_explains_how_to_get_and_run_the_folder(self):
        text = read("docs/bring-your-own-config.md")
        self.assertNotIn("repository root", text.lower(),
                         "the conversion guide still says repository root")
        self.assertIn("No installation is needed", text)
        self.assertIn("Download ZIP", text)
        self.assertIn("Open a terminal inside that folder", text)

    def test_the_front_page_and_start_page_explain_how_to_get_the_repository(self):
        zip_url = "https://github.com/CNCTrix/yudx-klipper/archive/refs/heads/main.zip"
        clone = "git clone https://github.com/CNCTrix/yudx-klipper.git"
        front = read("README.md").split("## The two choices", 1)[0]
        self.assertIn("## Get the repository folder", front)
        self.assertIn(zip_url, front)
        self.assertIn(clone, front)
        self.assertIn("configure.py", front)
        self.assertIn("generates this ZIP on demand", front)
        start = read("docs/getting-started.md")
        self.assertIn("## Get the repository folder", start)
        self.assertIn(zip_url, start)
        self.assertIn(clone, start)
        self.assertIn("configure.py", start)
        self.assertIn("generates this ZIP on demand", start)
        for step in ("docs/getting-started-step-04.md",
                     "docs/getting-started-step-06.md"):
            self.assertIn("getting-started.md#get-the-repository-folder",
                          read(step), step + " does not say where the folder comes from")


STEP_PAGES = [
    "docs/getting-started-step-01-build-and-fit.md",
    "docs/getting-started-step-02-wire-the-boards.md",
    "docs/getting-started-step-03-flash-the-boards.md",
    "docs/getting-started-step-04.md",
    "docs/getting-started-step-05.md",
    "docs/getting-started-step-06.md",
    "docs/getting-started-step-07.md",
    "docs/getting-started-step-08.md",
    "docs/getting-started-step-09.md",
    "docs/getting-started-step-10.md",
]

FENCED_BLOCK = re.compile(
    r"^[ \t]*```([A-Za-z0-9_-]*)[ \t]*\r?\n(.*?)^[ \t]*```[ \t]*$",
    re.MULTILINE | re.DOTALL,
)


def shell_commands(block):
    """Split a fenced block into logical commands; backslash joins lines."""
    commands = []
    current = ""
    for raw in block.splitlines():
        line = raw.strip()
        if not line or (line.startswith("#") and not current):
            continue
        current = (current + " " + line).strip() if current else line
        if current.endswith("\\"):
            current = current[:-1].rstrip()
        else:
            commands.append(current)
            current = ""
    if current:
        commands.append(current)
    return commands


class TheSetupStepsSayWhereCommandsRun(unittest.TestCase):
    def test_the_start_page_has_a_where_commands_run_legend(self):
        text = read("docs/getting-started.md")
        self.assertIn("## Where commands run", text)
        legend = text.split("## Where commands run", 1)[1].split("\n## ", 1)[0]
        for phrase in ("PC terminal", "repository folder", "configure.py",
                       "Printer host", "SSH", "~/klippy-env/bin/python",
                       "Mainsail/Fluidd console", "one at a time",
                       "Configuration files", "text files", "not commands to run",
                       "one command"):
            self.assertIn(phrase, legend,
                          "the start-page legend lost " + phrase)

    def test_every_step_page_names_the_kind_of_action(self):
        for page in STEP_PAGES:
            text = read(page)
            self.assertIn("Python", text, page + " does not mention Python")
            self.assertIn("Klipper", text, page + " does not mention Klipper")
            self.assertTrue(
                "Scripts in this step:" in text or "Where these commands run" in text,
                page + " does not open by naming what runs and where")
        for page in (STEP_PAGES[0], STEP_PAGES[1], STEP_PAGES[4]):
            self.assertIn("**Scripts in this step:** none", read(page),
                          page + " should say there is no script to run")
        for page in STEP_PAGES[6:]:
            text = read(page)
            for phrase in ("Mainsail/Fluidd", "console", "one at a time", "not Python"):
                self.assertIn(phrase, text, page + " lost the console explanation: " + phrase)

    def test_steps_name_pc_host_and_console_roles(self):
        step3 = read("docs/getting-started-step-03-flash-the-boards.md")
        for phrase in ("printer host", "SSH", "one box at a time", "not Klipper G-code"):
            self.assertIn(phrase, step3, "step 3 lost " + phrase)
        step4 = read("docs/getting-started-step-04.md")
        for phrase in ("on your PC", "repository folder",
                       "not Klipper console commands", "One box is one command"):
            self.assertIn(phrase, step4, "step 4 lost " + phrase)
        step6 = read("docs/getting-started-step-06.md")
        for phrase in ("run on your PC", "repository folder",
                       "Klipper configuration files", "Configuration files", "one command"):
            self.assertIn(phrase, step6, "step 6 lost " + phrase)

    def test_step_4_every_command_box_has_an_explanation_before_it(self):
        text = read("docs/getting-started-step-04.md").replace("\r\n", "\n")
        checked = 0
        for match in FENCED_BLOCK.finditer(text):
            if match.group(1) not in ("bash", "sh", "console"):
                continue
            checked += 1
            before = text[:match.start()].rstrip()
            intro = before.rsplit("\n\n", 1)[-1].strip()
            self.assertTrue(intro.endswith(":"),
                            "Step 4 command box has no explanatory paragraph before it:\n"
                            + match.group(0))
            self.assertGreater(len(intro.split()), 5,
                               "Step 4 command box explanation is too short:\n"
                               + match.group(0))
        self.assertGreaterEqual(checked, 15,
                                "Step 4 lost its individually boxed commands")
        prose = FENCED_BLOCK.sub("", text)
        for command in ("python generate.py", "git clone ", "mkdir -p ",
                        "tar -czf ", "scp -r ", "cp ../", "cp ~/",
                        "ssh <user>"):
            self.assertNotIn(command, prose,
                             "Step 4 leaves a script inside a paragraph: " + command)
        for line in prose.splitlines():
            if line.lstrip().startswith("|"):
                continue
            for span in re.findall(r"`([^`]+)`", line):
                self.assertFalse(span.startswith("--"),
                                 "Step 4 leaves a script option inside a sentence: "
                                 + span)
                for command in ("python ", "scp ", "ssh ", "mkdir ",
                                "tar ", "cp ", "git ", "cd "):
                    self.assertFalse(span.startswith(command),
                                     "Step 4 leaves a command inside a sentence: "
                                     + span)
                for syntax in ("[", "# ", "$HOME", "%USERPROFILE%",
                               "cmd.exe", "<", ">"):
                    self.assertNotIn(syntax, span,
                                     "Step 4 leaves config or shell syntax inside "
                                     "a sentence: " + span)

    def test_step_4_places_generator_options_in_a_table_and_one_command_box(self):
        text = read("docs/getting-started-step-04.md").replace("\r\n", "\n")
        path1 = text.split("## Path 1 — New build", 1)[1].split("\n## Path 2 — Have a printer already?", 1)[0]
        for option in ("`--printer`", "`--gantry-style`", "`--bed`",
                       "`--board`", "`--carriage`", "`--probe`", "`--out`"):
            rows = [line for line in path1.splitlines()
                    if line.startswith("|") and option in line]
            self.assertEqual(len(rows), 1,
                             "Step 4 generator option is not in its own table row: "
                             + option)

    def test_every_command_box_holds_one_command(self):
        for page in ["docs/getting-started.md"] + STEP_PAGES:
            text = read(page).replace("\r\n", "\n")
            for lang, block in FENCED_BLOCK.findall(text):
                if lang not in ("", "bash", "sh", "console"):
                    continue
                commands = shell_commands(block)
                self.assertLessEqual(
                    len(commands), 1,
                    "{} has a box with {} commands; split it or explain the sequence:\n{}"
                    .format(page, len(commands), block.strip()))

    def test_step_10_turns_heaters_off_with_cool_all(self):
        page = read("docs/getting-started-step-10.md")
        self.assertIn("COOL_ALL", page)
        self.assertIn("STOP_STANDBY", page)


class Step3ExplainsEveryFirmwareBuild(unittest.TestCase):
    def sections(self):
        text = read("docs/getting-started-step-03-flash-the-boards.md")
        hydra = text.split("## 3a.", 1)[1].split("## 3b.", 1)[0]
        micro4 = text.split("## 3b.", 1)[1].split("## 3c.", 1)[0]
        tool_lite = text.split("## 3c.", 1)[1].split("## 3d.", 1)[0]
        return text, hydra, micro4, tool_lite

    def test_step_3_explains_the_menu_keys_and_every_selection(self):
        text, hydra, micro4, tool_lite = self.sections()
        intro = " ".join(text.split())
        for phrase in ("arrow keys move", "Enter opens", "Space toggles",
                       "Press `Q`, then `Y`"):
            self.assertIn(phrase, intro,
                          "Step 3 does not explain the menuconfig keys: " + phrase)
        for section, phrases in (
            (hydra, ("Enable extra low-level configuration options",
                     "Micro-controller Architecture", "STMicroelectronics STM32",
                     "Processor model", "STM32F446",
                     "Bootloader offset", "No bootloader",
                     "Clock Reference", "8 MHz crystal",
                     "Communication interface", "USB (on PA11/PA12)",
                     "GPIO pins to set at micro-controller startup", "Not set")),
            (micro4, ("Enable extra low-level configuration options",
                      "Micro-controller Architecture", "Raspberry Pi RP2040/RP235x",
                      "Processor model", "rp2040",
                      "Bootloader offset", "16KiB bootloader",
                      "Communication interface", "USB (serial)",
                      "Optimize stepper code for 'step on both edges'",
                      "GPIO pins to set at micro-controller startup", "Not set")),
            (tool_lite, ("Enable extra low-level configuration options",
                         "Micro-controller Architecture", "Raspberry Pi RP2040/RP235x",
                         "Processor model", "rp2040",
                         "Bootloader offset", "16KiB bootloader",
                         "Communication interface", "CAN bus",
                         "CAN bus speed", "Optimize stepper code for 'step on both edges'",
                         "GPIO pins to set at micro-controller startup", "Not set")),
        ):
            flat = " ".join(section.split())
            for phrase in phrases:
                self.assertIn(phrase, flat,
                              "Step 3 lost a menuconfig selection: " + phrase)
        self.assertIn("**CAN RX gpio number** | **1**", tool_lite)
        self.assertIn("**CAN TX gpio number** | **0**", tool_lite)
        self.assertIn("**CAN bus speed** | **1000000**", tool_lite)

    def test_step_3_links_the_vendor_flashing_pages(self):
        text, _, _, _ = self.sections()
        for url in (
            "https://github.com/Pulsar3D-Official/Hydra/blob/main/Flashing/README.md",
            "https://mellow.klipper.cn/en/docs/category/fly-micro4",
            "https://mellow.klipper.cn/en/docs/ProductDoc/MainBoard/fly-micro/fly-micro4/flash/bl",
            "https://mellow.klipper.cn/en/docs/category/tool-lite-can",
            "https://mellow.klipper.cn/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/bl",
        ):
            self.assertIn(url, text, "Step 3 does not link " + url)

    def test_firmware_reminders_carry_every_menuconfig_setting(self):
        shared = ("Enable extra low-level configuration options",
                  "CAN RX gpio number", "CAN TX gpio number", "CAN bus speed",
                  "Optimize stepper code for 'step on both edges'",
                  "GPIO pins to set at micro-controller startup")
        for page in ("mcu/README.md", "docs/interfaces.md"):
            flat = " ".join(read(page).split())
            for phrase in shared + ("STMicroelectronics STM32", "STM32F446",
                                    "No bootloader", "8 MHz crystal",
                                    "USB (on PA11/PA12)", "Raspberry Pi RP2040/RP235x",
                                    "rp2040", "16KiB bootloader", "USB (serial)",
                                    "CAN bus", "1000000", "Not set"):
                self.assertIn(phrase, flat, "{} lost {}".format(page, phrase))
        hydra = " ".join(read("board-sets/pulsar3d-hydra/README.md").split())
        for phrase in ("Enable extra low-level configuration options",
                       "Micro-controller Architecture", "STMicroelectronics STM32",
                       "Processor model", "STM32F446", "Bootloader offset",
                       "No bootloader", "Clock Reference", "8 MHz crystal",
                       "Communication interface", "USB (on PA11/PA12)",
                       "GPIO pins to set at micro-controller startup", "Not set"):
            self.assertIn(phrase, hydra, "the Hydra page lost " + phrase)


if __name__ == "__main__":
    unittest.main()

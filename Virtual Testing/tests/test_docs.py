"""Guard the pages that must name every choice.

A trim once removed the Micro 4 rows from the tester page while every page still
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
    "docs/getting-started.md",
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

    def test_the_start_page_lists_every_combination(self):
        text = read("docs/getting-started.md")
        for flags in ("--build a", "--build b"):
            self.assertIn(flags, text, "the start page does not list " + flags)
        for heater in ("own", "micro4"):
            for answer in CARRIAGE_ANSWERS:
                line = "--heater-board {} {}".format(heater, answer)
                self.assertIn(line, text, "the start page does not list " + line)

    def test_the_start_page_carries_the_four_boards_on_usb(self):
        text = read("docs/getting-started.md")
        for phrase in ("USB", "hub", "serial/by-id", "HOTEND_1_2",
                       "HOTEND_7_8", "USB 2.0"):
            self.assertIn(phrase, text, "the start page does not mention " + phrase)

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
        start = re.findall(r"^### (\d+)\. ", read("docs/getting-started.md"), re.M)
        self.assertEqual(front, [str(n) for n in range(1, 13)], "the order table is not steps 1-12")
        self.assertEqual(start, [str(n) for n in range(1, 13)], "the start page is not steps 1-12")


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

    def test_open_issue_links_name_the_three_open_issues(self):
        page = read("README.md")
        self.assertNotIn("#4-#7", page)
        for number in (4, 6, 7):
            self.assertIn("issues/{}".format(number), page)
        self.assertIn("issues/5", page)
        notes = read("Virtual Testing/KNOWN_LIMITS_ISSUES.md")
        self.assertIn("Three are\nopen (#4, #6 and #7)", notes)
        self.assertIn("closed as documented scope", notes)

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


class TheOpenPrinterCatalogue(unittest.TestCase):
    def test_catalogue_names_multiple_families_and_fit_rules(self):
        page = read("docs/printers.md")
        data = json.loads(read("machines/printers.json"))
        self.assertIn("not tied to one brand", page)
        self.assertIn("not limited", read("docs/upstream.md"))
        self.assertEqual(len(data["families"]), 40)
        self.assertEqual(sum(len(family["profiles"])
                             for family in data["families"]), 73)
        flat = " ".join(page.split())
        self.assertIn("40 families and 73 shape presets", flat)
        self.assertIn("Mechanical-fit reports", page)
        fit = {family["id"]: family.get("fit_status", "")
               for family in data["families"]}
        self.assertEqual(fit["sv08-max"],
                         "User-reported proven (sold product)")
        self.assertIn("User-reported proven", fit["annex-denali"])
        self.assertIn("User-reported unproven", fit["snakeoil-lfr"])
        self.assertIn("Candidate", fit["creality-k1"])
        self.assertIn("electronics replacement only", fit["bambu-lab-x1-p1"])
        for family in data["families"]:
            self.assertIn(family["name"], page,
                          "printers.md lost family " + family["name"])
            self.assertIn(family["repo"], page,
                          "printers.md lost repo " + family["repo"])
            for profile in family["profiles"]:
                self.assertIn(profile["key"], page,
                              "printers.md lost profile " + profile["key"])
        for page_name in ("README.md", "docs/start.md",
                          "docs/getting-started.md",
                          "docs/bring-your-own-config.md"):
            self.assertIn("printers.md", read(page_name),
                          page_name + " does not link the open-printer page")

    def test_the_catalogue_is_examples_not_an_allow_list(self):
        for page_name in ("README.md", "docs/printers.md",
                          "docs/bring-your-own-config.md",
                          "docs/start.md", "docs/getting-started.md",
                          "docs/upstream.md"):
            flat = " ".join(read(page_name).split()).lower()
            self.assertIn("examples, not an allow-list", flat,
                          page_name + " does not call the catalogue examples")
        data = json.loads(read("machines/printers.json"))
        self.assertIn("examples, not an allow-list", data["note"])
        self.assertIn("corexy-klipper-config-gen",
                      read("docs/bring-your-own-config.md"))

    def test_user_supplied_mechanical_fit_reports_are_kept(self):
        page = read("docs/printers.md")
        section = page.split("## Mechanical-fit reports", 1)[1].split("\n## ", 1)[0]
        rows = [line for line in section.splitlines()
                if line.startswith("| ") and not line.startswith("| Printer")
                and "---" not in line]
        self.assertEqual(len(rows), 24, "the user fit table is not 24 rows")
        for row in (
            "| Voron 2.4 | 250 / 300 / 350 (scaled 500, 600) | Proven |",
            "| Sovol SV08 Max | 500 / 450 enclosed | Proven (sold product) |",
            "| Rat Rig V-Core 3.1 IDEX / Wide Boy | 300 / 400 / 500 | Proven (kit) |",
            "| MaybeCube | 275 (MC400) / 326×310 (MC450) | Proven (MC300 built; MC400/450 not) |",
            "| VzBot Vz330 | 330 | Proven |",
            "| CR-10 NG beta | 305×310×345 | Superseded by v1.2 |",
            "| CR-10 NG S4 remix | about 400 | Unproven |",
            "| CR-10 NG S5 remix | about 500 | Unproven |",
            "| SnakeOilXY-LFR | No size published | Unproven |",
            "| CR-10 CoreXY (Thingiverse) | 300 | Author's own build, videos |",
        ):
            self.assertIn(row, section, "mechanical-fit table lost " + row)
        self.assertIn("not tests run by this repository", section)
        self.assertIn("does not generate hybrid or IDEX", page)

    def test_closed_source_and_adapted_printers_are_documented(self):
        page = read("docs/printers.md")
        data = json.loads(read("machines/printers.json"))
        flat = " ".join(page.split())
        section = page.split("## Closed-source and adapted printers", 1)[1]
        section = section.split("\n## Mechanical-fit reports", 1)[0]
        for phrase in ("Closed-source and adapted printers",
                       "How to adapt a closed-source printer",
                       "Vendor Klipper with root or SSH",
                       "Mainline Klipper reflash",
                       "Community full firmware",
                       "Controller replacement",
                       "Existing toolchanger rework",
                       "Mechanical conversion bases for closed-source bed-slingers",
                       "Not direct fits", "void warranty",
                       "not a supported vendor upgrade",
                       "do not copy vendor configs"):
            self.assertIn(phrase, flat, "printers.md lost adaptation phrase " + phrase)
        for name in ("Anycubic Kobra S1", "Bambu Lab X1 / P1",
                     "Creality K1 Series", "Creality K2 Series",
                     "Elegoo Centauri Carbon", "FlashForge Adventurer 5M",
                     "Prusa CORE One", "Prusa XL",
                     "Qidi Tech Klipper Series", "Snapmaker U1",
                     "Tronxy X5SA", "Two Trees Sapphire Pro", "Ender 3 NG"):
            self.assertIn(name, section, "closed-source section lost " + name)
        for family in data["families"]:
            if "openness" in family:
                self.assertTrue(family.get("klipper_route"),
                                family["id"] + " has no klipper_route")
                for text in (family["name"], family["repo"]):
                    self.assertIn(text, section,
                                  "closed-source section lost " + text)
                for profile in family["profiles"]:
                    self.assertIn(profile["key"], section,
                                  "closed-source section lost " + profile["key"])
        self.assertIn("Not ready for YUDX", page)
        self.assertIn("not vanilla Klipper", page)

    def test_pages_no_longer_call_voron_the_only_target(self):
        self.assertNotIn("shape preset for a Voron 2.4 or Trident",
                         read("README.md"))
        self.assertNotIn("The six profiles are", read("docs/start.md"))
        self.assertNotIn("For a Voron 2.4 or Trident, add",
                         read("docs/getting-started.md"))
        self.assertNotIn("For a new **Voron",
                         read("docs/bring-your-own-config.md"))

    def test_voron_is_one_family_not_the_lead(self):
        data = json.loads(read("machines/printers.json"))
        self.assertNotIn("voron", data["families"][0]["id"].lower(),
                         "Voron still leads the printer catalogue")
        readme = read("README.md")
        self.assertIn("not the default", readme)
        self.assertNotIn("Upstream YUDX's first mounts target", readme)
        page = read("docs/printers.md")
        self.assertIn("not the default", page)
        self.assertNotIn("published mounts are for", page)
        self.assertNotIn("published mounts are for", read("docs/upstream.md"))
        start = read("docs/getting-started.md")
        self.assertIn("--profile snakeoil-250", start)
        self.assertNotIn("--profile voron24-350", start)


class TheConversionBranchIsClear(unittest.TestCase):
    def test_the_start_page_has_the_existing_printer_branch_before_the_steps(self):
        text = read("docs/getting-started.md")
        self.assertIn("## Choose your path", text)
        branch = text.split("## Choose your path", 1)[1].split("## The twelve steps", 1)[0]
        for phrase in ("Existing Klipper printer", "~/Desktop/yudx-printer-backup",
                       "bring-your-own-config.md", "convert_config.py",
                       "configure.py --from-config", "tool_0.cfg", "tool_7.cfg",
                       "separate copy", "Plugin sections"):
            self.assertIn(phrase, branch, "the conversion branch lost " + phrase)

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


if __name__ == "__main__":
    unittest.main()

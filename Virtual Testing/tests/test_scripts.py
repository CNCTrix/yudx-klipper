"""Unit tests for the Python tools that are not covered by the Klipper harness.

Run from the repository root:

    python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"

They cover the OrcaSlicer post-processor (tool order, repeats, temperatures,
preheat placement), the config converter and conflict checker, and the
configure.py installer. No Klipper install is needed.
"""

import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


HYDRA_ID = "/dev/serial/by-id/usb-Klipper_stm32f446xx_1A2B-if00"
TOOLHEAD_ID = "89abcdef0123"


def load(module_name, relative_path):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


orca = load("orca_tools_order", "optional/orca_tools_order.py")
convert = load("convert_config", "Printer Config Converter/convert_config.py")
conflicts = load("check_conflicts", "Printer Config Converter/check_conflicts.py")
configure = load("yudx_configure", "configure.py")
inspect_config = load("inspect_config", "Printer Config Converter/inspect_config.py")
prepare_folder = load("prepare_folder_test",
                      "Virtual Testing/prepare_folder_test.py")
chain = load("prepare_chain_test", "Virtual Testing/prepare_chain_test.py")


class OrcaToolOrderTests(unittest.TestCase):
    def test_repeated_tools_are_kept(self):
        text = "T0\nG1 X10\nT1\nG1 X20\nT2\nG1 X30\nT1\n"
        order, _ = orca.scan_export(text)
        self.assertEqual(order, [0, 1, 2, 1])

    def test_temperature_from_explicit_t_parameter(self):
        order, temps = orca.scan_export("M104 S225 T2\nT2\n")
        self.assertEqual(order, [2])
        self.assertEqual(temps[2], 225)

    def test_temperature_from_the_line_before_the_change(self):
        text = "M104 S215\nT1\nG1 X5\n"
        _, temps = orca.scan_export(text)
        self.assertEqual(temps[1], 215)

    def test_start_print_gets_order_and_temperatures(self):
        text = (
            "START_PRINT BED_TEMP=60 INITIAL_TOOL=2 EXTRUDER_TEMP=230\n"
            "M104 S220\nT2\nM104 S215\nT1\n"
        )
        order, temps = orca.scan_export(text)
        updated, changed = orca.rewrite_start_print(text, order, temps)
        self.assertTrue(changed)
        line = updated.splitlines()[0]
        self.assertIn("TOOLS_ORDER=2,1", line)
        self.assertIn("T1_TEMP=215", line)
        self.assertIn("T2_TEMP=220", line)

    def test_rewrite_is_idempotent(self):
        text = "START_PRINT INITIAL_TOOL=0\nM104 S210\nT0\n"
        order, temps = orca.scan_export(text)
        once, _ = orca.rewrite_start_print(text, order, temps)
        twice, _ = orca.rewrite_start_print(once, order, temps)
        self.assertEqual(once, twice)
        self.assertEqual(twice.count("TOOLS_ORDER="), 1)

    def test_order_is_capped(self):
        text = "".join("T{}\n".format(i % 8) for i in range(300))
        order, _ = orca.scan_export(text)
        self.assertEqual(len(order), orca.MAX_ORDER)

    def test_lead_zero_inserts_nothing(self):
        text = "START_PRINT\nG1 X100 F3000\nM104 S220\nT1\nG1 X0 F3000\n"
        lines = text.splitlines(keepends=True)
        order, temps = orca.scan_export(text)
        rewritten, _ = orca.rewrite_start_print(text, order, temps)
        lines = rewritten.splitlines(keepends=True)
        times = orca.estimate_times(lines, 1.6)
        start = orca.find_start_index(lines)
        self.assertEqual(orca.plan_preheats(lines, times, temps, 0, start), {})

    def test_preheat_is_inserted_before_the_change(self):
        # 60 s of travel between the start and the change, 45 s lead.
        text = (
            "START_PRINT\n"
            "M104 S220\nT1\n"
            "G1 X100 F60\nG1 X200 F60\nG1 X100 F60\nG1 X200 F60\n"
            "M104 S230\nT2\n"
        )
        order, temps = orca.scan_export(text)
        rewritten, _ = orca.rewrite_start_print(text, order, temps)
        lines = rewritten.splitlines(keepends=True)
        times = orca.estimate_times(lines, 1.0)
        start = orca.find_start_index(lines)
        inserts = orca.plan_preheats(lines, times, temps, 45.0, start)
        commands = [c for group in inserts.values() for c in group]
        self.assertTrue(any("PREHEAT_TOOL TOOL=2" in c for c in commands))


class ConverterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.original_root = convert.ROOT
        self.original_folder = convert.FOLDER
        convert.ROOT = self.root

    def tearDown(self):
        convert.ROOT = self.original_root
        convert.FOLDER = self.original_folder
        self.tmp.cleanup()

    def test_clashing_section_is_commented_and_others_kept(self):
        source = self.root / "printer.cfg"
        source.write_text(
            "[printer]\nkinematics: corexy\n\n[extruder]\nstep_pin: PA0\n\n[fan]\npin: PA1\n",
            encoding="utf-8")
        dest = self.root / "out" / "printer.cfg"
        report = []
        convert.convert_file(source, dest, {"extruder"}, set(), report)
        text = dest.read_text(encoding="utf-8")
        self.assertIn("[printer]", text)
        self.assertIn("# [extruder]", text)
        self.assertNotIn("\n[extruder]\n", text)
        self.assertIn("[include toolchanger/*.cfg]", text)

    def test_stock_toolhead_mcu_is_removed_whatever_it_is_called(self):
        source = self.root / "printer.cfg"
        source.write_text(
            """[mcu]
serial: /dev/serial/by-id/main

[mcu EBBCan]
canbus_uuid: 1234abcd

[printer]
kinematics: corexy

[neopixel sb_leds]
pin: EBBCan:gpio12

[extruder]
step_pin: EBBCan:gpio9
""",
            encoding="utf-8")
        dest = self.root / "out" / "printer.cfg"
        report = []
        convert.convert_file(source, dest, {"extruder"}, {"EBBCan"}, report)
        text = dest.read_text(encoding="utf-8")
        active = [line.strip() for line in text.splitlines()
                  if line.strip() in ("[mcu]", "[mcu EBBCan]", "[neopixel sb_leds]", "[printer]")]
        self.assertEqual(active, ["[mcu]", "[printer]"])
        self.assertIn("# [mcu EBBCan]", text)
        self.assertIn("# pin: EBBCan:gpio12", text)
        self.assertTrue(any("[mcu EBBCan]" in line for line in report))
        self.assertTrue(any("[neopixel sb_leds]" in line for line in report))

    def test_a_generated_changer_include_is_kept_once(self):
        # A bundle from a machine generator already includes the package. Converting
        # it must keep that line: commenting it out left the copy with a
        # probe:z_virtual_endstop and no file that defines [probe].
        source = self.root / "printer.cfg"
        source.write_text(
            "[printer]\nkinematics: corexy\n[include toolchanger/*.cfg]\n",
            encoding="utf-8")
        dest = self.root / "out" / "printer.cfg"
        convert.convert_file(source, dest, set(), set(), [])
        text = dest.read_text(encoding="utf-8")
        active = [line.strip() for line in text.splitlines()
                  if line.strip().lower() == "[include toolchanger/*.cfg]"]
        self.assertEqual(active, ["[include toolchanger/*.cfg]"])
        self.assertNotIn("replaced include", text)

    def test_stale_generated_include_is_commented(self):
        source = self.root / "printer.cfg"
        source.write_text(
            "[printer]\nkinematics: corexy\n[include ../generated/*.cfg]\n",
            encoding="utf-8")
        dest = self.root / "out" / "printer.cfg"
        convert.convert_file(source, dest, set(), set(), [])
        text = dest.read_text(encoding="utf-8")
        self.assertNotIn("\n[include ../generated/*.cfg]", text)
        self.assertIn("[include toolchanger/*.cfg]", text)

    def test_a_sensor_mcu_on_the_removed_board_goes_with_it(self):
        # `sensor_mcu: extra_mcu` names the board, not a pin, so the pin search
        # missed it: the section stayed live and Klipper stopped at start with
        # 'Unknown pin chip name'.
        source = self.root / "printer.cfg"
        source.write_text(
            "[mcu]\nserial: /dev/null\n\n[mcu extra_mcu]\ncanbus_uuid: 1234\n\n"
            "[printer]\nkinematics: corexy\n\n"
            "[temperature_sensor toolhead]\nsensor_type: temperature_mcu\n"
            "sensor_mcu: extra_mcu\n",
            encoding="utf-8")
        dest = self.root / "out" / "printer.cfg"
        report = []
        convert.convert_file(source, dest, set(), {"extra_mcu"}, report)
        text = dest.read_text(encoding="utf-8")
        self.assertIn("# [temperature_sensor toolhead]", text)
        self.assertIn("# sensor_mcu: extra_mcu", text)
        self.assertTrue(any("temperature_sensor toolhead" in line
                            and "sensor_mcu" in line for line in report))

    def test_the_folder_flag_names_the_include(self):
        # The package can sit in a folder of the builder's choosing, so the line
        # has to name that folder: [include yudx/*.cfg].
        source = self.root / "printer.cfg"
        source.write_text("[printer]\nkinematics: corexy\n", encoding="utf-8")
        convert.FOLDER = "yudx"
        dest = self.root / "out" / "printer.cfg"
        report = []
        convert.convert_file(source, dest, set(), set(), report)
        text = dest.read_text(encoding="utf-8")
        self.assertIn("[include yudx/*.cfg]", text)
        self.assertNotIn("[include toolchanger/*.cfg]", text)
        self.assertTrue(any("[include yudx/*.cfg]" in line for line in report))

    def test_the_folder_flag_replaces_a_toolchanger_include(self):
        source = self.root / "printer.cfg"
        source.write_text(
            "[printer]\nkinematics: corexy\n[include toolchanger/*.cfg]\n",
            encoding="utf-8")
        convert.FOLDER = "yudx"
        dest = self.root / "out" / "printer.cfg"
        convert.convert_file(source, dest, set(), set(), [])
        text = dest.read_text(encoding="utf-8")
        active = [line.strip() for line in text.splitlines()
                  if line.strip().lower() == "[include toolchanger/*.cfg]"]
        self.assertEqual(active, [])
        self.assertIn("[include yudx/*.cfg]", text)

    def test_a_folder_that_is_not_a_name_is_refused(self):
        for bad in ("../yudx", "yudx/*", "", "a/b", ".hidden"):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit) as caught:
                    convert.folder_name(bad)
                self.assertIn("--folder", str(caught.exception))

    def test_out_that_is_the_source_or_its_parent_is_refused(self):
        original = "[printer]\nkinematics: corexy\n"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            source = base / "printer.cfg"
            source.write_text(original, encoding="utf-8")
            for out in (base, source, base.parent):
                with self.subTest(out=out):
                    with self.assertRaises(SystemExit):
                        convert.main([str(source), "--out", str(out)])
                    self.assertEqual(source.read_text(encoding="utf-8"), original)
                    self.assertFalse((base / "CONVERSION_REPORT.txt").exists())

    def test_out_that_contains_the_source_folder_or_repo_is_refused(self):
        original = "[printer]\nkinematics: corexy\n"
        with tempfile.TemporaryDirectory() as tmp:
            source_dir = Path(tmp) / "cfg"
            source_dir.mkdir()
            (source_dir / "printer.cfg").write_text(original, encoding="utf-8")
            for out in (source_dir, Path(tmp), ROOT):
                with self.subTest(out=out):
                    with self.assertRaises(SystemExit):
                        convert.main([str(source_dir), "--out", str(out)])
                    self.assertEqual(
                        (source_dir / "printer.cfg").read_text(encoding="utf-8"),
                        original)

    def test_a_fresh_output_folder_still_converts(self):
        original = "[printer]\nkinematics: corexy\n"
        with tempfile.TemporaryDirectory() as tmp:
            source_dir = Path(tmp) / "cfg"
            source_dir.mkdir()
            (source_dir / "printer.cfg").write_text(original, encoding="utf-8")
            out = Path(tmp) / "converted"
            with contextlib.redirect_stdout(io.StringIO()):
                code = convert.main([str(source_dir), "--out", str(out)])
            self.assertEqual(code, 0)
            self.assertEqual(
                (source_dir / "printer.cfg").read_text(encoding="utf-8"),
                original)
            self.assertTrue((out / "printer.cfg").exists())


class BundleHandoffTests(unittest.TestCase):
    """The intake reads a generator's manifest.json and says what is left."""

    CONFIG = """[mcu]
serial: /dev/serial/by-id/usb-Klipper_stm32f446xx_1234-if00

[printer]
kinematics: corexy

[stepper_x]
step_pin: PA0
position_max: 350

[stepper_y]
step_pin: PA1
position_max: 350

[stepper_z]
step_pin: PA2
position_max: 300

[quad_gantry_level]
gantry_corners: -60,-10
"""

    def report(self, config, changer=None, machine="sovol-sv08"):
        manifest = {
            "schema_version": 1,
            "generator_version": "0.1.0",
            "provenance": {"klipper": "e6c3e65fd583f2759f60dbec20a559e45d08fbd3"},
            "selection": {
                "printer": "flying_gantry",
                "machine_id": machine,
                "xy_drive": "ab",
                "z_motors": 4,
                "board": "mellow_flyboard_407zg",
                "build_area_mm": {"x": "350", "y": "350", "z": "310"},
                "changer": changer,
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "printer.cfg").write_text(config, encoding="utf-8")
            (base / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            data = inspect_config.analyse(base / "printer.cfg")
            return data, inspect_config.write_report(data)

    def test_a_bundle_says_what_it_covers_and_what_is_still_to_get(self):
        data, report = self.report(self.CONFIG)
        self.assertEqual(data["bundle"]["machine"], "sovol-sv08")
        self.assertIn("From the machine generator (bundle handoff)", report)
        self.assertIn("sovol-sv08", report)
        self.assertIn("not included: this is a single-toolhead bundle", report)
        self.assertIn("convert_config.py", report)
        self.assertIn("Still to get for the changer", report)
        self.assertIn("eight docks", report)

    def test_a_bundle_with_the_changer_says_to_remove_nothing(self):
        data, report = self.report(
            self.CONFIG + "\n[include toolchanger/*.cfg]\n",
            changer={
                "id": "yudx",
                "include": "toolchanger/*.cfg",
                "url": "https://github.com/CNCTrix/yudx-klipper",
                "dock_row": {"pitch_mm": 40, "tools": 8, "row_mm": 280},
            },
        )
        self.assertTrue(data["verdict"].startswith("stop: a changer"))
        self.assertIn("included: 8 hotends at 40 mm pitch, 280 mm row", report)
        self.assertIn("remove:         nothing: keep the include", report)

    def test_a_bundle_from_a_custom_build_says_so(self):
        _, report = self.report(self.CONFIG, machine=None)
        self.assertIn("printer:        custom build", report)


class ConflictTests(unittest.TestCase):
    def test_sections_and_includes_are_collected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "printer.cfg"
            path.write_text(
                "[extruder]\nstep_pin: PA0\n[include ../generated/*.cfg]\n",
                encoding="utf-8")
            found, includes = conflicts.collect([path])
        self.assertIn("extruder", found)
        self.assertEqual(includes[0][1], "../generated/*.cfg")


class _FakeStdin:
    """A terminal that answers with prepared lines."""

    def __init__(self, lines):
        self.lines = list(lines)

    def isatty(self):
        return True

    def readline(self):
        return self.lines.pop(0) if self.lines else ""


class ConfigureTests(unittest.TestCase):

    def test_the_printer_flag_is_only_a_name(self):
        """No menu and no stored machine: the name labels the sheet, nothing more."""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "named"
            configure.main(["--out", str(out), "--printer", "my own frame",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("printer: my own frame", sheet)
        self.assertIn("dock mount: frame_front_top", sheet)

    def test_there_is_no_prebuilt_printer_menu(self):
        # The old complete-machine catalogue is gone; machines/printers.json
        # holds open-printer shape presets only.
        with self.assertRaises(SystemExit):
            configure.main(["--list-printers"])
        self.assertFalse(hasattr(configure, "MACHINES"))
        self.assertFalse(hasattr(configure, "PREBUILT"))
        self.assertTrue(hasattr(configure, "PRINTER_FAMILIES"))

    def test_profiles_fill_open_printer_shapes(self):
        cases = (
            ("voron24-350", "Voron 2.4 350", "corexy", "AB (2 motors)",
             "flying_gantry", "gantry", "350 x 350 mm"),
            ("trident-300", "Voron Trident 300", "corexy", "AB (2 motors)",
             "fixed_gantry", "fixed", "300 x 300 mm"),
            ("sv08-350", "Sovol SV08 350", "corexy", "AB (2 motors)",
             "flying_gantry", "gantry", "350 x 350 mm"),
            ("ratrig-vcore3-400", "Rat Rig V-Core 3 400", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "400 x 400 mm"),
            ("vz330", "VzBot Vz330", "corexy", "AWD (4 motors)",
             "fixed_gantry", "fixed", "330 x 330 mm"),
            ("monolith-v2-350", "Monolith V2 350", "monolith",
             "AB (2 motors)", "flying_gantry", "gantry", "350 x 350 mm"),
            ("monolith-vt-300", "Monolith VT 300", "monolith",
             "AB (2 motors)", "fixed_gantry", "fixed", "300 x 300 mm"),
            ("denali-250", "Annex Denali 250", "corexy", "AB (2 motors)",
             "fixed_gantry", "fixed", "250 x 250 mm"),
            ("blv-mgn-350", "BLV MGN Cube 350", "corexy", "AB (2 motors)",
             "fixed_gantry", "fixed", "350 x 350 mm"),
            ("cr10ng-305", "CR-10 NG v1.2", "corexy", "AB (2 motors)",
             "fixed_gantry", "fixed", "305 x 310 mm"),
            ("mercuryone-370", "Mercury One.1 370", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "370 x 370 mm"),
            ("mycorexy-400", "MY-CoreXY 400", "corexy", "AB (2 motors)",
             "flying_gantry", "gantry", "400 x 400 mm"),
            ("sv08-max-500", "Sovol SV08 Max 500", "corexy",
             "AB (2 motors)", "flying_gantry", "gantry", "500 x 500 mm"),
            ("k1-220", "Creality K1 220", "corexy", "AB (2 motors)",
             "fixed_gantry", "fixed", "229 x 226 mm"),
            ("k1-max-300", "Creality K1 Max 300", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "306.5 x 306 mm"),
            ("ad5m-220", "FlashForge Adventurer 5M / 5M Pro 220", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "220 x 220 mm"),
            ("qidi-plus-4-305", "Qidi Plus 4 305", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "305 x 305 mm"),
            ("ender3-ng-235", "Ender 3 NG 235", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "235 x 235 mm"),
            ("centauri-carbon-256", "Elegoo Centauri Carbon 256", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "256 x 256 mm"),
            ("bambu-x1-p1-256", "Bambu Lab X1C / P1S / P1P 256", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "256 x 256 mm"),
            ("prusa-xl-360", "Prusa XL 360", "corexy",
             "AB (2 motors)", "fixed_gantry", "fixed", "360 x 360 mm"),
        )
        for (profile, label, kinematics, drive, mount, style,
             area) in cases:
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / profile
                buffer = io.StringIO()
                with contextlib.redirect_stdout(buffer):
                    code = configure.main([
                        "--out", str(out), "--profile", profile,
                        "--build", "b", "--hydra", HYDRA_ID,
                        "--toolhead", TOOLHEAD_ID])
                sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
                config = (out / "00_config.cfg").read_text(encoding="utf-8")
            self.assertEqual(code, 0, profile)
            self.assertIn("profile: {}".format(profile), sheet)
            self.assertIn("printer: " + label, sheet)
            self.assertIn("kinematics: " + kinematics, sheet)
            self.assertIn("dock mount: " + mount, sheet)
            self.assertIn("dock style: " + style, sheet)
            self.assertIn("XY drive: " + drive, sheet)
            self.assertIn("build area: " + area, sheet)
            self.assertIn("profile source:", sheet)
            self.assertIn("profile licence:", sheet)
            self.assertIn("variable_dock_mount:              '{}'".format(mount),
                          config)

    def test_a_profile_is_a_default_and_explicit_flags_win(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mine"
            configure.main(["--out", str(out), "--profile", "sv08-350",
                            "--kinematics", "monolith", "--xy-drive", "awd",
                            "--size", "300x300", "--printer", "my frame",
                            "--build", "b", "--hydra", HYDRA_ID,
                            "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("printer: my frame", sheet)
        self.assertIn("profile: sv08-350", sheet)
        self.assertIn("profile source: Sovol3d/SV08", sheet)
        self.assertIn("profile licence: GPL-3.0", sheet)
        self.assertIn("kinematics: monolith", sheet)
        self.assertIn("XY drive: AWD (4 motors)", sheet)
        self.assertIn("build area: 300 x 300 mm", sheet)
        self.assertIn("dock mount: flying_gantry", sheet)

    def test_closed_source_profile_records_the_klipper_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "k1"
            configure.main(["--out", str(out), "--profile", "k1-220",
                            "--build", "b", "--hydra", HYDRA_ID,
                            "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("source type: Closed-source; vendor Klipper (root/SSH)",
                      sheet)
        self.assertIn("Klipper route: Stock Creality OS is Klipper-based",
                      sheet)
        self.assertIn("profile licence: Proprietary hardware and Creality OS",
                      sheet)

    def test_an_unknown_profile_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            configure.main(["--out", "x", "--profile", "sv08-400"])
        self.assertNotEqual(caught.exception.code, 0)

    def test_dock_direction_flag_sets_the_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "direction"
            configure.main(["--out", str(out), "--build", "b",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID,
                            "--dock-direction", "x-"])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("variable_dock_direction:          'X-'", config)
        self.assertIn("dock direction: X-", sheet)

    def test_build_b_fills_the_tool_lite_pins_without_a_mainboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "b"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = configure.main(["--out", str(out), "--build", "b",
                                       "--hydra", HYDRA_ID,
                                       "--toolhead", TOOLHEAD_ID])
            printed = buffer.getvalue()
            texts = "".join(path.read_text(encoding="utf-8")
                            for path in out.glob("*.cfg"))
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("filled from tool_lite", printed)
        self.assertIn("No placeholders left", printed)
        self.assertIn("toolhead:gpio24", texts)
        self.assertIn("toolhead:gpio22", texts)
        self.assertIn("PROBE_PIN=gpio22", sheet)

    def test_a_custom_build_records_its_drive_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mine"
            configure.main(["--out", str(out), "--printer", "my_own_v2",
                            "--xy-drive", "awd", "--kinematics", "corexy",
                            "--dock-style", "gantry", "--size", "350x350x330",
                            "--toolhead-board", "tool-lite", "--hydra", HYDRA_ID,
                            "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("printer: my_own_v2", sheet)
        self.assertIn("XY drive: AWD (4 motors)", sheet)
        self.assertIn("build area: 350 x 350 mm", sheet)

    def test_the_size_is_used_for_the_dock_row_fit(self):
        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stderr(buffer):
                configure.main(["--out", str(Path(tmp) / "x"), "--size", "200x200",
                                "--pitch", "40", "--tools", "8", "--dock-x", "10",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID])
        self.assertIn("do not fit", buffer.getvalue())

    def test_the_folder_flag_names_the_install_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "build"
            configure.main(["--out", str(out), "--folder", "yudx",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            snippet = (out / "printer_snippet.txt").read_text(encoding="utf-8")
            no_cfg_snippet = not (out / "printer_snippet.cfg").exists()
        self.assertIn("config/yudx/", sheet)
        self.assertIn("[include yudx/*.cfg]", sheet)
        self.assertNotIn("[include toolchanger/*.cfg]", sheet)
        # The snippet names the same folder, and is not a .cfg: the wildcard in
        # its own line would match it and Klipper would refuse a recursive include.
        self.assertIn("[include yudx/*.cfg]", snippet)
        self.assertTrue(no_cfg_snippet)

    def test_a_bad_folder_name_is_refused_by_the_builder(self):
        # argparse writes its own message to stderr and exits 2, like --size.
        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            with contextlib.redirect_stderr(buffer):
                with self.assertRaises(SystemExit) as caught:
                    configure.main(["--out", str(Path(tmp) / "b"),
                                    "--folder", "../yudx",
                                    "--toolhead-board", "none", "--hydra", HYDRA_ID])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("--folder", buffer.getvalue())

    def test_a_malformed_size_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"), "--size", "huge",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID])
        self.assertIn("--size", str(caught.exception))

    def test_every_motion_and_style_pair_is_reachable_from_flags(self):
        for kinematics in configure.KINEMATICS:
            for style, mount in configure.DOCK_STYLES.items():
                with tempfile.TemporaryDirectory() as tmp:
                    out = Path(tmp) / (kinematics + style)
                    configure.main(["--out", str(out), "--toolhead-board", "none",
                                    "--kinematics", kinematics,
                                    "--dock-style", style, "--hydra", HYDRA_ID])
                    config = (out / "00_config.cfg").read_text(encoding="utf-8")
                self.assertIn("variable_dock_mount:              '{}'".format(mount),
                              config)

    def test_an_unknown_kinematics_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            configure.main(["--out", "x", "--kinematics", "delta"])
        self.assertNotEqual(caught.exception.code, 0)

    def test_out_is_required(self):
        with self.assertRaises(SystemExit) as caught:
            configure.main(["--printer", "my machine"])
        self.assertNotEqual(caught.exception.code, 0)

    def test_out_that_is_the_repo_or_contains_it_is_refused(self):
        for out in (ROOT, ROOT / "toolchanger", ROOT.parent):
            with self.subTest(out=out):
                with self.assertRaises(SystemExit):
                    configure.main(["--out", str(out), "--force",
                                    "--toolhead-board", "none",
                                    "--hydra", HYDRA_ID])
                self.assertTrue((ROOT / "configure.py").exists())
                self.assertTrue((ROOT / "toolchanger" / "00_config.cfg").exists())

    def test_force_refuses_a_folder_that_is_not_an_earlier_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "work"
            out.mkdir()
            keep = out / "my_notes.txt"
            keep.write_text("do not delete", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(out), "--force",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID])
            self.assertEqual(keep.read_text(encoding="utf-8"), "do not delete")
        self.assertIn("BUILD_SHEET.txt", str(caught.exception))

    def test_force_still_replaces_an_earlier_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "build"
            configure.main(["--out", str(out), "--toolhead-board", "none",
                            "--hydra", HYDRA_ID])
            self.assertTrue((out / "BUILD_SHEET.txt").exists())
            with contextlib.redirect_stdout(io.StringIO()):
                code = configure.main(["--out", str(out), "--force",
                                       "--toolhead-board", "none",
                                       "--hydra", HYDRA_ID])
            self.assertEqual(code, 2)

    def test_dock_style_sets_the_dock_mount(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "fixed"
            configure.main(["--out", str(out), "--dock-style", "fixed",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertIn("variable_dock_mount:              'fixed_gantry'", config)

    def test_explicit_mount_wins_over_the_style(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "fixed"
            configure.main(["--out", str(out), "--dock-style", "fixed",
                            "--dock-mount", "frame_front_top",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertIn("variable_dock_mount:              'frame_front_top'", config)

    def test_custom_printer_keeps_the_shipped_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "mine"
            configure.main(["--out", str(out), "--printer", "custom",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertIn("variable_dock_mount:              'frame_front_top'", config)

    def test_build_sheet_lists_what_is_left(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "build"
            configure.main(["--out", str(out), "--printer", "custom",
                            "--kinematics", "corexy", "--dock-style", "gantry",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("kinematics: corexy", sheet)
        self.assertIn("dock mount: flying_gantry", sheet)
        self.assertIn("__PROBE_PIN__", sheet)
        self.assertIn("SET_DOCK_ROW", sheet)
        self.assertIn("--printer custom", sheet)

    def test_custom_build_takes_the_machine_from_flags(self):
        cases = [
            (["--kinematics", "monolith", "--dock-style", "gantry"], "flying_gantry"),
            (["--kinematics", "corexy", "--dock-style", "fixed"], "fixed_gantry"),
            (["--dock-style", "gantry"], "flying_gantry"),
            ([], "frame_front_top"),
            (["--dock-style", "gantry", "--dock-mount", "frame_front_top"],
             "frame_front_top"),
        ]
        for extra, expected in cases:
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "mine"
                configure.main(["--out", str(out), "--printer", "custom",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID] + extra)
                config = (out / "00_config.cfg").read_text(encoding="utf-8")
            self.assertIn("variable_dock_mount:              '{}'".format(expected),
                          config, extra)

    def test_unknown_pin_name_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"), "--toolhead-board", "none",
                                "--hydra", HYDRA_ID, "--pin", "PROBE_PNI=toolhead:gpio22"])
        message = str(caught.exception)
        self.assertIn("PROBE_PNI", message)
        self.assertIn("PROBE_PIN", message)

    def test_pin_given_twice_with_two_values_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"), "--toolhead-board", "none",
                                "--hydra", HYDRA_ID, "--pin", "PROBE_PIN=a",
                                "--pin", "PROBE_PIN=b"])
        self.assertIn("twice", str(caught.exception))

    def test_empty_pin_value_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"), "--toolhead-board", "none",
                                "--hydra", HYDRA_ID, "--pin", "PROBE_PIN="])
        self.assertIn("has no value", str(caught.exception))

    def test_a_bad_pin_does_not_replace_the_previous_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "install"
            out.mkdir()
            marker = out / "00_config.cfg"
            marker.write_text("filled in by hand", encoding="utf-8")
            with self.assertRaises(SystemExit):
                configure.main(["--out", str(out), "--force", "--toolhead-board", "none",
                                "--hydra", HYDRA_ID, "--pin", "NOPE=x"])
            self.assertEqual(marker.read_text(encoding="utf-8"), "filled in by hand")

    def test_out_that_is_a_file_is_refused_without_a_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "install"
            target.write_text("x", encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(target), "--force",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID])
            self.assertTrue(target.exists())
        self.assertIn("needs a directory", str(caught.exception))

    def test_more_tools_than_tool_files_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"), "--tools", "9",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID])
        self.assertIn("1..8", str(caught.exception))

    def test_pitch_must_be_positive(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"), "--pitch", "0",
                                "--toolhead-board", "none", "--hydra", HYDRA_ID])
        self.assertIn("greater than 0", str(caught.exception))

    def test_flying_gantry_ignores_the_dock_height(self):
        base = "variable_dock_position_z:         None    # dock height\n"
        args = configure.argparse.Namespace(
            board="none", hydra="abc", toolhead="", tools=8,
            dock_x=10.0, dock_y=200.0, dock_z=195.0, pitch=40.0, pitch_y=0.0,
            dock_mount="flying_gantry")
        text = configure.apply_config(base, args)
        self.assertIn("variable_dock_position_z:         None", text)
        self.assertNotIn("195.0", text)

    def test_sheet_names_the_tool_count_and_the_height_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "build"
            configure.main(["--out", str(out), "--tools", "4",
                            "--dock-style", "gantry", "--toolhead-board", "none",
                            "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("YUDX 4-tool changer", sheet)
        self.assertIn("height: not used", sheet)

    def test_stock_start_end_names_are_covered_by_aliases(self):
        """The converter disables a stock PRINT_START, so we must replace it."""
        ours = convert.our_section_names() if hasattr(convert, "our_section_names") else set()
        for name in convert.EXTRA_TARGETS:
            self.assertIn(name, ours, name)

    def test_a_stock_extruder_driver_goes_with_the_extruder(self):
        # Kit config: [extruder] and [tmc2209 extruder] are both on the
        # mainboard, so no pin names the removed board and the driver block
        # used to survive with the old motor's current.
        text = ("[mcu]\nserial: /dev/serial/by-id/x\n\n[extruder]\n"
                "step_pin: PE2\n\n[tmc2209 extruder]\nuart_pin: PE1\n"
                "run_current: 0.8\n")
        report = []
        out, disabled = convert.convert_text(
            text, Path("printer.cfg"), convert.our_section_names(), set(), report)
        self.assertIn("tmc2209 extruder", disabled)
        self.assertNotIn("\n[tmc2209 extruder]", out)
        self.assertTrue(any("stock extruder" in line for line in report))

    def test_an_accelerometer_takes_its_resonance_tester_with_it(self):
        # Prebuilt config: the ADXL is on the stock toolhead MCU and [resonance_tester]
        # has no pin of its own, so it used to be left pointing at nothing.
        text = ("[mcu]\nserial: /dev/serial/by-id/x\n\n[mcu extra_mcu]\n"
                "canbus_uuid: abc\n\n[adxl345]\ncs_pin: extra_mcu:PB12\n\n"
                "[resonance_tester]\naccel_chip: adxl345\n"
                "probe_points: 175, 175, 30\n")
        report = []
        out, disabled = convert.convert_text(
            text, Path("printer.cfg"), convert.our_section_names(),
            {"extra_mcu"}, report)
        self.assertIn("adxl345", disabled)
        self.assertIn("resonance_tester", disabled)
        self.assertNotIn("\n[resonance_tester]", out)

    def test_the_copy_is_verified_before_it_is_written(self):
        problems, _ = convert.verify_copy(
            [(Path("printer.cfg"), "[fan]\npin: EBB:PA1\n")], {"EBB"}, set())
        self.assertTrue(problems)
        self.assertIn("EBB:PA1", problems[0])
        problems, warnings = convert.verify_copy(
            [(Path("printer.cfg"),
              "[gcode_macro LIGHT]\ngcode:\n  M106 P0 S1 ; EBB:PA1\n")],
            {"EBB"}, set())
        self.assertEqual(problems, [])
        self.assertTrue(warnings)

    def test_a_converted_kit_config_has_no_orphan_extruder_driver(self):
        source = ROOT / "Virtual Testing" / "examples" / "voron2_octopus"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            convert.main([str(source), "--out", str(out)])
            text = (out / "printer.cfg").read_text(encoding="utf-8")
            report = (out / "CONVERSION_REPORT.txt").read_text(encoding="utf-8")
        live = [line.strip() for line in text.splitlines()
                if line.strip().startswith("[")]
        self.assertNotIn("[tmc2209 extruder]", live)
        self.assertNotIn("[extruder]", live)
        self.assertIn("[stepper_z]", live)
        self.assertIn("[tmc2209 stepper_z]", live)
        self.assertIn("Removed", report)

    def test_a_converted_prebuilt_config_loses_the_toolhead_accelerometer_chain(self):
        source = ROOT / "Virtual Testing" / "examples" / "sv08"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            convert.main([str(source), "--out", str(out)])
            text = (out / "printer.cfg").read_text(encoding="utf-8")
        live = [line.strip() for line in text.splitlines()
                if line.strip().startswith("[")]
        self.assertNotIn("[adxl345]", live)
        self.assertNotIn("[resonance_tester]", live)
        self.assertIn("[stepper_x]", live)
        self.assertIn("[bed_mesh]", live)

    def test_compat_file_defines_the_aliases(self):
        path = ROOT / "toolchanger" / "08_compat.cfg"
        text = path.read_text(encoding="utf-8")
        self.assertIn("[gcode_macro PRINT_START]", text)
        self.assertIn("[gcode_macro PRINT_END]", text)
        self.assertIn("START_PRINT {rawparams}", text)
        self.assertIn("END_PRINT {rawparams}", text)

    def test_build_letters_choose_the_mcu_blocks(self):
        # A is direct wiring: one block, the Hydra on USB. B adds the Tool-Lite
        # on CAN, which is the only CAN block the package writes.
        cases = {
            "a": (1, None),
            "b": (2, "canbus_uuid: " + TOOLHEAD_ID),
        }
        for letter, (count, toolhead_line) in cases.items():
            argv = ["--build", letter, "--hydra", HYDRA_ID]
            if letter == "b":
                argv += ["--toolhead", TOOLHEAD_ID]
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "build"
                configure.main(["--out", str(out)] + argv)
                config = (out / "00_config.cfg").read_text(encoding="utf-8")
            self.assertEqual(len(re.findall(r"(?m)^\[mcu", config)), count, letter)
            self.assertIn("serial: " + HYDRA_ID, config, letter)
            self.assertNotIn("canbus_uuid: " + HYDRA_ID, config, letter)
            if toolhead_line:
                self.assertIn(toolhead_line, config, letter)

    def test_a_usb_board_and_a_can_hydra_are_gone(self):
        # The two answers the old builds used to leave out are not offered: a
        # heater board has no CAN form, and the only carriage board is the
        # Tool-Lite, which has no USB form.
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                configure.main(["--out", str(Path(tmp) / "x"),
                                "--toolhead-board", "usb",
                                "--hydra", HYDRA_ID])
            with self.assertRaises(SystemExit):
                configure.main(["--out", str(Path(tmp) / "y"),
                                "--hydra-bus", "can", "--hydra", HYDRA_ID])

    def test_an_id_in_the_wrong_form_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "one"), "--build", "b",
                                "--hydra", "0123456789ab"])
            self.assertIn("/dev/serial/by-id/", str(caught.exception))
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "two"), "--build", "b",
                                "--hydra", HYDRA_ID,
                                "--toolhead", "/dev/serial/by-id/usb-Board-if00"])
            self.assertIn("CAN UUID", str(caught.exception))

    def test_the_wizard_keeps_the_flags_as_defaults(self):
        """Enter at every question keeps the shape the command line already gave."""
        answers = ["", "", "", "leave blank", "a", HYDRA_ID]
        fake = _FakeStdin([answer + chr(10) for answer in answers])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "kept"
            real = sys.stdin
            sys.stdin = fake
            try:
                configure.main(["--wizard", "--out", str(out),
                                "--kinematics", "monolith",
                                "--dock-style", "fixed",
                                "--size", "350x350"])
            finally:
                sys.stdin = real
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("printer: custom", sheet)
        self.assertIn("dock mount: fixed_gantry", sheet)
        self.assertIn("dock style: fixed", sheet)
        self.assertEqual(fake.lines, [])

    def test_wizard_asks_and_applies_the_answers(self):
        answers = ["custom", "monolith", "awd", "350x350", "fixed", "leave blank",
                   "b", "/dev/serial/by-id/usb-Hydra-if00", TOOLHEAD_ID]
        fake = _FakeStdin([answer + chr(10) for answer in answers])
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "wizard"
            real = sys.stdin
            sys.stdin = fake
            try:
                configure.main(["--wizard", "--out", str(out)])
            finally:
                sys.stdin = real
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("variable_dock_mount:              'fixed_gantry'", config)
        self.assertIn("serial: /dev/serial/by-id/usb-Hydra-if00", config)
        self.assertIn("canbus_uuid: " + TOOLHEAD_ID, config)
        self.assertIn("B - Fly Tool-Lite CAN on the carriage", sheet)
        self.assertIn("XY drive: AWD (4 motors)", sheet)

    def test_an_id_blank_names_the_bus_its_board_is_on(self):
        """The Hydra is on USB and asks for a path; the Tool-Lite asks for a UUID."""
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "b"
            configure.main(["--out", str(out), "--build", "b"])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("__HYDRA_USB_ID__", config)
        self.assertIn("__TOOLHEAD_CAN_UUID__", config)
        self.assertNotIn("__HYDRA_CAN_UUID__", config)
        self.assertNotIn("__TOOLHEAD_USB_ID__", config)
        self.assertNotIn("____", sheet)
        self.assertIn("the Hydra's USB device path", sheet)

    def test_the_wizard_fills_the_pins_from_your_mainboard(self):
        """A shape from flags and a board with a table: the pins come free."""
        answers = ["custom", "corexy", "ab", "350x350", "gantry",
                   "btt_octopus", "a", HYDRA_ID]
        fake = _FakeStdin([answer + chr(10) for answer in answers])
        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "shape"
            real = sys.stdin
            sys.stdin = fake
            try:
                with contextlib.redirect_stdout(buffer):
                    code = configure.main(["--wizard", "--out", str(out)])
            finally:
                sys.stdin = real
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        printed = buffer.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("filled from btt_octopus", printed)
        self.assertIn("No placeholders left", printed)
        self.assertIn("PE2", config)
        self.assertIn("PE5", config)
        self.assertEqual(fake.lines, [])

    def test_list_builds_names_the_two(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.assertEqual(configure.main(["--list-builds"]), 0)
        printed = buffer.getvalue()
        for letter in "AB":
            self.assertIn(letter, printed)
        for letter in "CD":
            self.assertNotIn(letter + "   toolhead", printed)

    def test_the_wizard_profile_skips_the_shape_questions(self):
        answers = ["snakeoil-250", "btt_octopus", "a", HYDRA_ID]
        fake = _FakeStdin([answer + chr(10) for answer in answers])
        buffer = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "profile"
            real = sys.stdin
            sys.stdin = fake
            try:
                with contextlib.redirect_stdout(buffer):
                    code = configure.main(["--wizard", "--out", str(out)])
            finally:
                sys.stdin = real
            texts = "".join(path.read_text(encoding="utf-8")
                            for path in out.glob("*.cfg"))
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        printed = buffer.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("printer: SnakeOil XY 250", sheet)
        self.assertIn("profile: snakeoil-250", sheet)
        self.assertIn("dock mount: fixed_gantry", sheet)
        self.assertIn("build area: 250 x 240 mm", sheet)
        self.assertIn("enable_pin: !PD4", texts)
        self.assertIn("filled from btt_octopus", printed)
        self.assertIn("No placeholders left", printed)
        self.assertEqual(fake.lines, [])

    def test_list_profiles_prints_open_printer_families_and_sources(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.assertEqual(configure.main(["--list-profiles"]), 0)
        printed = buffer.getvalue()
        self.assertNotIn("voron", configure.PRINTER_FAMILIES[0]["id"].lower(),
                         "Voron still leads the family list")
        self.assertLess(printed.index("HevORT"), printed.index("Voron 2.4"),
                        "the family list should not lead with Voron")
        for profile in ("voron24-250", "voron24-300", "voron24-350",
                        "trident-250", "trident-300", "trident-350",
                        "sv08-350", "snakeoil-250", "hevort-280",
                        "micron-180", "saladfork-160", "ratrig-vcore3-400",
                        "ratrig-vcore4-500", "vz330", "vz235",
                        "railcore2-300", "monolith-v2-350",
                        "monolith-vt-300", "denali-250", "denali-350",
                        "blv-mgn-300", "blv-mgn-350", "chaoscompiler-310",
                        "cr10ng-305", "dynasty-300", "maybecube-mc400",
                        "maybecube-mc450", "mycorexy-250", "mycorexy-300",
                        "mycorexy-400", "solidcore-350", "solidcore-400",
                        "sv08-max-500", "vn-corexy-300", "hevort-315",
                        "hevort-415", "hevort-515", "mercuryone-235",
                        "mercuryone-370", "k1-220", "k1c-220",
                        "k1-max-300", "k2-260", "k2-pro-300",
                        "k2-plus-350", "qidi-q1-pro-245",
                        "qidi-x-plus-3-280", "qidi-x-max-3-325",
                        "qidi-plus-4-305", "ad5m-220",
                        "centauri-carbon-256", "core-one-250",
                        "prusa-xl-360", "snapmaker-u1-270",
                        "x5sa-330", "sapphire-pro-235", "ender3-ng-235",
                        "bambu-x1-p1-256", "kobra-s1-250"):
            self.assertIn(profile, printed)
        for phrase in ("VoronDesign", "Sovol3d/SV08",
                       "SnakeOilXY/SnakeOil-XY", "MirageC79/HevORT",
                       "PrintersForAnts/Micron", "Rat-Rig/V-core-3",
                       "VzBoT3D/VzBoT-Vz330", "railcore/configs",
                       "Monolith3D/Monolith_Gantry", "Mercury One.1",
                       "Annex Engineering EULA", "User-reported",
                       "CR-10 NG", "no shape preset", "GPL-3.0",
                       "CC-BY-NC-SA", "docs/printers.md",
                       "source type:", "Klipper:", "Closed-source",
                       "Not ready", "vendor Klipper (root/SSH)",
                       "Creality K1 Series", "Qidi Tech Klipper Series",
                       "RH3D/E3NG"):
            self.assertIn(phrase, printed)

    def test_list_profiles_says_the_catalogue_is_examples_not_a_limit(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            self.assertEqual(configure.main(["--list-profiles"]), 0)
        printed = buffer.getvalue()
        self.assertIn("examples, not an allow-list", printed)
        self.assertIn("corexy-klipper-config-gen", printed)
        self.assertIn("--from-config", printed)
        help_buffer = io.StringIO()
        with contextlib.redirect_stdout(help_buffer):
            with self.assertRaises(SystemExit):
                configure.main(["--help"])
        help_text = " ".join(help_buffer.getvalue().split())
        self.assertIn("examples, not an allow-list",
                      help_text.replace("allow- list", "allow-list"))

    def test_open_printer_catalogue_is_data_driven_and_complete(self):
        data = json.loads(
            (Path(configure.__file__).resolve().parent / "machines"
             / "printers.json").read_text(encoding="utf-8"))
        families = data["families"]
        ids = [family["id"] for family in families]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(families), 40)
        keys = []
        for family in families:
            for field in ("name", "repo", "license", "kinematics",
                          "xy_drive", "dock_style", "source", "provenance"):
                self.assertTrue(family.get(field),
                                "{} has no {}".format(family.get("id"), field))
            if "fit_status" in family:
                self.assertTrue(family["fit_status"],
                                "{} has an empty fit_status".format(family["id"]))
            if "openness" in family:
                self.assertTrue(family.get("klipper_route"),
                                "{} has openness but no klipper_route".format(
                                    family["id"]))
            if "klipper_route" in family:
                self.assertTrue(family.get("openness"),
                                "{} has klipper_route but no openness".format(
                                    family["id"]))
            for entry in family["profiles"]:
                keys.append(entry["key"])
                profile = configure.PROFILES[entry["key"]]
                self.assertEqual(profile["family"], family["id"])
                self.assertEqual(profile["kinematics"], family["kinematics"])
                self.assertGreater(profile["travel_x"], 0)
                self.assertGreater(profile["travel_y"], 0)
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(len(keys), 73)
        self.assertEqual(set(keys), set(configure.PROFILES))
        fitted = {family["id"]: family for family in families}
        self.assertEqual(fitted["annex-denali"]["fit_status"],
                         "User-reported proven")
        self.assertIn("User-reported unproven",
                      fitted["snakeoil-lfr"]["fit_status"])
        self.assertEqual(fitted["cr10-corexy"]["profiles"], [])
        self.assertIn("vendor Klipper (root/SSH)",
                      fitted["creality-k1"]["openness"])
        self.assertIn("BLKC",
                      fitted["bambu-lab-x1-p1"]["klipper_route"])
        self.assertIn("GoKlipper",
                      fitted["anycubic-kobra-s1"]["openness"])
        self.assertIn("mainline Klipper reflash",
                      fitted["tronxy-x5sa"]["openness"])
        self.assertEqual(fitted["ender3-ng"]["profiles"][0]["key"],
                         "ender3-ng-235")
        self.assertEqual(configure.PROFILES["k1-220"]["travel_x"], 229.0)
        self.assertEqual(configure.PROFILES["k1-max-300"]["travel_x"], 306.5)
        self.assertEqual(configure.PROFILES["qidi-q1-pro-245"]["travel_x"], 245.0)
        self.assertEqual(configure.PROFILES["sapphire-pro-235"]["travel_x"], 230.0)
        self.assertIn("vendor Klipper",
                      configure.PROFILES["qidi-plus-4-305"]["openness"])
        self.assertIn("Root access",
                      configure.PROFILES["snapmaker-u1-270"]["klipper_route"])
        self.assertEqual(configure.PROFILES["dynasty-300"]["travel_y"], 324.5)
        self.assertEqual(configure.PROFILES["hevort-315"]["travel_x"], 315.0)
        self.assertEqual(configure.PROFILES["mercuryone-370"]["travel_x"], 370.0)
        self.assertEqual(configure.PROFILES["mycorexy-400"]["dock_style"], "gantry")
        self.assertEqual(configure.PROFILES["cr10ng-305"]["travel_y"], 310.0)
        self.assertEqual(configure.PROFILES["maybecube-mc400"]["travel_x"], 276.0)
        self.assertIn("sv08-350", configure.PROFILES)
        self.assertEqual(configure.PROFILES["sv08-350"]["license"], "GPL-3.0")
        self.assertEqual(configure.PROFILES["monolith-v2-350"]["kinematics"],
                         "monolith")
        self.assertEqual(configure.PROFILES["vz330"]["xy_drive"], "awd")
        self.assertEqual(configure.PROFILES["micron-120"]["travel_x"], 113.0)
        self.assertEqual(configure.PROFILES["railcore2-300"]["travel_x"], 290.0)
        self.assertEqual(configure.PROFILES["hevort-280"]["license"], "GPL-3.0")

    def test_one_mcu_block_per_board(self):
        base = """[mcu Hydra]
serial: __HYDRA_USB_ID__

[mcu toolhead]
canbus_uuid: __TOOLHEAD_CAN_UUID__

[save_variables]
filename: x
"""
        args = configure.argparse.Namespace(
            board="tool-lite", hydra="h1", toolhead="t1", tools=8,
            dock_x=10.0, dock_y=200.0, pitch=40.0, pitch_y=0.0)
        text = configure.apply_config(base, args)
        self.assertEqual(text.count("[mcu Hydra]"), 1)
        self.assertEqual(text.count("[mcu toolhead]"), 1)
        self.assertNotIn("__TOOLHEAD_CAN_UUID__", text)

    def test_a_supplied_prefix_is_not_doubled(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "board"
            pins = ["--pin", "PROBE_PIN=toolhead:gpio22"]
            for name in ("PART_FAN_PIN", "HOTEND_FAN_PIN", "E_STEP_PIN",
                         "E_DIR_PIN", "E_ENABLE_PIN", "E_UART_PIN"):
                pins += ["--pin", "{}=gpio9".format(name)]
            configure.main(["--out", str(out), "--build", "b",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID] + pins)
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertNotIn("toolhead:toolhead:", config)
        self.assertIn("^toolhead:gpio22", config)

    def test_direct_wiring_puts_the_pins_on_the_mainboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "direct"
            pins = []
            for name in ("PROBE_PIN", "PART_FAN_PIN", "HOTEND_FAN_PIN",
                         "E_STEP_PIN", "E_DIR_PIN", "E_ENABLE_PIN", "E_UART_PIN"):
                pins += ["--pin", "{}=PA9".format(name)]
            configure.main(["--out", str(out), "--build", "a",
                            "--hydra", HYDRA_ID] + pins)
            texts = "".join(path.read_text(encoding="utf-8")
                             for path in out.glob("*.cfg"))
        self.assertNotIn("toolhead:", texts)
        self.assertIn("step_pin: PA9", texts)

    def test_two_part_fans_drive_both_outputs_from_one_fan(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "direct"
            pins = []
            for name in ("PROBE_PIN", "PART_FAN_PIN", "HOTEND_FAN_PIN",
                         "E_STEP_PIN", "E_DIR_PIN", "E_ENABLE_PIN", "E_UART_PIN"):
                pins += ["--pin", "{}=PA9".format(name)]
            configure.main(["--out", str(out), "--build", "a", "--part-fans", "2",
                            "--hydra", HYDRA_ID] + pins
                           + ["--pin", "PART_FAN2_PIN=PA8"])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertIn("[multi_pin part_fans]", config)
        self.assertIn("pins: PA9, PA8", config)
        self.assertIn("pin: multi_pin:part_fans", config)
        self.assertNotIn("#[multi_pin part_fans]", config)
        # [fan] resolves its pin when it is created, so the chip type has to
        # be registered first: the block comes before [fan].
        self.assertLess(config.index("[multi_pin part_fans]"),
                        config.index(chr(10) + "[fan]" + chr(10)))

    def test_one_part_fan_leaves_the_second_socket_commented(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "board"
            pins = []
            for name in ("PROBE_PIN", "PART_FAN_PIN", "HOTEND_FAN_PIN",
                         "E_STEP_PIN", "E_DIR_PIN", "E_ENABLE_PIN", "E_UART_PIN"):
                pins += ["--pin", "{}=gpio9".format(name)]
            configure.main(["--out", str(out), "--build", "b",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID] + pins)
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertIn("[fan]\npin: toolhead:gpio9", config)
        self.assertNotIn("\n[multi_pin part_fans]", config)
        self.assertIn("#[multi_pin part_fans]", config)

    def test_a_second_part_fan_pin_is_only_asked_for_when_enabled(self):
        pins = []
        for name in ("PROBE_PIN", "PART_FAN_PIN", "HOTEND_FAN_PIN",
                     "E_STEP_PIN", "E_DIR_PIN", "E_ENABLE_PIN", "E_UART_PIN"):
            pins += ["--pin", "{}=PA9".format(name)]
        with tempfile.TemporaryDirectory() as tmp:
            one = io.StringIO()
            with contextlib.redirect_stdout(one):
                code = configure.main(["--out", str(Path(tmp) / "one"), "--build", "a",
                                       "--hydra", HYDRA_ID] + pins)
            two = io.StringIO()
            with contextlib.redirect_stdout(two):
                configure.main(["--out", str(Path(tmp) / "two"), "--build", "a",
                                "--part-fans", "2", "--hydra", HYDRA_ID] + pins)
        self.assertEqual(code, 0)
        self.assertNotIn("__PART_FAN2_PIN__", one.getvalue())
        self.assertIn("__PART_FAN2_PIN__", two.getvalue())

    def test_the_tool_lite_is_told_two_part_fans_need_another_output(self):
        note = configure.part_fan_note(
            configure.argparse.Namespace(board="tool-lite", part_fans=2))
        self.assertIn("parallel", note)
        self.assertIsNone(configure.part_fan_note(
            configure.argparse.Namespace(board="tool-lite", part_fans=1)))

    def test_direct_wiring_writes_no_toolhead_block(self):
        base = """[mcu Hydra]
serial: __HYDRA_USB_ID__

[mcu toolhead]
canbus_uuid: __TOOLHEAD_CAN_UUID__

[save_variables]
filename: x
"""
        args = configure.argparse.Namespace(
            board="none", hydra="abc123", toolhead="", tools=8,
            dock_x=10.0, dock_y=200.0, pitch=40.0, pitch_y=0.0)
        text = configure.apply_config(base, args)
        self.assertEqual(text.count("[mcu Hydra]"), 1)
        self.assertEqual(text.count("[mcu toolhead]"), 0)

    def test_the_two_blocks_carry_their_own_bus(self):
        base = (
            "[mcu Hydra]\nserial: __HYDRA_USB_ID__\n\n"
            "[mcu toolhead]\ncanbus_uuid: __TOOLHEAD_CAN_UUID__\n\n"
            "[save_variables]\nfilename: x\n"
        )
        args = configure.argparse.Namespace(
            board="tool-lite", hydra="/dev/serial/by-id/hydra",
            toolhead="abc123def456", tools=8,
            dock_x=10.0, dock_y=200.0, pitch=40.0, pitch_y=0.0)
        text = configure.apply_config(base, args)
        self.assertIn("serial: /dev/serial/by-id/hydra", text)
        self.assertIn("canbus_uuid: abc123def456", text)
        self.assertNotIn("__HYDRA_USB_ID__", text)
        self.assertIn("[save_variables]", text)

    def test_direct_wiring_drops_the_toolhead_mcu(self):
        base = "[mcu Hydra]\nserial: __HYDRA_USB_ID__\n\n[mcu toolhead]\ncanbus_uuid: __TOOLHEAD_CAN_UUID__\n\n[save_variables]\nfilename: x\n"
        args = configure.argparse.Namespace(
            board="none", hydra="/dev/serial/by-id/hydra",
            toolhead="", tools=8,
            dock_x=10.0, dock_y=200.0, pitch=40.0, pitch_y=0.0)
        text = configure.apply_config(base, args)
        self.assertIn("serial: /dev/serial/by-id/hydra", text)
        self.assertNotIn("[mcu toolhead]", text)

    def test_tool_count_and_dock_row(self):
        base = (
            "[gcode_macro _TOOLHEAD_CFG]\n"
            "variable_tool_count:              8       # T0 .. T7\n"
            "variable_dock_origin:             {'x': 10.0, 'y': 0.0}   # T0 dock\n"
            "variable_dock_pitch:              {'x': 40.0, 'y': 0.0}   # spacing\n"
            "variable_dock_position_z:         None    # dock height\n"
        )
        args = configure.argparse.Namespace(
            board="tool-lite", hydra="h", toolhead="t", tools=4,
            dock_x=12.5, dock_y=210.0, dock_z=195.0, pitch=35.0, pitch_y=1.0)
        text = configure.apply_config(base, args)
        self.assertIn("variable_tool_count:              4", text)
        self.assertIn("{'x': 12.5, 'y': 210.0}", text)
        self.assertIn("{'x': 35.0, 'y': 1.0}", text)
        self.assertIn("variable_dock_position_z:         195.0", text)

    def test_dock_mount_is_written(self):
        base = "variable_dock_mount:              'frame_front_top'   # where\n"
        args = configure.argparse.Namespace(
            board="none", hydra="abc123", toolhead="", tools=8,
            dock_x=10.0, dock_y=200.0, pitch=40.0, pitch_y=0.0,
            dock_mount="flying_gantry")
        text = configure.apply_config(base, args)
        self.assertIn("variable_dock_mount:              'flying_gantry'", text)

    def test_installer_reports_and_fills_pins(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "install"
            code = configure.main([
                "--out", str(out), "--toolhead-board", "none", "--hydra", HYDRA_ID,
                "--tools", "8", "--dock-x", "10", "--dock-y", "200",
            ])
            self.assertEqual(code, 2)  # pins still missing
            code = configure.main([
                "--out", str(out), "--toolhead-board", "none", "--hydra", HYDRA_ID,
                "--force",
                "--pin", "PROBE_PIN=toolhead:gpio22",
                "--pin", "PART_FAN_PIN=toolhead:gpio13",
                "--pin", "HOTEND_FAN_PIN=toolhead:gpio14",
                "--pin", "E_STEP_PIN=toolhead:gpio24",
                "--pin", "E_DIR_PIN=toolhead:gpio23",
                "--pin", "E_ENABLE_PIN=toolhead:gpio29",
                "--pin", "E_UART_PIN=toolhead:gpio25",
            ])
            self.assertEqual(code, 0)
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            self.assertIn("gpio22", config)
            self.assertNotIn("__PROBE_PIN__", config)
            # Direct wiring has no toolhead MCU, so no pin may name one.
            self.assertNotIn("toolhead:", config)
            self.assertNotIn("\n[mcu toolhead]", config)


class IntakeTests(unittest.TestCase):
    """The intake step: read a printer config, say what changes and what stops."""

    AB = """[mcu]
serial: /dev/serial/by-id/usb-Klipper_stm32f446xx_1234-if00

[mcu toolhead]
canbus_uuid: 0123456789ab

[printer]
kinematics: corexy

[stepper_x]
step_pin: PA0
position_max: 300

[stepper_y]
step_pin: PA1

[stepper_z]
step_pin: PA2

[stepper_z1]
step_pin: PA3

[quad_gantry_level]
gantry_corners: -60,-10

[probe]
pin: toolhead:gpio0

[extruder]
step_pin: toolhead:gpio9

[fan]
pin: toolhead:gpio13
"""

    AWD = """[mcu]
serial: /dev/serial/by-id/main

[mcu toolhead]
canbus_uuid: 0123456789ab

[printer]
kinematics: generic_cartesian

[stepper a0]
carriages: carriage_x-carriage_y
step_pin: PA0

[stepper a1]
carriages: carriage_x-carriage_y
step_pin: PA1

[stepper b0]
carriages: carriage_x+carriage_y
step_pin: PA2

[stepper b1]
carriages: carriage_x+carriage_y
step_pin: PA3

[stepper z]
step_pin: PA4

[carriage carriage_x]
endstop_pin: PA5

[carriage carriage_y]
endstop_pin: PA6

[carriage carriage_z]
endstop_pin: PA7

[quad_gantry_level]
gantry_corners: -60,-10

[extruder]
step_pin: toolhead:gpio9
"""

    def analyse(self, text, name="printer.cfg"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / name
            path.write_text(text, encoding="utf-8")
            return inspect_config.analyse(path)

    def test_ab_corexy_on_a_flying_gantry(self):
        data = self.analyse(self.AB)
        self.assertEqual(data["xy_drive"], "ab")
        self.assertEqual(data["xy_motors"], 2)
        self.assertEqual(data["z_motors"], 2)
        self.assertEqual(data["dock_style"], "gantry")
        self.assertEqual(data["dock_mount"], "flying_gantry")
        self.assertIn("extruder", data["removed"])
        self.assertEqual(data["verdict"], "ready")

    def test_four_motor_corexy_is_read_as_corexy_not_cartesian(self):
        data = self.analyse(self.AWD)
        self.assertEqual(data["kinematics_klipper"], "generic_cartesian")
        self.assertEqual(data["kinematics"], "corexy")
        self.assertEqual(data["xy_drive"], "awd")
        self.assertEqual(data["xy_motors"], 4)
        self.assertEqual(data["z_motors"], 1)

    def test_a_motor_on_the_stock_toolhead_board_is_a_stop(self):
        text = self.AWD.replace("step_pin: PA1", "step_pin: toolhead:gpio10")
        data = self.analyse(text)
        self.assertIn("stepper a1", data["motion_risk"])
        self.assertTrue(data["verdict"].startswith("stop: motion"))

    def test_a_bed_slinger_is_out_of_scope(self):
        data = self.analyse(self.AB.replace("kinematics: corexy",
                                           "kinematics: cartesian"))
        self.assertIsNotNone(data["out_of_scope"])
        self.assertEqual(data["verdict"], "out of scope")

    def test_the_scope_names_two_and_four_motor_corexy(self):
        data = self.analyse(self.AB.replace("kinematics: corexy",
                                           "kinematics: cartesian"))
        self.assertIn("AB (2 XY motors) or AWD (4)", data["out_of_scope"])

    def test_a_missing_kinematics_line_is_not_called_cartesian(self):
        data = self.analyse(self.AB.replace("kinematics: corexy\n", ""))
        self.assertEqual(data["verdict"], "out of scope")
        self.assertIn("kinematics: corexy", data["out_of_scope"])
        self.assertNotIn("Cartesian", data["out_of_scope"])

    def test_an_existing_changer_is_not_reinstalled(self):
        data = self.analyse(self.AB + "\n[include toolchanger/*.cfg]\n")
        self.assertTrue(data["verdict"].startswith("stop: a changer"))

    def test_the_folder_flag_names_the_include_it_reports(self):
        original = inspect_config.FOLDER
        try:
            inspect_config.FOLDER = "yudx"
            data = self.analyse(self.AB)
            self.assertEqual(data["include"], "[include yudx/*.cfg]")
            self.assertIn("[include yudx/*.cfg]",
                          inspect_config.write_report(data))
            data = self.analyse(self.AB + "\n[include yudx/*.cfg]\n")
            self.assertTrue(data["verdict"].startswith("stop: a changer"))
        finally:
            inspect_config.FOLDER = original

    def test_identifiers_are_never_reported_by_value(self):
        data = self.analyse(self.AB)
        report = inspect_config.write_report(data)
        self.assertNotIn("0123456789ab", report)
        self.assertIn("placeholder", report)
        self.assertIn("set", report)

    def test_both_mcus_are_listed(self):
        data = self.analyse(self.AB)
        self.assertEqual(data["mcus"], ["mcu", "toolhead"])

    def test_an_included_file_is_read_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "quad.cfg").write_text(
                "[quad_gantry_level]\ngantry_corners: -60,-10\n\n"
                "[stepper_z1]\nstep_pin: PA3\n", encoding="utf-8")
            printer = base / "printer.cfg"
            printer.write_text(
                "[mcu]\nserial: /dev/serial/by-id/x\n\n[printer]\n"
                "kinematics: corexy\n\n[include quad.cfg]\n",
                encoding="utf-8")
            data = inspect_config.analyse(printer)
        self.assertEqual(len(data["files"]), 2)
        self.assertEqual(data["dock_style"], "gantry")
        self.assertEqual(data["z_motors"], 1)

    def test_a_missing_include_stops_the_report(self):
        # An include can hold the macro, probe or driver section this run would
        # otherwise report as absent, so "ready" would be a guess.
        data = self.analyse(self.AB + "\n[include macros.cfg]\n")
        self.assertEqual(data["missing_includes"], ["macros.cfg"])
        self.assertTrue(data["verdict"].startswith("stop: an include"))
        self.assertIn("macros.cfg", " ".join(data["next"]))

    def test_a_mainboard_hotend_is_still_listed_as_replaced(self):
        data = self.analyse(
            "[mcu]\nserial: /dev/serial/by-id/x\n\n[printer]\nkinematics: corexy\n\n"
            "[extruder]\nstep_pin: PA0\n\n[fan]\npin: PA1\n")
        self.assertIn("extruder", data["removed"])
        self.assertEqual(data["removed_reasons"]["extruder"], "the changer defines it")
        self.assertIn("fan", data["removed"])

    def test_travel_is_read_for_the_fit_check(self):
        self.assertEqual(self.analyse(self.AB)["x_travel"], 300.0)
        self.assertIsNone(self.analyse(self.AB)["y_travel"])

    def test_travel_written_with_an_equals_sign_is_read(self):
        data = self.analyse(self.AB.replace("position_max: 300",
                                           "position_max = 300"))
        self.assertEqual(data["x_travel"], 300.0)

    def test_an_eddy_current_probe_is_found_by_its_section_name(self):
        data = self.analyse(self.AB.replace("[probe]\npin: toolhead:gpio0",
                                           "[beacon]\nmodel: beacon\n"
                                           "sensor: toolhead:gpio0"))
        self.assertEqual(data["probe"], "beacon")

    def test_the_stock_toolheads_mainboard_pins_are_suggested(self):
        data = self.analyse(
            "[mcu]\nserial: /dev/serial/by-id/x\n\n[printer]\nkinematics: corexy\n\n"
            "[extruder]\nstep_pin: PA0\ndir_pin: !PA1\nenable_pin: PA2\n"
            "heater_pin: PA3\n\n[tmc2209 extruder]\nuart_pin: PA4\n\n"
            "[fan]\npin: PA5\n\n[probe]\npin: ^PA6\n")
        pins = data["suggested_pins"]
        self.assertEqual(pins["E_STEP_PIN"], "PA0")
        self.assertEqual(pins["E_DIR_PIN"], "!PA1")
        self.assertEqual(pins["E_UART_PIN"], "PA4")
        self.assertEqual(pins["PROBE_PIN"], "^PA6")

    def test_pins_on_the_toolhead_board_are_not_suggested(self):
        data = self.analyse(self.AB)
        self.assertEqual(data["suggested_pins"], {})

    def test_an_include_that_is_missing_is_reported(self):
        data = self.analyse(self.AB + "\n[include macros.cfg]\n")
        self.assertIn("macros.cfg", data["missing_includes"])

    def test_the_next_command_points_at_the_folder_it_wrote(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "printer.cfg"
            src.write_text(self.AB, encoding="utf-8")
            out = Path(tmp) / "scan"
            inspect_config.main([str(src), "--out", str(out)])
            data = json.loads((out / "machine.json").read_text(encoding="utf-8"))
        self.assertTrue(any(str(out) in step for step in data["next"]))


class ConverterGuardTests(unittest.TestCase):
    """The converter must never quietly delete a motor."""

    def test_an_endstop_on_the_toolhead_board_keeps_the_stepper(self):
        # Kit configs: the X driver is on the mainboard and
        # only the endstop is on the EBB. Dropping [stepper_x] would lose a live
        # axis, so the section stays and the endstop asks for a new home.
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text(
                "[mcu]\nserial: /dev/serial/by-id/main\n\n[mcu EBB]\n"
                "canbus_uuid: 0123456789ab\n\n[stepper_x]\nstep_pin: PA0\n"
                "dir_pin: PA1\nendstop_pin: EBB:PB6\n\n"
                "[tmc2209 stepper_x]\nuart_pin: PE7\n",
                encoding="utf-8")
            out = Path(tmp) / "copy"
            code = convert.main([str(src), "--out", str(out)])
            copy = (out / "printer.cfg").read_text(encoding="utf-8")
            report = (out / "CONVERSION_REPORT.txt").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("[stepper_x]\nstep_pin: PA0", copy)
        self.assertIn("#endstop_pin: EBB:PB6", copy)
        self.assertIn("endstop_pin was on EBB and needs a new pin", report)

    def test_a_driver_on_the_toolhead_board_still_stops_the_conversion(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text(
                "[mcu]\nserial: /dev/serial/by-id/main\n\n[mcu toolhead]\n"
                "canbus_uuid: 0123456789ab\n\n[stepper a1]\n"
                "step_pin: toolhead:gpio10\n\n[extruder]\n"
                "step_pin: toolhead:gpio9\n", encoding="utf-8")
            out = Path(tmp) / "copy"
            with self.assertRaises(SystemExit) as caught:
                convert.main([str(src), "--out", str(out)])
            self.assertIn("stepper a1", str(caught.exception))
            self.assertFalse(out.exists())

    def test_the_flag_allows_it_after_a_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text(
                "[mcu]\nserial: /dev/serial/by-id/main\n\n[mcu toolhead]\n"
                "canbus_uuid: 0123456789ab\n\n[stepper a1]\n"
                "step_pin: toolhead:gpio10\n", encoding="utf-8")
            out = Path(tmp) / "copy"
            code = convert.main([str(src), "--out", str(out),
                                 "--allow-motion-removal"])
            self.assertEqual(code, 0)
            self.assertTrue((out / "printer.cfg").exists())
            self.assertIn("Motion sections disabled on request",
                          (out / "CONVERSION_REPORT.txt").read_text(encoding="utf-8"))

    def test_stock_heater_fans_are_disabled_in_the_copy(self):
        for section in ("heater_fan", "heater_fan hotend_fan"):
            with self.subTest(section=section), tempfile.TemporaryDirectory() as tmp:
                src = Path(tmp) / "in"
                src.mkdir()
                (src / "printer.cfg").write_text(
                    "[printer]\nkinematics: corexy\n\n[{}]\npin: PB1\n".format(section),
                    encoding="utf-8")
                out = Path(tmp) / "copy"
                code = convert.main([str(src), "--out", str(out)])
                copy = (out / "printer.cfg").read_text(encoding="utf-8")
                report = (out / "CONVERSION_REPORT.txt").read_text(encoding="utf-8")
            self.assertEqual(code, 0)
            self.assertNotIn("\n[{}]\n".format(section), copy)
            self.assertIn("# [{}]".format(section), copy)
            self.assertIn("[{}] disabled".format(section), report)
            self.assertIn("fan_generic hotend_fan", report)

    def test_report_points_to_the_shared_conversion_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text(
                "[printer]\nkinematics: corexy\n\n[extruder]\nstep_pin: PA0\n\n"
                "[gcode_macro START_PRINT]\ngcode:\n  G28\n",
                encoding="utf-8")
            out = Path(tmp) / "copy"
            code = convert.main([str(src), "--out", str(out)])
            report = (out / "CONVERSION_REPORT.txt").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("Original files were not modified. This is only a converted copy.",
                      report)
        self.assertIn("remove '# ' from every line", report)
        self.assertIn("Do not restore the stock toolhead MCU", report)
        self.assertIn("Plugin sections", report)
        self.assertIn("tool_0.cfg through tool_7.cfg", report)
        self.assertIn("check_conflicts.py", report)
        self.assertIn("configure.py --from-config", report)
        self.assertIn("docs/bring-your-own-config.md", report)

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text(
                "[printer]\nkinematics: corexy\n\n[fan]\npin: PA1\n",
                encoding="utf-8")
            out = Path(tmp) / "copy"
            code = convert.main([str(src), "--out", str(out), "--dry-run"])
            self.assertEqual(code, 0)
            self.assertFalse(out.exists())

    def test_the_include_goes_into_the_file_with_printer(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            main = src / "mymachine.cfg"
            main.write_text("[printer]\nkinematics: corexy\n\n[extruder]\n"
                            "step_pin: PA0\n", encoding="utf-8")
            (src / "macros.cfg").write_text("[gcode_macro X]\ngcode:\n  G28\n",
                                            encoding="utf-8")
            out = Path(tmp) / "copy"
            convert.main([str(src), "--out", str(out)])
            self.assertIn("[include toolchanger/*.cfg]",
                          (out / "mymachine.cfg").read_text(encoding="utf-8"))
            self.assertNotIn("[include toolchanger/*.cfg]",
                             (out / "macros.cfg").read_text(encoding="utf-8"))
            self.assertIn("mymachine.cfg",
                          (out / "CONVERSION_REPORT.txt").read_text(encoding="utf-8"))

    def test_out_inside_the_source_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text("[printer]\nkinematics: corexy\n",
                                            encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                convert.main([str(src), "--out", str(src / "copy")])
        self.assertIn("inside", str(caught.exception))

    def test_the_copy_goes_where_it_is_told(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in"
            src.mkdir()
            (src / "printer.cfg").write_text(
                "[printer]\nkinematics: corexy\n", encoding="utf-8")
            out = Path(tmp) / "elsewhere"
            code = convert.main([str(src), "--out", str(out), "--dry-run"])
            self.assertEqual(code, 0)
            convert.main([str(src), "--out", str(out)])
            self.assertTrue((out / "printer.cfg").exists())


class FolderInstallTests(unittest.TestCase):
    """The virtual install under a named folder: the include names that folder."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.original = (prepare_folder.GENERATED, prepare_folder.PRINTER,
                         prepare_folder.HERE)
        src = self.root / "src"
        generated = src / "generated"
        generated.mkdir(parents=True)
        (generated / "00_config.cfg").write_text(
            "[mcu]\nserial: /dev/null\n", encoding="utf-8")
        printer = src / "printer.cfg"
        printer.write_text(
            "[printer]\nkinematics: corexy\n[include generated/*.cfg]\n",
            encoding="utf-8")
        for name in prepare_folder.TESTS:
            (src / name).write_text("CONFIG printer.cfg\n", encoding="utf-8")
        prepare_folder.GENERATED = generated
        prepare_folder.PRINTER = printer
        prepare_folder.HERE = src

    def tearDown(self):
        (prepare_folder.GENERATED, prepare_folder.PRINTER,
         prepare_folder.HERE) = self.original
        self.tmp.cleanup()

    def test_the_install_lands_in_the_named_folder(self):
        out = self.root / "install"
        prepare_folder.main(["--folder", "yudx", "--out", str(out)])
        text = (out / "printer.cfg").read_text(encoding="utf-8")
        self.assertIn("[include yudx/*.cfg]", text)
        self.assertNotIn("generated/*.cfg", text)
        self.assertTrue((out / "yudx" / "00_config.cfg").exists())
        self.assertTrue((out / "yudx.test").exists())

    def test_a_bad_folder_name_is_refused(self):
        with self.assertRaises(SystemExit) as caught:
            prepare_folder.main(["--folder", "../x",
                                 "--out", str(self.root / "x")])
        self.assertEqual(caught.exception.code, 2)

    def test_a_missing_generated_copy_names_the_script_to_run(self):
        prepare_folder.GENERATED = self.root / "nothing"
        with self.assertRaises(SystemExit) as caught:
            prepare_folder.main(["--folder", "yudx",
                                 "--out", str(self.root / "x")])
        self.assertIn("prepare.py", str(caught.exception))


class ChainTests(unittest.TestCase):
    """One real stock config through inspect, convert, build and install."""

    def test_the_chain_installs_under_the_named_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "chain"
            code = chain.main(["--out", str(out)])
            install = out / "install"
            printer = (install / "printer.cfg").read_text(encoding="utf-8")
            config = (install / "yudx" / "tool_0.cfg").read_text(encoding="utf-8")
            test = (install / "chain.test").read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        # The machine side carries the line the builder wrote, for yudx/.
        self.assertIn("[include yudx/*.cfg]", printer)
        # The fault the chain found: a section naming the removed board.
        self.assertNotIn("\nsensor_mcu: extra_mcu", printer)
        self.assertIn("# [temperature_sensor Toolhead_Temp]", printer)
        # The fault the chain found: a carried min_temp over the cold floor.
        self.assertRegex(config, r"(?m)^min_temp: 0")
        self.assertRegex(config, r"(?m)^min_extrude_temp: 0")
        # The vendor's plugins are out of the copy this test loads.
        self.assertNotIn("[probe_pressure]", printer)
        self.assertNotIn("[z_offset_calibration]", printer)
        self.assertNotIn("include get_ip.cfg", printer)
        self.assertIn("CONFIG printer.cfg", test)

    def test_a_bad_folder_name_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                chain.main(["--out", str(Path(tmp) / "x"), "--folder", "../y"])
        self.assertIn("--folder", str(caught.exception))


class FromConfigTests(unittest.TestCase):
    """configure.py reads what inspect_config.py found."""

    def machine_json(self, tmp, **overrides):
        data = {
            "source": "somewhere/printer.cfg",
            "files": ["printer.cfg"],
            "kinematics": "monolith",
            "dock_style": "fixed",
            "dock_mount": "fixed_gantry",
            "xy_drive": "ab",
            "xy_motors": 2,
            "z_motors": 3,
            "removed": ["extruder"],
            "verdict": "ready",
            "out_of_scope": None,
        }
        data.update(overrides)
        path = Path(tmp) / "machine.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_it_fills_the_machine_and_records_the_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp)
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("variable_dock_mount:              'fixed_gantry'", config)
        self.assertIn("Detected from your config", sheet)
        self.assertIn("somewhere/printer.cfg", sheet)

    def test_a_higher_min_temp_is_not_carried_over_the_cold_floor(self):
        # The copy keeps min_extrude_temp: 0 so the latch E-moves work cold, and
        # Klipper refuses a min_extrude_temp below min_temp. A donor's 5 made the
        # converted install stop at start with a config error.
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, settings={
                "min_temp": {"option": "min_temp", "value": 5, "policy": "carry",
                             "section": "extruder", "text": "5"}})
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            config = (out / "tool_0.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertRegex(config, r"(?m)^min_temp: 0")
        self.assertRegex(config, r"(?m)^min_extrude_temp: 0")
        self.assertIn("min_temp 5 stayed 0", sheet)
        self.assertIn("min_extrude_temp", sheet)

    def test_the_folder_comes_from_the_inventory(self):
        # inspect_config.py names the install folder, so a run that reads its
        # machine.json builds under the same name without a second flag.
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, folder="yudx")
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            snippet = (out / "printer_snippet.txt").read_text(encoding="utf-8")
        self.assertIn("[include yudx/*.cfg]", sheet)
        self.assertIn("[include yudx/*.cfg]", snippet)

    def test_a_folder_flag_wins_over_the_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, folder="yudx")
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--folder", "mine",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("[include mine/*.cfg]", sheet)
        self.assertNotIn("[include yudx/*.cfg]", sheet)

    def test_a_bad_folder_in_the_inventory_is_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, folder="../escape")
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("[include toolchanger/*.cfg]", sheet)

    def test_an_explicit_flag_still_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp)
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--dock-mount", "frame_front_top",
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
        self.assertIn("variable_dock_mount:              'frame_front_top'", config)

    def test_a_stopped_inventory_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, verdict="stop: motion sections would be disabled")
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"),
                                "--from-config", str(path)])
        self.assertIn("stop: motion", str(caught.exception))

    def test_fewer_tools_do_not_bring_their_extruders(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "four"
            configure.main(["--out", str(out), "--toolhead-board", "none",
                            "--hydra", HYDRA_ID, "--tools", "4"])
            names = sorted(path.name for path in out.glob("tool_*.cfg"))
            self.assertEqual(names, ["tool_0.cfg", "tool_1.cfg", "tool_2.cfg",
                                     "tool_3.cfg"])
            joined = "".join((out / name).read_text(encoding="utf-8")
                             for name in names)
            self.assertNotIn("[extruder4]", joined)
            self.assertNotIn("[gcode_macro T4]", joined)

    def test_a_row_that_does_not_fit_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, x_travel=200.0)
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID,
                            "--tools", "8", "--pitch", "40", "--dock-x", "10"])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("do not fit", sheet)
        self.assertIn("X: the row spans 10.0..290.0 but the machine travels 0..200.0",
                      sheet)

    def test_a_diagonal_row_is_checked_on_y_as_well(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, x_travel=300.0, y_travel=200.0)
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID,
                            "--tools", "8", "--pitch", "10", "--pitch-y", "40"])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("Y: the row spans", sheet)

    def test_a_commented_position_max_can_be_supplied(self):
        # The stock kit files list 250/300/350 and comment all three out.
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "machine.json"
            bundle.write_text('{"kinematics": "corexy", "dock_style": "gantry", '
                              '"x_travel": null, "y_travel": null, "verdict": "ready"}',
                              encoding="utf-8")
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config", str(bundle),
                            "--travel-x", "350", "--hydra", HYDRA_ID,
                            "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("fit: inside this machine's X travel (350.0 mm)", sheet)

    def test_without_travel_the_sheet_says_the_fit_was_not_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "machine.json"
            bundle.write_text('{"kinematics": "corexy", "dock_style": "gantry", '
                              '"x_travel": null, "y_travel": null, "verdict": "ready"}',
                              encoding="utf-8")
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config", str(bundle),
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("fit: not checked", sheet)

    def test_the_spider_manifest_builds_a_direct_wiring_copy(self):
        # Transcribed from the generator's review page: flying gantry, AB, 4 Z,
        # cable bundle instead of CAN, so the extruder goes to the mainboard.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spider"
            code = configure.main([
                "--out", str(out), "--build", "a",
                "--from-config",
                str(ROOT / "Virtual Testing/examples/spider_ab_350/manifest.json"),
                "--dock-style", "gantry", "--hydra", HYDRA_ID,
                "--pin", "PROBE_PIN=PA1", "--pin", "PART_FAN_PIN=PA13",
                "--pin", "HOTEND_FAN_PIN=PA14", "--pin", "E_STEP_PIN=PE2",
                "--pin", "E_DIR_PIN=PE3", "--pin", "E_ENABLE_PIN=!PE4"])

            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            texts = "".join(path.read_text(encoding="utf-8")
                             for path in out.glob("*.cfg"))
        self.assertEqual(code, 0)
        self.assertIn("carriage: none", sheet)
        self.assertIn("fit: inside this machine's X travel (350.0 mm)", sheet)
        self.assertNotIn("toolhead:", texts)
        self.assertIn("step_pin: PE2", texts)
        # The file already writes "!" here; one marker, never "!!PE4".
        self.assertIn("enable_pin: !PE4", texts)
        self.assertNotIn("!!", texts)

    def test_the_spider_manifest_alone_decides_its_own_build(self):
        # No --build, --toolhead-board or --dock-style: the manifest's own fields
        # (cable bundle, flying gantry) must drive the copy.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spider"
            code = configure.main([
                "--out", str(out), "--from-config",
                str(ROOT / "Virtual Testing/examples/spider_ab_350/manifest.json"),
                "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            texts = "".join(path.read_text(encoding="utf-8")
                             for path in out.glob("*.cfg"))
        self.assertEqual(code, 2)  # 6 pins still to fill, by design
        self.assertIn("build: A", sheet)
        self.assertIn("carriage: none", sheet)
        self.assertIn("dock mount: flying_gantry", sheet)
        self.assertNotIn("toolhead:", texts)

    def generator_manifest(self, tmp, schema_version=1, **selection):
        """A manifest shaped like the sibling generator's, in a temp folder."""
        fields = {"printer": "flying_gantry", "xy_drive": "ab",
                  "build_area_mm": {"x": "350", "y": "350", "z": "310"},
                  "wiring": "direct"}
        fields.update(selection)
        path = Path(tmp) / "manifest.json"
        path.write_text(json.dumps({
            "schema_version": schema_version,
            "generator_version": "0.1.0",
            "selection": fields}), encoding="utf-8")
        return path

    def test_a_generator_manifest_wiring_key_is_read(self):
        # The generator writes the wiring under selection, not under electronics.
        # A machine with no carriage board must not be given one.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config",
                            str(self.generator_manifest(tmp))])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            texts = "".join(path.read_text(encoding="utf-8")
                             for path in out.glob("*.cfg"))
        self.assertIn("build: A", sheet)
        self.assertIn("carriage: none", sheet)
        self.assertNotIn("toolhead:", texts)

    def test_a_generator_manifest_build_area_reaches_the_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config",
                            str(self.generator_manifest(tmp))])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("build area: 350 x 350 mm", sheet)

    def test_a_manifest_schema_that_moved_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(out), "--from-config",
                                str(self.generator_manifest(tmp,
                                                            schema_version=2))])
            self.assertFalse(out.exists())
        self.assertIn("schema_version", str(caught.exception))
        self.assertIn("2", str(caught.exception))

    def test_a_manifest_with_no_schema_version_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.generator_manifest(tmp)
            document = json.loads(path.read_text(encoding="utf-8"))
            document.pop("schema_version")
            path.write_text(json.dumps(document), encoding="utf-8")
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "copy"),
                                "--from-config", str(path)])
        self.assertIn("schema_version", str(caught.exception))

    def test_a_manifest_with_an_unknown_xy_drive_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "copy"),
                                "--from-config",
                                str(self.generator_manifest(tmp,
                                                            xy_drive="banana"))])
        self.assertIn("xy_drive", str(caught.exception))
        self.assertIn("banana", str(caught.exception))

    def test_a_manifest_with_a_non_corexy_kinematics_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "copy"),
                                "--from-config",
                                str(self.generator_manifest(
                                    tmp, kinematics="cartesian"))])
        self.assertIn("kinematics", str(caught.exception))
        self.assertIn("cartesian", str(caught.exception))

    def test_a_monolith_manifest_kinematics_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config",
                            str(self.generator_manifest(tmp,
                                                        kinematics="monolith"))])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("kinematics: monolith", sheet)

    def test_an_explicit_interface_wins_over_the_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spider"
            configure.main([
                "--out", str(out), "--toolhead-board", "tool-lite",
                "--from-config",
                str(ROOT / "Virtual Testing/examples/spider_ab_350/manifest.json"),
                "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("carriage: tool-lite", sheet)
        self.assertIn("build: B", sheet)

    def test_a_marker_the_file_already_writes_is_not_doubled(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "install"
            pins = []
            for name in ("PART_FAN_PIN", "HOTEND_FAN_PIN", "E_STEP_PIN",
                         "E_DIR_PIN", "E_UART_PIN"):
                pins += ["--pin", "{}=PA9".format(name)]
            configure.main(["--out", str(out), "--build", "a",
                            "--hydra", HYDRA_ID] + pins
                           + ["--pin", "PROBE_PIN=^PA1",
                              "--pin", "E_ENABLE_PIN=!PA8"])
            texts = "".join(path.read_text(encoding="utf-8")
                             for path in out.glob("*.cfg"))
        self.assertIn("pin: ^PA1", texts)
        self.assertIn("enable_pin: !PA8", texts)
        self.assertNotIn("^^", texts)
        self.assertNotIn("!!", texts)

    def test_a_contradicting_marker_leaves_the_pin_open(self):
        # The file writes "!" for its own driver; a pin asking for "^" describes
        # a different part, so write nothing and keep asking for the pin.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "x"
            with contextlib.redirect_stdout(io.StringIO()) as printed:
                code = configure.main(["--out", str(out), "--build", "a",
                                       "--hydra", HYDRA_ID,
                                       "--pin", "E_ENABLE_PIN=^PA8"])
            texts = "".join(path.read_text(encoding="utf-8")
                             for path in out.glob("*.cfg"))
        self.assertEqual(code, 2)
        self.assertIn("E_ENABLE_PIN=^PA8", printed.getvalue())
        self.assertIn("left open", printed.getvalue())
        self.assertIn("__E_ENABLE_PIN__", texts)
        self.assertNotIn("^^", texts)

    def test_the_build_sheet_links_the_start_page_it_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--hydra", HYDRA_ID,
                            "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn(
            "https://github.com/CNCTrix/yudx-klipper/blob/main/docs/getting-started.md"
            "#8-find-where-the-docks-are", sheet)
        self.assertNotIn("#step-by-step", sheet)
        self.assertIn("Start here step 8", sheet)
        self.assertIn("Start here step 10", sheet)

    def test_a_mainboard_wired_donor_builds_direct_without_being_told(self):
        # The generic case: nothing on a carriage board, so the wires go to the
        # mainboard and no flag should be needed to notice it.
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(
                tmp, dock_style="gantry", dock_mount="flying_gantry",
                x_travel=350.0, y_travel=350.0,
                suggested_pins={"E_STEP_PIN": "PE2", "PART_FAN_PIN": "PA8",
                                "HOTEND_FAN_PIN": "PE5", "PROBE_PIN": "PA1"},
                removed_reasons={"extruder": "the changer defines it"})
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("build: A", sheet)
        self.assertIn("carriage: none", sheet)
        self.assertIn("wired straight to the mainboard", sheet)

    def test_a_donor_with_a_carriage_board_is_told_why_it_is_build_b(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(
                tmp, dock_style="gantry", dock_mount="flying_gantry",
                suggested_pins={"E_STEP_PIN": "PE2"},
                removed_reasons={"extruder": "on the stock toolhead board"})
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("build: B", sheet)
        self.assertIn("pass --build a", sheet)

    def test_every_blank_says_what_it_is_and_where_to_find_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = configure.main(["--out", str(out), "--build", "a"])
            printed = buffer.getvalue()
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertEqual(code, 2)
        for token in ("__PROBE_PIN__", "__PART_FAN_PIN__", "__E_STEP_PIN__"):
            self.assertIn(token, printed)
            self.assertIn(token, sheet)
        self.assertIn("what:", printed)
        self.assertIn("find:", printed)
        self.assertIn("serial/by-id", printed)
        self.assertIn("What each blank is, and how to find it", sheet)

    def test_the_sheet_says_how_to_settle_what_it_had_to_guess(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, dock_style=None, dock_mount=None,
                                    x_travel=None, y_travel=None)
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("Facts this run had to guess", sheet)
        self.assertIn("--dock-style", sheet)
        self.assertIn("--travel-x", sheet)
        self.assertIn("SET_DOCK_ROW", sheet)

    def test_a_board_table_fills_every_pin_without_being_told(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "octopus"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = configure.main(["--out", str(out),
                                       "--mainboard", "btt_octopus",
                                       "--hydra", HYDRA_ID,
                                       "--toolhead", TOOLHEAD_ID])
            printed = buffer.getvalue()
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            texts = "".join(path.read_text(encoding="utf-8")
                            for path in out.glob("*.cfg"))
        self.assertEqual(code, 0)
        self.assertIn("No placeholders left", printed)
        self.assertIn("Filled for you", sheet)
        self.assertIn("PROBE_PIN=PB7", sheet)
        self.assertIn("enable_pin: !PD4", texts)
        self.assertIn("pin: PA8", texts)

    def test_the_manta_tables_fill_the_changer_pins(self):
        cases = (
            ("btt_manta_m8p_v1_1", "PD8", "PD10", "PE6", "PE0", "PC0"),
            ("btt_manta_m8p_v2_0", "PC7", "PC6", "PF7", "PF9", "PF1"),
        )
        for board, step, uart, part, hotend, probe in cases:
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / board
                buffer = io.StringIO()
                with contextlib.redirect_stdout(buffer):
                    code = configure.main(["--out", str(out),
                                           "--mainboard", board,
                                           "--toolhead-board", "none",
                                           "--hydra", HYDRA_ID])
                printed = buffer.getvalue()
                texts = "".join(item.read_text(encoding="utf-8")
                                for item in out.glob("*.cfg"))
            self.assertEqual(code, 0)
            self.assertIn("filled from " + board, printed)
            self.assertIn("No placeholders left", printed)
            self.assertIn("step_pin: " + step, texts)
            self.assertIn("uart_pin: " + uart, texts)
            self.assertIn("pin: " + part, texts)
            self.assertIn("pin: " + hotend, texts)
            self.assertIn("pin: ^" + probe, texts)

    def test_the_spider_table_fills_all_seven_pins(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "spider"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = configure.main(["--out", str(out),
                                       "--mainboard", "spider_v2_2",
                                       "--toolhead-board", "none",
                                       "--hydra", HYDRA_ID])
            printed = buffer.getvalue()
            texts = "".join(item.read_text(encoding="utf-8")
                            for item in out.glob("*.cfg"))
        self.assertEqual(code, 0)
        self.assertIn("filled from spider_v2_2", printed)
        self.assertIn("No placeholders left", printed)
        for line in ("step_pin: PD5", "uart_pin: PD7", "pin: PA14",
                     "pin: PA13", "pin: ^PA3"):
            self.assertIn(line, texts)

    def test_any_mainboard_name_is_accepted(self):
        # A board this repo has no table for must not be an argparse error: the
        # changer asks for the same seven pins on every board.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "manta"
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                code = configure.main(["--out", str(out),
                                       "--mainboard", "btt_manta_m8p_v3_0",
                                       "--hydra", HYDRA_ID])
            printed = err.getvalue()
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertEqual(code, 2)
        self.assertIn("no table for 'btt_manta_m8p_v3_0'", printed)
        self.assertIn("mainboard table", sheet)
        self.assertIn("btt_manta_m8p_v3_0", sheet)

    def test_a_board_name_is_matched_however_it_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "octopus"
            configure.main(["--out", str(out), "--mainboard", "BTT Octopus",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            texts = "".join(item.read_text(encoding="utf-8")
                            for item in out.glob("*.cfg"))
        self.assertIn("pin: PA8", texts)

    def test_a_misspelt_board_names_the_one_it_meant(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy"
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                configure.main(["--out", str(out), "--mainboard",
                                "btt_octopuss", "--hydra", HYDRA_ID])
            printed = err.getvalue()
        self.assertIn("did you mean --mainboard btt_octopus?", printed)

    def test_the_sheet_says_the_xy_design_does_not_matter(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            manifest.write_text(json.dumps({
                "schema_version": 1,
                "selection": {"printer": "flying_gantry", "xy_drive": "awd",
                              "z_motors": 4,
                              "build_area_mm": {"x": "350", "y": "350"}},
            }), encoding="utf-8")
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(manifest),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("XY layout: AB and AWD take the same copy", sheet)
        self.assertIn("XY drive: awd (4 motors)", sheet)

    def test_the_pins_the_old_toolhead_used_are_filled_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, suggested_pins={
                "E_STEP_PIN": "PE2", "E_DIR_PIN": "PE3",
                "E_ENABLE_PIN": "!PD4", "PART_FAN_PIN": "PA8",
                "HOTEND_FAN_PIN": "PE5"})
            out = Path(tmp) / "copy"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--hydra", HYDRA_ID, "--pin", "PROBE_PIN=PB7"])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            texts = "".join(p.read_text(encoding="utf-8")
                            for p in out.glob("*.cfg"))
        self.assertIn("Filled for you", sheet)
        self.assertIn("E_STEP_PIN=PE2", sheet)
        self.assertIn("step_pin: PE2", texts)

    def test_an_explicit_pin_wins_over_the_board_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "octopus"
            configure.main(["--out", str(out), "--mainboard", "btt_octopus",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID,
                            "--pin", "PROBE_PIN=PA1"])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("PROBE_PIN=PA1", sheet)
        self.assertNotIn("PROBE_PIN=PB7", sheet)

    def test_the_old_can_name_means_the_tool_lite(self):
        # `can` is the same wiring as Mellow's board, kept so old notes and old
        # commands still build the one carriage board this package supports.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "can"
            configure.main(["--out", str(out), "--toolhead-board", "can",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
            texts = "".join(item.read_text(encoding="utf-8")
                            for item in out.glob("*.cfg"))
        self.assertIn("B - Fly Tool-Lite CAN on the carriage", sheet)
        self.assertIn("toolhead:", texts)

    def test_tool_lite_is_the_one_name_for_the_carriage_board(self):
        # `tool-lite` is the offered name, and it must write one copy. The older
        # `flylite` spelling is still accepted, so old commands and old pages
        # keep working, and must produce exactly the same files.
        self.assertIn("tool-lite", configure.TOOLHEAD_BOARDS)
        self.assertNotIn("flylite", configure.TOOLHEAD_BOARDS)
        copies = {}
        for name in ("flylite", "tool-lite", "tool_lite"):
            with tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "board"
                configure.main(["--out", str(out), "--toolhead-board", name,
                                "--hydra", HYDRA_ID,
                                "--toolhead", TOOLHEAD_ID])
                copies[name] = {
                    item.name: item.read_text(encoding="utf-8")
                    for item in sorted(out.glob("*.cfg"))
                }
        self.assertEqual(copies["flylite"], copies["tool-lite"])
        self.assertEqual(copies["flylite"], copies["tool_lite"])
        self.assertTrue(copies["flylite"])

    def test_tool_lite_is_accepted_for_the_board_table(self):
        # `--mainboard tool-lite` must find the board table, and the older
        # `fly_lite` name must lead to it as well.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pins"
            configure.main(["--out", str(out), "--mainboard", "tool-lite",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("E_STEP_PIN=gpio24", sheet)
        self.assertIn("PROBE_PIN=gpio22", sheet)

    def test_a_generated_manifest_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "manifest.json"
            manifest.write_text(json.dumps({
                "schema_version": 1,
                "selection": {"printer": "flying_gantry", "xy_drive": "ab",
                              "z_motors": 4, "board": "octopus_v1_1",
                              "build_area_mm": {"x": "300", "y": "300"}},
            }), encoding="utf-8")
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(manifest),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("bundle manifest", sheet)
        self.assertIn("inside this machine's X travel (300.0 mm)", sheet)

    def test_a_row_that_fits_says_so(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, x_travel=300.0)
            out = Path(tmp) / "install"
            configure.main(["--out", str(out), "--from-config", str(path),
                            "--toolhead-board", "none", "--hydra", HYDRA_ID,
                            "--tools", "4", "--pitch", "40", "--dock-x", "10"])
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("inside this machine's X travel (300.0 mm)", sheet)

    def test_an_out_of_scope_machine_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.machine_json(tmp, out_of_scope="bed-slingers are out of scope")
            with self.assertRaises(SystemExit) as caught:
                configure.main(["--out", str(Path(tmp) / "x"),
                                "--from-config", str(path)])
        self.assertIn("out of scope", str(caught.exception))


class CarriedValuesTests(unittest.TestCase):
    """What the machine's own config already set has to survive the conversion."""

    def settings(self, **entries):
        return {token: {"option": option, "policy": policy, "value": value,
                        "text": str(value), "section": "extruder"}
                for token, (option, policy, value) in entries.items()}

    def build(self, tmp, settings=None, extra=()):
        data = {"source": "somewhere/printer.cfg", "files": ["printer.cfg"],
                "kinematics": "corexy", "dock_style": "gantry",
                "dock_mount": "flying_gantry", "xy_drive": "ab",
                "xy_motors": 2, "z_motors": 3, "removed": ["extruder"],
                "verdict": "ready", "out_of_scope": None, "settings": settings}
        path = Path(tmp) / "machine.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        out = Path(tmp) / "install"
        configure.main(["--out", str(out), "--from-config", str(path),
                        "--toolhead-board", "none", "--hydra", HYDRA_ID] + list(extra))
        return out

    def test_the_intake_says_what_happens_to_each_value(self):
        data = inspect_config.analyse(ROOT / "Virtual Testing" / "examples" / "sv08")
        settings = data["settings"]
        self.assertEqual(settings["ROTATION_DISTANCE"]["policy"], "retune")
        self.assertEqual(settings["MICROSTEPS"]["value"], 16.0)
        self.assertEqual(settings["MAX_TEMP"]["policy"], "cap")
        self.assertEqual(settings["RUN_CURRENT"]["policy"], "changer")
        report = inspect_config.write_report(data)
        self.assertIn("Values your config already sets", report)
        self.assertIn("carried into the copy", report)
        self.assertIn("measure it again", report)

    def test_the_values_the_machine_states_are_kept_in_every_tool_file(self):
        settings = self.settings(
            NOZZLE_DIAMETER=("nozzle_diameter", "carry", 0.6),
            MICROSTEPS=("microsteps", "carry", 16.0),
            MAX_TEMP=("max_temp", "cap", 250.0),
            ROTATION_DISTANCE=("rotation_distance", "retune", 6.5),
        )
        with tempfile.TemporaryDirectory() as tmp:
            out = self.build(tmp, settings)
            tool0 = (out / "tool_0.cfg").read_text(encoding="utf-8")
            tool3 = (out / "tool_3.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("nozzle_diameter: 0.6", tool0)
        self.assertIn("nozzle_diameter: 0.6", tool3)
        self.assertIn("microsteps: 16", tool0)
        self.assertIn("max_temp: 250", tool0)
        # 6.5 mm/rev was the old extruder's gears: the YUDX gears are not it.
        self.assertIn("rotation_distance: 10.0", tool0)
        self.assertIn("kept in this copy", sheet)

    def test_a_looser_temperature_limit_is_not_carried(self):
        settings = self.settings(MAX_TEMP=("max_temp", "cap", 305.0))
        with tempfile.TemporaryDirectory() as tmp:
            out = self.build(tmp, settings)
            tool0 = (out / "tool_0.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("max_temp: 270", tool0)
        self.assertIn("stayed 270", sheet)
        self.assertIn("--set max_temp=305", sheet)

    def test_set_reaches_every_tool_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.build(tmp, None, ("--set", "nozzle_diameter=0.6"))
            for name in ("tool_0.cfg", "tool_1.cfg", "tool_7.cfg"):
                self.assertIn("nozzle_diameter: 0.6",
                              (out / name).read_text(encoding="utf-8"), name)

    def test_an_unknown_setting_is_refused_with_the_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit) as caught:
                self.build(tmp, None, ("--set", "rotation_distance=22.67"))
        self.assertIn("nozzle_diameter", str(caught.exception))


class ToolchangerSettingsTests(unittest.TestCase):
    """The installer writes the toolchanger settings it is given."""

    def build(self, tmp, extra=()):
        out = Path(tmp) / "install"
        with contextlib.redirect_stdout(io.StringIO()):
            configure.main(["--out", str(out), "--build", "b",
                            "--hydra", HYDRA_ID, "--toolhead", TOOLHEAD_ID]
                           + list(extra))
        return out

    def test_defaults_stay_when_no_toolchanger_value_is_given(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.build(tmp)
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            setup = (out / "02_setup.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        for line in (
                "variable_hotend_fan_on_temp:      50",
                "variable_hotend_fan_off_temp:     45",
                "variable_hotend_fan_poll:         2",
                "variable_park_x:                  0",
                "variable_park_y:                  0",
                "variable_park_z:                  20"):
            self.assertIn(line, config)
        self.assertIn("variable_ramp_band: 5", setup)
        self.assertNotIn("toolchanger settings:", sheet)

    def test_flags_write_values_and_keep_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.build(tmp, (
                "--hotend-fan-on-temp", "60",
                "--hotend-fan-off-temp", "52",
                "--hotend-fan-poll", "1.5",
                "--park-x", "15", "--park-y", "210", "--park-z", "35",
                "--ramp-band", "8"))
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            setup = (out / "02_setup.cfg").read_text(encoding="utf-8")
            sheet = (out / "BUILD_SHEET.txt").read_text(encoding="utf-8")
        self.assertIn("variable_hotend_fan_on_temp:      60      # deg C",
                      config)
        self.assertIn("variable_hotend_fan_off_temp:     52      # deg C",
                      config)
        self.assertIn("variable_hotend_fan_poll:         1.5", config)
        self.assertIn("variable_park_x:                  15", config)
        self.assertIn("variable_park_y:                  210", config)
        self.assertIn("variable_park_z:                  35", config)
        self.assertIn("variable_ramp_band: 8           # deg C", setup)
        self.assertIn("toolchanger settings: hotend_fan_off_temp 52, "
                      "hotend_fan_on_temp 60", sheet)
        self.assertIn("park_z 35, ramp_band 8", sheet)

    def test_set_can_write_a_toolchanger_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self.build(tmp, ("--set", "hotend_fan_on_temp=62",
                                   "--set", "variable_ramp_band=7"))
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            setup = (out / "02_setup.cfg").read_text(encoding="utf-8")
        self.assertIn("variable_hotend_fan_on_temp:      62", config)
        self.assertIn("variable_ramp_band: 7", setup)

    def test_profile_toolchanger_presets_are_written_and_flags_win(self):
        profile = {
            "label": "Preset Frame", "kinematics": "corexy",
            "xy_drive": "ab", "dock_style": "gantry",
            "travel_x": 300.0, "travel_y": 300.0,
            "source": "test fixture", "family": "test-fixture",
            "family_name": "Test Fixture", "repo": "https://example.invalid",
            "license": "GPL-3.0", "openness": "", "klipper_route": "",
            "toolchanger": {
                "hotend_fan_on_temp": 64.0, "hotend_fan_off_temp": 55.0,
                "hotend_fan_poll": 3.0, "park_x": 12.0,
                "park_y": 180.0, "park_z": 30.0, "ramp_band": 6.0,
            },
        }
        saved = dict(configure.PROFILES)
        configure.PROFILES["test-preset"] = profile
        try:
            with tempfile.TemporaryDirectory() as tmp:
                out = self.build(tmp, (
                    "--profile", "test-preset", "--park-x", "99",
                    "--set", "hotend_fan_poll=4"))
                config = (out / "00_config.cfg").read_text(encoding="utf-8")
                setup = (out / "02_setup.cfg").read_text(encoding="utf-8")
        finally:
            configure.PROFILES.clear()
            configure.PROFILES.update(saved)
        self.assertIn("variable_hotend_fan_on_temp:      64", config)
        self.assertIn("variable_hotend_fan_off_temp:     55", config)
        self.assertIn("variable_hotend_fan_poll:         4", config)
        self.assertIn("variable_park_x:                  99", config)
        self.assertIn("variable_park_y:                  180", config)
        self.assertIn("variable_park_z:                  30", config)
        self.assertIn("variable_ramp_band: 6", setup)

    def test_loader_reads_optional_toolchanger_presets(self):
        data = {"families": [{
            "id": "demo", "name": "Demo", "repo": "https://example.invalid",
            "license": "GPL-3.0", "kinematics": "corexy",
            "xy_drive": "ab", "dock_style": "gantry", "source": "test",
            "toolchanger": {"hotend_fan_on_temp": 58.0},
            "profiles": [{
                "key": "demo-300", "label": "Demo 300",
                "travel_x": 300, "travel_y": 300,
                "toolchanger": {"park_z": 25.0},
            }],
        }]}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "printers.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            saved = configure.PRINTERS_PATH
            configure.PRINTERS_PATH = path
            try:
                families, profiles = configure.load_printers()
            finally:
                configure.PRINTERS_PATH = saved
        self.assertEqual(profiles["demo-300"]["toolchanger"],
                         {"hotend_fan_on_temp": 58.0, "park_z": 25.0})
        self.assertEqual(
            families[0]["profiles"][0]["toolchanger"],
            {"hotend_fan_on_temp": 58.0, "park_z": 25.0})

    def test_invalid_toolchanger_values_are_refused(self):
        cases = (
            (("--hotend-fan-on-temp", "40"), "hotend-fan-on-temp"),
            (("--hotend-fan-off-temp", "60"), "hotend-fan-off-temp"),
            (("--hotend-fan-poll", "0"), "hotend-fan-poll"),
            (("--ramp-band", "0"), "ramp-band"),
        )
        for extra, phrase in cases:
            with self.subTest(extra=extra):
                with tempfile.TemporaryDirectory() as tmp:
                    with self.assertRaises(SystemExit) as caught:
                        configure.main(["--out", str(Path(tmp) / "x"),
                                        "--build", "b", "--hydra", HYDRA_ID,
                                        "--toolhead", TOOLHEAD_ID]
                                       + list(extra))
                self.assertIn(phrase, str(caught.exception))


if __name__ == "__main__":
    unittest.main()

"""`--heater-board`: one table per way to heat the eight hotends.

The shipped copy is written for one Pulsar3D Hydra. The other documented
layouts put the heaters on four Micro 4 boards or on eight Tool-Lite CAN
boards, so configure.py has to write those MCU blocks and move each tool's
heater, thermistor and dock fan onto its own board.

Run from the repository root:

    python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

HYDRA_ID = "0123456789ab"
TOOLHEAD_ID = "89abcdef0123"


def load(module_name, relative_path):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


configure = load("yudx_configure_boards", "configure.py")
prepare_layouts = load("yudx_prepare_layouts",
                       "Virtual Testing/prepare_layouts.py")
scenarios = load("yudx_scenarios", "Virtual Testing/scenarios.py")


class HeaterBoardTests(unittest.TestCase):
    def run_layout(self, *extra):
        """Write one bundle and return (folder, stdout, stderr, exit code)."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name) / "bundle"
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = configure.main([
                "--out", str(out), "--hydra", HYDRA_ID,
                "--toolhead", TOOLHEAD_ID, *extra,
            ])
        return out, stdout.getvalue(), stderr.getvalue(), code

    def read(self, out: Path, name: str) -> str:
        return (out / name).read_text(encoding="utf-8")

    def test_the_default_is_the_hydra_copy(self):
        out, _, _, _ = self.run_layout()
        config = self.read(out, "00_config.cfg")
        self.assertIn("[mcu Hydra]", config)
        self.assertIn("[controller_fan hydra_fan]", config)
        self.assertEqual(len(re.findall(r"^\[neopixel ", config, re.M)), 8)
        self.assertIn("heater_pin: Hydra:PE9", self.read(out, "tool_0.cfg"))
        self.assertIn("one Pulsar3D Hydra", self.read(out, "BUILD_SHEET.txt"))

    def test_micro4_writes_four_rear_boards_and_moves_every_pin(self):
        out, _, _, _ = self.run_layout("--heater-board", "micro4")
        config = self.read(out, "00_config.cfg")
        # No Hydra board, fan or comment survives in this layout.
        self.assertNotIn("Hydra", config)
        self.assertNotIn("hydra_fan", config)
        for name in ("HOTEND_1_2", "HOTEND_3_4", "HOTEND_5_6", "HOTEND_7_8"):
            self.assertIn("[mcu {}]".format(name), config)
        self.assertEqual(len(re.findall(r"^\[neopixel ", config, re.M)), 4)
        self.assertIn("[neopixel dock_led_1_2]", config)
        self.assertNotIn("[neopixel dock_led_t0]", config)
        first = self.read(out, "tool_0.cfg")
        self.assertIn("heater_pin: HOTEND_1_2:gpio20", first)
        self.assertIn("sensor_pin: HOTEND_1_2:gpio28", first)
        self.assertIn("pin: HOTEND_1_2:gpio16", first)
        self.assertNotIn("Hydra", first)
        self.assertIn("sensor_pin: HOTEND_1_2:gpio29", self.read(out, "tool_1.cfg"))
        self.assertIn("heater_pin: HOTEND_3_4:gpio20", self.read(out, "tool_2.cfg"))
        last = self.read(out, "tool_7.cfg")
        self.assertIn("heater_pin: HOTEND_7_8:gpio21", last)
        self.assertIn("sensor_pin: HOTEND_7_8:gpio29", last)
        self.assertIn("four Mellow Fly Micro 4 boards", self.read(out, "BUILD_SHEET.txt"))

    def test_tool_lite_x9_writes_eight_rear_boards_and_no_leds(self):
        out, _, _, _ = self.run_layout("--heater-board", "tool-lite-x9")
        config = self.read(out, "00_config.cfg")
        # No Hydra board, fan or comment survives in this layout.
        self.assertNotIn("Hydra", config)
        self.assertNotIn("hydra_fan", config)
        for n in range(1, 9):
            self.assertIn("[mcu HOTEND_{}]".format(n), config)
        # The Tool-Lite CAN has no addressable LED output.
        self.assertNotIn("\n[neopixel", config)
        first = self.read(out, "tool_0.cfg")
        self.assertIn("heater_pin: HOTEND_1:gpio6", first)
        self.assertIn("sensor_pin: HOTEND_1:gpio28", first)
        self.assertIn("pin: HOTEND_1:gpio13", first)
        self.assertNotIn("Hydra", first)
        last = self.read(out, "tool_7.cfg")
        self.assertIn("heater_pin: HOTEND_8:gpio6", last)
        self.assertIn("sensor_pin: HOTEND_8:gpio28", last)
        self.assertIn("nine Mellow Fly Tool-Lite CAN boards",
                      self.read(out, "BUILD_SHEET.txt"))

    def test_a_layout_copy_never_names_a_board_it_does_not_have(self):
        for layout, led in (("micro4", "two_in_series"),
                            ("tool-lite-x9", "none")):
            out, _, _, _ = self.run_layout("--heater-board", layout)
            for path in out.glob("*.cfg"):
                self.assertNotIn("Hydra", path.read_text(encoding="utf-8"),
                                 "{} still names the Hydra in {}".format(
                                     layout, path.name))
            self.assertIn("variable_led_layout:              '{}'".format(led),
                          self.read(out, "00_config.cfg"))
        out, _, _, _ = self.run_layout()
        self.assertIn("variable_led_layout:              'per_dock'",
                      self.read(out, "00_config.cfg"))

    def test_each_rear_board_asks_for_its_own_can_id(self):
        out, _, _, _ = self.run_layout("--heater-board", "tool-lite-x9")
        sheet = self.read(out, "BUILD_SHEET.txt")
        for n in range(1, 9):
            self.assertIn("__HOTEND_{}_CAN_UUID__".format(n), sheet)

    def test_a_fewer_tool_machine_lists_only_its_own_heaters(self):
        # Klipper refuses a controller fan that names a heater the copy lacks.
        out, _, _, _ = self.run_layout("--tools", "4")
        config = self.read(out, "00_config.cfg")
        self.assertIn("heater: extruder, extruder1, extruder2, extruder3", config)
        self.assertNotIn("extruder7", config)

    def test_own_is_refused_with_the_page_to_read(self):
        out, _, stderr, code = self.run_layout("--heater-board", "own")
        self.assertEqual(code, 2)
        self.assertIn("mcu/README.md", stderr)
        self.assertFalse(out.exists(), "nothing may be written for 'own'")

    def test_a_fewer_tool_machine_keeps_its_boards(self):
        out, _, _, _ = self.run_layout("--heater-board", "micro4", "--tools", "4")
        config = self.read(out, "00_config.cfg")
        # The four rear boards stay: they are wiring, not a tool count.
        self.assertIn("[mcu HOTEND_1_2]", config)
        self.assertIn("[mcu HOTEND_7_8]", config)
        self.assertFalse((out / "tool_4.cfg").exists())
        self.assertFalse((out / "tool_7.cfg").exists())


class LayoutHarnessTests(unittest.TestCase):
    """prepare_layouts.py must build a copy klippy can load."""

    def test_every_board_gets_a_dictionary_and_no_real_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            run_test = prepare_layouts.write_layout("micro4", Path(tmp))
            test = run_test.read_text(encoding="utf-8")
            self.assertIn("DICTIONARY stm32f103.dict", test)
            for name in ("HOTEND_1_2", "HOTEND_7_8", "toolhead"):
                self.assertIn("{}=".format(name), test)
            heat = (Path(tmp) / "micro4" / "heat.test").read_text(encoding="utf-8")
            self.assertIn("HOTEND_5_6=rp2040.dict", heat)
            config = (Path(tmp) / "micro4" / "generated" /
                      "00_config.cfg").read_text(encoding="utf-8")
            self.assertIn("[mcu HOTEND_5_6]", config)
            self.assertNotIn("canbus_uuid:", config)
            self.assertNotIn("__HOTEND", config)

    def test_direct_wiring_puts_the_carriage_pins_on_the_mainboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            prepare_layouts.write_layout(
                "micro4", Path(tmp),
                ["--interface", "direct", "--tools", "4"],
                "micro4-direct-t4")
            config = (Path(tmp) / "micro4-direct-t4" / "generated" /
                      "00_config.cfg").read_text(encoding="utf-8")
            self.assertIn("pin: PB0", config)      # part fan
            self.assertIn("pin: PB1", config)      # hotend fan
            for line in config.splitlines():
                if line.startswith("pin:"):
                    self.assertNotIn("toolhead:", line)
            self.assertNotIn(chr(10) + "[mcu toolhead]", config)

    def test_the_matrix_covers_every_case(self):
        self.assertEqual(prepare_layouts.INTERFACES,
                         ("can", "usb", "mixed", "direct"))
        self.assertEqual(prepare_layouts.TOOL_COUNTS, (4, 5, 6, 7, 8))
        self.assertEqual(len(prepare_layouts.LAYOUT_DICTS), 3)
        self.assertEqual(
            len(prepare_layouts.LAYOUT_DICTS) *
            len(prepare_layouts.INTERFACES) *
            len(prepare_layouts.TOOL_COUNTS), 60)


class ScenarioTests(unittest.TestCase):
    """scenarios.py covers every answer configure.py reads, two at a time."""

    def test_every_value_meets_every_other_value(self):
        rows = scenarios.cases()
        seen = set()
        for case in rows:
            seen.update(scenarios.case_pairs(case))
        missing = []
        for index, first in enumerate(scenarios.NAMES):
            for second in scenarios.NAMES[index + 1:]:
                for one in scenarios.VALUES[first]:
                    for two in scenarios.VALUES[second]:
                        if (first, one, second, two) not in seen:
                            missing.append((first, one, second, two))
        self.assertEqual(missing, [])
        for name in scenarios.NAMES:
            self.assertEqual({case[name] for case in rows},
                             set(scenarios.VALUES[name]))

    def test_the_same_answers_give_the_same_cases(self):
        rows = scenarios.cases()
        self.assertEqual(rows, scenarios.cases())
        labels = [scenarios.label(number, case)
                  for number, case in enumerate(rows, 1)]
        self.assertEqual(len(labels), len(set(labels)))
        self.assertLess(len(rows), 60, "the full cross product is too many")

    def test_every_case_carries_the_flags_for_its_answers(self):
        case = {name: scenarios.VALUES[name][0] for name in scenarios.NAMES}
        args = scenarios.configure_args(case)
        for flag in ("--heater-board", "--tools", "--part-fans",
                     "--kinematics", "--dock-mount", "--xy-drive",
                     "--mainboard", "--size"):
            self.assertIn(flag, args)
        case["board"] = "none"
        self.assertNotIn("--mainboard", scenarios.configure_args(case))

    def test_a_second_part_fan_case_leaves_no_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            prepare_layouts.write_layout(
                "hydra", Path(tmp),
                ["--part-fans", "2", "--interface", "can"], "fans2")
            config = (Path(tmp) / "fans2" / "generated" /
                      "00_config.cfg").read_text(encoding="utf-8")
            self.assertNotIn("__PART_FAN2_PIN__", config)
            self.assertIn("[multi_pin part_fans]", config)

    def test_a_usb_carriage_board_on_a_can_hydra_asks_for_a_usb_path(self):
        # The covering array holds both combinations the four builds leave out.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), \
                    contextlib.redirect_stderr(stderr):
                code = configure.main([
                    "--out", str(out), "--toolhead-board", "usb",
                    "--hydra-bus", "can", "--hydra", HYDRA_ID,
                    "--toolhead", "/dev/serial/by-id/usb-Klipper_test",
                    # A carriage table fills the carriage pins.
                    "--mainboard", "tool_lite",
                ])
            self.assertEqual(code, 0)
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            self.assertIn("canbus_uuid: {}".format(HYDRA_ID), config)
            self.assertIn("serial: /dev/serial/by-id/usb-Klipper_test", config)

    def test_a_mainboard_table_does_not_fill_carriage_pins(self):
        # Klipper stops at "Pin 'PA8' is not a valid pin name on mcu
        # 'toolhead'" if a mainboard table fills a carriage board's pin.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), \
                    contextlib.redirect_stderr(stderr):
                code = configure.main([
                    "--out", str(out), "--interface", "can",
                    "--mainboard", "btt_octopus", "--hydra", HYDRA_ID,
                    "--toolhead", TOOLHEAD_ID,
                ])
            self.assertEqual(code, 2)          # carriage pins still to fill
            self.assertIn("No pin was filled from it", stderr.getvalue())
            config = (out / "00_config.cfg").read_text(encoding="utf-8")
            self.assertNotIn("toolhead:PA8", config)

    def test_a_case_carries_its_machine_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            prepare_layouts.write_layout(
                "hydra", Path(tmp), ["--interface", "can"], "awd",
                machine="awd-bed-mesh")
            printer = (Path(tmp) / "awd" / "printer.cfg").read_text(
                encoding="utf-8")
            self.assertIn("[stepper_x1]", printer)
            self.assertIn("[bed_mesh]", printer)
            self.assertNotIn("[quad_gantry_level]", printer)


if __name__ == "__main__":
    unittest.main()

"""`--heater-board`: one table per way to heat the eight hotends.

The shipped copy is written for one Pulsar3D Hydra. The other documented
layout puts the heaters on four Micro 4 boards, so configure.py has to write
those MCU blocks and move each tool's heater, thermistor and dock fan onto its
own board.

Run from the repository root:

    python -m unittest discover -s "Virtual Testing/tests" -t "Virtual Testing/tests"
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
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

    def test_micro4_boards_are_usb_devices(self):
        # Every heater board is on USB, so the four rear boards name a path from
        # ls /dev/serial/by-id/. The pins do not change.
        out, _, _, code = self.run_layout("--heater-board", "micro4")
        config = self.read(out, "00_config.cfg")
        for name in ("HOTEND_1_2", "HOTEND_3_4", "HOTEND_5_6", "HOTEND_7_8"):
            self.assertIn("[mcu {}]\nserial: __{}_USB_ID__".format(name, name),
                          config)
        # The carriage board keeps the CAN adapter in this run; only the four
        # rear boards move to USB.
        rear = re.findall(r"^\[mcu HOTEND_\d_\d\][\s\S]*?(?=^\[|\Z)",
                          config, re.M)
        self.assertEqual(len(rear), 4)
        for block in rear:
            self.assertIn("serial:", block)
            self.assertNotIn("canbus_uuid", block)
        self.assertIn("ls /dev/serial/by-id/", config)
        self.assertNotIn("the [mcu] blocks below are CAN", config)
        sheet = self.read(out, "BUILD_SHEET.txt")
        self.assertIn("rear heater boards: four Mellow Fly Micro 4 boards", sheet)
        self.assertIn("through one hub", sheet)
        self.assertEqual(code, 2)

    def test_a_rear_id_must_be_a_usb_path(self):
        with self.assertRaises(SystemExit) as caught:
            self.run_layout("--heater-board", "micro4",
                            "--pin", "HOTEND_1_2_USB_ID=1a2b3c4d5e6f")
        self.assertIn("USB path", str(caught.exception))

    def test_a_rear_board_id_can_be_filled_with_pin(self):
        # The four rear blocks are written by the builder, not shipped, so their
        # ID blanks are filled with --pin.
        out, _, _, _ = self.run_layout(
            "--heater-board", "micro4",
            "--pin", "HOTEND_1_2_USB_ID=/dev/serial/by-id/usb-Klipper_rp2040_1-if00")
        self.assertIn("serial: /dev/serial/by-id/usb-Klipper_rp2040_1-if00",
                      self.read(out, "00_config.cfg"))

    def test_the_hydra_is_a_usb_board(self):
        # The Hydra has no CAN form in this package: its block names a USB path,
        # and the only CAN block left is the carriage board's.
        out, _, _, _ = self.run_layout()
        config = self.read(out, "00_config.cfg")
        self.assertIn("[mcu Hydra]\nserial: " + HYDRA_ID, config)
        self.assertNotIn("canbus_uuid: " + HYDRA_ID, config)

    def test_the_nine_board_layout_is_gone(self):
        # One Tool-Lite per dock was removed on 2026-12-14: four Micro 4 boards
        # and one Tool-Lite on the carriage do the same job for less.
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                self.run_layout("--heater-board", "tool-lite-x9")
        self.assertNotIn("tool-lite-x9", configure.layouts.HEATER_BOARDS)

    def test_a_layout_copy_never_names_a_board_it_does_not_have(self):
        out, _, _, _ = self.run_layout("--heater-board", "micro4")
        for path in out.glob("*.cfg"):
            self.assertNotIn("Hydra", path.read_text(encoding="utf-8"),
                             "micro4 still names the Hydra in {}".format(
                                 path.name))
        self.assertIn("variable_led_layout:              'two_in_series'",
                      self.read(out, "00_config.cfg"))
        # The Micro 4 LED file is color_order GRBW, so this copy may send and
        # save the white chip; the Hydra's LEDs are GRB.
        self.assertIn("variable_led_white:              True",
                      self.read(out, "00_config.cfg"))
        out, _, _, _ = self.run_layout()
        self.assertIn("variable_led_layout:              'per_dock'",
                      self.read(out, "00_config.cfg"))
        self.assertIn("variable_led_white:               False",
                      self.read(out, "00_config.cfg"))

    def test_each_rear_board_asks_for_its_own_usb_path(self):
        out, _, _, _ = self.run_layout("--heater-board", "micro4")
        sheet = self.read(out, "BUILD_SHEET.txt")
        for name in ("HOTEND_1_2", "HOTEND_3_4", "HOTEND_5_6", "HOTEND_7_8"):
            self.assertIn("__{}_USB_ID__".format(name), sheet)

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

    def write_own(self, data):
        """A temporary --own-boards file, for the own-layout tests."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "own.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    @staticmethod
    def own_tools(board, indices):
        return [{"tool": index, "heater": "gpio{}".format(20 + index),
                 "sensor": "gpio{}".format(26 + index),
                 "fan": "gpio{}".format(10 + index)}
                for index in indices]

    def own_two_boards(self):
        return {"boards": [
            {"name": "REAR_A", "id_key": "REAR_A_USB_ID",
             "tools": self.own_tools("REAR_A", range(0, 4))},
            {"name": "REAR_B",
             "tools": self.own_tools("REAR_B", range(4, 8))},
        ]}

    def test_own_writes_the_builder_boards_and_moves_every_pin(self):
        path = self.write_own(self.own_two_boards())
        out, stdout, stderr, code = self.run_layout(
            "--heater-board", "own", "--own-boards", str(path))
        # Exit 2 is the normal end of a run that still has ID blanks; the two
        # rear boards' USB paths are blank on purpose.
        self.assertIn(code, (0, 2), stderr)
        self.assertFalse(stderr, "a good file must not warn")
        self.assertIn("__REAR_A_USB_ID__", stdout)
        config = self.read(out, "00_config.cfg")
        self.assertIn("[mcu REAR_A]", config)
        self.assertIn("[mcu REAR_B]", config)
        self.assertNotIn("[mcu Hydra]", config)
        self.assertNotIn("hydra_fan", config)
        # The own set has no addressable LED output, so no Hydra LED section
        # may survive and SET_TOOL_LED must know it has none.
        self.assertNotIn("[neopixel dock_led_t0]", config)
        self.assertIn("variable_led_layout:              'none'", config)
        tool5 = self.read(out, "tool_5.cfg")
        self.assertIn("heater_pin: REAR_B:gpio25", tool5)
        self.assertIn("sensor_pin: REAR_B:gpio31", tool5)
        self.assertIn("pin: REAR_B:gpio15", tool5)
        sheet = self.read(out, "BUILD_SHEET.txt")
        self.assertIn("your own heater boards", sheet)
        self.assertIn("REAR_A: __REAR_A_USB_ID__", sheet)
        self.assertIn("REAR_B: __REAR_B_USB_ID__", sheet)

    def test_own_names_the_tool_the_file_does_not_list(self):
        data = self.own_two_boards()
        data["boards"][1]["tools"] = [
            row for row in data["boards"][1]["tools"] if row["tool"] != 5]
        path = self.write_own(data)
        out, _, stderr, code = self.run_layout(
            "--heater-board", "own", "--own-boards", str(path))
        self.assertEqual(code, 2)
        self.assertIn("tool 5", stderr)
        self.assertFalse(out.exists(), "nothing may be written for a bad file")

    def test_own_refuses_a_tool_listed_twice(self):
        data = self.own_two_boards()
        data["boards"][1]["tools"][0]["tool"] = 0
        path = self.write_own(data)
        out, _, stderr, code = self.run_layout(
            "--heater-board", "own", "--own-boards", str(path))
        self.assertEqual(code, 2)
        self.assertIn("listed twice", stderr)
        self.assertFalse(out.exists(), "nothing may be written for a bad file")

    def test_the_power_block_matches_the_heater_and_carriage_choice(self):
        out, _, _, _ = self.run_layout()
        sheet = self.read(out, "BUILD_SHEET.txt")
        self.assertIn("Board: Pulsar3D Hydra", sheet)
        self.assertIn("Fuse: 5A time-delay", sheet)
        self.assertNotIn("Fly Micro-4", sheet)
        self.assertIn("Carriage board: Fly Tool-Lite CAN", sheet)

        out, _, _, _ = self.run_layout("--heater-board", "micro4")
        sheet = self.read(out, "BUILD_SHEET.txt")
        self.assertIn("Fuse: 7.5A or 10A per board branch", sheet)
        self.assertNotIn("exceeds 5A per board fuse", sheet)
        self.assertIn("Max simultaneous heaters: 4", sheet)
        self.assertIn("Heater budget: 200W soft / 220W hard", sheet)
        self.assertNotIn("Max simultaneous heaters: 2 at once across ALL boards", sheet)
        self.assertNotIn("Heater budget: 120W shared", sheet)

    def test_scheduler_follows_the_board_layout(self):
        out, _, _, _ = self.run_layout("--heater-board", "micro4")
        setup = self.read(out, "02_setup.cfg")
        self.assertIn("variable_max_ramping: 4", setup)
        self.assertIn("variable_max_watts: 200", setup)
        self.assertIn("variable_hard_watts: 220", setup)
        self.assertIn("W budget (two boards at a time, 7.5 A or 10 A fuse per board)",
                      setup)
        self.assertNotIn("120 W", setup)
        tool0 = self.read(out, "tool_0.cfg")
        self.assertIn("max_ramping 4", tool0)
        self.assertIn("24 V only", tool0)
        self.assertNotIn("at most TWO", tool0)
        self.assertNotIn("120 W", tool0)
        flow = self.read(out, "03_print.cfg")
        self.assertIn("200 W heater budget", flow)
        self.assertNotIn("120 W", flow)
        self.assertNotIn("120 W", self.read(out, "07_recovery.cfg"))
        for path in out.glob("*.cfg"):
            self.assertNotIn("120 W", path.read_text(encoding="utf-8"),
                             "micro4 still quotes 120 W in {}".format(path.name))
        out, _, _, _ = self.run_layout()
        setup = self.read(out, "02_setup.cfg")
        self.assertIn("variable_max_ramping: 2", setup)
        self.assertIn("variable_max_watts: 100", setup)
        self.assertIn("variable_hard_watts: 115", setup)

        path = self.write_own(self.own_two_boards())
        out, _, _, _ = self.run_layout(
            "--heater-board", "own", "--own-boards", str(path))
        sheet = self.read(out, "BUILD_SHEET.txt")
        self.assertIn("own heater board(s)", sheet)
        self.assertIn("size each board's 24V branch fuse", sheet)
        self.assertNotIn("Fly Micro-4", sheet)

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
            self.assertIn("max_ramping = 4", heat)
            self.assertIn("_TCH_TEST_ASSERT_TEMP TOOL=2 TARGET=200", heat)
            self.assertNotIn("_TCH_TEST_ASSERT_TEMP TOOL=2 TARGET=0", heat)
            config = (Path(tmp) / "micro4" / "generated" /
                      "00_config.cfg").read_text(encoding="utf-8")
            self.assertIn("[mcu HOTEND_5_6]", config)
            self.assertNotIn("canbus_uuid:", config)
            self.assertNotIn("__HOTEND", config)

    def test_hydra_heat_script_keeps_the_two_ramp_wait(self):
        with tempfile.TemporaryDirectory() as tmp:
            prepare_layouts.write_layout("hydra", Path(tmp))
            heat = (Path(tmp) / "hydra" / "heat.test").read_text(encoding="utf-8")
            self.assertIn("max_ramping = 2", heat)
            self.assertIn("_TCH_TEST_ASSERT_TEMP TOOL=2 TARGET=0", heat)
            self.assertIn("_TCH_TEST_ASSERT_QUEUE EXPECTED=1", heat)

    def test_direct_wiring_puts_the_carriage_pins_on_the_mainboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            prepare_layouts.write_layout(
                "micro4", Path(tmp),
                ["--toolhead-board", "none", "--tools", "4"],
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
        self.assertEqual(prepare_layouts.CARRIAGES, ("tool-lite", "none"))
        self.assertEqual(prepare_layouts.TOOL_COUNTS, (4, 5, 6, 7, 8))
        self.assertEqual(len(prepare_layouts.LAYOUT_DICTS), 2)
        self.assertEqual(
            len(prepare_layouts.LAYOUT_DICTS) *
            len(prepare_layouts.CARRIAGES) *
            len(prepare_layouts.TOOL_COUNTS), 20)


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
                ["--part-fans", "2", "--toolhead-board", "tool-lite"], "fans2")
            config = (Path(tmp) / "fans2" / "generated" /
                      "00_config.cfg").read_text(encoding="utf-8")
            self.assertNotIn("__PART_FAN2_PIN__", config)
            self.assertIn("[multi_pin part_fans]", config)

    def test_a_mainboard_table_does_not_fill_carriage_pins(self):
        # Klipper stops at "Pin 'PA8' is not a valid pin name on mcu
        # 'toolhead'" if a mainboard table fills a carriage board's pin.
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bundle"
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), \
                    contextlib.redirect_stderr(stderr):
                code = configure.main([
                    "--out", str(out), "--toolhead-board", "tool-lite",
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
                "hydra", Path(tmp), ["--toolhead-board", "tool-lite"], "awd",
                machine="awd-bed-mesh")
            printer = (Path(tmp) / "awd" / "printer.cfg").read_text(
                encoding="utf-8")
            self.assertIn("[stepper_x1]", printer)
            self.assertIn("[bed_mesh]", printer)
            self.assertNotIn("[quad_gantry_level]", printer)


if __name__ == "__main__":
    unittest.main()

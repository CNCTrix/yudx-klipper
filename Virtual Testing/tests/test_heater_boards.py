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


if __name__ == "__main__":
    unittest.main()

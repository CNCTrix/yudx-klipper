"""Guard the four settings faults fixed in R167 (v0.1.7-test).

Each check names the fault it would let back in, so a later edit that undoes the
fix fails here and not on a printer.
"""

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def macro_body(rel, name):
    """The gcode: body of [gcode_macro NAME], comments dropped, no next section."""
    part = read(rel).split("[gcode_macro " + name + "]", 1)[1]
    part = part.split("\n[", 1)[0]
    body = part.split("gcode:", 1)[1]
    return "\n".join(line for line in body.splitlines()
                     if not line.strip().startswith("#"))


class TheLatchMovesInRelativeE(unittest.TestCase):
    """Fault (a): an M82 slicer left E absolute, so G0 E-1.5 jumped to E = -1.5."""

    def setUp(self):
        self.body = macro_body("toolchanger/01_core.cfg", "_TOOLCHANGER_DOCK_LOAD_TOOL")

    def test_relative_e_starts_before_the_first_latch_move(self):
        self.assertIn("M83", self.body, "the latch no longer sets relative E")
        self.assertLess(self.body.index("M83"), self.body.index("G0 E-"),
                        "M83 must come before the first latch E move")

    def test_the_slicer_mode_is_restored_not_forced(self):
        # M82 must sit behind the saved mode, or every M83 (OrcaSlicer) print
        # would come out of a tool change in absolute E.
        self.assertIn("{% set latch_e_absolute = printer.gcode_move.absolute_extrude|int %}",
                      self.body)
        self.assertNotIn("\n  M82\n", self.body.replace("\r\n", "\n") + "\n",
                         "M82 is unconditional; restore the saved mode instead")
        self.assertIn("{% if latch_e_absolute == 1 %} M82 {% endif %}", self.body)


class TheDockedToolCoolsUnlessItIsNext(unittest.TestCase):
    """Fault (b): order.index(current) found the first visit of a repeated tool."""

    def setUp(self):
        self.body = macro_body("toolchanger/02_setup.cfg", "_TCH_POST_DOCK_COOL")

    def test_the_cursor_decides_the_next_tool(self):
        self.assertIn("state.order_pos", self.body,
                      "_TCH_POST_DOCK_COOL stopped reading the order_pos cursor")
        self.assertNotIn("order.index(", self.body,
                         "order.index() takes the first visit, not the cursor")


class ANinthToolGetsItsPressureAdvanceSlot(unittest.TestCase):
    """Fault (c): SET_TOOL_PA wrote pa_t8, which _TCH_PA did not declare."""

    def test_the_template_names_the_variable_to_add(self):
        text = read("optional/tool_X.cfg.example")
        self.assertIn("[gcode_macro _TCH_PA]", text)
        self.assertIn("variable_pa_t8", text)
        self.assertIn("06_maintenance.cfg", text)


class TheToolheadHallSensorSectionIsShown(unittest.TestCase):
    """Fault (d): _TOOLHEAD_CFG.has_hall_sensor: True demanded this section."""

    def test_the_example_names_the_button_section(self):
        text = read("optional/hall_sensors.cfg.example")
        self.assertIn("[gcode_button toolhead_hall_sensor]", text)
        self.assertIn("_TOOLHEAD_CFG", text)


class TheSharedToolchangerMacrosFitYudx(unittest.TestCase):
    """New macros follow the YUDX tool count, shared extruder and safety rules."""

    def test_unload_all_checks_state_and_homing_and_uses_the_tool_count(self):
        body = macro_body("toolchanger/06_maintenance.cfg", "UNLOAD_ALL")
        self.assertIn("printer.print_stats.state", body)
        self.assertIn("printing", body)
        self.assertIn("paused", body)
        self.assertIn("homed_axes", body)
        self.assertIn("params.TOOLS", body)
        self.assertIn("range(count)", body)
        self.assertIn("UNLOAD_FILAMENT TOOL=", body)
        self.assertIn("COOL_ALL", body)
        self.assertIn("PARK_TOOL", body)

    def test_toggle_filament_sensors_covers_every_configured_tool(self):
        body = macro_body("optional/filament_motion.cfg.example",
                          "TOGGLE_FILAMENT_SENSORS")
        self.assertIn("tool_count", body)
        self.assertIn("params.ENABLE", body)
        self.assertIn("SET_FILAMENT_SENSOR", body)
        self.assertIn("range(count)", body)

    def test_calibration_hooks_name_the_compatible_project_macros(self):
        xy = macro_body("optional/calibration.cfg.example", "_TCH_CALIBRATE_XY")
        for name in ("CALIBRATE_TOOL_OFFSETS", "CALIBRATE_ALL_OFFSETS",
                     "NUDGE_CALIBRATE_ALL_TOOLS_XY", "NUDGE_CALIBRATE_RING_XY",
                     "TOOLS_CALIBRATE", "NUDGE_CALIBRATE"):
            self.assertIn(name, xy)
        z = macro_body("optional/calibration.cfg.example", "_TCH_CALIBRATE_Z")
        for name in ("BEACON_CALIBRATE_ALL_TOOLS_Z", "TOOL_Z_CALIBRATE"):
            self.assertIn(name, z)


if __name__ == "__main__":
    unittest.main()

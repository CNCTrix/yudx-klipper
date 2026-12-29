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


class TheToolchangerSettingsAreVariables(unittest.TestCase):
    """New settings keep their defaults and are named, not hidden in bodies."""

    def test_hotend_fan_watcher_uses_the_fan_variables(self):
        text = read("toolchanger/00_config.cfg")
        for name in ("hotend_fan_on_temp", "hotend_fan_off_temp",
                     "hotend_fan_poll"):
            self.assertIn("variable_{}:".format(name), text)
        part = text.split("[delayed_gcode _TCH_HOTEND_FAN_TICK]", 1)[1].split("\n[", 1)[0]
        self.assertIn("cfg.hotend_fan_on_temp|float", part)
        self.assertIn("cfg.hotend_fan_off_temp|float", part)
        self.assertIn("cfg.hotend_fan_poll|float", part)
        self.assertNotIn("temp > 50.0", part)

    def test_end_print_park_defaults_are_variables(self):
        body = macro_body("toolchanger/03_print.cfg", "END_PRINT")
        self.assertIn("params.X|default(cfg.park_x)", body)
        self.assertIn("params.Y|default(cfg.park_y)", body)
        self.assertIn("params.Z|default(cfg.park_z)", body)
        text = read("toolchanger/00_config.cfg")
        for name in ("park_x", "park_y", "park_z"):
            self.assertIn("variable_{}:".format(name), text)

    def test_heat_scheduler_ramp_band_is_a_variable(self):
        text = read("toolchanger/02_setup.cfg")
        self.assertIn("variable_ramp_band: 5", text)
        tick = text.split("[delayed_gcode _TCH_HEAT_TICK]", 1)[1].split("\n[", 1)[0]
        self.assertIn("s.ramp_band|float", tick)
        self.assertNotIn("target - 5", tick)
        status = macro_body("toolchanger/02_setup.cfg", "HEAT_STATUS")
        self.assertIn("s.ramp_band|float", status)
        self.assertNotIn("target - 5", status)

    def test_clear_tool_spool_checks_the_tool_number(self):
        body = macro_body("toolchanger/02_setup.cfg", "CLEAR_TOOL_SPOOL")
        self.assertIn("cfg.tool_count", body)
        self.assertIn("CLEAR_TOOL_SPOOL: TOOL must be 0..", body)
        self.assertIn("SET_GCODE_VARIABLE MACRO=T{ t } VARIABLE=spool_id",
                      body)

    def test_set_tool_led_checks_the_tool_number(self):
        body = macro_body("toolchanger/06_maintenance.cfg", "SET_TOOL_LED")
        self.assertIn("t >= cfg.tool_count|int", body)
        self.assertIn("SET_TOOL_LED: TOOL must be 0..", body)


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


class StartPrintNeedsAnEmptyToolhead(unittest.TestCase):
    """Z homing, QGL/Z tilt and mesh use the Omron, which sits above the nozzle."""

    def setUp(self):
        self.body = macro_body("toolchanger/03_print.cfg", "START_PRINT")

    def test_the_mounted_tool_check_comes_before_heat_and_motion(self):
        guard = self.body.index("current_tool_id")
        self.assertIn("mounted >= 0", self.body)
        for command in ("M140", "G28", "QUAD_GANTRY_LEVEL", "Z_TILT_ADJUST",
                        "BED_MESH_CALIBRATE", "BED_CALIBRATION",
                        "SCHEDULE_HEAT"):
            self.assertLess(guard, self.body.index(command),
                            "START_PRINT must refuse a mounted tool before " + command)

    def test_the_error_names_the_ways_to_clear_it(self):
        guard = self.body[self.body.index("current_tool_id"):]
        for phrase in ("is mounted", "no hotend loaded", "PARK_TOOL",
                       "RESET_TOOL_STATE"):
            self.assertIn(phrase, guard)


class ProbeCommandsNeedAnEmptyToolhead(unittest.TestCase):
    """Wrapping Klipper's probe commands stops probing with a tool mounted."""

    WRAPPED = (("PROBE", "_TCH_BASE_PROBE"),
               ("PROBE_CALIBRATE", "_TCH_BASE_PROBE_CALIBRATE"),
               ("PROBE_ACCURACY", "_TCH_BASE_PROBE_ACCURACY"))

    def test_each_probe_command_is_wrapped_and_guarded(self):
        text = read("toolchanger/09_guards.cfg")
        for macro, base in self.WRAPPED:
            part = text.split("[gcode_macro " + macro + "]", 1)[1]
            part = part.split("\n[", 1)[0]
            self.assertIn("rename_existing: " + base, part)
            self.assertIn("_TCH_GUARD_NO_TOOL COMMAND=" + macro, part)
            self.assertIn(base + " {rawparams}", part)
            self.assertLess(part.index("_TCH_GUARD_NO_TOOL"),
                            part.index(base + " {rawparams}"),
                            macro + " must guard before the original command")

    def test_the_guard_refuses_a_mounted_tool_and_names_the_fix(self):
        body = macro_body("toolchanger/09_guards.cfg", "_TCH_GUARD_NO_TOOL")
        for phrase in ("printer.save_variables.variables.current_tool_id",
                       "mounted >= 0", "action_raise_error",
                       "PARK_TOOL", "RESET_TOOL_STATE"):
            self.assertIn(phrase, body)

    def test_the_probe_guard_is_in_the_wildcard_folder(self):
        text = read("toolchanger/00_config.cfg")
        self.assertIn("09_guards.cfg", text)
        self.assertIn("09_guards.cfg", read("docs/files.md"))
        self.assertIn("09_guards.cfg", read("docs/macros.md"))


class LevelingAndMeshCommandsCanBeGuarded(unittest.TestCase):
    """BBox-Launchpad's wider guard set is opt-in because the commands vary."""

    WRAPPED = (("QUAD_GANTRY_LEVEL", "_TCH_BASE_QUAD_GANTRY_LEVEL"),
               ("Z_TILT_ADJUST", "_TCH_BASE_Z_TILT_ADJUST"),
               ("SCREWS_TILT_CALCULATE", "_TCH_BASE_SCREWS_TILT_CALCULATE"),
               ("BED_MESH_CALIBRATE", "_TCH_BASE_BED_MESH_CALIBRATE"))

    def test_each_leveling_command_is_wrapped_and_guarded(self):
        text = read("optional/level_guards.cfg.example")
        for macro, base in self.WRAPPED:
            part = text.split("[gcode_macro " + macro + "]", 1)[1]
            part = part.split("\n[", 1)[0]
            self.assertIn("rename_existing: " + base, part)
            if macro == "BED_MESH_CALIBRATE":
                guard = "_TCH_LEVEL_GUARD"
            else:
                guard = "_TCH_GUARD_NO_TOOL COMMAND=" + macro
            self.assertIn(guard, part)
            self.assertIn(base + " {rawparams}", part)
            self.assertLess(part.index(guard),
                            part.index(base + " {rawparams}"),
                            macro + " must guard before the original command")

    def test_the_example_points_at_the_always_on_guards(self):
        text = read("optional/level_guards.cfg.example")
        self.assertIn("09_guards.cfg", text)
        self.assertIn("_TCH_GUARD_NO_TOOL", read("toolchanger/09_guards.cfg"))
        self.assertIn("level_guards.cfg.example", read("toolchanger/09_guards.cfg"))
        self.assertIn("level_guards.cfg.example", read("docs/files.md"))
        self.assertIn("level_guards.cfg.example", read("docs/references.md"))

    def test_the_mesh_guard_parks_a_mounted_tool_by_default(self):
        text = read("optional/level_guards.cfg.example")
        self.assertIn("[gcode_macro _TCH_LEVEL_GUARD]", text)
        self.assertIn("variable_park_before_mesh: True", text)
        part = text.split("[gcode_macro BED_MESH_CALIBRATE]", 1)[1]
        self.assertIn("_TCH_LEVEL_GUARD", part)
        self.assertNotIn("_TCH_GUARD_NO_TOOL", part,
                         "BED_MESH_CALIBRATE must use the park-or-refuse guard")
        body = macro_body("optional/level_guards.cfg.example",
                          "_TCH_LEVEL_GUARD")
        for phrase in ("homed_axes", "PARK_TOOL", "RESET_TOOL_STATE",
                       "_TCH_GUARD_NO_TOOL", "park_before_mesh"):
            self.assertIn(phrase, body)


class PrintPickupUsesALittleLessUnretract(unittest.TestCase):
    """BBox-Launchpad cuts oozing by shortening the load unretract in a print."""

    def setUp(self):
        self.body = macro_body("toolchanger/01_core.cfg",
                               "_TOOLCHANGER_DOCK_LOAD_TOOL")

    def test_default_is_one_millimetre_and_glossary_names_it(self):
        self.assertIn("variable_print_unretract_short:   1.0",
                      read("toolchanger/00_config.cfg"))
        self.assertIn("variable_print_unretract_short", read("docs/glossary.md"))

    def test_the_reduced_close_applies_only_to_a_print_pickup(self):
        self.assertIn("config.print_unretract_short", self.body)
        self.assertIn("printer['gcode_macro _TCH_PRINT_STATE'].printing", self.body)
        self.assertIn("printer.print_stats.state in ('printing', 'paused')",
                      self.body)
        self.assertIn("close_dist = close_dist - print_short", self.body)
        self.assertIn("if docking == 0 %} G0 E{close_dist}", self.body)
        self.assertIn("if docking == 1 %} G0 E{config.extruder_close_dist}",
                      self.body)
        self.assertIn("if docking == 0 %} G0 E-{config.extruder_open_dist}",
                      self.body)


class EveryToolKeepsTheExtrusionCrossSectionCap(unittest.TestCase):
    """BBox-Launchpad sets 5.0 mm2 on every tool; our tool files keep it."""

    def test_each_tool_file_sets_five_square_millimetres(self):
        paths = ["toolchanger/tool_{}.cfg".format(n) for n in range(8)]
        paths.append("optional/tool_X.cfg.example")
        for rel in paths:
            self.assertIn("\nmax_extrude_cross_section: 5.0\n", read(rel),
                          rel + " lost the extrusion cross-section cap")


class OneDockCanBeRepeated(unittest.TestCase):
    """BBox-Launchpad's single-tool dock test, as a macro-only TEST_TOOL."""

    def test_test_tool_checks_state_and_homing_and_round_trips_one_tool(self):
        body = macro_body("toolchanger/05_test.cfg", "TEST_TOOL")
        for phrase in ("params.TOOL", "params.COUNT", "print_stats.state",
                       "homed_axes", "PARK_TOOL", "T{ t }"):
            self.assertIn(phrase, body)
        self.assertIn("TEST_TOOL TOOL=n [COUNT=1]", read("toolchanger/02_setup.cfg"))
        self.assertIn("TEST_TOOL TOOL=n [COUNT=1]", read("docs/macros.md"))


if __name__ == "__main__":
    unittest.main()

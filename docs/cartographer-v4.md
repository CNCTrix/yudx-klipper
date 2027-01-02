# Cartographer V4 eddy probe (optional Z probe)

This is an option for the Z probe. It replaces the YUDX Omron D2F-01
microswitch with a Cartographer V4 eddy probe. It applies to a build with the
Mellow Fly Tool-Lite CAN on the carriage.

The V4 is a CAN node on the **same CAN bus as the Tool-Lite**. It takes its
5 V from the Tool-Lite `Probe/servo/BLTouch` header. It joins the CAN pair that
is already in the umbilical, so no extra wire runs to the host.

> **Not shipped in the defaults, and not tested on a printer.** The shipped
> configs and macros use the Omron. You edit `toolchanger/00_config.cfg` and
> `toolchanger/09_guards.cfg`, and you add the probe sections to `printer.cfg`.
>
> **5 V only.** The Cartographer V4 runs on 5 V. 24 V destroys it. Never use the
> 24 V `Probe` header or the 24 V KF pins for it.

## 1. Wiring

```text
UTOC-1 KF128 #2 ── 4-wire umbilical ──> Tool-Lite KF
  VCC (+24 V) ──> VCC / VIN+
  GND         ──> GND / VIN-
  CAN_H       ──> OUT/H  ──┬──> Cartographer V4 yellow (CAN_H)
  CAN_L       ──> IN/L   ──┴──> Cartographer V4 white  (CAN_L)

Tool-Lite Probe/servo/BLTouch 5-pin header
  5 V   ──> Cartographer V4 red   (5 V only)
  GND   ──> Cartographer V4 black (GND)
  io7   ──> not used (servo signal)
  io22  ──> not used (sensor signal; the Omron is removed)
```

- **Parallel, not series.** The V4 `CAN_H` joins the Tool-Lite `OUT/H`; the V4
  `CAN_L` joins the Tool-Lite `IN/L`. These are the same two wires that come
  from the UTOC-1 `KF128 #2` (or the mainboard CAN port). Keep the V4 CAN leads
  short, and put a twist in the yellow/white pair about every 24 mm.
- **5 V from the BLTouch header.** The header has 5 V, GND and the two signals
  (`io7`, `io22`). With the Omron gone, only the 5 V and GND pins are used. Check
  the pin order on the board silkscreen and Mellow's pinout diagram.
- **Terminators stay as they are.** The UTOC-1 has a fixed 120 Ω terminator and
  the Tool-Lite has its own 120 Ω. That is the two ends of the bus. Leave the
  V4 terminator off (it is off by default). With power off, measure about **60 Ω**
  across CAN_H and CAN_L. About 40 Ω means three terminators; disable one.
- **USB is the other way.** The V4 ships with USB firmware and can run on a USB
  cable to the host instead of CAN. That needs a USB run in the umbilical and
  is not covered here.

## 2. Flash the V4 to CAN over USB (do this first)

The V4 ships with USB firmware. You switch it to CAN firmware while it is
plugged into the printer host by USB. These commands run on the **printer host
over SSH** (for example the Raspberry Pi 5). Do not connect the probe to CAN
while it is flashing.

Clone the Cartographer firmware folder once (skip if `~/cartographer_firmware`
already exists):

```bash
git clone https://github.com/Cartographer3D/cartographer_firmware.git ~/cartographer_firmware
```

Plug the V4 into the host by USB. Go to the folder:

```bash
cd ~/cartographer_firmware
```

Start the switch script:

```bash
./fw_update.sh --switch-to-can
```

Answer the questions:

1. Confirm the probe is a **V4**.
2. CAN speed: **1** (1,000,000 baud). It must match `can0` in
   [Host setup](host-setup.md).
3. CAN interface: **`can0`** (press Enter).
4. Firmware version: the latest offered.
5. Build: **Full** (the Pi 5 has enough CPU; Lite is for low-power hosts).
6. Confirm the switch.

Keep the USB cable connected until the script says it is done. Then unplug USB
and wire the probe for CAN as in section 1. Later firmware updates go over CAN
with `./fw_update.sh --update`.

## 3. Install the Klipper plugin

The Cartographer needs its Klipper plugin. It requires Klipper 0.13 or later (or
Kalico). This command runs on the **printer host over SSH** and assumes Klipper
is in `~/klipper` and the Python environment is `~/klippy-env` (as with KIAUH
and MainsailOS):

```bash
curl -s -L https://raw.githubusercontent.com/Cartographer3D/cartographer3d-plugin/refs/heads/main/scripts/install.sh | bash -s -- --klipper ~/klipper --klippy-env ~/klippy-env
```

To let Mainsail/Fluidd update the plugin and the firmware folder, add the
`[update_manager]` sections from Cartographer's
[Klipper Setup](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/software-configuration/klipper-setup/)
page to `moonraker.conf`.

## 4. Find the probe UUID

Power the printer, then stop Klipper on the printer host and scan the bus:

```bash
sudo systemctl stop klipper
```

```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```

You must see **two** UUIDs: the Tool-Lite (`toolhead`) and the Cartographer
(`cartographer`). Write the Cartographer UUID down. `canbus_query.py` lists only
boards that are not yet in `printer.cfg`, so the probe drops off the list after
you enter its UUID.

## 5. Edit the configs

### `toolchanger/00_config.cfg`

Comment out the whole `[probe]` block (the header and every line below it,
including `pin`, `z_offset` and the `samples_*` lines). The Omron is gone, and
the Cartographer plugin registers the `probe` object itself.

### `toolchanger/09_guards.cfg`

Comment out the whole `[gcode_macro PROBE_CALIBRATE]` block. The plugin
overrides `PROBE`, `PROBE_ACCURACY` and `QUERY_PROBE`, but it does not register
`PROBE_CALIBRATE` when there is no `[probe]` section. Klipper stops at startup
with `Existing command PROBE_CALIBRATE not found` if the wrapper stays.

The `PROBE` and `PROBE_ACCURACY` wrappers can stay: they still refuse while a
tool is mounted. Optional: change the error text in `_TCH_GUARD_NO_TOOL`, which
names the Omron button, not the probe coil.

### `printer.cfg`

The printer's Z must use the probe as its endstop:

```ini
[stepper_z]
endstop_pin: probe:z_virtual_endstop
homing_retract_dist: 0
position_min: -5
```

The Cartographer must home Z near the centre of the bed. If the printer has no
centre homing yet, add (or keep the existing) centre position:

```ini
[safe_z_home]
home_xy_position: 150, 150
```

Set `150, 150` to the centre of your bed.

Add the probe connection and section:

```ini
[mcu cartographer]
canbus_uuid: <probe UUID>

[cartographer]
mcu: cartographer
x_offset: <mm>
y_offset: <mm>
verbose: no
```

`x_offset` and `y_offset` are the distance from the T0 nozzle tip to the centre
of the probe coil. Measure them on your toolhead; do not copy a default.

Add the accelerometer for your V4 board version. Use **only** the block that
matches your probe: the wrong `cs_pin` causes an endless boot loop.

```ini
# Cartographer V4.0 and V4.1 (ADXL345)
[adxl345]
cs_pin: cartographer:PA0
spi_bus: spi1
```

```ini
# Cartographer V4.2 (LIS2DW, firmware 6.3.0 or later)
[lis2dw]
i2c_mcu: cartographer
i2c_bus: i2c1_PA13_PA14
i2c_address: 25
```

Add the probe temperature sensor:

```ini
[temperature_sensor cartographer]
sensor_type: temperature_mcu
sensor_mcu: cartographer
min_temp: 5
max_temp: 105
```

Optional, from Cartographer's Klipper Setup page: tune the mesh for the scan
probe, for example `zero_reference_position` at the bed centre, `speed: 300`,
`horizontal_move_z: 3`, `probe_count: 20, 20`, `adaptive_margin: 10` and
`mesh_pps: 0, 0` in `[bed_mesh]`.

**Using `CNCTrix/yudx-klipper-config-gen` (Step 4 Option B):** pick Cartographer
as the Z probe (`--probe cartographer`) with endstop XY homing. The generated
`printer.cfg` has `[cartographer]` and an `[mcu cartographer]` with a `serial:`
line. Replace `serial:` with `canbus_uuid: <probe UUID>`, and add the
accelerometer and temperature sensor blocks above. Set the measured offsets.

## 6. Calibrate and test

Follow Cartographer's own calibration pages for
[scan calibration](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/software-configuration/scan-calibration/),
[touch calibration](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/software-configuration/touch-calibration/)
and [Z offset](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/software-configuration/z-offset/).
For the Z offset, with T0 as the nozzle reference:

```gcode
CARTOGRAPHER_CALIBRATE METHOD=manual
```

Then save it:

```gcode
SAVE_CONFIG
```

Keep the YUDX rules:

- Park the tool with `PARK_TOOL` before Z homing, `QUAD_GANTRY_LEVEL` /
  `Z_TILT_ADJUST` and `BED_MESH_CALIBRATE`. `START_PRINT` still refuses to start
  while a tool is mounted.
- Per-tool nozzle offsets still come from the sexball method and
  `SAVE_TOOL_OFFSET` ([offset calibration](offset-calibration.md)).
- Probing with a tool mounted is outside this package. The package macros and
  guards are written for probing with no tool.

After `FIRMWARE_RESTART`, check that `Config Check [OK]` shows and `QUERY_PROBE`
answers. Then home and run a bed mesh with no tool mounted.

Cartographer pages:
[Klipper Setup](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/software-configuration/klipper-setup/),
[V4 — Switching from USB to CAN](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/v4-switching-from-usb-to-can/),
[CAN Termination](https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/probe-installation/can-termination/).
Tool-Lite pinout: [FLY Docs](https://docs.3dmellow.com/en/docs/ProductDoc/ToolBoard/tool-lite/tool-lite-can/pin).

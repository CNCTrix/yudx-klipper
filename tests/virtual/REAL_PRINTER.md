# Integration test with an existing printer config

This is the third virtual test. The first two check the package in isolation;
this one answers: **"what happens when we add this repo to a printer that
already has a working Klipper config?"**

Any existing Klipper machine works for this — a Voron, a Tronxy, a factory
printer that has been converted, or an SV08 running on a Pi 5. Those names are
just examples of **a host plus an existing set of config files**. The procedure
below is the same for all of them.

To get started quickly, three ready-made snapshots are included in
[`examples/`](examples/SOURCES.md): Voron 2.4, Voron Trident and SV08. They are
test fixtures only, not production configs and not the latest upstream files —
re-fetch them if you need current versions. Copy one folder into
`real_host/` to try the procedure below without supplying your own config.

## What it tests

| Tested | Not tested |
|---|---|
| Duplicate sections between your config and the package | Real motion, heating or endstops |
| Duplicate `T0`–`T7` / `START_PRINT` / `END_PRINT` macros | Real pin electrical behaviour |
| Missing sections our config check expects | CAN bus, wiring, fuse limits |
| Whether our package can be included alongside your motion config | Real tool-change timing and mechanics |
| Pin names that exist in your MCU's dictionary | Third-party plugin runtime behaviour |

## 1. Copy your existing config into the test folder

Make a **copy** — never edit the config on your real machine during this test.

```
tests/virtual/real_host/
    printer.cfg
    ...all files that printer.cfg includes...
```

The SV08/Pi 5 case is simply one concrete example of such a folder.

## 2. Find the conflicts

From the repo root:

```bash
python tests/virtual/check_conflicts.py tests/virtual/real_host
```

The script reports section names and macro names that both your config and
`toolchanger/` define. It edits nothing. Typical removals from your copy:

- `[extruder]` and any `[extruder1]`…`[extruder7]`
- `[fan]`, `[fan_generic hotend_fan]`, dock fans
- `[probe]`
- `[save_variables]`
- `[verify_heater extruder...]`
- `START_PRINT`, `END_PRINT`, `T0`–`T7`
- `PAUSE`, `RESUME`, `CANCEL_PRINT`, `CLEAR_PAUSE` if using our recovery file
- any `[mcu Hydra]` or `[mcu toolhead]` you may already have added

Keep the motion side: `[mcu]` for your mainboard, `[printer]`, steppers,
TMC drivers, bed heater, endstops, QGL/Z-tilt, `[virtual_sdcard]`,
`[pause_resume]`, `[respond]`, and so on.

Third-party modules (timelapse plugins, cameras, custom UI macros) may need
their Klipper extras installed in the test environment. If they cause errors,
remove their sections from the copy for this test — they are not part of the
YUDX package.

## 3. Point the copy at our generated files

At the end of `real_host/printer.cfg`, add:

```ini
[include ../generated/*.cfg]
```

Generate those files first with:

```bash
python tests/virtual/prepare.py
```

## 4. Generate a dictionary for your mainboard

The example in `README.md` uses an STM32F103 mainboard. If your real machine
uses a different MCU, run `make menuconfig` in the Klipper source, select that
architecture/processor, `make`, and copy `out/klipper.dict` into
`tests/virtual/dict/` under a name you choose, for example `mainboard.dict`.

The Hydra and toolhead dictionaries are still `stm32f446.dict` and
`rp2040.dict` as in the other tests. No dictionary is needed for the host
computer.

For the bundled examples: the two Voron configs use an STM32F446 Octopus, so
their `[mcu]` can use `stm32f446.dict`. The SV08 snapshot still shows the
**stock** machine's two STM32F103 MCUs (`[mcu]` and `[mcu extra_mcu]`), but the
YUDX conversion **removes the factory toolhead board**: delete `[mcu extra_mcu]`
and every `extra_mcu:` pin reference that belonged to it (extruder, fans,
probe, sensor, TMC UART). The remaining mainboard is `[mcu]` with the
`stm32f103.dict` dictionary.

Final MCU count for a converted machine:

- **Direct wiring to the mainboard:** mainboard `[mcu]` + Hydra `[mcu Hydra]` — two MCUs.
- **With the Mellow Fly Lite:** add `[mcu toolhead]` — three MCUs.

There is no `extra_mcu` in either case.

## 5. Create a test script and run it

Copy `yudx.test` to `real_host/yudx.test` and change its first dictionary line:

```
DICTIONARY mainboard.dict Hydra=stm32f446.dict toolhead=rp2040.dict
CONFIG printer.cfg
```

For direct wiring without a Fly Lite, drop `toolhead=rp2040.dict` and delete
`[mcu toolhead]` from the config copy.

Then:

```bash
cd ~/klipper
~/klippy-env/bin/python scripts/test_klippy.py \
    -d ~/yudx-klipper/tests/virtual/dict \
    ~/yudx-klipper/tests/virtual/real_host/yudx.test -v
```

`All 1 test cases passed` means our package loads cleanly on top of your
existing motion configuration. Errors point to the conflicting line.

## Why this is worth doing before sharing the repo

This is the test that most closely resembles what a user will do: take a
working printer, remove the stock extruder/macros, drop in `toolchanger/`, and
restart Klipper. It catches the class of problem that shows up in Mainsail or
Fluidd as "Klipper has encountered an error" before anyone touches hardware.

It still does not prove the machine prints. Docking, offsets, heating, the
power budget and extrusion calibration need a real printer — see the main
README's commissioning steps.

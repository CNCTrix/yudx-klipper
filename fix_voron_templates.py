#!/usr/bin/env python3
"""Fill in template values in Voron 2.4 configs so Klipper can load them."""
import pathlib
import re

BOARDS = ['kraken', 'm8p', 'octopus', 'skr13', 'skr14', 'spider']

for b in BOARDS:
    p = pathlib.Path(f'Virtual Testing/examples/voron2_{b}/printer.cfg')
    if not p.exists():
        print(f'SKIP: {b} - file not found')
        continue

    text = p.read_text(encoding='utf-8')
    original = text

    if b == 'octopus':
        # Uncomment extruder heater_pin (Octopus 1.0/1.1: PA2)
        text = text.replace(
            '#heater_pin: PA2\n## Octopus PRO 1.1\n#heater_pin: PA0',
            'heater_pin: PA2\n## Octopus PRO 1.1\n#heater_pin: PA0'
        )
        # Uncomment bed heater_pin (Octopus 1.0/1.1: PA3)
        text = text.replace(
            '#heater_pin: PA3\n## Other wiring guides may use BED_OUT to control the SSR. Uncomment the following line for those cases\n#heater_pin: PA1',
            'heater_pin: PA3\n## Other wiring guides may use BED_OUT to control the SSR. Uncomment the following line for those cases\n#heater_pin: PA1'
        )
        # Uncomment Z position_max for 300mm build (260)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and i > 140 and i < 165:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    elif b == 'kraken':
        # Uncomment Z position_max for 300mm build (260)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and i > 150 and i < 170:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    elif b == 'm8p':
        # Fix duplicate ADC_TEMPERATURE: comment out temperature_host sensor_type
        text = text.replace(
            'sensor_type: temperature_host',
            '#sensor_type: temperature_host  # disabled to avoid duplicate ADC_TEMPERATURE pin'
        )
        # Uncomment Z position_max for 300mm build (290)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 290' and i > 130 and i < 145:
                lines[i] = 'position_max: 290'
                break
        text = '\n'.join(lines)

    elif b == 'spider':
        # Uncomment Z position_max for 300mm build (260)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and i > 130 and i < 145:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    if text != original:
        p.write_text(text, encoding='utf-8')
        print(f'Fixed: {b}')
    else:
        print(f'No changes needed: {b}')

print('Done.')

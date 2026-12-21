#!/usr/bin/env python3>
"""Add sensor_type to heater_bed for all Voron configs."""
import pathlib

BOARDS = ['kraken', 'm8p', 'octopus', 'skr13', 'skr14', 'spider']

for b in BOARDS:
    p = pathlib.Path(f'Virtual Testing/examples/voron2_{b}/printer.cfg')
    if not p.exists():
        print(f'SKIP: {b} - file not found')
        continue

    lines = p.read_text(encoding='utf-8').splitlines()
    new_lines = []
    changes = 0
    in_heater_bed = False

    for line in lines:
        if line.strip() == '[heater_bed]':
            in_heater_bed = True
            new_lines.append(line)
        elif in_heater_bed:
            if line.strip().startswith('['):
                in_heater_bed = False
                new_lines.append(line)
            elif line.strip().startswith('#sensor_type:'):
                # Replace with temperature_mcu
                new_lines.append('sensor_type: temperature_mcu')
                changes += 1
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)

    text = '\n'.join(new_lines)
    if changes > 0:
        p.write_text(text, encoding='utf-8')
        print(f'Fixed: {b} ({changes} heater_bed sensor_type)')
    else:
        print(f'No heater_bed changes: {b}')

print('Done.')

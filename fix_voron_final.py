#!/usr/bin/env python3
"""Final fix for remaining Voron 2.4 template issues."""
import pathlib

BOARDS = ['kraken', 'm8p', 'octopus', 'spider']

for b in BOARDS:
    p = pathlib.Path(f'Virtual Testing/examples/voron2_{b}/printer.cfg')
    if not p.exists():
        print(f'SKIP: {b} - file not found')
        continue

    text = p.read_text(encoding='utf-8')
    original = text

    if b == 'octopus':
        # Uncomment bed heater_pin PA3 (simple line-by-line replace)
        text = text.replace('#heater_pin: PA3', 'heater_pin: PA3')
        # Uncomment Z position_max for 300mm
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and 140 < i < 165:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    elif b == 'kraken':
        # Uncomment bed heater_pin PF7
        text = text.replace('#heater_pin: PF7', 'heater_pin: PF7')
        # Uncomment Z position_max for 300mm
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and 150 < i < 170:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    elif b == 'spider':
        # Uncomment points for 300mm build in quad_gantry_level
        text = text.replace(
            '#points:\n#   50,25\n#   50,225\n#   250,225\n#   250,25',
            'points:\n  50,25\n  50,225\n  250,225\n  250,25'
        )
        # Uncomment Z position_max for 300mm
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and 130 < i < 145:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    if text != original:
        p.write_text(text, encoding='utf-8')
        print(f'Fixed: {b}')
    else:
        print(f'No changes needed: {b}')

print('Done.')

#!/usr/bin/env python3
"""Final fix for all remaining Voron 2.4 template issues."""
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
        # Uncomment bed heater_pin PA3
        text = text.replace('#heater_pin: PA3', 'heater_pin: PA3')
        # Uncomment Z position_max for 300mm
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and 140 < i < 165:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)
        # Uncomment probe points for 300mm build in quad_gantry_level
        text = text.replace(
            '#points:\n#   50,25\n#   50,275\n#   250,275\n#   250,25',
            'points:\n  50,25\n  50,275\n  250,275\n  250,25'
        )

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
        # Uncomment probe points for 300mm build in quad_gantry_level
        text = text.replace(
            '#points:\n#   50,25\n#   50,175\n#   200,175\n#   200,25',
            'points:\n  50,25\n  50,175\n  200,175\n  200,25'
        )

    elif b == 'm8p':
        # Remove the empty [temperature_sensor SoC] section
        lines = text.splitlines()
        new_lines = []
        skip_section = False
        for i, line in enumerate(lines):
            if line.strip() == '[temperature_sensor SoC]':
                skip_section = True
                continue
            if skip_section:
                if line.strip().startswith('['):
                    skip_section = False
                    new_lines.append(line)
                elif line.strip() == '' or line.startswith('#') or line.startswith('##'):
                    continue
                else:
                    skip_section = False
                    new_lines.append(line)
            else:
                new_lines.append(line)
        text = '\n'.join(new_lines)
        # Change extruder sensor_type from temperature_mcu to temperature_host
        # (heater_bed keeps temperature_mcu, extruder uses temperature_host to avoid ADC_TEMPERATURE conflict)
        lines = text.splitlines()
        in_extruder = False
        for i, line in enumerate(lines):
            if line.strip() == '[extruder]':
                in_extruder = True
            if in_extruder and 'sensor_type: temperature_mcu' in line:
                lines[i] = 'sensor_type: temperature_host'
                break
            if in_extruder and line.strip().startswith('[') and line.strip() != '[extruder]':
                in_extruder = False
        text = '\n'.join(lines)
        # Uncomment Z position_max for 300mm (290)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 290' and 130 < i < 145:
                lines[i] = 'position_max: 290'
                break
        text = '\n'.join(lines)

    elif b == 'spider':
        # Uncomment probe points for 300mm build in quad_gantry_level
        text = text.replace(
            '#points:\n#   50,25\n#   50,225\n#   250,225\n#   250,25',
            'points:\n  50,25\n  50,225\n  250,225\n  250,25'
        )
        # Uncomment gantry_corners for 300mm build
        text = text.replace(
            '#gantry_corners:\n#   -60,-10\n#   360,370',
            'gantry_corners:\n  -60,-10\n  360,370'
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

#!/usr/bin/env python3
"""Fix remaining template issues in Voron 2.4 configs."""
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
        # Uncomment bed heater_pin PA3 (Octopus 1.0/1.1 SSR pin)
        text = text.replace(
            '#heater_pin: PA3\n## Other wiring guides may use BED_OUT to control the SSR. Uncomment the following line for those cases\n#heater_pin: PA1',
            'heater_pin: PA3\n## Other wiring guides may use BED_OUT to control the SSR. Uncomment the following line for those cases\n#heater_pin: PA1'
        )
        # Uncomment Z position_max for 300mm
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and 140 < i < 165:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    elif b == 'kraken':
        # Find heater_bed section and uncomment heater_pin
        lines = text.splitlines()
        in_bed = False
        for i, line in enumerate(lines):
            if '[heater_bed]' in line:
                in_bed = True
            if in_bed and '#heater_pin: PF7' in line:
                lines[i] = 'heater_pin: PF7'
                break
            if in_bed and line.strip().startswith('[') and '[heater_bed]' not in line:
                in_bed = False
        text = '\n'.join(lines)
        # Uncomment Z position_max for 300mm
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 260' and 150 < i < 170:
                lines[i] = 'position_max: 260'
                break
        text = '\n'.join(lines)

    elif b == 'm8p':
        # Remove the empty [temperature_sensor SoC] section (lines 30-31)
        lines = text.splitlines()
        new_lines = []
        skip_section = False
        for i, line in enumerate(lines):
            if line.strip() == '[temperature_sensor SoC]':
                skip_section = True
                continue
            if skip_section:
                if line.strip().startswith('[') and line.strip() != '[temperature_sensor SoC]':
                    skip_section = False
                    new_lines.append(line)
                elif line.strip() == '' or line.startswith('##') or line.startswith('#'):
                    continue  # skip blank and comment lines in this section
                else:
                    skip_section = False
                    new_lines.append(line)
            else:
                new_lines.append(line)
        text = '\n'.join(new_lines)
        # Uncomment Z position_max for 300mm (290)
        lines = text.splitlines()
        for i, line in enumerate(lines):
            if line.strip() == '#position_max: 290' and 130 < i < 145:
                lines[i] = 'position_max: 290'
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

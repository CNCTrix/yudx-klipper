#!/usr/bin/env python3
"""Correctly fix all Voron 2.4 configs for Klippy virtual testing."""
import pathlib

POINTS_300MM = ['  50,25', '  50,225', '  250,225', '  250,25']

BOARDS = ['kraken', 'm8p', 'octopus', 'skr13', 'skr14', 'spider']

for b in BOARDS:
    p = pathlib.Path(f'Virtual Testing/examples/voron2_{b}/printer.cfg')
    if not p.exists():
        print(f'SKIP: {b} - file not found')
        continue

    lines = p.read_text(encoding='utf-8').splitlines()
    new_lines = []
    changes = 0

    i = 0
    while i < len(lines):
        line = lines[i]

        # --- Fix quad_gantry_level: uncomment 300mm gantry_corners and points ---
        if line.strip() == '[quad_gantry_level]':
            new_lines.append(line)
            i += 1
            # Read until next section
            qgl_lines = []
            while i < len(lines) and not (lines[i].strip().startswith('[') and lines[i].strip() != '[quad_gantry_level]'):
                qgl_lines.append(lines[i])
                i += 1
            # Process the quad_gantry_level section content
            in_300mm = False
            in_points = False
            point_count = 0
            for ql in qgl_lines:
                if 'Gantry Corners for 300mm Build' in ql:
                    in_300mm = True
                    new_lines.append(ql)
                elif in_300mm and ql.strip() == '#gantry_corners:':
                    new_lines.append('gantry_corners:')
                    changes += 1
                elif in_300mm and ql.strip() == '#   -60,-10':
                    new_lines.append('  -60,-10')
                    changes += 1
                elif in_300mm and ql.strip() == '#   360,370':
                    new_lines.append('  360,370')
                    changes += 1
                elif in_300mm and ql.strip() == '#points:':
                    new_lines.append('points:')
                    in_points = True
                    changes += 1
                elif in_300mm and in_points and ql.strip().startswith('#   ') and point_count < 4:
                    cv = ql.strip().lstrip('#').strip()
                    if ',' in cv:
                        new_lines.append(POINTS_300MM[point_count])
                        point_count += 1
                        changes += 1
                    else:
                        new_lines.append(ql)
                elif in_300mm and in_points and ql.strip() == '':
                    in_points = False
                    new_lines.append(ql)
                else:
                    new_lines.append(ql)
            continue

        # --- Fix stepper_x/y/z: uncomment position_endstop: 300 and position_max ---
        if line.strip() in ['[stepper_x]', '[stepper_y]', '[stepper_z]']:
            new_lines.append(line)
            i += 1
            # Read until next section
            st_lines = []
            while i < len(lines) and not (lines[i].strip().startswith('[') and lines[i].strip() != line.strip()):
                st_lines.append(lines[i])
                i += 1
            # Process stepper section
            for sl in st_lines:
                if b == 'm8p' and sl.strip() == '#position_endstop: 300':
                    new_lines.append('position_endstop: 300')
                    changes += 1
                elif b == 'm8p' and sl.strip() == '#position_max: 290':
                    new_lines.append('position_max: 290')
                    changes += 1
                elif b == 'spider' and sl.strip() == '#position_endstop: 300':
                    new_lines.append('position_endstop: 300')
                    changes += 1
                elif b == 'spider' and sl.strip() == '#position_max: 260':
                    new_lines.append('position_max: 260')
                    changes += 1
                elif b in ['kraken', 'octopus'] and sl.strip() == '#position_endstop: 300':
                    new_lines.append('position_endstop: 300')
                    changes += 1
                elif b in ['kraken', 'octopus'] and sl.strip() == '#position_max: 260':
                    new_lines.append('position_max: 260')
                    changes += 1
                else:
                    new_lines.append(sl)
            continue

        # --- Fix Octopus/Kraken heater_bed: uncomment heater_pin ---
        if b in ['kraken', 'octopus'] and line.strip() == '[heater_bed]':
            new_lines.append(line)
            i += 1
            hb_lines = []
            while i < len(lines) and not (lines[i].strip().startswith('[') and lines[i].strip() != '[heater_bed]'):
                hb_lines.append(lines[i])
                i += 1
            for hl in hb_lines:
                if b == 'octopus' and hl.strip() == '#heater_pin: PA3':
                    new_lines.append('heater_pin: PA3')
                    changes += 1
                elif b == 'kraken' and hl.strip() == '#heater_pin: PF7':
                    new_lines.append('heater_pin: PF7')
                    changes += 1
                else:
                    new_lines.append(hl)
            continue

        # --- Fix M8P: remove [temperature_sensor SoC] section (duplicate ADC_TEMPERATURE) ---
        if b == 'm8p' and line.strip() == '[temperature_sensor SoC]':
            # Skip this section
            i += 1
            while i < len(lines) and not (lines[i].strip().startswith('[')):
                i += 1
            changes += 1
            continue

        new_lines.append(line)
        i += 1

    text = '\n'.join(new_lines)
    if changes > 0:
        p.write_text(text, encoding='utf-8')
        print(f'Fixed: {b} ({changes} changes)')
    else:
        print(f'No changes: {b}')

print('Done.')

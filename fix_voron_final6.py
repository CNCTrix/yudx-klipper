#!/usr/bin/env python3>
"""Final fix for all Voron 2.4 configs - properly handle gantry_corners vs points."""
import pathlib

# All boards use the same 300mm probe points
POINTS_300MM = ['  50,25', '  50,225', '  250,225', '  250,25']

BOARDS = ['kraken', 'm8p', 'octopus', 'spider']

for b in BOARDS:
    p = pathlib.Path(f'Virtual Testing/examples/voron2_{b}/printer.cfg')
    if not p.exists():
        print(f'SKIP: {b} - file not found')
        continue

    text = p.read_text(encoding='utf-8')
    original = text

    lines = text.splitlines()
    in_qgl = False
    qgl_300 = False
    in_points = False
    point_idx = 0
    
    for i, line in enumerate(lines):
        if line.strip() == '[quad_gantry_level]':
            in_qgl = True
            qgl_300 = False
            in_points = False
            point_idx = 0
        if in_qgl:
            if 'Gantry Corners for 300mm Build' in line:
                qgl_300 = True
            if qgl_300:
                if line.strip() == '#gantry_corners:':
                    lines[i] = 'gantry_corners:'
                elif line.strip() == '#   -60,-10':
                    lines[i] = '  -60,-10'
                elif line.strip() == '#   360,370':
                    lines[i] = '  360,370'
                elif line.strip() == '#points:':
                    lines[i] = 'points:'
                    in_points = True
                elif in_points and line.strip().startswith('#   ') and point_idx < 4:
                    comment_val = line.strip().lstrip('#').strip()
                    if ',' in comment_val:
                        lines[i] = POINTS_300MM[point_idx]
                        point_idx += 1
                elif in_points and line.strip() == '' and point_idx >= 4:
                    in_points = False
            if line.strip().startswith('[') and '[quad_gantry_level]' not in line:
                in_qgl = False
                qgl_300 = False
                in_points = False
                point_idx = 0
    text = '\n'.join(lines)

    # Uncomment position_endstop and position_max for stepper_x/y/z for M8P and Spider
    if b in ['m8p', 'spider']:
        lines = text.splitlines()
        for section in ['stepper_x', 'stepper_y', 'stepper_z']:
            in_s = False
            for i, line in enumerate(lines):
                if line.strip() == f'[{section}]':
                    in_s = True
                if in_s:
                    if b == 'm8p' and line.strip() == '#position_endstop: 300':
                        lines[i] = 'position_endstop: 300'
                    if b == 'm8p' and line.strip() == '#position_max: 290':
                        lines[i] = 'position_max: 290'
                    if b == 'spider' and line.strip() == '#position_endstop: 300':
                        lines[i] = 'position_endstop: 300'
                    if b == 'spider' and line.strip() == '#position_max: 260':
                        lines[i] = 'position_max: 260'
                if in_s and line.strip().startswith('[') and line.strip() != f'[{section}]':
                    in_s = False
        text = '\n'.join(lines)

    if text != original:
        p.write_text(text, encoding='utf-8')
        print(f'Fixed: {b}')
    else:
        print(f'No changes needed: {b}')

print('Done.')

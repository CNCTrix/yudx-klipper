#!/usr/bin/env python3
"""Fix all remaining Voron 2.4 template issues for Klippy loading."""
import pathlib

# Board-specific 300mm probe points
POINTS_300MM = {
    'kraken': ['  50,25', '  50,175', '  200,175', '  200,25'],
    'octopus': ['  50,25', '  50,225', '  250,225', '  250,25'],
    'spider': ['  50,25', '  50,225', '  250,225', '  250,25'],
}

BOARDS = ['kraken', 'm8p', 'octopus', 'spider']

for b in BOARDS:
    p = pathlib.Path(f'Virtual Testing/examples/voron2_{b}/printer.cfg')
    if not p.exists():
        print(f'SKIP: {b} - file not found')
        continue

    text = p.read_text(encoding='utf-8')
    original = text

    # Uncomment position_endstop: 300 in stepper_x
    lines = text.splitlines()
    in_x = False
    for i, line in enumerate(lines):
        if line.strip() == '[stepper_x]':
            in_x = True
        if in_x and line.strip() == '#position_endstop: 300':
            lines[i] = 'position_endstop: 300'
            break
        if in_x and line.strip().startswith('[') and '[stepper_x]' not in line:
            in_x = False
    text = '\n'.join(lines)

    # Uncomment gantry_corners and points for 300mm in quad_gantry_level
    lines = text.splitlines()
    in_qgl = False
    qgl_300 = False
    point_idx = 0
    for i, line in enumerate(lines):
        if line.strip() == '[quad_gantry_level]':
            in_qgl = True
            qgl_300 = False
            point_idx = 0
        if in_qgl:
            if 'Gantry Corners for 300mm Build' in line:
                qgl_300 = True
            if qgl_300 and line.strip() == '#gantry_corners:':
                lines[i] = 'gantry_corners:'
            if qgl_300 and line.strip() == '#   -60,-10':
                lines[i] = '  -60,-10'
            if qgl_300 and line.strip() == '#   360,370':
                lines[i] = '  360,370'
            if qgl_300 and line.strip() == '#points:':
                lines[i] = 'points:'
            if qgl_300 and line.strip().startswith('#   ') and point_idx < 4:
                # Replace the commented point with the correct uncommented value
                expected = POINTS_300MM.get(b, ['  50,25', '  50,225', '  250,225', '  250,25'])[point_idx]
                # Extract the coordinates from the comment line
                comment_val = line.strip().lstrip('#').strip()
                # Only replace if it looks like a coordinate pair
                if ',' in comment_val:
                    lines[i] = expected
                    point_idx += 1
            if line.strip().startswith('[') and '[quad_gantry_level]' not in line:
                in_qgl = False
                qgl_300 = False
                point_idx = 0
    text = '\n'.join(lines)

    if text != original:
        p.write_text(text, encoding='utf-8')
        print(f'Fixed: {b}')
    else:
        print(f'No changes needed: {b}')

print('Done.')

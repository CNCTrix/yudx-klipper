#!/usr/bin/env python3
"""Comment out 350mm points in Voron configs (gantry_corners already commented)."""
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
    in_qgl = False
    qgl_350 = False

    for line in lines:
        if line.strip() == '[quad_gantry_level]':
            in_qgl = True
            qgl_350 = False
            new_lines.append(line)
        elif in_qgl:
            if 'Gantry Corners for 350mm Build' in line:
                qgl_350 = True
                new_lines.append(line)
            elif qgl_350 and line.strip() == '#gantry_corners:':
                new_lines.append(line)
            elif qgl_350 and line.strip().startswith('#   ') and ',' in line.strip().lstrip('#').strip():
                new_lines.append(line)
            elif qgl_350 and line.strip() == 'points:':
                # Comment out points: in 350mm section
                new_lines.append('#points:')
                changes += 1
            elif qgl_350 and line.strip() == '' and changes > 0:
                new_lines.append(line)
            elif line.strip().startswith('[') and '[quad_gantry_level]' not in line:
                in_qgl = False
                qgl_350 = False
                new_lines.append(line)
            else:
                new_lines.append(line)
        else:
            new_lines.append(line)

    text = '\n'.join(new_lines)
    p.write_text(text, encoding='utf-8')
    print(f'Processed: {b} ({changes} changes)')

print('Done.')

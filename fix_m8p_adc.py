#!/usr/bin/env python3
"""Fix M8P duplicate ADC_TEMPERATURE - remove [temperature_sensor MCU] section."""
import pathlib

p = pathlib.Path('Virtual Testing/examples/voron2_m8p/printer.cfg')
text = p.read_text(encoding='utf-8')
original = text

# Remove the [temperature_sensor MCU] section (uses temperature_mcu = ADC_TEMPERATURE)
lines = text.splitlines()
new_lines = []
skip_section = False
for i, line in enumerate(lines):
    if line.strip() == '[temperature_sensor MCU]':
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

if text != original:
    p.write_text(text, encoding='utf-8')
    print('Fixed: m8p - removed [temperature_sensor MCU] section')
else:
    print('No changes needed: m8p')

print('Done.')

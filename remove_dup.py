lines = open('G:/Projects/yudx-klipper/docs/getting-started.md', encoding='utf-8').readlines()
# Remove lines 125-133 (0-indexed 124-132)
del lines[124:133]
open('G:/Projects/yudx-klipper/docs/getting-started.md', 'w', encoding='utf-8').writelines(lines)
print('Done')
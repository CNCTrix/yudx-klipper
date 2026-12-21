lines = open('G:/Projects/yudx-klipper/docs/getting-started.md', encoding='utf-8').readlines()
# Remove line 125 (index 124) - the duplicate "> and other common mistakes..."
del lines[124]
open('G:/Projects/yudx-klipper/docs/getting-started.md', 'w', encoding='utf-8').writelines(lines)
print('Done')
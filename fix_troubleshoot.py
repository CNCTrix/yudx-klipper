lines = open('G:/Projects/yudx-klipper/docs/troubleshooting.md', encoding='utf-8').readlines()
for i, line in enumerate(lines):
    if 'Release zip' in line or 'Zip doesn' in line or 'Missing files in zip' in line or "Can't find toolchanger" in line:
        print(f'{i+1}: {repr(line)}')
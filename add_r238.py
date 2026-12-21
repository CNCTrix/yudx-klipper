lines = open('G:/Projects/yudx-klipper/CHANGELOG.md', encoding='utf-8').readlines()

# Find line "Added README pointer to the AI implementation guide."
insert_at = None
for i, line in enumerate(lines):
    if line == 'Added README pointer to the AI implementation guide.\n':
        insert_at = i + 2  # Insert after the following blank line
        break

insert_text = '''\n## R238 — Remove release zip workflow (2026-12-20)\n\nRemoved release zip workflow: `maintainers/verify_release_zip.py`,\n`Virtual Testing/tests/test_release.py`, and all zip references from docs.\nTesters clone the repo or use GitHub\'s "Code → Download ZIP"; no release tags\nwith zips. Docs and tooling only; no config, macro, pin, board, heater or\nmotion setting changed. Nothing ran on hardware.\n'''

lines.insert(insert_at, insert_text)
open('G:/Projects/yudx-klipper/CHANGELOG.md', 'w', encoding='utf-8').writelines(lines)
print('Done')
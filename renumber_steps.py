import pathlib
import re

ROOT = pathlib.Path('G:/Projects/yudx-klipper')

# Step 1: Delete step-04 page
step_04 = ROOT / 'docs' / 'getting-started-step-04-download-the-release-zip.md'
if step_04.exists():
    step_04.unlink()
    print(f'Deleted: {step_04.name}')

# Step 2: Rename step-05 → step-04, step-06 → step-05, ..., step-12 → step-11
# Process in ASCENDING order so we don't overwrite files we haven't renamed yet
renames = []
for i in range(5, 13):
    old = f'getting-started-step-{i:02d}'
    new = f'getting-started-step-{i-1:02d}'
    matches = list(ROOT.glob(f'docs/{old}-*.md'))
    for m in matches:
        new_path = m.parent / f'{new}{m.suffix}'
        m.rename(new_path)
        print(f'Renamed: {m.name} → {new_path.name}')

# Step 3: Update all cross-references in .md files
# Pattern: getting-started-step-XX.md → getting-started-step-YY.md where YY = XX-1
for i in range(5, 13):
    old_str = f'getting-started-step-{i:02d}'
    new_str = f'getting-started-step-{i-1:02d}'
    
    for p in ROOT.glob('docs/**/*.md'):
        text = p.read_text(encoding='utf-8')
        if old_str in text:
            text = text.replace(old_str, new_str)
            p.write_text(text, encoding='utf-8')
            print(f'Updated references in: {p.name}')

print('Done!')
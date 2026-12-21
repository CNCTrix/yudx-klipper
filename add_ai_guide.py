import pathlib

p = pathlib.Path('G:/Projects/yudx-klipper/docs/getting-started.md')
lines = p.read_text(encoding='utf-8').splitlines()

# Find line with inspect_config.py and convert_config.py
insert_after = None
for i, line in enumerate(lines):
    if 'inspect_config.py' in line and 'convert_config.py' in line:
        insert_after = i + 1  # Insert after this line (0-indexed + 1 = next line)
        break

ai_block = [
    '',
    '> 🤖 AI help at this step: Want an AI assistant to help interpret your',
    '> config? See [`docs/ai-implementation.md`](docs/ai-implementation.md) for a',
    '> step-by-step guide, or copy the [AI prompt template](docs/ai-prompt-template.md)',
    '> and paste your `printer.cfg` into it. The AI can explain what each section does',
    '> and what to expect after conversion.',
    '>',
    '> ⚠️ Before converting: Run `Printer Config Converter/preflight_check.py` on',
    '> your `printer.cfg` first. It catches missing sections, invalid G-code syntax,',
    '> and other common mistakes before they cause conversion failures.',
]

for j, line in enumerate(ai_block):
    lines.insert(insert_after + j, line)

p.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('Done')
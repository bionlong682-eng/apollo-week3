from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
for report in sorted(root.rglob('*.md')):
    refs = re.findall(r'!\[.*?\]\((.*?)\)', report.read_text(encoding='utf8'))
    for ref in refs:
        image = report.parent / ref
        if not image.is_file() or not image.stat().st_size:
            raise SystemExit(f'Missing image: {image}')
    print(report.name, len(refs))

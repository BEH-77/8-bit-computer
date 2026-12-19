"""Check tracked Markdown local links, headings and code-fence balance.

Use --mermaid-dir to export diagrams for optional Mermaid CLI rendering.
"""
import argparse
import re
from pathlib import Path
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--mermaid-dir',type=Path)
args=p.parse_args();errors=[];diagrams=[]
paths=[*ROOT.glob('*.md'),*(ROOT/'docs').rglob('*.md'),*(ROOT/'programs').rglob('*.md'),*(ROOT/'simulations').rglob('*.md')]
for path in paths:
    text=path.read_text()
    if text.count('```')%2:errors.append(f'{path}: unbalanced code fence')
    for match in re.finditer(r'!?\[[^\n]*?\]\(([^)]+)\)',text):
        link=unquote(match.group(1).strip('<>'))
        if re.match(r'^[a-z]+:',link):continue
        name,_,anchor=link.partition('#')
        target=(path.parent/name).resolve() if name else path
        if not target.exists():errors.append(f'{path.relative_to(ROOT)}: missing {link}')
        if anchor and target.is_file() and target.suffix=='.md':
            content=target.read_text()
            anchors={re.sub(r'[^\w -]','',h.lower()).replace(' ','-') for h in re.findall(r'^#+ (.+)$',content,re.M)}
            anchors.update(re.findall(r'<a id="([^"]+)"',content))
            if anchor not in anchors:errors.append(f'{path.relative_to(ROOT)}: missing anchor {link}')
    diagrams.extend(re.findall(r'```mermaid\n(.*?)\n```',text,re.S))
if args.mermaid_dir:
    args.mermaid_dir.mkdir(parents=True,exist_ok=True)
    for i,diagram in enumerate(diagrams): (args.mermaid_dir/f'{i:02d}.mmd').write_text(diagram)
print(f'{len(paths)} Markdown files; {len(diagrams)} Mermaid blocks; {len(errors)} link/fence errors')
for error in errors:print(error)
raise SystemExit(bool(errors))

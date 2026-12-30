#!/usr/bin/env python3
"""Fail when prose surfaces drift from pack version/counts."""
import json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
version=json.loads((ROOT/'agent-pack/version.json').read_text())['version']
idx=json.loads((ROOT/'agent-pack/index/knowledge-index.json').read_text())
notes=len(idx.get('entries') or [])
sources=len(idx.get('sources') or [])
cat=json.loads((ROOT/'agent-pack/catalog/skills.json').read_text())
items=cat if isinstance(cat,list) else cat.get('skills') or cat.get('entries') or []
catalog=len(items); pinned=sum(1 for x in items if x.get('pinned_ref'))
problems=[]
def check(rel, patterns):
    text=(ROOT/rel).read_text(encoding='utf-8', errors='ignore')
    for pat, label in patterns:
        if not re.search(pat, text): problems.append(f'{rel}: missing {label}')
check('llms.txt', [(re.escape(version),'version'),(rf'\b{notes}\b','notes'),(rf'\b{catalog}\b','catalog'),(rf'\b{sources}\b','sources')])
check('HOW-IT-WORKS.md', [(rf'\b{notes} notes\b','current notes')])
check('site/index.template.html', [(r'queries 0 · install fetches','qualified network claim'),(rf'>{pinned}</span><span class="stat-label">pinned external skills','pinned count')])
check('scripts/publish.py', [(r'installs catalog skills at audited pinned refs','description')])
for rel in ['README.md','README.pt-BR.md','index.html','site/index.template.html','llms.txt','HOW-IT-WORKS.md']:
    text=(ROOT/rel).read_text(encoding='utf-8',errors='ignore')
    for stale in [r'57 catalog',r'85 sources',r'agent-pack 0\.7\.9',r'pack 0\.7\.8',r'writes to disk</span><span class="spec-val">none',r'network calls</span><span class="spec-val ok">0']:
        if re.search(stale,text): problems.append(f'{rel}: stale claim {stale}')
for rel in ['llms.txt','agent-pack/llms.txt']:
    text=(ROOT/rel).read_text(encoding='utf-8',errors='ignore')
    opt=text.split('## Optional',1)[-1]
    for line in opt.splitlines():
        if line.startswith('- ') and not re.match(r'- \[[^\]]+\]\([^)]+\)',line):
            problems.append(f'{rel}: Optional item without link: {line}')
    if 'Muse TESTED 2026-12-29' not in text:
        problems.append(f'{rel}: missing dated compatibility status')
if problems:
    print('\n'.join(problems)); sys.exit(1)
print(f'consistent: pack {version}, {notes} notes, {catalog} catalog, {sources} sources, {pinned} pinned')

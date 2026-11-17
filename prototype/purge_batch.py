import hashlib, shutil
from pathlib import Path
from collections import defaultdict
roots = [Path(r'C:/Users/antho/.hermes_local/espace_pro'),
         Path(r'C:/Users/antho/.hermes_local/espace_prive')]
groups = defaultdict(list)
for base in roots:
    for p in base.rglob('*'):
        if p.is_file():
            groups[hashlib.sha256(p.read_bytes()).hexdigest()].append(p)
dup = {h: sorted(ps) for h, ps in groups.items() if len(ps) > 1}
keep = {h: min(ps) for h, ps in dup.items()}
to_delete = sorted([str(p) for h, ps in dup.items() for p in ps if p != keep[h]])
n = 15
for fp in to_delete[:n]:
    p = Path(fp)
    if not p.exists():
        print('skip(already gone):', fp.split('\\')[-1]); continue
    shutil.copy2(p, Path(r'C:/Users/antho/.hermes_local/kb_backup_duplicates') / p.name)
    p.unlink()
    print('deleted:', p.name)
print('--- remaining duplicates:', len(to_delete) - n, 'of', len(to_delete))

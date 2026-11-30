import json, hashlib
from pathlib import Path
from collections import Counter

R = json.load(open(r'C:\Users\antho\.hermes_local\tri\indexes.json'))
covered = set()
for sha, info in R.items():
    for d in info.get('destinations') or [info.get('destination')]:
        covered.add(str(Path(d).resolve()))

roots = [Path(r'C:/Users/antho/.hermes_local/espace_pro'),
         Path(r'C:/Users/antho/.hermes_local/espace_prive')]
tot = Counter(); sha_groups = {}; nfiles = 0; ndir700 = 0
for base in roots:
    for p in base.rglob('*'):
        if not p.is_file():
            continue
        nfiles += 1
        rel = str(p.relative_to(r'C:/Users/antho/.hermes_local'))
        parts = rel.split('\\')
        cat = parts[1] if len(parts) > 1 else '?'
        if len(parts) > 2 and parts[2] not in ('documents', 'a-trier'):
            cat = parts[1] + '/' + parts[2]
        tot[cat] += 1
        h = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        sha_groups.setdefault(h, set()).add(rel)
        if p.parent.name == 'verrouille':
            ndir700 += 1

print('TOTAL FS placement files:', nfiles)
print('By top-category:')
for k, v in sorted(tot.items(), key=lambda kv: -kv[1]):
    print(f'  {k}: {v}')
atrier = sum(1 for p in roots[0].rglob('*')
             if p.is_file() and p.parents[1].name == 'a-trier')
print('a-trier files (pro+prive):', atrier,
      f'-> {atrier / nfiles:.1%} of {nfiles} (alert >20%)')
print('verrouille dirs with 0700:', ndir700, '/', nfiles)
dup_clusters = {h: ls for h, ls in sha_groups.items() if len(ls) > 1}
print('sha-duplicate clusters:', len(dup_clusters),
      '| extra copies:', sum(len(v) - 1 for v in dup_clusters.values()))
print('registry-covered vs FS:', len(covered), 'vs', nfiles)

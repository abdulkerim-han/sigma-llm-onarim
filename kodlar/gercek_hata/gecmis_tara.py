# BENIOKU: SigmaHQ git gecmisinden, gelistiricilerin duzelttigi process_creation kurallarinin (onceki, sonraki) surum ciftlerini cikarir.
# Kullanim: py -3.13 kodlar\gercek_hata\gecmis_tara.py <sigma.git> -> veriler/gercek_hata/surum_ciftleri.json.gz
import collections, gzip, json, re, subprocess, sys
import yaml
R = sys.argv[1]; Y = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
g = lambda *a, **k: subprocess.run(['git', '-C', R, *a], capture_output=True, check=True, **k).stdout
bas = g('rev-parse', 'HEAD').decode().strip()
h = g('log', '--no-merges', '-M60%', '--diff-filter=MR', '--raw', '--no-abbrev', '--format=@@%H%x09%cs%x09%s', '--', 'rules/windows/process_creation').decode('utf-8', 'replace')
P, c = [], None
for l in h.splitlines():
    if l.startswith('@@'): c = l[2:].split('\t', 2)
    elif l.startswith(':') and c:
        m, yol = l.split('\t', 1); m = m.split(); yol = yol.split('\t')
        if yol[-1].endswith('.yml') and m[2] != m[3]: P.append(dict(commit=c[0], tarih=c[1], mesaj=c[2], eski=m[2], yeni=m[3], yol=yol[-1]))
kim = sorted({x for p in P for x in (p['eski'], p['yeni'])})
ham = g('cat-file', '--batch', input='\n'.join(kim).encode() + b'\n'); B, i = {}, 0
while i < len(ham):
    j = ham.index(b'\n', i); k, _, n = ham[i:j].split(); n = int(n); B[k.decode()] = ham[j + 1:j + 1 + n].decode('utf-8', 'replace'); i = j + 2 + n
def oku(s):
    try: d = yaml.load(s, Y)
    except yaml.YAMLError: return None
    return d if isinstance(d, dict) and isinstance(d.get('detection'), dict) else None
C = {k: oku(v) for k, v in B.items()}; say = collections.Counter(); out = []
for p in P:
    a, b = C[p['eski']], C[p['yeni']]
    if not a or not b: say['okunamadi'] += 1; continue
    if a['detection'] == b['detection']: say['tespit ayni'] += 1; continue
    if a.get('logsource') != b.get('logsource'): say['logsource degisti'] += 1; continue
    say['tespit degisti'] += 1
    out.append(dict(p, kural_id=p['yol'].split('/')[-1][:-4].replace('proc_creation_win_', ''), sigma_id=b.get('id'), eski_yaml=B[p['eski']], yeni_yaml=B[p['yeni']]))
with gzip.open('veriler/gercek_hata/surum_ciftleri.json.gz', 'wt', encoding='utf-8') as f: json.dump(dict(kaynak='SigmaHQ/sigma', bas=bas, ciftler=out), f, ensure_ascii=False)
print('HEAD', bas, '| degisiklik', len(P), dict(say), '| kural', len({o['sigma_id'] for o in out}))
def yap(x): return json.dumps(x, sort_keys=True, default=str)
def dg(x):
    if isinstance(x, dict): return set().union(set(), *(dg(v) for k, v in x.items() if k != 'condition'))
    if isinstance(x, list): return set().union(set(), *(dg(v) for v in x))
    return {str(x)}
def kys(x):
    if isinstance(x, dict): return set(x) | set().union(set(), *(kys(v) for v in x.values()))
    return set().union(set(), *(kys(v) for v in x)) if isinstance(x, list) else set()
t = collections.Counter(); fp = 0
for o in out:
    a, b = C[o['eski']]['detection'], C[o['yeni']]['detection']; E = []
    if dg(b) - dg(a): E.append('deger eklendi')
    if dg(a) - dg(b): E.append('deger silindi')
    fk, fy = {k for k in a if 'filter' in k.lower()}, {k for k in b if 'filter' in k.lower()}
    if yap({k: a[k] for k in fk}) != yap({k: b[k] for k in fy}): E.append('filtre degisti')
    if {k.split('|')[0] for k in kys(a)} == {k.split('|')[0] for k in kys(b)} and kys(a) != kys(b): E.append('operator degisti')
    if str(a.get('condition')) != str(b.get('condition')): E.append('kosul ifadesi degisti')
    if not (dg(a) ^ dg(b)) and len(E) == 0: E.append('yalniz yapi')
    t.update(E); fp += bool(re.search(r'(?i)\bfps?\b|false.positive', o['mesaj']))
print('degisiklik turleri (cakisir):', dict(t.most_common())); print('mesajinda FP gecen:', fp, '| yil:', dict(sorted(collections.Counter(o['tarih'][:4] for o in out).items())))
print('mesaj baslari:', collections.Counter(re.split(r'[:( ]', o['mesaj'].lower())[0] for o in out).most_common(12))

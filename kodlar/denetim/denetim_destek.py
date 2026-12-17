# BENIOKU: D-14. K-51 ek 2 destek sayiminin bagimsiz denetimi: bolme, tanim ve sadelestirme yeniden yazildi; destek_say.py ve sade.py kullanilmaz.
# Ayrica her bolumdeki farkli PROGRAM/HEDEF AD sayisini verir (davranis sayisi port ya da kullanici farkiyla sisebilir).
# Kullanim: py -3.13 -X utf8 kodlar\denetim\denetim_destek.py > sonuclar_loglar\denetim_destek.txt
import gzip, hashlib, json, pathlib, posixpath, re
onc = {'duzeltme': 0, 'dogrulama': 1, 'test': 2}; B = json.load(open('veriler/kahin/bolme.json', encoding='utf-8')); es = {}
with gzip.open('veriler/havuz.jsonl.gz', 'rt', encoding='utf-8') as f:
    for l in f:
        e = json.loads(l); b = B.get(e['event_id'])
        if b: k = posixpath.dirname(e['_source']); es[k] = min(es.get(k, 9), onc[b])
def bol(k):
    if k in es: return es[k]
    return [0, 0, 0, 0, 1, 1, 2, 2, 2, 2][int(hashlib.sha1(k.encode()).hexdigest(), 16) % 10]
def norm(s):
    p = s.lower().split('\\'); o = []
    for i, x in enumerate(p):
        if i and p[i - 1] == 'users' and i < len(p) - 1 and x not in ('public', 'default'): x = '<u>'
        if i and p[i - 1] == 'temp' and re.fullmatch(r'\d', x): continue
        o.append(x)
    s = '\\'.join(o); s = re.sub(r's-1-5-21(-\d+)+(_classes)?', '<sid>', s); s = re.sub(r'\{?\b[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\b\}?', '<guid>', s)
    return re.sub(r'\d{4,}', '<n>', re.sub(r'[0-9a-f]{32,}', '<ozet>', s))
AY = lambda s: s.replace('/', '\\').lower()
def yazilabilir(p):
    p = AY(p).strip('"\' ')
    if '\\\\' in p: p = p.replace('\\\\', '\\')
    d = p.split('\\')
    return any(x in d[:-1] for x in ('appdata', 'temp', 'downloads', 'desktop', 'programdata', 'perflogs', '$recycle.bin')) or '\\users\\public\\' in p or '\\windows\\tasks\\' in p or '\\windows\\tracing\\' in p \
        or (len(d) >= 4 and d[1] == 'users' and d[3] in ('documents', 'music', 'pictures', 'videos')) or (len(d) == 4 and d[1] == 'users')
SIS = set('svchost lsass csrss winlogon services smss wininit explorer taskhost taskhostw spoolsv conhost dllhost rundll32 regsvr32 runtimebroker lsm lsaiso userinit dwm ctfmon sihost searchindexer werfault cmd powershell wuauclt'.split())
def sinif(e):
    i, im = e['EventID'], e.get('Image') or ''; ad = AY(im).split('\\')[-1]
    if i == '13':
        p = AY(e.get('TargetObject') or '').split('\\'); d = e.get('Details') or ''
        if 'currentversion' in p:
            s = p[p.index('currentversion') + 1:]; metin = d and d not in ('(Empty)', 'Binary Data') and d[:5] not in ('DWORD', 'QWORD')
            if metin and (len(s) > 1 and s[0] in ('run', 'runonce', 'runonceex', 'runservices', 'runservicesonce') or s[:3] == ['policies', 'explorer', 'run'] and len(s) > 3): return 'R1', ad, (norm(im), norm(e['TargetObject']), d.lower() if len(d) < 25 else norm(d))
    if i == '3' and (e.get('Initiated') or '').lower() == 'true' and yazilabilir(im) and not AY(im).startswith(('c:\\programdata\\microsoft\\', 'c:\\programdata\\chocolatey\\', 'c:\\programdata\\package cache\\')):
        q = e.get('DestinationPort') or ''; return 'N1', ad, (norm(im), q if q.isdigit() and int(q) < 10000 else '<yuksek>')
    if i == '7045':
        p = e.get('ImagePath') or ''
        if yazilabilir(p) and 'windows defender' not in p.lower(): return 'S1', AY(p).split('\\')[-1].strip('" '), (norm(e.get('ServiceName') or ''), norm(p))
def dosya(e):
    im, f = e.get('Image') or '', AY(e.get('TargetFilename') or ''); d = f.split('\\'); z = (norm(im), norm(e.get('TargetFilename') or ''))
    if '\\start menu\\programs\\startup\\' in f and d[-1] != 'desktop.ini': yield 'F1', d[-1], z
    kok, uz = posixpath.splitext(d[-1])
    if uz == '.exe' and kok in SIS and not (len(d) > 2 and d[1] == 'windows' and d[2] in ('system32', 'syswow64', 'winsxs', 'softwaredistribution', 'servicing', 'installer', 'prefetch', 'explorer.exe')) and not d[1].startswith(('$windows', 'program files')): yield 'F3', d[-1], z
T = {}
for p in pathlib.Path('veriler/yeni_kategori/parca').glob('*.json.gz'):
    j = json.load(gzip.open(p, 'rt', encoding='utf-8')); k = posixpath.dirname(j['ozet']['yol']); b = bol(k)
    for e in j['olaylar']:
        for r in (list(dosya(e)) if e['EventID'] == '11' else [x for x in [sinif(e)] if x]): T.setdefault((r[0], r[2]), []).append((b, k, r[1]))
A = {}
for l in open('sonuclar_loglar/yeni_kategori_destek.txt', encoding='utf-8'):
    m = re.match(r'(\w\d): .*?(\d+) davranis/(\d+) .*?(\d+) davranis/(\d+) .*?(\d+) davranis/(\d+)', l)
    if m: A[m[1]] = tuple(map(int, m.groups()[1:]))
ay = 0
for t in ('R1', 'N1', 'F1', 'F3', 'S1'):
    s = []; ek = []
    for b in (0, 1, 2):
        x = [[r for r in v if r[0] == b] for (a, _), v in T.items() if a == t and min(r[0] for r in v) == b]; s += [len(x), len({r[1] for v in x for r in v})]; ek.append(sorted({r[2] for v in x for r in v}))
    ay += tuple(s) == A[t]; print(f"{t}: {'AYNI' if tuple(s) == A[t] else 'FARKLI ' + str(A[t])} {tuple(s)} | farkli ad: gel {len(ek[0])}, dog {len(ek[1])}, test {len(ek[2])} -> {ek[2]}")
print('ayni', ay, '/ 5')

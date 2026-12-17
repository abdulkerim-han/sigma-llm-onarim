# BENIOKU: K-51 madde 4. SigmaHQ'nun yeni kategorilerdeki kurallarini Splunk olaylarinda calistirir; kac kaynak klasorunde aday oldugunu sayar.
# Model calismaz, etiket uretmez. OTRF okunmaz.
# Kullanim: py -3.13 -X utf8 kodlar\yeni_kategori\kural_tara.py <sigma.git> > sonuclar_loglar\yeni_kategori_kural_tarama.txt
import collections, glob, gzip, io, json, subprocess, sys, tarfile, tempfile
import yaml
sys.path.insert(0, 'kodlar/hat'); from degerlendir import Degerlendirici
GRUP = {'Registry': {'12', '13', '14'}, 'Network': {'3'}, 'File': {'11'}, 'Service': {'7045'}}
KAT = {'registry_set': 'Registry', 'registry_add': 'Registry', 'registry_delete': 'Registry', 'registry_event': 'Registry', 'network_connection': 'Network', 'file_event': 'File'}
EID = {'registry_set': {'13'}, 'registry_add': {'12'}, 'registry_delete': {'12'}}
ol = {g: {} for g in GRUP}
for p in sorted(glob.glob('veriler/yeni_kategori/parca/*.json.gz')):
    j = json.load(gzip.open(p, 'rt', encoding='utf-8')); kl = j['ozet']['yol'].rsplit('/', 1)[0]
    for e in j['olaylar']:
        g = next(g for g, s in GRUP.items() if e['EventID'] in s); n = e.pop('n')
        k = json.dumps({a: v for a, v in e.items() if a not in ('SourcePort', 'SourceIp')}, sort_keys=True)
        z = ol[g].setdefault(k, dict(e, _kl=set())); z['_kl'].add(kl)
D = {}
for g, s in ol.items():
    L = list(s.values())
    for i, e in enumerate(L):
        e['event_id'] = f'{g}{i}'
        if g == 'Service': e['Provider_Name'] = 'Service Control Manager'
    D[g] = ({e['event_id']: e for e in L}, Degerlendirici(L, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'_kl', 'event_id'}))
    print(f'{g}: {len(L)} tekil olay')
t = tarfile.open(fileobj=io.BytesIO(subprocess.run(['git', '-C', sys.argv[1], 'archive', 'HEAD', 'rules/windows'], capture_output=True, check=True).stdout))
say, out = collections.Counter(), []
for m in t.getmembers():
    if not m.name.endswith('.yml'): continue
    y = t.extractfile(m).read().decode('utf-8'); d = yaml.safe_load(y); ls = d.get('logsource', {}); c = ls.get('category')
    g = KAT.get(c) or ('Service' if ls.get('service') == 'system' and '7045' in json.dumps(d['detection']) else None)
    if not g: continue
    say[g, 'kural'] += 1; ev, deg = D[g]
    try: r = deg.calistir(y)
    except Exception as h: say[g, 'calismayan'] += 1; continue
    es = [ev[k] for k, v in r.items() if v and (c not in EID or ev[k]['EventID'] in EID[c])]
    if c == 'registry_add': es = [e for e in es if e.get('EventType') == 'CreateKey']
    if c == 'registry_delete': es = [e for e in es if e.get('EventType', '').startswith('Delete')]
    if not es: continue
    say[g, 'eslesen'] += 1; kl = set().union(*(e['_kl'] for e in es)); say[g, '>=3 klasor'] += len(kl) >= 3
    out.append(dict(grup=g, kategori=c or '7045', ad=m.name.rsplit('/', 1)[1][:-4], yol=m.name, id=d['id'], baslik=d['title'], aciklama=d.get('description'), seviye=d.get('level'), durum=d.get('status'),
                    etiketler=d.get('tags'), olay=len(es), klasor=sorted(kl), yaml=y, ornek=[{a: v for a, v in e.items() if a != '_kl'} for e in es[:6]]))
out.sort(key=lambda o: (o['grup'], -len(o['klasor']), -o['olay']))
with gzip.open('veriler/yeni_kategori/kural_adaylari.json.gz', 'wt', encoding='utf-8') as f: json.dump(out, f, ensure_ascii=False)
for g in GRUP: print(g, {b: n for (a, b), n in say.items() if a == g})
for o in out:
    if len(o['klasor']) >= 3: print(f"{o['grup']:8} klasor {len(o['klasor']):3} olay {o['olay']:5} {o['seviye']:8} {o['ad']} | {o['baslik']}")

# BENIOKU: Gercek hata egitim adaylari (K-50 ve eki): SigmaHQ (eski, yeni) ciftlerinden test kurallari ve akrabalari cikarilir.
# Egitim ornegi URETMEZ, yalniz aday havuzunu ve sizinti sayimini verir.
# Kullanim: py -3.13 -X utf8 kodlar\gercek_hata\egitim_cifti.py <sigma.git> > sonuclar_loglar\gercek_hata_egitim_adaylari.txt
import collections, gzip, json, re, subprocess, sys, tempfile
import yaml
sys.path.insert(0, 'kodlar/hat'); from degerlendir import Degerlendirici
Y = getattr(yaml, 'CSafeLoader', yaml.SafeLoader); oku = lambda s: yaml.load(s, Y)
C = json.load(gzip.open('veriler/gercek_hata/surum_ciftleri.json.gz', 'rt', encoding='utf-8'))['ciftler']
HARIC = set(yaml.safe_load(open('kodlar/yeni_deney/amaclar.yml', encoding='utf-8'))) | {g['kural_id'] for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8'))}
IZIN = {'Image', 'OriginalFileName', 'CommandLine', 'ParentImage', 'ParentCommandLine', 'User'}
def ciftler(d):
    for s, blok in d['detection'].items():
        if s in ('condition', 'timeframe'): continue
        for b in blok if isinstance(blok, list) else [blok]:
            if not isinstance(b, dict): yield '<anahtar>', str(b); continue
            for a, v in b.items():
                for x in v if isinstance(v, list) else [v]: yield a.split('|')[0], str(x)
def tam(d):   # operator (modifier) dahil; liste/anahtar sirasi onemsiz
    o = []
    for s, blok in d['detection'].items():
        for b in blok if isinstance(blok, list) else [blok]:
            o += [(s, a, str(x)) for a, v in b.items() for x in (v if isinstance(v, list) else [v])] if isinstance(b, dict) else [(s, '', str(b))]
    return sorted(o)
imza = lambda d: {v.strip().lower() for a, v in ciftler(d) if a not in ('Image', 'OriginalFileName') and len(v.strip()) >= 5}
kimlik = lambda d: {d.get('id')} | {(r or {}).get('id') for r in d.get('related') or []} - {None}
# 1) git ad zinciri (birlesik kume): ayni dosyanin tum adlari ve ayni kimlik
ata = {}
def bul(x):
    while ata.setdefault(x, x) != x: ata[x] = ata[ata[x]]; x = ata[x]
    return x
def birles(a, b): ata[bul(a)] = bul(b)
h = subprocess.run(['git', '-C', sys.argv[1], 'log', '--no-merges', '-M60%', '--diff-filter=R', '--name-status', '--format=', '--', 'rules/windows'], capture_output=True, check=True).stdout.decode('utf-8', 'replace')
for l in h.splitlines():
    p = l.split('\t')
    if len(p) == 3: birles(p[1], p[2])
for c in C:
    c['e'], c['y'] = oku(c['eski_yaml']), oku(c['yeni_yaml'])
    for d in (c['e'], c['y']):
        if d.get('id'): birles(c['yol'], d['id'])
G = {}
for k in HARIC:
    for yol in (f'veriler/sigmahq_depo/process_creation/proc_creation_win_{k}.yml',): G[k] = oku(open(yol, encoding='utf-8').read())
kok = {bul(G[k]['id']) for k in HARIC}; hid = set().union(*(kimlik(d) for d in G.values())); him = set().union(*(imza(d) for d in G.values())); n0 = len(him)
for c in C:
    if bul(c['yol']) in kok or c['kural_id'] in HARIC: him |= imza(c['e']) | imza(c['y']); hid |= (kimlik(c['e']) | kimlik(c['y'])) - {None}
print('haric kural', len(HARIC), '| haric imza: bugunku', n0, '-> tarihi surumlerle', len(him))
neden = collections.Counter(); kal = []; cikan = {bul(c['yol']) for c in C if imza(c['e']) & him or imza(c['y']) & him or (kimlik(c['e']) | kimlik(c['y'])) & hid}
gor = set()
for c in C:
    z = bul(c['yol'])
    if z in kok: neden['test/haric kuralin kendisi'] += 1
    elif z in cikan: neden['akraba (zincirin bir halkasi)'] += 1
    elif {a for d in (c['e'], c['y']) for a, _ in ciftler(d)} - IZIN: neden['izinli olmayan alan'] += 1
    elif tam(c['e']) == tam(c['y']): neden['yalniz yapi'] += 1
    else:
        a = json.dumps([c['e']['detection'], c['y']['detection']], sort_keys=True, default=str)
        if a in gor: neden['ayni cift (baska dal)'] += 1; continue
        gor.add(a); c['zincir'] = z; kal.append(c)
print('cikarilan:', dict(neden), '\nkalan cift', len(kal), '| kural zinciri', len({c['zincir'] for c in kal}))
s = {}
for r in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')):
    if r['bolum'] == 'duzeltme': s.setdefault(r['anahtar'], r)
s = list(s.values())
for i, r in enumerate(s): r['event_id'] = f'g{i}'
deg = Degerlendirici(s, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'}); bel = {}
def es(y):
    if y not in bel:
        try: bel[y] = {e for e, v in deg.calistir(y).items() if v}
        except Exception: bel[y] = None
    return bel[y]
d = collections.Counter(); cik = []
for c in kal:
    a, b = es(c['eski_yaml']), es(c['yeni_yaml'])
    if a is None or b is None: d['calismayan surum'] += 1; continue
    d['gelistirmede farkli eslesme' if a != b else 'ayni eslesme'] += 1
    cik.append({k: c[k] for k in ('commit', 'tarih', 'mesaj', 'yol', 'kural_id', 'sigma_id', 'zincir', 'eski_yaml', 'yeni_yaml')} | dict(fark=a != b))
print('calistirma:', dict(d), '| farkli eslesen kural', len({c['zincir'] for c in cik if c['fark']}))
E = {'proc_creation_win_' + k for k in json.load(open('veriler/ince_ayar/kural_listesi.json', encoding='utf-8'))['egitim_kurallari']}
print('mevcut egitimde de gecen kural zinciri:', len({c['zincir'] for c in cik if c['yol'].split('/')[-1][:-4] in E}))
with gzip.open('veriler/gercek_hata/egitim_adaylari.json.gz', 'wt', encoding='utf-8') as f: json.dump(cik, f, ensure_ascii=False)

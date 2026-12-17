# BENIOKU: K-51. Aday kurallarda bagimsiz davranis sayisi: rastgele adlar/kullanicilar sadelestirilir, ayni davranisi paylasan klasorler
# tek "bagimsiz kume" sayilir (bolumler bu kumelere gore ayrilir). Model calismaz.
# Kullanim: py -3.13 -X utf8 kodlar\yeni_kategori\cesitlilik.py <sigma.git> > sonuclar_loglar\yeni_kategori_cesitlilik.txt
import collections, glob, gzip, json, re, sys, tempfile
sys.path.insert(0, 'kodlar/hat'); from degerlendir import Degerlendirici
def sade(v):
    v = str(v).lower()
    v = re.sub(r's-1-5-21-[\d-]+(_classes)?', '<sid>', v); v = re.sub(r'\\users\\(?!public|default)[^\\]+', r'\\users\\<u>', v)
    v = re.sub(r'\{?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}?', '<guid>', v)
    v = re.sub(r'__psscriptpolicytest_[^\\]+', '__psscriptpolicytest_<r>', v); v = re.sub(r'\\temp\\(\d\\)?[a-z0-9]{8}(?=[\\.])', r'\\temp\\<r>', v)
    return re.sub(r'\d{3,}', '<n>', v)
GRUP = {'12': 'Registry', '13': 'Registry', '14': 'Registry', '3': 'Network', '11': 'File', '7045': 'Service'}
AL = {'Registry': ('EventType', 'Image', 'TargetObject', 'Details'), 'Network': ('Image', 'DestinationPort', 'Initiated'), 'File': ('Image', 'TargetFilename'), 'Service': ('ServiceName', 'ImagePath')}
ol = collections.defaultdict(dict)
for p in sorted(glob.glob('veriler/yeni_kategori/parca/*.json.gz')):
    j = json.load(gzip.open(p, 'rt', encoding='utf-8')); kl = j['ozet']['yol'].rsplit('/', 1)[0]
    for e in j['olaylar']:
        g = GRUP[e['EventID']]; e.pop('n'); k = json.dumps({a: v for a, v in e.items() if a not in ('SourcePort', 'SourceIp')}, sort_keys=True)
        ol[g].setdefault(k, dict(e, _kl=set()))['_kl'].add(kl)
A = json.load(gzip.open('veriler/yeni_kategori/kural_adaylari.json.gz', 'rt', encoding='utf-8')); D = {}
for g, s in ol.items():
    L = list(s.values())
    for i, e in enumerate(L): e['event_id'] = f'{g}{i}'; e.update({'Provider_Name': 'Service Control Manager'} if g == 'Service' else {})
    D[g] = ({e['event_id']: e for e in L}, Degerlendirici(L, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'_kl', 'event_id'}))
R = []
for o in A:
    ev, deg = D[o['grup']]; k2 = collections.defaultdict(set); ham = {}
    for k, v in deg.calistir(o['yaml']).items():
        e = ev[k]
        if not v or (o['kategori'] == 'registry_set' and e['EventID'] != '13') or (o['kategori'] in ('registry_add', 'registry_delete') and e['EventID'] != '12'): continue
        z = tuple(sade(e.get(a, '')) for a in AL[o['grup']]); k2[z] |= e['_kl']; ham.setdefault(z, e)
    ata = {}
    def bul(x):
        while ata.setdefault(x, x) != x: x = ata[x]
        return x
    for s in k2.values():
        s = sorted(s)
        for a in s[1:]: ata[bul(a)] = bul(s[0])
        bul(s[0])
    o['davranis'] = len(k2); o['kume'] = len({bul(x) for x in ata}); o['ham'] = [(len(k2[z]), z) for z in sorted(k2, key=lambda z: -len(k2[z]))]; R.append(o)
R.sort(key=lambda o: (o['grup'], -min(o['kume'], o['davranis']), -o['davranis']))
for o in R:
    if o['kume'] < 2 and o['grup'] != 'Service': continue
    print(f"\n{o['grup']:8} bagimsiz kume {o['kume']:2} | davranis {o['davranis']:3} | klasor {len(o['klasor']):2} | {o['ad']} [{o['seviye']}]")
    for n, z in o['ham'][:5]: print(f'     {n:2} klasor: ' + ' | '.join(x[:95] for x in z))

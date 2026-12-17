# BENIOKU: Varyasyon test seti (K-31) uzerinde olcum. (1) olaylar.py'deki sentetik olaylari 17 kuralin hepsi icin
# etiketle.py olcutleriyle etiketler, yazar niyetiyle uyusmayanlari raporlar; (2) verilen kosu klasorlerindeki
# gecerli (secilmis) kurallari ve hazir SigmaHQ kurallarini bu olaylarda calistirip P/R/F1 hesaplar.
# Model yeniden calistirilmaz; bu olaylar hicbir istemde yer almaz.
# Kullanim (PROJE_NIHAI klasorunden):
#   py -3 kodlar\varyasyon\olaylar.py
#   py -3 kodlar\varyasyon\varyasyon_olc.py sonuclar_loglar\yeni_deney_A [sonuclar_loglar\yeni_deney_B ...]
import sys, os, re, json, base64, collections, statistics
KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOD, '..', 'hat'))
from degerlendir import Degerlendirici

# etiketle.py'nin olcut fonksiyonlarini (dosya okuma/yazma kismi olmadan) yukle
src = open(os.path.join(KOD, '..', 'yeniden_olcum', 'etiketle.py'), encoding='utf-8').read()
src = src[src.index('def ad(d):'):src.index('etiketler, say = {}')]
ns = dict(re=re, base64=base64, collections=collections)
exec(src, ns)
OLCUTLER = ns['OLCUTLER']

olay = json.load(open(os.path.join('veriler', 'varyasyon', 'olaylar.json'), encoding='utf-8'))
etiket = {k: {} for k in OLCUTLER}
uyusmaz = []
for x in olay:
    d = dict(Image=x['Image'], CommandLine=x['CommandLine'], OriginalFileName=x['OriginalFileName'],
             kullanicilar={x['User']})
    for k, f in OLCUTLER.items():
        et, ger = f(d)
        etiket[k][x['anahtar']] = et
    if etiket[x['niyet_kural']][x['anahtar']] != x['niyet_etiket']:
        uyusmaz.append((x['anahtar'], x['niyet_kural'], x['niyet_etiket'], etiket[x['niyet_kural']][x['anahtar']], x['CommandLine'][:90]))
print(f'{len(olay)} sentetik olay; niyet ile olcut uyusmazligi: {len(uyusmaz)}')
for u in uyusmaz:
    print('  !', u)
caprazlar = [(k, x['anahtar'], x['niyet_kural']) for x in olay for k in OLCUTLER
             if k != x['niyet_kural'] and etiket[k][x['anahtar']] == 'hedef']
print(f'Baska kuralin da hedefi olan olay: {len(caprazlar)}', caprazlar[:10])

H = {k: {a for a, e in v.items() if e == 'hedef'} for k, v in etiket.items()}
X = {k: {a for a, e in v.items() if e == 'sarmalayici'} for k, v in etiket.items()}
GIZLI = {'niyet_kural', 'niyet_etiket', 'varyasyon', 'anahtar', 'bolum', 'event_id'}
# gercek olaylardaki tum alanlar bos degerle eklenir (kurallar Description, Product ... alanlarina bakabilir)
alanlar = set()
for e in json.load(open(os.path.join('veriler', 'kahin', 'degerlendirme_olaylari.json'), encoding='utf-8')):
    alanlar |= set(e)
alanlar -= {'olay_sayisi', 'ornek_olay'}
satir = [dict({a: '' for a in alanlar}, **x, event_id=f'r{i}') for i, x in enumerate(olay)]
tmp = os.path.join(os.environ.get('TEMP', '.'), 'varyasyon_tmp')
deg = Degerlendirici(satir, 'pysigma', None, tmp, alanlar='hepsi', gizli_alanlar=GIZLI)

def olc(kural_yaml, k):
    m = deg.calistir(kural_yaml)
    M = {satir[int(e[1:])]['anahtar'] for e, v in m.items() if v} - X[k]
    tp, fp, fn = len(M & H[k]), len(M - H[k]), len(H[k] - M)
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None
    return dict(TP=tp, FP=fp, FN=fn, precision=p, recall=r, F1=f)

if len(sys.argv) < 2:
    sys.exit()

orijinal = {}
for g in json.load(open(os.path.join('veriler', 'kahin', 'gorevler.json'), encoding='utf-8')):
    orijinal.setdefault(g['kural_id'], g['orijinal_yaml'])
for k in OLCUTLER:
    p = os.path.join('veriler', 'sigmahq', f'{k}.yml')
    if k not in orijinal and os.path.exists(p):
        orijinal[k] = open(p, encoding='utf-8').read()

ort = lambda v: round(statistics.mean(v), 3) if v else None
f2 = lambda v: '-' if v is None else f'{v:.2f}'
sonuc = {'olay_sayisi': len(olay), 'niyet_uyusmazligi': uyusmaz, 'hazir_kurallar': {}, 'gruplar': {}, 'kural_bazinda': {}}
print('\nHazir SigmaHQ kurallari (varyasyon seti):')
for k in OLCUTLER:
    if k in orijinal:
        h = olc(orijinal[k], k)
        sonuc['hazir_kurallar'][k] = h
        print(f"  {k:44} hedef={len(H[k])} P={f2(h['precision'])} R={f2(h['recall'])} F1={f2(h['F1'])} (FP={h['FP']} FN={h['FN']})")

g, kb = collections.defaultdict(list), collections.defaultdict(list)
for klasor in sys.argv[1:]:
    for l in open(os.path.join(klasor, 'kayit.jsonl'), encoding='utf-8'):
        s = json.loads(l)
        if not s['gecerli']:
            continue
        m = olc(s['kural'], s['kural_id'])
        anahtar = f"{s['gorev']}|{s['tur_grubu']}|{s['kosul']}"
        g[anahtar].append(m)
        kb[f"{s['kural_id']}|{s['gorev']}|{s['kosul']}"].append(m['F1'])
print('\nModel kurallari (varyasyon seti; gecerli ciktilar, ortalama):')
for key in sorted(g):
    ms = g[key]
    o = dict(n=len(ms), precision=ort([m['precision'] for m in ms if m['precision'] is not None]),
             recall=ort([m['recall'] for m in ms if m['recall'] is not None]),
             F1=ort([m['F1'] for m in ms if m['F1'] is not None]))
    sonuc['gruplar'][key] = o
    print(f"  {key:44} n={o['n']:3} P={f2(o['precision'])} R={f2(o['recall'])} F1={f2(o['F1'])}")
sonuc['kural_bazinda'] = {k: ort([x for x in v if x is not None]) for k, v in sorted(kb.items())}
out = os.path.join(sys.argv[1], 'varyasyon_ozet.json')
json.dump(sonuc, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('->', out)

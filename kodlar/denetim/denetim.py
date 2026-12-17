# Bagimsiz denetim: kayit.jsonl'daki kurallari yeniden calistirir, olcutleri kendi kodumuzla hesaplar,
# ozet.json ile karsilastirir ve istemlerde dogrulama/test sizintisi arar. Kullanim: PROJE_NIHAI'den
#   py -3 <bu dosya> sonuclar_loglar\yeni_deney_<zaman>
import sys, os, json, gzip, collections, statistics
sys.path.insert(0, os.path.join('kodlar', 'hat'))
from degerlendir import Degerlendirici

kosu = sys.argv[1]
satir = json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8'))
for i, s in enumerate(satir): s['event_id'] = f'r{i}'
# davranis = anahtar; her anahtarin bolumu ve (bolum, image, cl) uclusu
davr = {}
for s in satir:
    davr.setdefault(s['anahtar'], (s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or ''))
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
etiket = {k: {(x['bolum'], x['Image'].lower(), x['CommandLine']): x['etiket'] for x in v} for k, v in E.items()}

def sayim(eslesen, kural, bolum):
    tp = fp = fn = tn = 0
    for a, u in davr.items():
        if u[0] != bolum: continue
        e = etiket[kural].get(u)
        if e == 'sarmalayici': continue
        h, m = e == 'hedef', a in eslesen
        if h and m: tp += 1
        elif m: fp += 1
        elif h: fn += 1
        else: tn += 1
    return dict(TP=tp, FP=fp, FN=fn, TN=tn)

def prf(c):
    p = c['TP'] / (c['TP'] + c['FP']) if c['TP'] + c['FP'] else None
    r = c['TP'] / (c['TP'] + c['FN']) if c['TP'] + c['FN'] else None
    f = 2 * c['TP'] / (2 * c['TP'] + c['FP'] + c['FN']) if c['TP'] + c['FP'] + c['FN'] else None
    return p, r, f

GIZLI = {'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'}
deg = Degerlendirici(satir, 'pysigma', None, os.path.join(os.environ.get('TEMP', '.'), 'denetim_tmp'), alanlar='hepsi', gizli_alanlar=GIZLI)
def es(kural_yaml):
    m = deg.calistir(kural_yaml)
    return {satir[int(e[1:])]['anahtar'] for e, v in m.items() if v}

gorevler = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8'))}
orijinal = {}
for g in gorevler.values(): orijinal.setdefault(g['kural_id'], g['orijinal_yaml'])
# K-30: gorevler.json'da metni olmayan yeni kurallarin SigmaHQ metni
for f in os.listdir(os.path.join('veriler', 'sigmahq')):
    if f.endswith('.yml'):
        orijinal.setdefault(f[:-4], open(os.path.join('veriler', 'sigmahq', f), encoding='utf-8').read())

# sizinti icin: dogrulama ve test bolumune ozgu komut satirlari (uzunluk >= 20)
ozgu = {b: {u[2] for u in davr.values() if u[0] == b and len(u[2]) >= 20} for b in ('dogrulama', 'test')}
gelistirme_cl = {u[2] for u in davr.values() if u[0] == 'duzeltme'}

# Birden fazla klasor verilirse kayitlar birlestirilir (or. 8 + 9 kural Llama); ozet.json karsilastirmasi ilk klasorle yapilir.
kayit = [json.loads(l) for k_ in sys.argv[1:] for l in open(os.path.join(k_, 'kayit.jsonl'), encoding='utf-8')]
uyusmaz, sizinti, grup = [], collections.Counter(), collections.defaultdict(list)
bas_cache = {}
bitis = collections.Counter()
for r in kayit:
    for t in r['turlar']:
        for d in t['denemeler']:
            bitis[(d.get('yanit') or {}).get('bitis_nedeni')] += 1
    # sizinti: istemlerde dogrulama/test komut satiri gecmesin
    for t in r['turlar']:
        for d in t['denemeler']:
            for b in ('dogrulama', 'test'):
                for cl in ozgu[b]:
                    if cl in d['istem'] and not any(cl in g and g != cl for g in ()):
                        if not any(cl in g for g in gelistirme_cl):
                            sizinti[(b, r['is_id'], cl[:80])] += 1
    key = (r['gorev'], r['tur_grubu'], r['kosul'])
    x = dict(gecerli=bool(r['gecerli']))
    if r['gorev'] == 'duzeltme':
        bas_yaml = orijinal[r['kural_id']] if r['tur_grubu'] == 'gercek_hata' else gorevler[r['is_id']]['model_yaml']
        if r['is_id'] not in bas_cache:
            bas_cache[r['is_id']] = prf(sayim(es(bas_yaml), r['kural_id'], 'test'))[2]
        x['bas_F1'] = bas_cache[r['is_id']]
    if r['gecerli']:
        c = sayim(es(r['kural']), r['kural_id'], 'test')
        x['c'] = c
        x['P'], x['R'], x['F1'] = prf(c)
        k = r['test']
        if (k['TP'], k['FP'], k['FN']) != (c['TP'], c['FP'], c['FN']):
            uyusmaz.append((r['is_id'], r['kosul'], r['tekrar'], k, c))
        if r['gorev'] == 'duzeltme' and x['F1'] is not None and x['bas_F1'] is not None:
            x['kazanc'] = x['F1'] - x['bas_F1']
    grup[key].append(x)

ort = lambda v: round(statistics.mean(v), 3) if v else None
ozet = json.load(open(os.path.join(kosu, 'ozet.json'), encoding='utf-8'))['gruplar']
print('GRUP | gecerli | P R F1 | bas_F1 kazanc | TP FP FN TN (toplam) || ozet.json')
for key, xs in sorted(grup.items()):
    g = [x for x in xs if x['gecerli']]
    top = {k: sum(x['c'][k] for x in g) for k in ('TP', 'FP', 'FN', 'TN')} if g else {}
    satir_ = dict(gecerli=f"{len(g)}/{len(xs)}", P=ort([x['P'] for x in g if x['P'] is not None]),
                  R=ort([x['R'] for x in g if x['R'] is not None]), F1=ort([x['F1'] for x in g if x['F1'] is not None]),
                  bas=ort([x['bas_F1'] for x in xs if x.get('bas_F1') is not None]) if key[0] == 'duzeltme' else None,
                  kazanc=ort([x['kazanc'] for x in g if 'kazanc' in x]) if key[0] == 'duzeltme' else None)
    oz = ozet.get(f'{key[1]}|{key[2]}', {})
    print('/'.join(key), satir_, top, '||', {k: oz.get(k) for k in ('gecerli', 'precision', 'recall', 'F1', 'baslangic_F1', 'onarim_kazanci')})
print('\nKayit sayisi:', len(kayit), '| model cagrisi bitis nedenleri:', dict(bitis))
print('TP/FP/FN uyusmazligi:', len(uyusmaz))
for u in uyusmaz[:10]: print('  ', u)
print('Sizinti (istemde dogrulama/test komut satiri):', len(sizinti))
for k, v in list(sizinti.items())[:15]: print('  ', k, v)

# Hazir SigmaHQ kurallarinin test olcumu (ozet.json 'hazir_kurallar_test' ile karsilastirma)
oz_h = json.load(open(os.path.join(kosu, 'ozet.json'), encoding='utf-8')).get('hazir_kurallar_test', {})
print('\nHazir kurallar (test): kural | bagimsiz TP FP FN TN F1 || ozet.json TP FP FN')
for k in oz_h:
    c = sayim(es(orijinal[k]), k, 'test')
    f = prf(c)[2]
    ok = (c['TP'], c['FP'], c['FN']) == (oz_h[k]['TP'], oz_h[k]['FP'], oz_h[k]['FN'])
    print(f"  {k:<44} {c['TP']:>3} {c['FP']:>3} {c['FN']:>3} {c['TN']:>4} {'-' if f is None else round(f, 3)} || {oz_h[k]['TP']} {oz_h[k]['FP']} {oz_h[k]['FN']} {'AYNI' if ok else 'FARKLI'}")

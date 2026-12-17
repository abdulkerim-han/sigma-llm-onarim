# BENIOKU: K-44 istatistikleri. Ham kosu kayitlarindaki TP/FP/FN sayilarindan bagimsiz hesap (istatistik.py'yi kullanmaz).
# Kesin Wilcoxon + kesin isaret cevirme testi + bootstrap GA + etki buyuklugu + Holm. Cikti: konsol ve istatistik_K44.json
# Kullanim (PROJE_NIHAI'den): py -3.13 kodlar\analiz\istatistik_v2.py > sonuclar_loglar\istatistik_K44.txt
import collections, json, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
S = 'sonuclar_loglar/yeni_deney_'
KOSULAR = {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'],
           'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}
GRUPLAR = [('kontrollu_bozma', 'amac'), ('kontrollu_bozma', 'geri_bildirim'), ('gercek_hata', 'amac'),
           ('gercek_hata', 'geri_bildirim'), ('uretim', 'aciklama'), ('uretim', 'ornekli'), ('uretim', 'dongu')]
TOHUM, B = 20261114, 10000
veri = {m: [json.loads(l) for k in ks for l in open(f'{S}{k}/kayit.jsonl', encoding='utf-8')] for m, ks in KOSULAR.items()}

destek = {}
for kayit in veri.values():
    for r in kayit:
        for t in (r.get('test'), (r.get('baslangic') or {}).get('test')):
            if t:
                n = t['TP'] + t['FN']
                assert destek.setdefault(r['kural_id'], n) == n, r['kural_id']

def sayim(r, kip):
    """(TP, FP, FN) ya da None. kip: A (baslangic korunur), B (gecersiz = 0), G (yalniz gecerli)."""
    if r['gecerli']:
        t = r['test']
    elif kip == 'G':
        return None
    elif kip == 'A' and r['gorev'] == 'duzeltme':
        t = r['baslangic']['test']
    else:
        return 0, 0, destek[r['kural_id']]
    return t['TP'], t['FP'], t['FN']

def f1(s):
    tp, fp, fn = s
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0

def sec(m, g):
    return [r for r in veri[m] if (r['tur_grubu'], r['kosul']) == g]

def kural_f1(m, g, kip, sifir_dahil=False):
    gorev = collections.defaultdict(list)
    for r in sec(m, g):
        s = sayim(r, kip)
        if s is not None and (destek[r['kural_id']] or sifir_dahil):
            gorev[r['kural_id'], r['is_id']].append(f1(s))
    kural = collections.defaultdict(list)
    for (k, _), v in gorev.items():
        kural[k].append(np.mean(v))
    return {k: float(np.mean(v)) for k, v in kural.items()}

def mikro(m, g, kip):
    t = np.array([s for r in sec(m, g) if destek[r['kural_id']] and (s := sayim(r, kip)) is not None])
    return f1(t.sum(0)) if len(t) else None

def isaretler(n):
    return ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1

def testler(f):
    d = np.array([x for x in f if abs(x) > 1e-12]); n = len(d)
    if n == 0:
        return dict(n0=0, p_wilcoxon=1.0, p_isaret=1.0, r=0.0)
    a = np.round(np.abs(d), 12)
    sira = np.array([(a < x).sum() + ((a == x).sum() + 1) / 2 for x in a])
    I = isaretler(n)
    W = (np.sign(d) * sira).sum()
    pw = (np.abs(I @ sira) >= abs(W) - 1e-9).mean()
    pi = (np.abs(I @ np.abs(d)) >= abs(d.sum()) - 1e-12).mean()
    return dict(n0=n, p_wilcoxon=float(pw), p_isaret=float(pi), r=float(W / sira.sum()))

def karsilastir(ad, a, b):
    ortak = sorted(set(a) & set(b))
    if not ortak:
        return dict(ad=ad, n=0)
    f = np.array([b[k] - a[k] for k in ortak])
    rng = np.random.default_rng(TOHUM)
    bs = f[rng.integers(0, len(f), (B, len(f)))].mean(1)
    alt, ust = np.percentile(bs, [2.5, 97.5])
    return dict(ad=ad, n=len(f), ort1=float(np.mean([a[k] for k in ortak])), ort2=float(np.mean([b[k] for k in ortak])),
                fark=float(f.mean()), alt=float(alt), ust=float(ust), **testler(f))

def holm(ps):
    s = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0.0] * len(ps); m = 0.0
    for j, i in enumerate(s):
        m = max(m, min(1.0, (len(ps) - j) * ps[i])); out[i] = m
    return out

def aileler(kip, sifir=False):
    D = {m: {g: kural_f1(m, g, kip, sifir) for g in GRUPLAR} for m in KOSULAR}
    ad = lambda g: '/'.join(g)
    def kosul(ms):
        return [karsilastir(f'{m}: {g} {k2} - {k1}', D[m][g, k1], D[m][g, k2]) for m in ms for g, k1, k2 in
                [('kontrollu_bozma', 'amac', 'geri_bildirim'), ('gercek_hata', 'amac', 'geri_bildirim'),
                 ('uretim', 'aciklama', 'ornekli'), ('uretim', 'ornekli', 'dongu')]]
    return {'a) Taban modeller: kosul': kosul(['Llama', 'Phi', 'Gemma']),
            'b) Taban modeller arasi': [karsilastir(f'{m} - Llama: {ad(g)}', D['Llama'][g], D[m][g]) for m in ('Phi', 'Gemma') for g in GRUPLAR],
            'c) LoRA - taban': [karsilastir(f'{m}-LoRA - {m}: {ad(g)}', D[m][g], D[f'{m}-LoRA'][g]) for m in ('Phi', 'Llama') for g in GRUPLAR],
            'd) LoRA modelleri: kosul': kosul(['Phi-LoRA', 'Llama-LoRA'])}

print('Test destegi (hedef sayisi):', dict(sorted(destek.items())))
cikti = {'destek': destek, 'olcutler': {}, 'testler': {}}
print('\n=== OLCUTLER (test; destek 0 kural haric). A: gecersiz duzeltme=baslangic, B: gecersiz=0, G: yalniz gecerli ===')
print(f'{"model":11}{"grup":32}{"gecerlilik":>12}{"makroA":>8}{"makroB":>8}{"makroG (n kural)":>18}{"mikroA":>8}{"mikroB":>8}{"mikroG":>8}')
for m in KOSULAR:
    for g in GRUPLAR:
        rs = sec(m, g); gec = sum(r['gecerli'] for r in rs)
        K = {k: kural_f1(m, g, k) for k in 'ABG'}; M = {k: mikro(m, g, k) for k in 'ABG'}
        o = dict(deneme=len(rs), gecerli=gec, n_kural=len(K['A']), n_kural_G=len(K['G']),
                 **{f'makro{k}': float(np.mean(list(v.values()))) if v else None for k, v in K.items()}, **{f'mikro{k}': v for k, v in M.items()})
        cikti['olcutler'][f'{m}|{"/".join(g)}'] = o
        y = lambda v: '-' if v is None else f'{v:.3f}'
        print(f'{m:11}{"/".join(g):32}{f"{gec}/{len(rs)}":>12}{y(o["makroA"]):>8}{y(o["makroB"]):>8}{y(o["makroG"]) + " (" + str(len(K["G"])) + ")":>18}{y(M["A"]):>8}{y(M["B"]):>8}{y(M["G"]):>8}')

def yaz(baslik, F, anahtar):
    print(f'\n=== {baslik} ===')
    hepsi = [x for v in F.values() for x in v if x['n']]
    for x, p in zip(hepsi, holm([x['p_wilcoxon'] for x in hepsi])):
        x['holm_tum'] = p
    for aile, v in F.items():
        v2 = [x for x in v if x['n']]
        for x, p in zip(v2, holm([x['p_wilcoxon'] for x in v2])):
            x['holm'] = p
        print(f'-- {aile} ({len(v2)} test)')
        for x in v:
            if not x['n']:
                print(f'  {x["ad"]:52} ortak kural yok'); continue
            print(f'  {x["ad"]:52} n={x["n"]:>2} (0 olmayan {x["n0"]:>2}) {x["ort1"]:.3f}->{x["ort2"]:.3f} fark={x["fark"]:+.3f} '
                  f'[{x["alt"]:+.3f}; {x["ust"]:+.3f}] r={x["r"]:+.2f} pW={x["p_wilcoxon"]:.4f} pIsaret={x["p_isaret"]:.4f} Holm={x["holm"]:.4f} HolmTum={x["holm_tum"]:.4f}')
    cikti['testler'][anahtar] = F

yaz('BIRINCIL (A: gecersiz duzeltme = baslangic, gecersiz uretim = 0; destek 0 kural haric)', aileler('A'), 'A')
yaz('UCTAN UCA (B: gecersiz = 0; destek 0 kural haric)', aileler('B'), 'B')
yaz('IKINCIL (G: yalniz gecerli ciktilar; destek 0 kural haric)', aileler('G'), 'G')
yaz('ESKI TANIM (A, destek 0 kuralda F1 = 0; K-36/K-39/K-41 ile karsilastirma)', aileler('A', True), 'A_eski')
json.dump(cikti, open('sonuclar_loglar/istatistik_K44.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

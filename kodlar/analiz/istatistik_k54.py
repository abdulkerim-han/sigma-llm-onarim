# BENIOKU: K-54 analizi (Gemma 3 1B / 4B / 12B, ayni aile, ince ayarsiz). Yontem K-54 ve K-55 duzeltmesinde sonuc gorulmeden yazildi; olcutler K-44.
# Holm ailesi (8 test): {4B - 1B, 12B - 4B} x {1. grup (kontrollu bozma), 2. grup} x {amac, geri_bildirim}. Uretim, 3a ve 3b betimsel.
# Kaynak: 1B ve 12B (uc grup) ile 4B 1. grup: Kaggle K-54 (notebookc056f4d494, surum 1 + 3; surum 2 kullanilmaz, K-54 eki); 4B 2. grup ve 3b: D-16 Kaggle olcumu (ayni ortam).
# Tanimlar istatistik_k53.py ile ayni (kopyalandi).
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\istatistik_k54.py > sonuclar_loglar\istatistik_k54.txt
import collections, glob, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
K54 = sorted(glob.glob('sonuclar_loglar/kaggle_k54_2026122*/olcum'))   # surum 1 ve sonraki surumler; her klasor icin en uzun kayit alinir
D16 = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
OZET = {'1B': 'gemma3:1b', '4B': 'gemma3:4b', '12B': 'gemma3:12b'}
BEKLENEN_OZET = {'1B': '97558784bdc9', '4B': '68ceab7e468a', '12B': 'b92b218582c5'}   # K-54
N = {'g1': 459, 'g2': 492, 'g3': 108}
def k54(m, g):
    aday = [p for d in K54 for p in glob.glob(f'{d}/yeni_deney_k53_gemma3_{m.lower()}_{g}/kayit.jsonl')]
    return max((oku(p) for p in aday), key=len) if aday else []
V = {}
for m in ('1B', '4B', '12B'):
    for g in ('g1', 'g2', 'g3'):
        if m == '4B' and g != 'g1':
            V[m, g] = oku(f'{D16}gemma{"-g3" if g == "g3" else ""}/kayit.jsonl')
        else:
            V[m, g] = k54(m, g)
EKSIK = {k: len(R) for k, R in V.items() if len(R) != N[k[1]]}
print('kayit sayilari:', {f'{m}|{g}': len(R) for (m, g), R in V.items()}, '| eksik:', EKSIK or 'yok')
# K-54 eki (20.12.2026, 12B sonuclari gorulmeden): kota yuzunden yalniz 12B g3 (3b, betimsel) eksik kalabilir; o zaman 12B 3b raporlanmaz.
for (m, g), R in V.items():   # Denetim 12 bulgu 2: deneme tekilligi (birlesik devam dosyalari icin)
    assert len({(r['is_id'], r['kosul'], r['tekrar']) for r in R}) == len(R), f'{m} {g}: yinelenen deneme'
assert all(len(R) <= N[g] for (m, g), R in V.items()), 'beklenenden fazla kayit'
assert not set(EKSIK) - {('12B', 'g3')}, 'Eksik kayit var; analiz tam veriyle yapilir (K-54).'
G3_12B_YOK = ('12B', 'g3') in EKSIK and len(V['12B', 'g3']) < N['g3']
if G3_12B_YOK:
    print(f"NOT: 12B g3 eksik ({len(V['12B', 'g3'])}/108); K-54 ekine gore 12B icin 3b raporlanmaz.")
    V['12B', 'g3'] = []
for (m, g), R in V.items():
    if G3_12B_YOK and (m, g) == ('12B', 'g3'): continue
    ad = {r.get('model') for r in R}; assert ad == {OZET[m]}, (m, g, ad)
for d in K54:
    for p in glob.glob(f'{d}/yeni_deney_k53_gemma3_*/ortam_*.json'):
        o = json.load(open(p)); (ad, oz), = o['modeller'].items()
        m = {v: k for k, v in OZET.items()}[ad]; assert oz.startswith(BEKLENEN_OZET[m]), (p, oz[:12])
        assert o['ollama'] == '0.40.22' and 'T4' in o['gpu'], p
G3 = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))}
OLC3 = {g for g, x in G3.items() if x['testte_olculur']}
KOS = ('amac', 'geri_bildirim')
TOHUM, B = 20261114, 10000
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]

destek = {}
for R in V.values():
    for r in R:
        for t in (r.get('test'), (r.get('baslangic') or {}).get('test')):
            if t:
                assert destek.setdefault(r['kural_id'], t['TP'] + t['FN']) == t['TP'] + t['FN'], r['kural_id']

def f1(t):
    tp, fp, fn = t
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0

ucl = lambda t: (t['TP'], t['FP'], t['FN'])

def sayim(r, kip):
    """A: gecersiz duzeltme = baslangic kurali, gecersiz uretim = 0; B: gecersiz = 0; G: yalniz gecerli; S: baslangic kurali."""
    if kip == 'S':
        return ucl(r['baslangic']['test'])
    if r['gecerli']:
        return ucl(r['test'])
    if kip == 'G':
        return None
    if kip == 'A' and r['gorev'] == 'duzeltme':
        return ucl(r['baslangic']['test'])
    return 0, 0, destek[r['kural_id']]

def kural_f1(R, sec, kip):
    gorev = collections.defaultdict(list)
    for r in R:
        if not sec(r) or not destek[r['kural_id']]:
            continue
        s = sayim(r, kip)
        if s is not None:
            gorev[r['kural_id'], r['is_id']].append(f1(s))
    kural = collections.defaultdict(list)
    for (k, _), v in gorev.items():
        kural[k].append(np.mean(v))
    return {k: float(np.mean(v)) for k, v in kural.items()}

def testler(f):
    d = np.array([x for x in f if abs(x) > 1e-12]); n = len(d)
    if n == 0:
        return dict(n0=0, p_wilcoxon=1.0, p_isaret=1.0, r=0.0)
    a = np.round(np.abs(d), 12)
    sira = np.array([(a < x).sum() + ((a == x).sum() + 1) / 2 for x in a])
    I = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1
    W = (np.sign(d) * sira).sum()
    return dict(n0=n, p_wilcoxon=float((np.abs(I @ sira) >= abs(W) - 1e-9).mean()),
                p_isaret=float((np.abs(I @ np.abs(d)) >= abs(d.sum()) - 1e-12).mean()), r=float(W / sira.sum()))

def karsilastir(ad, a, b, test=True):
    ortak = sorted(set(a) & set(b))
    if not ortak:
        return dict(ad=ad, n=0)
    f = np.array([b[k] - a[k] for k in ortak])
    bs = f[np.random.default_rng(TOHUM).integers(0, len(f), (B, len(f)))].mean(1)
    alt, ust = np.percentile(bs, [2.5, 97.5])
    x = dict(ad=ad, n=len(f), ort1=float(np.mean([a[k] for k in ortak])), ort2=float(np.mean([b[k] for k in ortak])),
             fark=float(f.mean()), alt=float(alt), ust=float(ust), iyi=int((f > 1e-12).sum()), kotu=int((f < -1e-12).sum()))
    if test:
        x.update(testler(f))
    return x

def holm(ps):
    s = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0.0] * len(ps); m = 0.0
    for j, i in enumerate(s):
        m = max(m, min(1.0, (len(ps) - j) * ps[i])); out[i] = m
    return out

def satir(x):
    if not x['n']:
        return f'  {x["ad"]:50} ortak kural yok'
    s = (f'  {x["ad"]:50} n={x["n"]:>2} {x["ort1"]:.3f}->{x["ort2"]:.3f} fark={x["fark"]:+.3f} [{x["alt"]:+.3f}; {x["ust"]:+.3f}] '
         f'iyi/kotu={x["iyi"]}/{x["kotu"]}')
    if 'p_wilcoxon' in x:
        s += f' r={x["r"]:+.2f} pW={x["p_wilcoxon"]:.4f} pIsaret={x["p_isaret"]:.4f}'
    if 'holm' in x:
        s += f' Holm={x["holm"]:.4f}'
    return s

# grup secicileri
GRUP = {'1. grup (kontrollu bozma)': ('g1', lambda kos: lambda r: r['tur_grubu'] == 'kontrollu_bozma' and r['kosul'] == kos),
        '2. grup (gorulmeyen bozma)': ('g2', lambda kos: lambda r: r['kosul'] == kos),
        '3a (1. grubun gercek hata gorevleri)': ('g1', lambda kos: lambda r: r['tur_grubu'] == 'gercek_hata' and r['kosul'] == kos),
        '3b (SigmaHQ gecmisi, olculebilen gorevler)': ('g3', lambda kos: lambda r: r['kosul'] == kos and r['is_id'] in OLC3)}

cikti = {'kaynak': K54 + [D16], 'destek': destek, 'eksik': {f'{m}|{g}': n for (m, g), n in EKSIK.items()}}
F = {}
MOD = ('1B', '4B', '12B')
print('#' * 100 + '\n# K-54: Gemma 3 1B / 4B / 12B (ince ayarsiz; Kaggle T4; 3 tekrar)\n' + '#' * 100)
print(f'\n{"model":6}{"grup":44}{"kosul":15}{"gecerlilik":>11}{"basl.":>7}{"makroA":>8}{"kazancA":>9}{"makroB":>8}{"makroG(n)":>11}{"kotulesen":>10}')
for gad, (g, secf) in GRUP.items():
    for m in MOD:
        if G3_12B_YOK and m == '12B' and g == 'g3': continue
        for kos in KOS:
            R = V[m, g]; sec = secf(kos); rs = [r for r in R if sec(r)]
            for kip in 'ABGS':
                F[m, gad, kos, kip] = kural_f1(R, sec, kip)
            A, S_ = F[m, gad, kos, 'A'], F[m, gad, kos, 'S']
            kot = sum(A[k] < S_[k] - 1e-12 for k in A)
            o = dict(deneme=len(rs), gecerli=sum(r['gecerli'] for r in rs), n_kural=len(A), n_kural_G=len(F[m, gad, kos, 'G']),
                     **{f'makro{k}': float(np.mean(list(F[m, gad, kos, k].values()))) if F[m, gad, kos, k] else None for k in 'ABGS'}, kotulesen=kot)
            o['kazancA'] = o['makroA'] - o['makroS']
            cikti.setdefault('olcutler', {})[f'{m}|{gad}|{kos}'] = o
            yG = '-' if o['makroG'] is None else f'{o["makroG"]:.3f}'
            print(f'{m:6}{gad:44}{kos:15}{o["gecerli"]:>5}/{o["deneme"]:<5}{o["makroS"]:7.3f}{o["makroA"]:8.3f}{o["kazancA"]:+9.3f}'
                  f'{o["makroB"]:8.3f}{yG + "(" + str(o["n_kural_G"]) + ")":>11}{f"{kot}/{len(A)}":>10}')
print('\n=== URETIM (betimsel; A: gecersiz = 0) ===')
for m in MOD:
    for kos in ('aciklama', 'ornekli', 'dongu'):
        R = V[m, 'g1']; sec = lambda r, kos=kos: r['tur_grubu'] == 'uretim' and r['kosul'] == kos
        A = kural_f1(R, sec, 'A'); rs = [r for r in R if sec(r)]
        F[m, 'uretim', kos, 'A'] = A
        cikti.setdefault('uretim', {})[f'{m}|{kos}'] = dict(gecerli=sum(r['gecerli'] for r in rs), deneme=len(rs), makroA=float(np.mean(list(A.values()))), n=len(A))
        print(f'  {m:6}{kos:10} gecerli {sum(r["gecerli"] for r in rs):>2}/{len(rs)}  makroA={np.mean(list(A.values())):.3f} (n kural {len(A)})')
for kip, baslik in (('A', 'BIRINCIL (A)'), ('B', 'EK (B: gecersiz = 0)'), ('G', 'EK (G: yalniz gecerli)')):
    T = [karsilastir(f'{b} - {a} | {gad[:8]} | {kos}', F[a, gad, kos, kip], F[b, gad, kos, kip])
         for a, b in (('1B', '4B'), ('4B', '12B')) for gad in list(GRUP)[:2] for kos in KOS]
    for x, p in zip(T, holm([x['p_wilcoxon'] for x in T])):
        x['holm'] = p
    print(f'\n=== HOLM AILESI (8 test), {baslik}; kural duzeyinde kesin Wilcoxon ===')
    for x in T:
        print(satir(x))
    cikti.setdefault('aile', {})[kip] = T
print('\n=== BETIMSEL: 3a, 3b ve uretim (A) ===')
for a, b in (('1B', '4B'), ('4B', '12B')):
    for gad in list(GRUP)[2:]:
        if G3_12B_YOK and b == '12B' and GRUP[gad][0] == 'g3': continue
        for kos in KOS:
            x = karsilastir(f'{b} - {a} | {gad[:3]} | {kos}', F[a, gad, kos, 'A'], F[b, gad, kos, 'A'], test=False)
            print(satir(x)); cikti.setdefault('betimsel', []).append(x)
    for kos in ('aciklama', 'ornekli', 'dongu'):
        x = karsilastir(f'{b} - {a} | uretim | {kos}', F[a, 'uretim', kos, 'A'], F[b, 'uretim', kos, 'A'], test=False)
        print(satir(x)); cikti.setdefault('betimsel', []).append(x)
json.dump(cikti, open('sonuclar_loglar/istatistik_k54.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('\n-> sonuclar_loglar/istatistik_k54.json')

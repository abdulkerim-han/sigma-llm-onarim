# BENIOKU: K-53 analizi (gercek hata orneklerinin etkisi). Yontem sonuc gorulmeden yazildi: K-53, eki, ucuncu ve dorduncu eki; olcutler K-44.
# Ana Holm ailesi (8 test): {v1_boyu, tam} - gercek_yok x {1. grup (kontrollu bozma), 2. grup} x {amac, geri_bildirim}; birincil test v1_boyu - gercek_yok.
# Betimsel: tam - v1_boyu (boyut), 3a (1. grubun gercek hata gorevleri), 3b, uretim, kotulestirilen kural orani, D-16 taban/Kasim LoRA ile karsilastirma.
# Ablasyon ailesi 2. Kaggle oturumu bitince ayrica hesaplanir (aile buyuklugu sonuctan once sabit; yarim setlerle hesaplanmaz).
# Kaynak: sonuclar_loglar/kaggle_k53_20261219 (notebook67e64e1bb9). Hesap istatistik_grup2_3b.py ve istatistik_v2.py ile ayni tanimlar.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\istatistik_k53.py > sonuclar_loglar\istatistik_k53.txt
import collections, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
K = 'sonuclar_loglar/kaggle_k53_20261219/olcum/yeni_deney_k53_'
D16 = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
KOS = ('amac', 'geri_bildirim')
TOHUM, B = 20261114, 10000
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
SET = ('gercek_yok', 'v1_boyu', 'tam')
V = {(s, g): oku(f'{K}{s}_{g}/kayit.jsonl') for s in SET for g in ('g1', 'g2', 'g3')}
for (s, g), R in V.items():
    assert len(R) == {'g1': 459, 'g2': 492, 'g3': 108}[g], (s, g, len(R))
TABAN = {('Llama', g): oku(f'{D16}llama{"-g3" if g == "g3" else ""}/kayit.jsonl') for g in ('g2', 'g3')}
TABAN.update({('Llama-LoRA (Kasim)', g): oku(f'{D16}llama-lora{"-g3" if g == "g3" else ""}/kayit.jsonl') for g in ('g2', 'g3')})
G3 = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))}
OLC3 = {g for g, x in G3.items() if x['testte_olculur']}

destek = {}
for R in list(V.values()) + list(TABAN.values()):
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
cikti = {'kaynak': K, 'destek': destek}
F = {}   # (set, grup, kos, kip) -> {kural: F1}
print('#' * 100 + '\n# K-53: gercek hata orneklerinin etkisi (Llama 3.1 8B LoRA, Kaggle T4; 3 tekrar)\n' + '#' * 100)
print(f'\n{"set":12}{"grup":44}{"kosul":15}{"gecerlilik":>11}{"basl.":>7}{"makroA":>8}{"kazancA":>9}{"makroB":>8}{"makroG(n)":>11}{"kotulesen":>10}{"kopya":>6}')
for gad, (g, secf) in GRUP.items():
    for s in SET:
        for kos in KOS:
            R = V[s, g]; sec = secf(kos)
            rs = [r for r in R if sec(r)]
            for kip in 'ABGS':
                F[s, gad, kos, kip] = kural_f1(R, sec, kip)
            A, S_ = F[s, gad, kos, 'A'], F[s, gad, kos, 'S']
            kot = sum(A[k] < S_[k] - 1e-12 for k in A)
            o = dict(deneme=len(rs), gecerli=sum(r['gecerli'] for r in rs), n_kural=len(A), n_kural_G=len(F[s, gad, kos, 'G']),
                     **{f'makro{k}': float(np.mean(list(F[s, gad, kos, k].values()))) if F[s, gad, kos, k] else None for k in 'ABGS'},
                     kotulesen=kot, kopya=sum(bool(r.get('kopya')) for r in rs if r['gecerli']))
            o['kazancA'] = o['makroA'] - o['makroS']
            cikti.setdefault('olcutler', {})[f'{s}|{gad}|{kos}'] = o
            yG = '-' if o['makroG'] is None else f'{o["makroG"]:.3f}'
            print(f'{s:12}{gad:44}{kos:15}{o["gecerli"]:>5}/{o["deneme"]:<5}{o["makroS"]:7.3f}{o["makroA"]:8.3f}{o["kazancA"]:+9.3f}'
                  f'{o["makroB"]:8.3f}{yG + "(" + str(o["n_kural_G"]) + ")":>11}{f"{kot}/{len(A)}":>10}{o["kopya"]:>6}')
print('basl. = baslangic (bozuk/eski) kuralin makro-F1; kazancA = makroA - basl.; kotulesen = kural duzeyinde A < basl. olan kural / kural sayisi\n'
      '(K-53 eki "kotulestirilen kural orani"). Test destegi 0 olan kural F1 ortalamalarina girmez (K-44).')

print('\n=== URETIM (1. grup; betimsel; A: gecersiz = 0) ===')
for s in SET:
    for kos in ('aciklama', 'ornekli', 'dongu'):
        R = V[s, 'g1']; sec = lambda r, kos=kos: r['tur_grubu'] == 'uretim' and r['kosul'] == kos
        A = kural_f1(R, sec, 'A'); rs = [r for r in R if sec(r)]
        F[s, 'uretim', kos, 'A'] = A
        print(f'  {s:12}{kos:10} gecerli {sum(r["gecerli"] for r in rs):>2}/{len(rs)}  makroA={np.mean(list(A.values())):.3f} (n kural {len(A)})')

def aile(kip):
    T = []
    for s in ('v1_boyu', 'tam'):
        for gad in list(GRUP)[:2]:
            for kos in KOS:
                T.append(karsilastir(f'{s} - gercek_yok | {gad[:8]} | {kos}', F['gercek_yok', gad, kos, kip], F[s, gad, kos, kip]))
    for x, p in zip(T, holm([x['p_wilcoxon'] for x in T])):
        x['holm'] = p
    return T

for kip, baslik in (('A', 'BIRINCIL (A: gecersiz duzeltme = baslangic kurali)'), ('B', 'EK (B: gecersiz = 0)'), ('G', 'EK (G: yalniz gecerli ciktilar)')):
    print(f'\n=== ANA HOLM AILESI, {baslik}; 8 test, kural duzeyinde kesin Wilcoxon, Holm aile icinde ===')
    print('    birincil test: v1_boyu - gercek_yok (gercek orneklerin etkisi, egitim seti boyutu sabit)')
    T = aile(kip)
    for x in T:
        print(satir(x))
    cikti.setdefault('ana_aile', {})[kip] = T

print('\n=== BETIMSEL: boyut etkisi (tam - v1_boyu; Holm ailesine girmez, test verilmez; %95 bootstrap GA) ===')
for gad in GRUP:
    for kos in KOS:
        print(satir(karsilastir(f'tam - v1_boyu | {gad[:8]} | {kos}', F['v1_boyu', gad, kos, 'A'], F['tam', gad, kos, 'A'], test=False)))
print('\n=== BETIMSEL: gercek hataya aktarim (3a + 3b; K-53 dorduncu eki, onaylayici test yok) ===')
for s in ('v1_boyu', 'tam'):
    for gad in list(GRUP)[2:]:
        for kos in KOS:
            x = karsilastir(f'{s} - gercek_yok | {gad[:3]} | {kos}', F['gercek_yok', gad, kos, 'A'], F[s, gad, kos, 'A'], test=False)
            print(satir(x)); cikti.setdefault('gercek_hata', []).append(x)
print('\n=== BETIMSEL: uretim (A) ===')
for s in ('v1_boyu', 'tam'):
    for kos in ('aciklama', 'ornekli', 'dongu'):
        print(satir(karsilastir(f'{s} - gercek_yok | uretim | {kos}', F['gercek_yok', 'uretim', kos, 'A'], F[s, 'uretim', kos, 'A'], test=False)))

print('\n=== BETIMSEL: D-16 ile (ayni Kaggle ortami; 2. grup ve 3b; taban Llama ve Kasim LoRA) ===')
for gad, g in (('2. grup (gorulmeyen bozma)', 'g2'), ('3b (SigmaHQ gecmisi, olculebilen gorevler)', 'g3')):
    secf = GRUP[gad][1]
    for m in ('Llama', 'Llama-LoRA (Kasim)'):
        for kos in KOS:
            Fm = kural_f1(TABAN[m, g], secf(kos), 'A')
            for s in SET:
                print(satir(karsilastir(f'{s} - {m} | {gad[:8]} | {kos}', Fm, F[s, gad, kos, 'A'], test=False)))

json.dump(cikti, open('sonuclar_loglar/istatistik_k53.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('\n-> sonuclar_loglar/istatistik_k53.json')

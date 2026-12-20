# BENIOKU: 2. test grubu (gorulmeyen kontrollu bozmalar, K-46) ve 3b (SigmaHQ gecmisinden dogal hatalar, K-50) analizi.
# Kaynak: Kaggle olcum kosusu (K-47 ikinci eki), denetim: sonuclar_loglar/denetim_kaggle_olcum.txt.
# Yontem onceden yazildi: K-44 (olcutler, testler, Holm), K-46 madde 6-7 (ana aile: grup 2 LoRA - taban; tur bazinda betimsel),
# K-47 eki (yerel LoRA kosulari ile ortam esitligi), K-50 eki (3b betimsel; ezber olcusu; gelistirmede hatasi olmayan gorev
# geri bildirim karsilastirmasina girmez; testte olculemeyen gorev ayri sayilir). Hesap istatistik_v2.py ile ayni tanimlarla,
# bagimsiz yazildi. Kural, istem ya da komut metni yazdirmaz.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\istatistik_grup2_3b.py > sonuclar_loglar\istatistik_grup2_3b.txt
import collections, json, sys
import numpy as np, yaml
sys.stdout.reconfigure(encoding='utf-8')
K = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
MOD = {'Llama': 'llama', 'Phi': 'phi', 'Gemma': 'gemma', 'Llama-LoRA': 'llama-lora', 'Phi-LoRA': 'phi-lora'}
KOS = ('amac', 'geri_bildirim')
TOHUM, B = 20261114, 10000
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
V2 = {m: oku(f'{K}{d}/kayit.jsonl') for m, d in MOD.items()}
V3 = {m: oku(f'{K}{d}-g3/kayit.jsonl') for m, d in MOD.items()}
G3 = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))}

destek = {}
for V in (V2, V3):
    for R in V.values():
        for r in R:
            for t in (r.get('test'), r['baslangic']['test']):
                if t:
                    assert destek.setdefault(r['kural_id'], t['TP'] + t['FN']) == t['TP'] + t['FN'], r['kural_id']

def f1(t):
    tp, fp, fn = t
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0

def ucl(t):
    return t['TP'], t['FP'], t['FN']

def sayim(r, kip):
    """A: gecersiz = baslangic kurali; B: gecersiz = 0; G: yalniz gecerli; S: baslangic kurali."""
    if kip == 'S':
        return ucl(r['baslangic']['test'])
    if r['gecerli']:
        return ucl(r['test'])
    if kip == 'G':
        return None
    if kip == 'A':
        return ucl(r['baslangic']['test'])
    return 0, 0, destek[r['kural_id']]

def kural_f1(R, kos, kip, gorevler=None):
    gorev = collections.defaultdict(list)
    for r in R:
        if r['kosul'] != kos or not destek[r['kural_id']] or (gorevler is not None and r['is_id'] not in gorevler):
            continue
        s = sayim(r, kip)
        if s is not None:
            gorev[r['kural_id'], r['is_id']].append(f1(s))
    kural = collections.defaultdict(list)
    for (k, _), v in gorev.items():
        kural[k].append(np.mean(v))
    return {k: float(np.mean(v)) for k, v in kural.items()}

def mikro(R, kos, kip, gorevler=None):
    t = [s for r in R if r['kosul'] == kos and destek[r['kural_id']] and (gorevler is None or r['is_id'] in gorevler)
         and (s := sayim(r, kip)) is not None]
    return f1(np.array(t).sum(0)) if t else None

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
             fark=float(f.mean()), alt=float(alt), ust=float(ust))
    if test:
        x.update(testler(f))
    return x

def holm(ps):
    s = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0.0] * len(ps); m = 0.0
    for j, i in enumerate(s):
        m = max(m, min(1.0, (len(ps) - j) * ps[i])); out[i] = m
    return out

y = lambda v: '-' if v is None else f'{v:.3f}'
def satir(x, holm_var=True):
    if not x['n']:
        return f'  {x["ad"]:46} ortak kural yok'
    s = f'  {x["ad"]:46} n={x["n"]:>2} {x["ort1"]:.3f}->{x["ort2"]:.3f} fark={x["fark"]:+.3f} [{x["alt"]:+.3f}; {x["ust"]:+.3f}]'
    if 'p_wilcoxon' in x:
        s += f' (0 olmayan {x["n0"]:>2}) r={x["r"]:+.2f} pW={x["p_wilcoxon"]:.4f} pIsaret={x["p_isaret"]:.4f}'
    if holm_var and 'holm' in x:
        s += f' Holm={x["holm"]:.4f}'
    return s

cikti = {'destek': destek}
# ------------------------------------------------------------------ 2. GRUP
print('#' * 100 + '\n# 2. TEST GRUBU: egitimde gorulmeyen kontrollu bozmalar (82 gorev, 16 kural, 3 tekrar; K-46)\n' + '#' * 100)
sifir = sorted(k for k in {r['kural_id'] for r in V2['Llama']} if not destek[k])
print('Test destegi 0 olan kural (F1 ortalamalarina girmez, K-44 madde 2):', sifir or 'yok')
print(f'\n{"model":11}{"kosul":15}{"gecerlilik":>12}{"basl.":>7}{"makroA":>8}{"kazancA":>9}{"makroB":>8}{"makroG(n)":>12}{"mikroA":>8}{"kopya":>7}')
tab2 = {}
for m, R in V2.items():
    for kos in KOS:
        rs = [r for r in R if r['kosul'] == kos]; gec = sum(r['gecerli'] for r in rs)
        F = {k: kural_f1(R, kos, k) for k in 'ABGS'}
        o = dict(deneme=len(rs), gecerli=gec, kopya=sum(bool(r.get('kopya')) for r in rs if r['gecerli']),
                 **{f'makro{k}': float(np.mean(list(v.values()))) for k, v in F.items() if v}, n_kural=len(F['A']), n_kural_G=len(F['G']),
                 mikroA=mikro(R, kos, 'A'), mikroB=mikro(R, kos, 'B'))
        o['kazancA'] = o['makroA'] - o['makroS']
        tab2[m, kos] = (o, F)
        print(f'{m:11}{kos:15}{f"{gec}/{len(rs)}":>12}{o["makroS"]:7.3f}{o["makroA"]:8.3f}{o["kazancA"]:+9.3f}{o["makroB"]:8.3f}'
              f'{y(o.get("makroG")) + "(" + str(o["n_kural_G"]) + ")":>12}{y(o["mikroA"]):>8}{o["kopya"]:>7}')
cikti['grup2_olcutler'] = {f'{m}|{k}': v[0] for (m, k), v in tab2.items()}
print('basl. = baslangic (bozuk) kuralin makro-F1; kazancA = makroA - basl. (ayni kurallar). kopya = gecerli ciktilarda ornek kopyalama sayisi.')

def aile_yaz(baslik, aile, anahtar):
    print(f'\n=== {baslik} ===')
    hepsi = [x for v in aile.values() for x in v if x['n']]
    for x, p in zip(hepsi, holm([x['p_wilcoxon'] for x in hepsi])):
        x['holm_tum'] = p
    for ad, v in aile.items():
        v2 = [x for x in v if x['n']]
        for x, p in zip(v2, holm([x['p_wilcoxon'] for x in v2])):
            x['holm'] = p
        print(f'-- {ad} ({len(v2)} test, Holm aile icinde)')
        for x in v:
            print(satir(x))
    cikti.setdefault('grup2_testler', {})[anahtar] = aile

for kip, baslik in (('A', 'BIRINCIL (A: gecersiz duzeltme = baslangic kurali)'), ('B', 'UCTAN UCA (B: gecersiz = 0)'),
                    ('G', 'IKINCIL (G: yalniz gecerli ciktilar; modeller farkli alt kumelerde olculur)')):
    D = {m: {kos: tab2[m, kos][1][kip] for kos in KOS} for m in MOD}
    aile_yaz(baslik, {
        'ANA AILE (K-46 madde 6): LoRA - taban': [karsilastir(f'{m}-LoRA - {m}: {kos}', D[m][kos], D[f'{m}-LoRA'][kos]) for m in ('Llama', 'Phi') for kos in KOS],
        'ek a) taban modellerde kosul (geri_bildirim - amac)': [karsilastir(f'{m}: geri_bildirim - amac', D[m]['amac'], D[m]['geri_bildirim']) for m in ('Llama', 'Phi', 'Gemma')],
        'ek b) taban modeller arasi': [karsilastir(f'{m} - Llama: {kos}', D['Llama'][kos], D[m][kos]) for m in ('Phi', 'Gemma') for kos in KOS],
        'ek d) LoRA modellerinde kosul': [karsilastir(f'{m}: geri_bildirim - amac', D[m]['amac'], D[m]['geri_bildirim']) for m in ('Llama-LoRA', 'Phi-LoRA')],
    }, kip)

print('\n=== ONARIM KAZANCI, kural duzeyinde (A - baslangic; betimsel, %95 bootstrap GA; test yok) ===')
for m in MOD:
    for kos in KOS:
        F = tab2[m, kos][1]
        print(satir(karsilastir(f'{m}: {kos}', F['S'], F['A'], test=False), False))

# tur bazinda, olculebilir gorevler (bozma test F1'ini degistiren), betimsel (K-46 madde 7 ve eki)
print('\n=== TUR BAZINDA (betimsel; yalniz test F1i bozmayla dusen gorevler, K-46 eki; gorev duzeyi ortalama, A) ===')
def tur(r):
    return r['is_id'].split('__')[2]
olculebilir = {r['is_id'] for r in V2['Llama'] if f1(ucl(r['baslangic']['test'])) < f1(ucl(r['hazir_test'])) - 1e-12}  # K-46 eki: test F1i bozmayla dusen
print('olculebilir gorev:', len(olculebilir), '/', len({r['is_id'] for r in V2['Llama']}))
turlar = sorted({tur(r) for r in V2['Llama']})
print(f'{"tur":17}{"gorev":>6}{"basl.":>7} | ' + ' | '.join(f'{m[:10]:>10} a/gb' for m in MOD))
tur_cikti = {}
for t in turlar:
    gs = sorted(g for g in olculebilir if g.split('__')[2] == t)
    basl = np.mean([f1(ucl(r['baslangic']['test'])) for r in V2['Llama'] if r['is_id'] in gs and r['kosul'] == 'amac' and r['tekrar'] == 0])
    hucre = []
    for m, R in V2.items():
        k = []
        for kos in KOS:
            gv = collections.defaultdict(list)
            for r in R:
                if r['kosul'] == kos and r['is_id'] in gs:
                    gv[r['is_id']].append(f1(sayim(r, 'A')) - f1(sayim(r, 'S')))
            k.append(float(np.mean([np.mean(v) for v in gv.values()])))
        tur_cikti[t, m] = k
        hucre.append(f'{k[0]:+.2f}/{k[1]:+.2f}')
    print(f'{t:17}{len(gs):>6}{basl:7.2f} | ' + ' | '.join(f'{h:>15}' for h in hucre))
print('Hucre: ortalama onarim kazanci (A), amac / geri_bildirim. Gorev sayilari kucuk; anlamlilik iddiasi kurulmaz.')
cikti['grup2_tur'] = {f'{t}|{m}': v for (t, m), v in tur_cikti.items()}

# ortam esitligi (K-47 eki): yerel LoRA kosulari vs Kaggle
print('\n=== ORTAM ESITLIGI (K-47 eki): yerel RTX 3050 kosusu -> Kaggle T4, kural duzeyi makro-F1 (A) ===')
for m, yerel in (('Llama-LoRA', 'llama-lora'), ('Phi-LoRA', 'phi-lora')):
    RL = oku(f'sonuclar_loglar/yeni_deney_gorulmeyen_{yerel}/kayit.jsonl')
    print(f'  {m}: yerel kayit {len(RL)}, gecerli {sum(r["gecerli"] for r in RL)}; Kaggle gecerli {sum(r["gecerli"] for r in V2[m])}')
    for kos in KOS:
        x = karsilastir(f'{m}: {kos} (Kaggle - yerel)', kural_f1(RL, kos, 'A'), tab2[m, kos][1]['A'], test=False)
        print(satir(x, False)); cikti.setdefault('ortam_esitligi', []).append(x)

# ------------------------------------------------------------------ 3b
print('\n' + '#' * 100 + '\n# 3b: SigmaHQ gecmisinden dogal hatalar (18 gorev, 7 kural; K-50 eki: betimsel, anlamlilik iddiasi yok)\n' + '#' * 100)
olc = {g for g, x in G3.items() if x['testte_olculur']}
olc_gb = {g for g in olc if G3[g]['gelistirmede_hata'] > 0}
print(f'testte olculebilen gorev {len(olc)} (kural {len({G3[g]["kural_id"] for g in olc})}); bunlardan gelistirmede FP/FN olan '
      f'(geri bildirim karsilastirmasina giren) {len(olc_gb)}; testte olculemeyen {len(G3) - len(olc)} gorev ayri sayilir.')
print(f'\n{"model":11}{"kosul":15}{"gecerlilik":>11}{"basl.":>7}{"makroA":>8}{"kazancA":>9}{"makroB":>8}{"makroG(n)":>11}{"kopya":>6}   (gecerlilik 18 gorevin hepsinden; F1 sutunlari testte olculebilen {len(olc)} gorevden)')
tab3 = {}
for m, R in V3.items():
    for kos in KOS:
        rs = [r for r in R if r['kosul'] == kos]
        F = {k: kural_f1(R, kos, k, olc) for k in 'ABGS'}
        o = {f'makro{k}': float(np.mean(list(v.values()))) for k, v in F.items() if v}
        o.update(gecerli=sum(r['gecerli'] for r in rs), deneme=len(rs), n_kural_G=len(F['G']),
                 kopya=sum(bool(r.get('kopya')) for r in rs if r['gecerli']))
        o['kazancA'] = o['makroA'] - o['makroS']; tab3[m, kos] = (o, F)
        print(f'{m:11}{kos:15}{o["gecerli"]:>5}/{o["deneme"]:<5}{o["makroS"]:7.3f}{o["makroA"]:8.3f}{o["kazancA"]:+9.3f}{o["makroB"]:8.3f}'
              f'{y(o.get("makroG")) + "(" + str(o["n_kural_G"]) + ")":>11}{o["kopya"]:>6}')
cikti['grup3b_olcutler'] = {f'{m}|{k}': v[0] for (m, k), v in tab3.items()}
print('\n-- 3b betimsel karsilastirmalar (A; %95 bootstrap GA; kural sayisi kucuk, test verilmez)')
for m in ('Llama', 'Phi'):
    for kos in KOS:
        print(satir(karsilastir(f'{m}-LoRA - {m}: {kos}', tab3[m, kos][1]['A'], tab3[f'{m}-LoRA', kos][1]['A'], test=False), False))
for m in MOD:
    a, b = (kural_f1(V3[m], kos, 'A', olc_gb) for kos in KOS)
    print(satir(karsilastir(f'{m}: geri_bildirim - amac ({len(olc_gb)} gorev)', a, b, test=False), False))

# ezber olcusu (K-50 eki, onceden sabit)
print('\n=== EZBER OLCUSU (K-50 eki): gecerli ciktinin tespit bolumu ile bugunku SigmaHQ surumu ===')
def yapraklar(x):
    if isinstance(x, dict):
        return {(k, v) for k2, v2 in x.items() for k, v in (((k2 + '/' + a, b) for a, b in yapraklar(v2)) if isinstance(v2, (dict, list)) else [(k2, str(v2).lower())])}
    if isinstance(x, list):
        return {p for e in x for p in (yapraklar(e) if isinstance(e, (dict, list)) else {('', str(e).lower())})}
    return {('', str(x).lower())}
def norm(x):
    if isinstance(x, dict):
        return tuple(sorted((k, norm(v)) for k, v in x.items()))
    if isinstance(x, list):
        return tuple(sorted((norm(e) for e in x), key=repr))
    return str(x).lower()
def tespit(metin):
    try:
        return (yaml.safe_load(metin) or {}).get('detection')
    except Exception:
        return None
def degerler(d):
    return {v for _, v in yapraklar({k: v for k, v in d.items() if k != 'condition'})}
bugun = {g: tespit(x['orijinal_yaml']) for g, x in G3.items()}
basl = {g: tespit(x['model_yaml']) for g, x in G3.items()}
assert all(bugun.values()) and all(basl.values())
def ezber(cift):
    ayni = [norm(a) == norm(b) for a, b in cift]
    jac = [len(degerler(a) & degerler(b)) / len(degerler(a) | degerler(b)) if degerler(a) | degerler(b) else 1.0 for a, b in cift]
    return sum(ayni), len(ayni), float(np.mean(jac))
s = ezber([(basl[g], bugun[g]) for g in G3])
print(f'  {"baslangic kurali (modele verilen eski surum)":42} birebir ayni {s[0]}/{s[1]}  Jaccard {s[2]:.3f}')
ez = {}
for m, R in V3.items():
    for kos in KOS:
        cift = [(d, bugun[r['is_id']]) for r in R if r['kosul'] == kos and r['gecerli'] and (d := tespit(r['kural']))]
        s = ezber(cift); ez[f'{m}|{kos}'] = s
        print(f'  {m + " " + kos:42} birebir ayni {s[0]:>2}/{s[1]:<3} ({(s[0] / s[1] if s[1] else 0):5.1%})  Jaccard {s[2]:.3f}')
cikti['ezber'] = ez
print('Birebir: anahtar ve liste sirasi yok sayilarak tespit bolumu ayni. Jaccard: condition disindaki tespit degerleri kumesi.')

# 3b hata kategorisi (betimsel)
print('\n=== 3b HATA KATEGORISI (betimsel; testte olculebilen gorevler; gorev duzeyi ortalama kazanc A, amac/geri_bildirim) ===')
kat = sorted({G3[g]['hata_kategorisi'] for g in olc})
for k in kat:
    gs = [g for g in olc if G3[g]['hata_kategorisi'] == k]
    h = []
    for m, R in V3.items():
        v = []
        for kos in KOS:
            gv = collections.defaultdict(list)
            for r in R:
                if r['kosul'] == kos and r['is_id'] in gs:
                    gv[r['is_id']].append(f1(sayim(r, 'A')) - f1(sayim(r, 'S')))
            v.append(np.mean([np.mean(x) for x in gv.values()]))
        h.append(f'{v[0]:+.2f}/{v[1]:+.2f}')
    print(f'  {k[:34]:34} gorev={len(gs)} | ' + ' | '.join(f'{m[:10]:>10} {x}' for m, x in zip(MOD, h)))

json.dump(cikti, open('sonuclar_loglar/istatistik_grup2_3b.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('\n-> sonuclar_loglar/istatistik_grup2_3b.json')

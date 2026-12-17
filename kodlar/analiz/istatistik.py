# BENIOKU: K-36 istatistiksel analizi. Kural duzeyinde eslestirilmis karsilastirmalar (kesin Wilcoxon + bootstrap GA).
# Kullanim (PROJE_NIHAI klasorunden):
#   py -3 kodlar\analiz\istatistik.py > sonuclar_loglar\istatistik_K36.txt
import json, os, random, statistics, collections, itertools

KOSULAR = {
    'Llama': ['sonuclar_loglar/yeni_deney_20261113_000755', 'sonuclar_loglar/yeni_deney_20261113_044152'],
    'Phi': ['sonuclar_loglar/yeni_deney_20261113_094924'],
    'Gemma': ['sonuclar_loglar/yeni_deney_20261113_195155'],
}
TOHUM, B = 20261114, 10000

def oku(klasorler):
    return [json.loads(l) for k in klasorler for l in open(os.path.join(k, 'kayit.jsonl'), encoding='utf-8')]

def deger(r, birincil):
    """Kaydin test F1'i. Birincil: duzeltmede gecersiz = baslangic F1, uretimde gecersiz = 0. Ikincil: gecersiz = None."""
    if r['gecerli']:
        f = r['test']['F1']
        return 0.0 if f is None else f
    if not birincil:
        return None
    if r['gorev'] == 'duzeltme':
        f = r['baslangic']['test']['F1']
        return 0.0 if f is None else f
    return 0.0

def kural_degerleri(kayit, tur_grubu, kosul, birincil):
    """kural -> (gorev ortalamalarinin ortalamasi); gorev = 3 tekrarin ortalamasi (None'lar atilir)."""
    gorev = collections.defaultdict(list)
    for r in kayit:
        if r['tur_grubu'] == tur_grubu and r['kosul'] == kosul:
            v = deger(r, birincil)
            if v is not None:
                gorev[(r['kural_id'], r['is_id'])].append(v)
    kural = collections.defaultdict(list)
    for (k, _), vs in gorev.items():
        kural[k].append(statistics.mean(vs))
    return {k: statistics.mean(v) for k, v in kural.items()}

def wilcoxon_kesin(farklar):
    d = [x for x in farklar if abs(x) > 1e-12]
    n = len(d)
    if n == 0:
        return None, 0
    mutlak = sorted(range(n), key=lambda i: abs(d[i]))
    sira = [0.0] * n
    i = 0
    while i < n:   # esit mutlak degerlere ortalama sira
        j = i
        while j + 1 < n and abs(abs(d[mutlak[j + 1]]) - abs(d[mutlak[i]])) < 1e-12:
            j += 1
        for t in range(i, j + 1):
            sira[mutlak[t]] = (i + j) / 2 + 1
        i = j + 1
    W = sum(s for s, x in zip(sira, d) if x > 0)
    beklenen = sum(sira) / 2
    sapma = abs(W - beklenen)
    uc = 0
    for isaret in itertools.product((0, 1), repeat=n):   # n <= 17 -> en fazla 131.072
        w = sum(s for s, e in zip(sira, isaret) if e)
        if abs(w - beklenen) >= sapma - 1e-9:
            uc += 1
    return uc / 2 ** n, n

def bootstrap(farklar, rnd):
    n = len(farklar)
    ort = sorted(statistics.mean(rnd.choice(farklar) for _ in range(n)) for _ in range(B))
    return ort[int(0.025 * B)], ort[int(0.975 * B) - 1]

def karsilastir(ad, a, b):
    """b - a, ortak kurallar uzerinden."""
    ortak = sorted(set(a) & set(b))
    if not ortak:
        print(f'  {ad:<52} ortak kural yok')
        return
    f = [b[k] - a[k] for k in ortak]
    p, n0 = wilcoxon_kesin(f)
    ga = bootstrap(f, random.Random(TOHUM)) if len(f) > 1 else (None, None)
    ps = '-' if p is None else f'{p:.3f}'
    gas = '-' if ga[0] is None else f'[{ga[0]:+.3f}; {ga[1]:+.3f}]'
    print(f'  {ad:<52} n={len(ortak):>2} (sifir olmayan {n0:>2})  ort1={statistics.mean(a[k] for k in ortak):.3f} '
          f'ort2={statistics.mean(b[k] for k in ortak):.3f}  fark={statistics.mean(f):+.3f}  %95GA {gas}  p={ps}')

veri = {m: oku(k) for m, k in KOSULAR.items()}
for birincil in (True, False):
    print('=' * 20, 'BIRINCIL (gecersiz: duzeltme=baslangic, uretim=0)' if birincil else 'IKINCIL (yalniz gecerli ciktilar)', '=' * 20)
    D = {m: {(g, k): kural_degerleri(v, g, k, birincil) for g, k in
             [('kontrollu_bozma', 'amac'), ('kontrollu_bozma', 'geri_bildirim'), ('gercek_hata', 'amac'),
              ('gercek_hata', 'geri_bildirim'), ('uretim', 'aciklama'), ('uretim', 'ornekli'), ('uretim', 'dongu')]}
         for m, v in veri.items()}
    print('Kosul karsilastirmalari (model ici; fark = ikinci - birinci):')
    for m in D:
        karsilastir(f'{m}: kontrollu  geri_bildirim - amac', D[m][('kontrollu_bozma', 'amac')], D[m][('kontrollu_bozma', 'geri_bildirim')])
        karsilastir(f'{m}: gercek(betimsel) geri_bildirim - amac', D[m][('gercek_hata', 'amac')], D[m][('gercek_hata', 'geri_bildirim')])
        karsilastir(f'{m}: uretim  ornekli - aciklama', D[m][('uretim', 'aciklama')], D[m][('uretim', 'ornekli')])
        karsilastir(f'{m}: uretim  dongu - ornekli', D[m][('uretim', 'ornekli')], D[m][('uretim', 'dongu')])
    print('Model karsilastirmalari (fark = ikinci model - Llama):')
    for diger in ('Phi', 'Gemma'):
        for anahtar in [('kontrollu_bozma', 'amac'), ('kontrollu_bozma', 'geri_bildirim'),
                        ('uretim', 'aciklama'), ('uretim', 'ornekli'), ('uretim', 'dongu')]:
            karsilastir(f'{diger} - Llama: {anahtar[0]}/{anahtar[1]}', D['Llama'][anahtar], D[diger][anahtar])
    print()

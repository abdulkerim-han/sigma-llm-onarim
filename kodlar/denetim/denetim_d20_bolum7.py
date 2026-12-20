# BENIOKU: D-20 bagimsiz denetim (Denetim 11 bulgu 2a, 2b, 2c, 17, 18). Tez Bolum 7 Tablo 7.1 (3b gecerlilik), Tablo 7.5 (kotulesen),
# Tablo 7.3 (tum hucreler) ve 07:227-240 yuzde cumleleri; 05_Veri_Seti "155 makine" ve "10.848 / 4" sayilari.
# Yazarin betigi (kodlar/analiz/tez_tablolari.py) import edilmez, kopyalanmaz; yalniz ham kayit.jsonl ve veriler/ okunur.
# Kural, istem, olay metni ekrana basilmaz; yalniz sayi.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\denetim\denetim_d20_bolum7.py  ->  sonuclar_loglar/denetim_d20_bolum7.txt
import gzip, json, sys
from collections import Counter, defaultdict
from statistics import mean

sys.stdout.reconfigure(encoding='utf-8')
CIKTI = []
def yaz(s=''):
    CIKTI.append(s); print(s)

def jsonl(yol):
    with open(yol, encoding='utf-8') as f:
        return [json.loads(s) for s in f if s.strip()]

# ---------------------------------------------------------------- kayit yollari (yalniz yol bilgisi tez_tablolari.py'den alindi)
Y = 'sonuclar_loglar/'
KAG = Y + 'kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
K53 = Y + 'kaggle_k53_20261219/olcum/yeni_deney_k53_'
YOL = {
    'Llama 3.1 8B': {'g1': [Y + 'yeni_deney_20261113_000755', Y + 'yeni_deney_20261113_044152'], 'g2': [KAG + 'llama'], 'g3': [KAG + 'llama-g3']},
    'Phi-4-mini': {'g1': [Y + 'yeni_deney_20261113_094924'], 'g2': [KAG + 'phi'], 'g3': [KAG + 'phi-g3']},
    'Gemma 3 4B': {'g1': [Y + 'yeni_deney_20261113_195155'], 'g2': [KAG + 'gemma'], 'g3': [KAG + 'gemma-g3']},
    'Phi-LoRA': {'g1': [Y + 'yeni_deney_20261128_220515'], 'g2': [KAG + 'phi-lora'], 'g3': [KAG + 'phi-lora-g3']},
    'Llama-LoRA (sentetik)': {'g1': [Y + 'yeni_deney_20261129_152229'], 'g2': [KAG + 'llama-lora'], 'g3': [KAG + 'llama-lora-g3']},
    'K-53 gerçek örneksiz': {g: [K53 + 'gercek_yok_' + g] for g in ('g1', 'g2', 'g3')},
    'K-53 gerçek örnekli': {g: [K53 + 'v1_boyu_' + g] for g in ('g1', 'g2', 'g3')},
    'K-53 tam': {g: [K53 + 'tam_' + g] for g in ('g1', 'g2', 'g3')},
    'Claude (referans)': {g: [Y + 'referans_sonnet_' + g] for g in ('g1', 'g2', 'g3')},
}
KAY = {m: {g: [r for d in ds for r in jsonl(d + '/kayit.jsonl')] for g, ds in gg.items()} for m, gg in YOL.items()}

# tekrar eden kayit olmamali (iki Llama klasoru birlesiyor)
for m, gg in KAY.items():
    for g, R in gg.items():
        c = Counter((r['gorev'], r['kural_id'], r['is_id'], r['kosul'], r.get('tur_grubu'), r['tekrar']) for r in R)
        assert max(c.values()) == 1, (m, g, 'yinelenen kayit')

# ---------------------------------------------------------------- temel hesaplar (kendi yazimim)
def F1(tp, fp, fn):
    d = 2 * tp + fp + fn
    return 2 * tp / d if d else 0.0

def ucl(t):
    return t['TP'], t['FP'], t['FN']

# test destegi: baslangic kuralinin test TP+FN'i; gecerli ciktilarin test TP+FN'i ile tutarli olmali
DESTEK = {}
for gg in KAY.values():
    for R in gg.values():
        for r in R:
            for t in ((r.get('baslangic') or {}).get('test'), r.get('test')):
                if t is not None:
                    d = t['TP'] + t['FN']
                    assert DESTEK.setdefault(r['kural_id'], d) == d, 'destek tutarsiz'

def f1_A(r):
    """Olcut A, onarim: gecersiz -> baslangic kurali."""
    return F1(*ucl(r['test'])) if r['gecerli'] else F1(*ucl(r['baslangic']['test']))

def f1_S(r):
    return F1(*ucl(r['baslangic']['test']))

def kural_ort(R, fn):
    """tekrarlar -> gorev -> kural; destek 0 kural cikar."""
    gv = defaultdict(list)
    for r in R:
        if DESTEK[r['kural_id']] > 0:
            gv[(r['kural_id'], r['is_id'])].append(fn(r))
    kv = defaultdict(list)
    for (k, _), v in gv.items():
        kv[k].append(mean(v))
    return {k: mean(v) for k, v in kv.items()}

# 3b "testte olculebilen": bozuk (baslangic) ve duzeltilmis (hazir) surumun test F1'i farkli; kendi tanimimla kayitlardan
olc3_kayit = {}
for gg in KAY.values():
    for r in gg['g3']:
        a, b = r['baslangic']['test'], r['hazir_test']
        tanimli = (a['TP'] + a['FN']) > 0
        o = tanimli and abs(F1(*ucl(a)) - F1(*ucl(b))) > 1e-9
        assert olc3_kayit.setdefault(r['is_id'], o) == o
OLC3 = {g for g, o in olc3_kayit.items() if o}
G3 = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))}
bayrak = {g for g, x in G3.items() if x['testte_olculur']}

SAY = dict(hucre=0, uyusmaz=[])
def kars(etiket, tez, ben, tez_satir=''):
    SAY['hucre'] += 1
    ok = tez == ben
    if not ok: SAY['uyusmaz'].append((etiket, tez_satir, tez, ben))
    yaz(f'  {etiket:60} tez {tez:>14} | bağımsız {ben:>14} | {"tutuyor" if ok else "TUTMUYOR"}')

yuz = lambda x: f'%{100 * x:.0f}'
kaz = lambda x: f'{x:+.2f}'.replace('.', ',')

yaz('D-20 bağımsız denetim: tez Bölüm 7 (Tablo 7.1 3b geçerlilik, Tablo 7.5 kötüleşen, Tablo 7.3) ve Bölüm 5 (makine, sızıntı sayıları)')
yaz('Yazarın betiği import edilmedi; kaynak: ham kayit.jsonl dosyaları ve veriler/. Kural/istem/olay metni basılmadı.')
yaz()
yaz(f'3b görevleri: {len(olc3_kayit)}; kayıtlardan hesaplanan "testte ölçülebilen": {len(OLC3)}; gorevler_gercek_gecmis.json bayrağı: {len(bayrak)}; '
    f'iki küme aynı mı: {OLC3 == bayrak}')

# ================================================================ (a) Tablo 7.1, 3b gecerlilik
yaz('\n(a) Tablo 7.1 3b geçerli çıktı oranı (07:30-38). Payda: 18 görev x tekrar (54) ve ölçülebilen 13 görev x tekrar (39)')
TEZ71 = {  # (amac, geri b.)
    'Llama 3.1 8B': ('%38', '%41'), 'Phi-4-mini': ('%13', '%21'), 'Gemma 3 4B': ('%72', '%18'), 'Phi-LoRA': ('%100', '%97'),
    'Llama-LoRA (sentetik)': ('%100', '%95'), 'K-53 gerçek örneksiz': ('%100', '%100'), 'K-53 gerçek örnekli': ('%97', '%100'),
    'K-53 tam': ('%100', '%100'), 'Claude (referans)': ('%92', '%92')}
eslesme = Counter()
for m, (ta, tg) in TEZ71.items():
    for kos, tz in (('amac', ta), ('geri_bildirim', tg)):
        R = [r for r in KAY[m]['g3'] if r['kosul'] == kos]
        R13 = [r for r in R if r['is_id'] in OLC3]
        v18 = sum(r['gecerli'] for r in R); v13 = sum(r['gecerli'] for r in R13)
        s18, s13 = yuz(v18 / len(R)), yuz(v13 / len(R13))
        eslesme['18'] += tz == s18; eslesme['13'] += tz == s13
        yaz(f'  {m:24} {kos:14} 18 görev: {v18}/{len(R)} = {s18:5} | 13 görev: {v13}/{len(R13)} = {s13:5} | tez {tz:5}')
        kars(f'7.1 3b {kos} geçerlilik {m} (13 görev paydası)', tz, s13, f'07:{30 + list(TEZ71).index(m)}')
yaz(f'  Tezdeki 18 hücreden 54/18 paydasıyla tutan: {eslesme["18"]}, 39/13 paydasıyla tutan: {eslesme["13"]}')

# ================================================================ (b) Tablo 7.5 kotulesen
yaz('\n(b) Tablo 7.5 "kötüleşen" (07:173-181): kural düzeyi A-F1 < başlangıç F1; geri bildirim koşulu; destek-0 kural hariç')
SEC = {
    '1. grup': ('g1', lambda r: r.get('tur_grubu') == 'kontrollu_bozma'),
    '2. grup': ('g2', lambda r: True),
    '3a': ('g1', lambda r: r.get('tur_grubu') == 'gercek_hata'),
    '3b': ('g3', lambda r: r['is_id'] in OLC3),
}
TEZ75 = {
    'Llama 3.1 8B': ('5/12', '7/16', '5/6', '1/6'), 'Phi-4-mini': ('4/12', '6/16', '0/6', '1/6'), 'Gemma 3 4B': ('2/12', '2/16', '0/6', '0/6'),
    'Phi-LoRA': ('1/12', '5/16', '4/6', '1/6'), 'Llama-LoRA (sentetik)': ('0/12', '6/16', '3/6', '2/6'),
    'K-53 gerçek örneksiz': ('2/12', '6/16', '1/6', '3/6'), 'K-53 gerçek örnekli': ('0/12', '2/16', '4/6', '0/6'),
    'K-53 tam': ('0/12', '4/16', '2/6', '2/6'), 'Claude (referans)': ('0/12', '0/16', '0/6', '0/6')}
for m, tz in TEZ75.items():
    for (grp, (g, s)), t in zip(SEC.items(), tz):
        R = [r for r in KAY[m][g] if r['gorev'] == 'duzeltme' and r['kosul'] == 'geri_bildirim' and s(r)]
        KA, KS = kural_ort(R, f1_A), kural_ort(R, f1_S)
        kot = sum(KA[k] < KS[k] - 1e-12 for k in KA)
        kars(f'7.5 {grp} kötüleşen {m}', t, f'{kot}/{len(KA)}', f'07:{173 + list(TEZ75).index(m)}')
# bilgi: 3b suzgecsiz
def kot_suzgecsiz(m):
    R = [r for r in KAY[m]['g3'] if r['kosul'] == 'geri_bildirim']
    KA, KS = kural_ort(R, f1_A), kural_ort(R, f1_S)
    return f'{sum(KA[k] < KS[k] - 1e-12 for k in KA)}/{len(KA)}'
yaz('  Bilgi (3b, 18 görev süzgeçsiz): ' + ', '.join(f'{m}: {kot_suzgecsiz(m)}' for m in TEZ75))

# ================================================================ (c) Tablo 7.3
yaz('\n(c) Tablo 7.3 (07:196-217): geri bildirim; birim çıktı; "iyileştirilen" = A-F1 > başlangıç F1; kazanç = çıktı ortalaması A-F1 - başlangıç F1')
yaz('    1. grup: kontrollü bozma, bozma (op, yön) ile; 2. grup: test F1\'i bozmayla düşen görevler, op ile; 3b: ölçülebilen 13 görev, el ile kategori ile; destek-0 kural hariç')
M73 = ['Llama 3.1 8B', 'Llama-LoRA (sentetik)', 'K-53 gerçek örnekli', 'Claude (referans)']
KAT1 = {('deger_sil', 'daraltir'): 'Eksik değer (kapsamı daraltır)', ('deger_sil', 'genisletir'): 'Eksik "all" değeri (genişletir)',
        ('modifier_sil', 'daraltir'): 'Yanlış operatör: contains → eşit', ('alan_sil', 'genisletir'): 'Eksik koşul',
        ('hepsi_birine', 'genisletir'): 'Yanlış bağlaç: all of → 1 of'}
KAT2 = {'yanlis_operator': 'Yanlış operatör', 'fazladan_kosul': 'Fazladan koşul', 'yanlis_alan': 'Yanlış alan seçimi',
        'baglac_degisimi': 'Yanlış mantıksal bağlaç', 'deger_kisaltma': 'Kapsamı aşırı genişletme (değer kısaltma)',
        'yazim_hatasi': 'Kapsamı aşırı daraltma (yazım hatası)'}
KAT3 = {'eksik deger': 'Eksik değer', 'fazla secim + eksik deger': 'Fazla seçim + eksik değer', 'eksik filtre + fazla deger': 'Eksik filtre + fazla değer',
        'eksik secim': 'Eksik seçim (eksik koşul)', 'fazla genis filtre + fazla deger': 'Fazla geniş filtre + fazla değer', 'yanlis alan': 'Yanlış alan seçimi',
        'yanlis operator (all)': 'Yanlış operatör (all)', 'yanlis operator (contains yok)': 'Yanlış operatör (contains eksik)',
        'yanlis operator (endswith)': 'Yanlış operatör (endswith)'}
HT = defaultdict(lambda: defaultdict(list)); GOR = defaultdict(set); GOR_M = defaultdict(lambda: defaultdict(set))
atlanan = Counter()
for m in M73:
    for r in KAY[m]['g1']:
        if r.get('tur_grubu') != 'kontrollu_bozma' or r['kosul'] != 'geri_bildirim': continue
        if DESTEK[r['kural_id']] == 0: atlanan[m, 'g1 destek0'] += 1; continue
        anahtar = (KAT1[r['bozma']['op'], r['bozma']['yon']], 'görülen')
        HT[anahtar][m].append(f1_A(r) - f1_S(r)); GOR[anahtar].add(r['is_id']); GOR_M[anahtar][m].add(r['is_id'])
    for r in KAY[m]['g2']:
        if r.get('tur_grubu') != 'gorulmeyen_bozma' or r['kosul'] != 'geri_bildirim': continue
        if DESTEK[r['kural_id']] == 0: atlanan[m, 'g2 destek0'] += 1; continue
        if not f1_S(r) < F1(*ucl(r['hazir_test'])) - 1e-12: atlanan[m, 'g2 düşmeyen'] += 1; continue
        anahtar = (KAT2[r['bozma']['op']], 'görülmeyen')
        HT[anahtar][m].append(f1_A(r) - f1_S(r)); GOR[anahtar].add(r['is_id']); GOR_M[anahtar][m].add(r['is_id'])
    for r in KAY[m]['g3']:
        if r['kosul'] != 'geri_bildirim' or r['is_id'] not in OLC3: continue
        anahtar = (KAT3[G3[r['is_id']]['hata_kategorisi']], 'gerçek (3b)')
        HT[anahtar][m].append(f1_A(r) - f1_S(r)); GOR[anahtar].add(r['is_id']); GOR_M[anahtar][m].add(r['is_id'])
yaz('  Atlanan çıktı sayıları: ' + ', '.join(f'{k[0]} {k[1]}: {v}' for k, v in sorted(atlanan.items())))
g2olc = {g for k, s in GOR.items() if k[1] == 'görülmeyen' for g in s}
yaz(f'  2. grupta ölçülebilir (test F1\'i bozmayla düşen) görev: {len(g2olc)}')

TEZ73 = [  # kategori, egitimde, gorev, Llama, LoRA, gercek ornekli, Claude
    ('Eksik değer (kapsamı daraltır)', 'görülen', 14, '%12 (+0,06)', '%26 (+0,18)', '%29 (+0,14)', '%93 (+0,64)'),
    ('Eksik "all" değeri (genişletir)', 'görülen', 5, '%0 (-0,15)', '%53 (+0,05)', '%47 (+0,07)', '%80 (+0,30)'),
    ('Yanlış operatör: contains → eşit', 'görülen', 8, '%17 (+0,03)', '%100 (+0,81)', '%83 (+0,69)', '%100 (+0,88)'),
    ('Eksik koşul', 'görülen', 9, '%0 (-0,07)', '%22 (+0,06)', '%22 (+0,04)', '%78 (+0,52)'),
    ('Yanlış bağlaç: all of → 1 of', 'görülen', 7, '%14 (-0,04)', '%86 (+0,60)', '%71 (+0,42)', '%100 (+0,78)'),
    ('Yanlış operatör', 'görülmeyen', 15, '%11 (+0,05)', '%11 (+0,06)', '%29 (+0,26)', '%87 (+0,83)'),
    ('Fazladan koşul', 'görülmeyen', 16, '%4 (+0,03)', '%2 (+0,01)', '%10 (+0,04)', '%88 (+0,72)'),
    ('Yanlış alan seçimi', 'görülmeyen', 14, '%14 (+0,08)', '%7 (-0,01)', '%21 (+0,09)', '%100 (+0,75)'),
    ('Yanlış mantıksal bağlaç', 'görülmeyen', 8, '%12 (+0,08)', '%21 (+0,15)', '%33 (+0,30)', '%100 (+0,91)'),
    ('Kapsamı aşırı genişletme (değer kısaltma)', 'görülmeyen', 12, '%8 (-0,05)', '%33 (-0,06)', '%19 (-0,05)', '%92 (+0,54)'),
    ('Kapsamı aşırı daraltma (yazım hatası)', 'görülmeyen', 15, '%9 (-0,02)', '%31 (+0,21)', '%36 (+0,23)', '%100 (+0,74)'),
    ('Eksik değer', 'gerçek (3b)', 3, '%0 (-0,02)', '%0 (-0,12)', '%33 (+0,01)', '%100 (+0,48)'),
    ('Fazla seçim + eksik değer', 'gerçek (3b)', 3, '%11 (-0,02)', '%22 (+0,01)', '%33 (-0,01)', '%67 (+0,44)'),
    ('Eksik filtre + fazla değer', 'gerçek (3b)', 1, '%33 (+0,02)', '%0 (-0,32)', '%33 (+0,02)', '%100 (+0,05)'),
    ('Eksik seçim (eksik koşul)', 'gerçek (3b)', 1, '%0 (+0,00)', '%0 (+0,00)', '%0 (+0,00)', '%100 (+0,20)'),
    ('Fazla geniş filtre + fazla değer', 'gerçek (3b)', 1, '%33 (+0,02)', '%0 (-0,32)', '%33 (+0,02)', '%100 (+0,05)'),
    ('Yanlış alan seçimi', 'gerçek (3b)', 1, '%33 (+0,03)', '%33 (+0,02)', '%33 (+0,11)', '%100 (+1,00)'),
    ('Yanlış operatör (all)', 'gerçek (3b)', 1, '%33 (+0,03)', '%0 (+0,00)', '%0 (+0,00)', '%100 (+1,00)'),
    ('Yanlış operatör (contains eksik)', 'gerçek (3b)', 1, '%33 (+0,27)', '%100 (+0,80)', '%67 (+0,53)', '%100 (+0,80)'),
    ('Yanlış operatör (endswith)', 'gerçek (3b)', 1, '%0 (+0,00)', '%0 (+0,00)', '%0 (+0,00)', '%100 (+1,00)'),
]
ORAN = {}
satir0 = 198
for i, (kat, eg, ng, *hs) in enumerate(TEZ73):
    k = (kat, eg)
    yaz(f'  -- {kat} [{eg}] (07:{satir0 + i})')
    kars(f'7.3 görev sayısı {kat} [{eg}]', str(ng), str(len(GOR[k])), f'07:{satir0 + i}')
    farkli = {m: len(GOR_M[k][m]) for m in M73}
    if len(set(farkli.values())) > 1: yaz(f'     not: modele göre görev sayısı farklı {farkli}')
    for m, tz in zip(M73, hs):
        v = HT[k][m]; n_iy = sum(x > 1e-12 for x in v); o = n_iy / len(v); kz = mean(v)
        ORAN[k, m] = o
        ben = f'{yuz(o)} ({kaz(kz)})'
        tz_n = tz.replace('-', '+') if kz == 0 else tz   # "-0,00"/"+0,00" ayni deger sayilir
        yaz(f'     {m:24} iyileştirilen {n_iy}/{len(v)}, kazanç {kz:+.4f}')
        kars(f'7.3 {kat} [{eg}] {m}', tz, ben, f'07:{satir0 + i}')

g1top = sum(len(GOR[k]) for k in GOR if k[1] == 'görülen')
yaz(f'  1. grup görev toplamı (destek>0): {g1top}; 2. grup: {sum(len(GOR[k]) for k in GOR if k[1] == "görülmeyen")}; '
    f'3b: {sum(len(GOR[k]) for k in GOR if k[1] == "gerçek (3b)")}')

# --- 07:227-240 cumleleri
yaz('\n  07:227-240 yüzde cümleleri')
r = lambda kat, eg, m: yuz(ORAN[(kat, eg), m])
L, S_, G_, C = M73
def aralik(hucreler):
    v = [ORAN[h] for h in hucreler]; return f'%{100 * min(v):.0f}–{100 * max(v):.0f}'
icerik = [('Eksik değer (kapsamı daraltır)', 'görülen'), ('Eksik koşul', 'görülen'), ('Fazladan koşul', 'görülmeyen'), ('Yanlış alan seçimi', 'görülmeyen')]
karma = [('Fazla seçim + eksik değer', 'gerçek (3b)'), ('Eksik filtre + fazla değer', 'gerçek (3b)'), ('Fazla geniş filtre + fazla değer', 'gerçek (3b)')]
kars('07:227 sentetik LoRA contains→eşit', '%100', r('Yanlış operatör: contains → eşit', 'görülen', S_), '07:227')
kars('07:228 sentetik LoRA all of→1 of', '%86', r('Yanlış bağlaç: all of → 1 of', 'görülen', S_), '07:228')
kars('07:229 sentetik LoRA görülmeyen operatör', '%11', r('Yanlış operatör', 'görülmeyen', S_), '07:229')
kars('07:229 sentetik LoRA görülmeyen bağlaç', '%21', r('Yanlış mantıksal bağlaç', 'görülmeyen', S_), '07:229')
kars('07:232 içerik türleri yerel aralık', '%0–29', aralik([(k, m) for k in icerik for m in (L, S_, G_)]), '07:232')
kars('07:232 içerik türleri referans aralık', '%78–100', aralik([(k, C) for k in icerik]), '07:232')
kars('07:233 gerçek örnekli contains→eşit (%100 → ?)', '%83', r('Yanlış operatör: contains → eşit', 'görülen', G_), '07:233')
kars('07:233 gerçek örnekli all of→1 of (%86 → ?)', '%71', r('Yanlış bağlaç: all of → 1 of', 'görülen', G_), '07:233')
kars('07:234 gerçek örnekli yanlış operatör (%11 → ?)', '%29', r('Yanlış operatör', 'görülmeyen', G_), '07:234')
kars('07:234 gerçek örnekli bağlaç (%21 → ?)', '%33', r('Yanlış mantıksal bağlaç', 'görülmeyen', G_), '07:234')
kars('07:236 sentetik LoRA aşırı genişletme', '%33', r('Kapsamı aşırı genişletme (değer kısaltma)', 'görülmeyen', S_), '07:236')
kars('07:236 sentetik LoRA aşırı daraltma', '%31', r('Kapsamı aşırı daraltma (yazım hatası)', 'görülmeyen', S_), '07:236')
kars('07:237 sentetik LoRA aşırı genişletme kazancı', '-0,06', kaz(mean(HT[('Kapsamı aşırı genişletme (değer kısaltma)', 'görülmeyen')][S_])).replace('+', ''), '07:237')
kars('07:237 gerçek örnekli aşırı daraltma', '%36', r('Kapsamı aşırı daraltma (yazım hatası)', 'görülmeyen', G_), '07:237')
kars('07:237 "%36\'ya %19": gerçek örnekli aşırı genişletme', '%19', r('Kapsamı aşırı genişletme (değer kısaltma)', 'görülmeyen', G_), '07:237')
yaz(f'     not: 07:237 "%36\'ya %19" gerçek örnekli modelin daraltma ile genişletme oranını karşılaştırıyor; aynı türde sentetik LoRA {r("Kapsamı aşırı daraltma (yazım hatası)", "görülmeyen", S_)}')
kars('07:239 contains eksik yerel aralık', '%33–100', aralik([(('Yanlış operatör (contains eksik)', 'gerçek (3b)'), m) for m in (L, S_, G_)]), '07:239')
kars('07:240 karma hatalar yerel aralık', '%0–33', aralik([(k, m) for k in karma for m in (L, S_, G_)]), '07:240')

# ================================================================ (e) 1. grup gorevlerinin kurallara dagilimi
yaz('\n(e) 1. grup (kontrollü bozma) görevleri, geri bildirim koşulu, model bazında')
for m in M73:
    R = [x for x in KAY[m]['g1'] if x.get('tur_grubu') == 'kontrollu_bozma' and x['kosul'] == 'geri_bildirim']
    gorev = {x['is_id']: x['kural_id'] for x in R}
    kural = Counter(gorev.values())
    d0 = [k for k in kural if DESTEK[k] == 0]
    yaz(f'  {m:24} görev {len(gorev)}, kural {len(kural)}, destek-0 kural {len(d0)} (görevi {sum(kural[k] for k in d0)}), '
        f'destek>0 görev {sum(v for k, v in kural.items() if DESTEK[k] > 0)} / kural {sum(DESTEK[k] > 0 for k in kural)}; '
        f'kural başına görev dağılımı {dict(sorted(Counter(kural.values()).items()))}')
yaz('  (Kural kimlikleri basılmadı; destek-0 kural, test hedefi olmayan kuraldır.)')

# ================================================================ (d) Bolum 5 sayilari
yaz('\n(d) 05_Veri_Seti.md: makine sayısı ve sızıntı temizliğinde çıkarılan olayların kaynağı')
B = json.load(open('veriler/kahin/bolme.json', encoding='utf-8'))
host, bol, dav = set(), {}, {}
host_bolum = defaultdict(set)
with gzip.open('veriler/havuz.jsonl.gz', 'rt', encoding='utf-8') as f:
    for s in f:
        e = json.loads(s)
        host.add(e['_host']); host_bolum[B[e['event_id']]].add(e['_host'])
        bol[e['event_id']] = B[e['event_id']]; dav[e['event_id']] = (e['Image'], e['CommandLine'])
yaz(f'  havuz olayı {len(bol)}, bolme.json anahtarı {len(B)}, ortak {len(set(B) & set(bol))}')
kars('05:15 farklı makine (_host, tüm havuz)', '155', str(len(host)), '05:15')
yaz('  bölüm başına makine: ' + ', '.join(f'{k}: {len(v)}' for k, v in sorted(host_bolum.items(), key=lambda x: str(x[0]))))
# Projenin davranis anahtari (denetim.py, denetim_gorulmeyen.py, sizinti_benzerlik.py): Image kucuk harf, CommandLine birebir
yaz('  Birincil tanım projenin davranış anahtarıdır: Image küçük harf, CommandLine birebir. Diğer ikisi duyarlılık için.')
for ad, norm in (('Image küçük harf, CommandLine birebir', lambda t: (str(t[0] or '').lower(), t[1] or '')),
                 ('ikisi birebir', lambda t: t), ('ikisi küçük harf', lambda t: (str(t[0]).lower(), str(t[1]).lower()))):
    gel = {norm(dav[e]) for e, b in bol.items() if b == 'duzeltme'}
    dog = {norm(dav[e]) for e, b in bol.items() if b == 'dogrulama'}
    cik = [e for e, b in bol.items() if b is None]
    n_gel = sum(norm(dav[e]) in gel for e in cik)
    n_dog = sum(norm(dav[e]) not in gel and norm(dav[e]) in dog for e in cik)
    yaz(f'  [{ad}] çıkarılan {len(cik)}: geliştirme davranışının tekrarı {n_gel}, (geliştirmede yok) doğrulama davranışının tekrarı {n_dog}, '
        f'ikisinde de yok {len(cik) - n_gel - n_dog}')
    if ad.startswith('Image'):
        kars('05:35 çıkarılan olay', '10.852', f'{len(cik):,}'.replace(',', '.'), '05:35')
        kars('05:35 geliştirme tekrarı', '10.848', f'{n_gel:,}'.replace(',', '.'), '05:35')
        kars('05:35 doğrulama tekrarı', '4', str(n_dog), '05:35')

# ================================================================ ozet
yaz(f'\nÖZET: karşılaştırılan hücre {SAY["hucre"]}, uyuşmazlık {len(SAY["uyusmaz"])}')
for e, st, t, b in SAY['uyusmaz']:
    yaz(f'  UYUŞMAZ {st}: {e}: tez {t}, bağımsız {b}')
open('sonuclar_loglar/denetim_d20_bolum7.txt', 'w', encoding='utf-8').write('\n'.join(CIKTI) + '\n')

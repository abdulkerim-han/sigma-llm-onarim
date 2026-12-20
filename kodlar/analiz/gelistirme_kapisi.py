# BENIOKU: K-53 gelistirme kapisi (KARARLAR, "K-53 gelistirme kapisi uygulama notu", 20.12.2026). Keşifsel, betimsel:
# test yok, p degeri yok, Holm yok; ana sonucun yerine gecmez. Model kosusu yok; mevcut kayitlardan hesaplanir.
# Kapi: deneme gecerliyse ve gelistirme.FP + gelistirme.FN < baslangic.duzeltme.FP + baslangic.duzeltme.FN ise cikti kabul
# edilir (test F1 = ciktinin test F1'i); degilse (gecersiz, esit ya da buyuk) baslangic kurali kalir (baslangic.test).
# Kapisiz A = K-44 A tanimi (gecersiz duzeltme = baslangic kurali). Toplama K-44: tekrar -> gorev -> kural ortalamasi,
# test destegi 0 olan kural cikar. F1, mevcut betiklerdeki gibi test TP/FP/FN sayilarindan hesaplanir.
# Veri secimi ve destek hesabi mevcut betiklerden aynen kopyalandi (import edilmedi: o betikler calisinca kendi
# ciktilarini yeniden yazar): istatistik_v2.py (1. grup, 3a; bes ana model, yerel), istatistik_grup2_3b.py (2. grup, 3b;
# D-16 Kaggle), istatistik_k53.py (gercek_yok, v1_boyu, tam), istatistik_k54.py (Gemma 1B, 12B; 12B 3b eksikse atlanir).
# Dogrulama: kapisiz makro-A, ilgili istatistik ciktisindaki (JSON) makroA ile 3 ondalikta karsilastirilir ve assert edilir.
# Kural, istem ya da olay metni yazdirmaz.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\gelistirme_kapisi.py
import collections, glob, json, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
KOS = ('amac', 'geri_bildirim')
GRUPLAR = ('1. grup', '3a', '2. grup', '3b')

def destek_hesapla(kayitlar):
    destek = {}
    for R in kayitlar:
        for r in R:
            for t in (r.get('test'), (r.get('baslangic') or {}).get('test')):
                if t:
                    assert destek.setdefault(r['kural_id'], t['TP'] + t['FN']) == t['TP'] + t['FN'], r['kural_id']
    return destek

# ---------------------------------------------------------------- veri (mevcut betiklerden aynen)
# istatistik_v2.py
S = 'sonuclar_loglar/yeni_deney_'
KOSULAR = {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'],
           'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}
VY = {m: [json.loads(l) for k in ks for l in open(f'{S}{k}/kayit.jsonl', encoding='utf-8')] for m, ks in KOSULAR.items()}
D_V2 = destek_hesapla(VY.values())
# istatistik_grup2_3b.py
KG = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
MOD = {'Llama': 'llama', 'Phi': 'phi', 'Gemma': 'gemma', 'Llama-LoRA': 'llama-lora', 'Phi-LoRA': 'phi-lora'}
V2 = {m: oku(f'{KG}{d}/kayit.jsonl') for m, d in MOD.items()}
V3 = {m: oku(f'{KG}{d}-g3/kayit.jsonl') for m, d in MOD.items()}
D_G23 = destek_hesapla(list(V2.values()) + list(V3.values()))
G3 = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))}
OLC3 = {g for g, x in G3.items() if x['testte_olculur']}
# istatistik_k53.py
K53 = 'sonuclar_loglar/kaggle_k53_20261219/olcum/yeni_deney_k53_'
SET = ('gercek_yok', 'v1_boyu', 'tam')
V53 = {(s, g): oku(f'{K53}{s}_{g}/kayit.jsonl') for s in SET for g in ('g1', 'g2', 'g3')}
for (s, g), R in V53.items():
    assert len(R) == {'g1': 459, 'g2': 492, 'g3': 108}[g], (s, g, len(R))
TABAN = {('Llama', g): oku(f'{KG}llama{"-g3" if g == "g3" else ""}/kayit.jsonl') for g in ('g2', 'g3')}
TABAN.update({('Llama-LoRA (Kasim)', g): oku(f'{KG}llama-lora{"-g3" if g == "g3" else ""}/kayit.jsonl') for g in ('g2', 'g3')})
D_K53 = destek_hesapla(list(V53.values()) + list(TABAN.values()))
# istatistik_k54.py
K54 = sorted(glob.glob('sonuclar_loglar/kaggle_k54_2026122*/olcum'))
N = {'g1': 459, 'g2': 492, 'g3': 108}
def k54(m, g):
    aday = [p for d in K54 for p in glob.glob(f'{d}/yeni_deney_k53_gemma3_{m.lower()}_{g}/kayit.jsonl')]
    return max((oku(p) for p in aday), key=len) if aday else []
V54 = {}
for m in ('1B', '4B', '12B'):
    for g in ('g1', 'g2', 'g3'):
        V54[m, g] = oku(f'{KG}gemma{"-g3" if g == "g3" else ""}/kayit.jsonl') if (m == '4B' and g != 'g1') else k54(m, g)
EKSIK = {k: len(R) for k, R in V54.items() if len(R) != N[k[1]]}
for (m, g), R in V54.items():
    assert len({(r['is_id'], r['kosul'], r['tekrar']) for r in R}) == len(R), f'{m} {g}: yinelenen deneme'
assert all(len(R) <= N[g] for (m, g), R in V54.items()), 'beklenenden fazla kayit'
assert not set(EKSIK) - {('12B', 'g3')}, 'Eksik kayit var (K-54).'
G3_12B_YOK = ('12B', 'g3') in EKSIK
if G3_12B_YOK:
    V54['12B', 'g3'] = []
D_K54 = destek_hesapla(V54.values())

# ---------------------------------------------------------------- hesap
ucl = lambda t: (t['TP'], t['FP'], t['FN'])
def f1(t):
    tp, fp, fn = t
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0

def kabul(r):
    return bool(r['gecerli']) and (r['gelistirme']['FP'] + r['gelistirme']['FN']
                                   < r['baslangic']['duzeltme']['FP'] + r['baslangic']['duzeltme']['FN'])

def sayim(r, kip):
    """A: kapisiz (gecersiz = baslangic); K: kapili; S: baslangic kurali."""
    assert r['gorev'] == 'duzeltme'
    if kip == 'S':
        return ucl(r['baslangic']['test'])
    if kip == 'A':
        return ucl(r['test'] if r['gecerli'] else r['baslangic']['test'])
    return ucl(r['test'] if kabul(r) else r['baslangic']['test'])

def kural_f1(rs, destek, kip):
    gorev = collections.defaultdict(list)
    for r in rs:
        if destek[r['kural_id']]:
            gorev[r['kural_id'], r['is_id']].append(f1(sayim(r, kip)))
    kural = collections.defaultdict(list)
    for (k, _), v in gorev.items():
        kural[k].append(np.mean(v))
    return {k: float(np.mean(v)) for k, v in kural.items()}

# hucreler: (model, grup, kosul) -> (kayitlar, destek, referans makroA)
RJ = {a: json.load(open(f'sonuclar_loglar/{a}.json', encoding='utf-8')) for a in ('istatistik_K44', 'istatistik_grup2_3b', 'istatistik_k53', 'istatistik_k54')}
GAD = {'1. grup': '1. grup (kontrollu bozma)', '2. grup': '2. grup (gorulmeyen bozma)',
       '3a': '3a (1. grubun gercek hata gorevleri)', '3b': '3b (SigmaHQ gecmisi, olculebilen gorevler)'}
TG = {'1. grup': 'kontrollu_bozma', '3a': 'gercek_hata'}
def secim(R, grup, kos):
    if grup in TG:
        return [r for r in R if r['tur_grubu'] == TG[grup] and r['kosul'] == kos]
    return [r for r in R if r['kosul'] == kos and (grup != '3b' or r['is_id'] in OLC3)]
GKOD = {'1. grup': 'g1', '3a': 'g1', '2. grup': 'g2', '3b': 'g3'}

HUCRE = []
for m in ('Llama', 'Phi', 'Gemma', 'Llama-LoRA', 'Phi-LoRA'):
    for grup in GRUPLAR:
        for kos in KOS:
            if grup in TG:
                rs, d = secim(VY[m], grup, kos), D_V2
                ref = RJ['istatistik_K44']['olcutler'][f'{m}|{TG[grup]}/{kos}']['makroA']; kaynak = 'istatistik_K44'
            else:
                rs, d = secim((V2 if grup == '2. grup' else V3)[m], grup, kos), D_G23
                ref = RJ['istatistik_grup2_3b']['grup2_olcutler' if grup == '2. grup' else 'grup3b_olcutler'][f'{m}|{kos}']['makroA']
                kaynak = 'istatistik_grup2_3b'
            HUCRE.append((m, grup, kos, rs, d, ref, kaynak))
for s in SET:
    for grup in GRUPLAR:
        for kos in KOS:
            HUCRE.append((f'K53-{s}', grup, kos, secim(V53[s, GKOD[grup]], grup, kos), D_K53,
                          RJ['istatistik_k53']['olcutler'][f'{s}|{GAD[grup]}|{kos}']['makroA'], 'istatistik_k53'))
for m in ('1B', '12B'):
    for grup in GRUPLAR:
        if G3_12B_YOK and m == '12B' and grup == '3b':
            continue
        for kos in KOS:
            HUCRE.append((f'Gemma-{m}', grup, kos, secim(V54[m, GKOD[grup]], grup, kos), D_K54,
                          RJ['istatistik_k54']['olcutler'][f'{m}|{GAD[grup]}|{kos}']['makroA'], 'istatistik_k54'))

sonuc, uyusmayan = [], []
for m, grup, kos, rs, d, ref, kaynak in HUCRE:
    A, Kp, S_ = (kural_f1(rs, d, k) for k in 'AKS')
    assert set(A) == set(Kp) == set(S_)
    o = dict(model=m, grup=grup, kosul=kos, deneme=len(rs), gecerli=sum(r['gecerli'] for r in rs), kabul=sum(kabul(r) for r in rs),
             makroA_kapisiz=float(np.mean(list(A.values()))), makroA_kapili=float(np.mean(list(Kp.values()))),
             makro_baslangic=float(np.mean(list(S_.values()))), n_kural=len(A),
             kotulesen_kapili=sum(Kp[k] < S_[k] - 1e-12 for k in Kp), kotulesen_kapisiz=sum(A[k] < S_[k] - 1e-12 for k in A),
             referans_makroA=ref, referans_kaynak=kaynak)
    o['fark'] = o['makroA_kapili'] - o['makroA_kapisiz']
    o['referans_tutar'] = f'{o["makroA_kapisiz"]:.3f}' == f'{ref:.3f}'
    if not o['referans_tutar']:
        uyusmayan.append(o)
    sonuc.append(o)

print('#' * 110)
print('# K-53 GELISTIRME KAPISI (keşifsel, betimsel; K-53 geliştirme kapısı uygulama notu)')
print('# Test yok, p degeri yok, Holm yok; ana sonucun yerine gecmez. Kural duzeyi makro-F1 (K-44: tekrar -> gorev -> kural; destek 0 kural haric).')
print('#' * 110)
if G3_12B_YOK:
    print(f"NOT: Gemma-12B 3b kaydi eksik ({EKSIK[('12B', 'g3')]}/108); K-54 ekine gore raporlanmaz.")
print(f'\n{"model":18}{"grup":9}{"kosul":15}{"deneme":>7}{"gecerli":>8}{"kabul":>7}{"basl.":>7}{"kapisiz":>9}{"kapili":>8}{"fark":>8}'
      f'{"kotulesen kapili":>18}{"(kapisiz)":>10}{"ref.":>7}')
onceki = None
for o in sonuc:
    if onceki and onceki != o['model']:
        print()
    onceki = o['model']
    print(f'{o["model"]:18}{o["grup"]:9}{o["kosul"]:15}{o["deneme"]:>7}{o["gecerli"]:>8}{o["kabul"]:>7}{o["makro_baslangic"]:7.3f}'
          f'{o["makroA_kapisiz"]:9.3f}{o["makroA_kapili"]:8.3f}{o["fark"]:+8.3f}{f"{o["kotulesen_kapili"]}/{o["n_kural"]}":>18}'
          f'{f"{o["kotulesen_kapisiz"]}/{o["n_kural"]}":>10}{"tutar" if o["referans_tutar"] else "TUTMAZ":>7}')
print('\ndeneme = onarim denemesi (tekrarlar dahil); gecerli = gecerli cikti; kabul = kapidan gecen cikti (gecerli ve gelistirme FP+FN kesin kucuk).\n'
      'basl. = baslangic kuralinin makro-F1; kapisiz = K-44 A (gecersiz = baslangic); kapili = kapi uygulanmis; fark = kapili - kapisiz.\n'
      'kotulesen = kural duzeyinde F1 < baslangic F1 olan kural / kural sayisi. 3b: testte olculebilen 13 gorev (OLC3).\n'
      'ref. = kapisiz makro-A, ilgili istatistik ciktisindaki makroA ile 3 ondalikta karsilastirmasi.')
print(f'\nDOGRULAMA: {len(sonuc) - len(uyusmayan)}/{len(sonuc)} hucrede kapisiz makro-A mevcut ciktilarla 3 ondalikta ayni.')
json.dump(dict(tanim='K-53 gelistirme kapisi uygulama notu; keşifsel, betimsel (test, p, Holm yok)', eksik_12B_3b=G3_12B_YOK,
               hucreler=sonuc, dogrulama=dict(toplam=len(sonuc), tutan=len(sonuc) - len(uyusmayan))),
          open('sonuclar_loglar/gelistirme_kapisi.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('-> sonuclar_loglar/gelistirme_kapisi.json')
assert not uyusmayan, [(o['model'], o['grup'], o['kosul'], o['makroA_kapisiz'], o['referans_makroA']) for o in uyusmayan]

# BENIOKU: Tez Bolum 7 tablolari ve grafikleri. Yeni yontem yok: K-44 olcutleri (A birincil), yalniz denetlenmis kayitlar (D-14..D-19).
# Her makro-F1 hucresi denetlenmis ozet JSON'larla (istatistik_K44, istatistik_grup2_3b, istatistik_k53, denetim_referans_tablo) karsilastirilir;
# fark varsa betik durur. Hata turu tablosu betimseldir (birim: cikti; danismanin s. 7 tablosu).
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\tez_tablolari.py  ->  belgeler/tez/tablolar/*.md, belgeler/tez/sekiller/*.png
import collections, json, os, sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
L = 'sonuclar_loglar/yeni_deney_'
D16 = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
K53 = 'sonuclar_loglar/kaggle_k53_20261219/olcum/yeni_deney_k53_'
REF = 'sonuclar_loglar/referans_sonnet_'
g1 = lambda *ks: [r for k in ks for r in oku(f'{L}{k}/kayit.jsonl')]
MODELLER = {   # ad -> {grup: kayitlar}
    'Llama 3.1 8B': dict(g1=g1('20261113_000755', '20261113_044152'), g2=oku(f'{D16}llama/kayit.jsonl'), g3=oku(f'{D16}llama-g3/kayit.jsonl')),
    'Phi-4-mini': dict(g1=g1('20261113_094924'), g2=oku(f'{D16}phi/kayit.jsonl'), g3=oku(f'{D16}phi-g3/kayit.jsonl')),
    'Gemma 3 4B': dict(g1=g1('20261113_195155'), g2=oku(f'{D16}gemma/kayit.jsonl'), g3=oku(f'{D16}gemma-g3/kayit.jsonl')),
    'Phi-LoRA': dict(g1=g1('20261128_220515'), g2=oku(f'{D16}phi-lora/kayit.jsonl'), g3=oku(f'{D16}phi-lora-g3/kayit.jsonl')),
    'Llama-LoRA (sentetik)': dict(g1=g1('20261129_152229'), g2=oku(f'{D16}llama-lora/kayit.jsonl'), g3=oku(f'{D16}llama-lora-g3/kayit.jsonl')),
    'Llama-LoRA (K-53, gerçek örneksiz)': {g: oku(f'{K53}gercek_yok_{g}/kayit.jsonl') for g in ('g1', 'g2', 'g3')},
    'Llama-LoRA (K-53, gerçek örnekli)': {g: oku(f'{K53}v1_boyu_{g}/kayit.jsonl') for g in ('g1', 'g2', 'g3')},
    'Llama-LoRA (K-53, tam)': {g: oku(f'{K53}tam_{g}/kayit.jsonl') for g in ('g1', 'g2', 'g3')},
    'Claude Sonnet 5.5 (referans)': {g: oku(f'{REF}{g}/kayit.jsonl') for g in ('g1', 'g2', 'g3')},
}
KISA = {'Llama 3.1 8B': 'Llama', 'Phi-4-mini': 'Phi', 'Gemma 3 4B': 'Gemma', 'Phi-LoRA': 'Phi-LoRA', 'Llama-LoRA (sentetik)': 'Llama-LoRA'}
K53AD = {'Llama-LoRA (K-53, gerçek örneksiz)': 'gercek_yok', 'Llama-LoRA (K-53, gerçek örnekli)': 'v1_boyu', 'Llama-LoRA (K-53, tam)': 'tam'}
G3 = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))}
OLC3 = {g for g, x in G3.items() if x['testte_olculur']}

destek = {}
for M in MODELLER.values():
    for R in M.values():
        for r in R:
            for t in (r.get('test'), (r.get('baslangic') or {}).get('test')):
                if t:
                    assert destek.setdefault(r['kural_id'], t['TP'] + t['FN']) == t['TP'] + t['FN'], r['kural_id']
f1 = lambda t: 2 * t[0] / (2 * t[0] + t[1] + t[2]) if sum(t) else 0.0
ucl = lambda t: (t['TP'], t['FP'], t['FN'])
def sayim(r, kip):   # K-44: A gecersiz duzeltme = baslangic, gecersiz uretim = 0; S baslangic
    if kip == 'S': return ucl(r['baslangic']['test'])
    if r['gecerli']: return ucl(r['test'])
    if kip == 'A' and r['gorev'] == 'duzeltme': return ucl(r['baslangic']['test'])
    return 0, 0, destek[r['kural_id']]
def kural_f1(R, sec, kip='A'):   # kip G: yalniz gecerli ciktilar
    gorev = collections.defaultdict(list)
    for r in R:
        if sec(r) and destek[r['kural_id']] and (kip != 'G' or r['gecerli']):
            gorev[r['kural_id'], r['is_id']].append(f1(sayim(r, 'B' if kip == 'G' else kip)))
    kural = collections.defaultdict(list)
    for (k, _), v in gorev.items(): kural[k].append(np.mean(v))
    return {k: float(np.mean(v)) for k, v in kural.items()}
def makro(R, sec, kip='A'):
    d = kural_f1(R, sec, kip)
    return (float(np.mean(list(d.values()))) if d else None), len(d)

HUCRE = [  # (sutun, grup, secici)
    ('1. grup amaç', 'g1', lambda r: r['tur_grubu'] == 'kontrollu_bozma' and r['kosul'] == 'amac'),
    ('1. grup geri b.', 'g1', lambda r: r['tur_grubu'] == 'kontrollu_bozma' and r['kosul'] == 'geri_bildirim'),
    ('2. grup amaç', 'g2', lambda r: r['kosul'] == 'amac'),
    ('2. grup geri b.', 'g2', lambda r: r['kosul'] == 'geri_bildirim'),
    ('3a amaç', 'g1', lambda r: r['tur_grubu'] == 'gercek_hata' and r['kosul'] == 'amac'),
    ('3a geri b.', 'g1', lambda r: r['tur_grubu'] == 'gercek_hata' and r['kosul'] == 'geri_bildirim'),
    ('3b amaç', 'g3', lambda r: r['kosul'] == 'amac' and r['is_id'] in OLC3),
    ('3b geri b.', 'g3', lambda r: r['kosul'] == 'geri_bildirim' and r['is_id'] in OLC3),
    ('Üretim açıklama', 'g1', lambda r: r['gorev'] == 'uretim' and r['kosul'] == 'aciklama'),
    ('Üretim örnekli', 'g1', lambda r: r['gorev'] == 'uretim' and r['kosul'] == 'ornekli'),
    ('Üretim döngü', 'g1', lambda r: r['gorev'] == 'uretim' and r['kosul'] == 'dongu'),
]
T = {}   # (model, sutun) -> dict
for m, M in MODELLER.items():
    for ad, g, sec in HUCRE:
        rs = [r for r in M[g] if sec(r)]
        if not rs: continue
        a, n = makro(M[g], sec, 'A'); s = makro(M[g], sec, 'S')[0] if rs[0]['gorev'] == 'duzeltme' else None
        G, nG = makro(M[g], sec, 'G')
        kot = None
        if s is not None:
            KA, KS = kural_f1(M[g], sec, 'A'), kural_f1(M[g], sec, 'S'); kot = sum(KA[k] < KS[k] - 1e-12 for k in KA)
        T[m, ad] = dict(A=a, B=makro(M[g], sec, 'B')[0], G=G, nG=nG, S=s, n_kural=n, kotulesen=kot, deneme=len(rs),
                        gecerlilik=sum(r['gecerli'] for r in rs) / len(rs), tekrar=len({r['tekrar'] for r in rs}))

# --- denetlenmis ozetlerle karsilastirma (fark = dur)
K44 = json.load(open('sonuclar_loglar/istatistik_K44.json', encoding='utf-8'))['olcutler']
G23 = json.load(open('sonuclar_loglar/istatistik_grup2_3b.json', encoding='utf-8'))
K53J = json.load(open('sonuclar_loglar/istatistik_k53.json', encoding='utf-8'))['olcutler']
REFJ = {(x['grup'], x['kosul']): x for x in json.load(open('sonuclar_loglar/denetim_referans_tablo.json', encoding='utf-8'))['tablo']}
K44AD = {'1. grup amaç': 'kontrollu_bozma/amac', '1. grup geri b.': 'kontrollu_bozma/geri_bildirim', '3a amaç': 'gercek_hata/amac',
         '3a geri b.': 'gercek_hata/geri_bildirim', 'Üretim açıklama': 'uretim/aciklama', 'Üretim örnekli': 'uretim/ornekli', 'Üretim döngü': 'uretim/dongu'}
K53G = {'1. grup': '1. grup (kontrollu bozma)', '2. grup': '2. grup (gorulmeyen bozma)', '3a': '3a (1. grubun gercek hata gorevleri)', '3b': '3b (SigmaHQ gecmisi, olculebilen gorevler)'}
REFG = {'1. grup': 'g1 kontrollu_bozma', '2. grup': 'g2', '3a': '3a (g1 gercek_hata)', 'Üretim': 'uretim'}
kont, fark = 0, []
def esit(m, ad, beklenen, tol, kip='A'):
    global kont
    if beklenen is None or T[m, ad][kip] is None: return
    kont += 1
    if abs(T[m, ad][kip] - beklenen) > tol: fark.append((m, ad, kip, T[m, ad][kip], beklenen))
for (m, ad), x in T.items():
    kos = 'amac' if ad.endswith('amaç') else 'geri_bildirim' if ad.endswith('geri b.') else None
    grup = ad.rsplit(' ', 1)[0] if kos == 'amac' else ad.rsplit(' ', 2)[0] if kos else 'Üretim'
    for kip in 'ABG':
        if m in KISA and ad in K44AD: esit(m, ad, K44.get(f'{KISA[m]}|{K44AD[ad]}', {}).get('makro' + kip), 1e-9, kip)
        if m in KISA and grup == '2. grup': esit(m, ad, G23['grup2_olcutler'].get(f'{KISA[m]}|{kos}', {}).get('makro' + kip), 1e-9, kip)
        if m in KISA and grup == '3b': esit(m, ad, G23['grup3b_olcutler'].get(f'{KISA[m]}|{kos}', {}).get('makro' + kip), 1e-9, kip)
    if m in K53AD and grup in K53G: esit(m, ad, K53J.get(f'{K53AD[m]}|{K53G[grup]}|{kos}', {}).get('makroA'), 1e-9)
    if m.startswith('Claude'):
        k = REFJ.get((REFG.get(grup, ''), kos or {'Üretim açıklama': 'aciklama', 'Üretim örnekli': 'ornekli', 'Üretim döngü': 'dongu'}[ad])) if grup != '3b' else \
            next((v for (gg, kk), v in REFJ.items() if gg.startswith('3b') and kk == kos), None)
        if k: esit(m, ad, k['makro_F1_A'], 5e-4)
print(f'denetlenmis ozetlerle karsilastirma: {kont} hucre, fark {len(fark)}')
for f in fark: print('  FARK', f)
assert not fark and kont >= 60, 'denetlenmis degerlerle uyusmuyor'

# --- hata turu tablosu (danisman s. 7): basarili = ciktinin A-F1'i baslangic F1'inden buyuk
TUR = {('deger_sil', 'daraltir'): ('Eksik değer (kapsamı daraltır)', 'görülen'), ('deger_sil', 'genisletir'): ('Eksik "all" değeri (genişletir)', 'görülen'),
       ('modifier_sil', 'daraltir'): ('Yanlış operatör: contains → eşit', 'görülen'), ('alan_sil', 'genisletir'): ('Eksik koşul', 'görülen'),
       ('hepsi_birine', 'genisletir'): ('Yanlış bağlaç: all of → 1 of', 'görülen'),
       ('yanlis_operator', None): ('Yanlış operatör', 'görülmeyen'), ('fazladan_kosul', None): ('Fazladan koşul', 'görülmeyen'),
       ('yanlis_alan', None): ('Yanlış alan seçimi', 'görülmeyen'), ('baglac_degisimi', None): ('Yanlış mantıksal bağlaç', 'görülmeyen'),
       ('deger_kisaltma', None): ('Kapsamı aşırı genişletme (değer kısaltma)', 'görülmeyen'),
       ('yazim_hatasi', None): ('Kapsamı aşırı daraltma (yazım hatası)', 'görülmeyen')}
def turu(r):
    b = r['bozma']; return TUR.get((b['op'], b['yon'])) or TUR[b['op'], None]
HT_MODEL = ['Llama 3.1 8B', 'Llama-LoRA (sentetik)', 'Llama-LoRA (K-53, gerçek örnekli)', 'Claude Sonnet 5.5 (referans)']
HT = collections.defaultdict(lambda: collections.defaultdict(list))   # (tur) -> model -> [basarili]
KAT3B = {'eksik deger': 'Eksik değer', 'fazla secim + eksik deger': 'Fazla seçim + eksik değer', 'eksik filtre + fazla deger': 'Eksik filtre + fazla değer',
         'eksik secim': 'Eksik seçim (eksik koşul)', 'fazla genis filtre + fazla deger': 'Fazla geniş filtre + fazla değer', 'yanlis alan': 'Yanlış alan seçimi',
         'yanlis operator (all)': 'Yanlış operatör (all)', 'yanlis operator (contains yok)': 'Yanlış operatör (contains eksik)',
         'yanlis operator (endswith)': 'Yanlış operatör (endswith)'}
HTG = collections.defaultdict(lambda: collections.defaultdict(list))  # (op, model) -> gorev -> [kazanc]  (denetlenmis grup2_tur ile karsilastirma)
for m in HT_MODEL:
    for g, tg in (('g1', 'kontrollu_bozma'), ('g2', 'gorulmeyen_bozma')):
        for r in MODELLER[m][g]:
            if r['tur_grubu'] != tg or r['kosul'] != 'geri_bildirim' or not destek[r['kural_id']]: continue
            once, sonra = f1(sayim(r, 'S')), f1(sayim(r, 'A'))
            if tg == 'gorulmeyen_bozma' and not once < f1(ucl(r['hazir_test'])) - 1e-12: continue   # K-46 eki: yalniz test F1'i bozmayla dusen (olculebilir) gorevler
            t = turu(r)
            HT[t][m].append((sonra > once + 1e-12, sonra - once)); HT[t]['_gorev'].append(r['is_id'])
            if tg == 'gorulmeyen_bozma': HTG[r['bozma']['op'], m][r['is_id']].append(sonra - once)
    for r in MODELLER[m]['g3']:   # 3b: SigmaHQ gecmisindeki gercek hatalar, hata kategorisine gore (testte olculebilen gorevler)
        if r['kosul'] != 'geri_bildirim' or r['is_id'] not in OLC3: continue
        once, sonra = f1(sayim(r, 'S')), f1(sayim(r, 'A'))
        t = (KAT3B.get(G3[r['is_id']]['hata_kategorisi'], G3[r['is_id']]['hata_kategorisi']), 'gerçek (3b)')
        HT[t][m].append((sonra > once + 1e-12, sonra - once)); HT[t]['_gorev'].append(r['is_id'])

for (op, m), gv in HTG.items():
    if m in KISA:
        kont += 1; b = G23['grup2_tur'][f'{op}|{KISA[m]}'][1]; o = float(np.mean([np.mean(x) for x in gv.values()]))
        if abs(o - b) > 1e-9: fark.append(('tur', op, m, o, b))
print(f'hata turu kazanci da dahil: {kont} hucre, fark {len(fark)}'); assert not fark

# --- markdown tablolari
os.makedirs('belgeler/tez/tablolar', exist_ok=True); os.makedirs('belgeler/tez/sekiller', exist_ok=True)
v = lambda x: '–' if x is None else f'{x:.3f}'.replace('.', ',')
yuzde = lambda x: f'%{100 * x:.0f}'
def tablo_ana(sutunlar, baslik):
    s = [f'| Model | ' + ' | '.join(sutunlar) + ' |', '|---|' + '---:|' * len(sutunlar)]
    bas = [f'| *Başlangıç kuralı* | ' + ' | '.join(v(T.get(('Llama 3.1 8B', c), {}).get('S')) for c in sutunlar) + ' |']
    for m in MODELLER:
        hucre = []
        for c in sutunlar:
            x = T.get((m, c))
            hucre.append('–' if not x else f'{v(x["A"])} ({yuzde(x["gecerlilik"])})')
        ad = f'**{m}**' if m.startswith('Claude') else m
        s.append(f'| {ad} | ' + ' | '.join(hucre) + ' |')
    return f'**{baslik}**\n\n' + '\n'.join(s[:2] + (bas if 'Üretim açıklama' not in sutunlar else []) + s[2:]) + '\n'
md = ['<!-- tez_tablolari.py ile uretildi; elle degistirme. Kaynak: denetlenmis kayitlar (D-14..D-19). -->\n']
md.append(tablo_ana(['1. grup amaç', '1. grup geri b.', '2. grup amaç', '2. grup geri b.', '3a amaç', '3a geri b.', '3b amaç', '3b geri b.'],
                    'Tablo 7.1. Onarım görevi: test bölümünde kural düzeyi makro-F1 (ölçüt A) ve parantez içinde geçerli çıktı oranı'))
md.append('\nKural sayısı (test hedefi olan): 1. grup 12, 2. grup 16, 3a 6, 3b 6. Yerel modeller 3 tekrar, Claude Sonnet 5.5 1 tekrar. '
          'Ölçüt A: geçersiz düzeltmede başlangıç kuralı yerinde kalır. 1. grup eğitimde görülen, 2. grup görülmeyen bozma türleridir; '
          '3a güncel SigmaHQ kuralının hatası, 3b SigmaHQ geçmişindeki geliştirici düzeltmeleridir. Referans satırı istatistik testlerine girmez.\n')
md.append('\n' + tablo_ana(['Üretim açıklama', 'Üretim örnekli', 'Üretim döngü'],
                           'Tablo 7.2. Sıfırdan üretim: test bölümünde kural düzeyi makro-F1 (ölçüt A; geçersiz üretim = 0) ve geçerli çıktı oranı'))
md.append('\n16 kural (test hedefi olan). Açıklama: yalnız amaç ve alanlar; örnekli: ek olarak geliştirme bölümünden 5 hedef + 5 kapsam dışı olay; '
          'döngü: örnekli + en çok 3 tur geri bildirim.\n')
# hata turu
mk = {'Llama 3.1 8B': 'Llama 3.1 8B', 'Llama-LoRA (sentetik)': 'Llama-LoRA (sentetik)', 'Llama-LoRA (K-53, gerçek örnekli)': 'Llama-LoRA (gerçek örnekli)',
      'Claude Sonnet 5.5 (referans)': 'Claude Sonnet 5.5'}
s = ['| Hata kategorisi | Eğitimde | Görev | ' + ' | '.join(mk[m] for m in HT_MODEL) + ' |', '|---|---|---:|' + '---:|' * len(HT_MODEL)]
sira = [x for x in TUR.values() if x[1] == 'görülen'] + [x for x in TUR.values() if x[1] == 'görülmeyen'] + \
       sorted((k for k in HT if k[1] == 'gerçek (3b)'), key=lambda k: (-len(set(HT[k]['_gorev'])), k[0]))
HTJ = {}
for k in sira:
    if k not in HT: continue
    hucre = []
    for m in HT_MODEL:
        b = HT[k][m]; o = np.mean([x[0] for x in b]); kz = np.mean([x[1] for x in b])
        hucre.append(f'{yuzde(o)} ({kz:+.2f})'.replace('.', ','))
        HTJ[f'{k[0]}|{k[1]}|{m}'] = dict(basari=float(o), kazanc=float(kz), cikti=len(b))
    s.append(f'| {k[0]} | {k[1]} | {len(set(HT[k]["_gorev"]))} | ' + ' | '.join(hucre) + ' |')
md.append('\n**Tablo 7.3. Hata türüne göre onarım (geri bildirim koşulu): iyileştirilen çıktı oranı ve parantez içinde ortalama onarım kazancı**\n\n' + '\n'.join(s) + '\n')
md.append('\n"İyileştirilen": çıktının test F1\'i (ölçüt A) başlangıç kuralının test F1\'inden büyük. Birim çıktıdır (betimsel; test yok); '
          'görev sayısı türdeki farklı görevlerdir. 2. grupta yalnız test F1\'i bozmayla düşen 80 ölçülebilir görev kullanıldı (K-46 eki). '
          'Kategori eşlemesi K-46 madde 2\'deki gibidir: değer kısaltma "kapsamı aşırı genişletme", yazım hatası "kapsamı aşırı daraltma" karşılığıdır. '
          'Danışmanın önerdiği kategorilerden "yanlış operatör" ve "yanlış bağlaç" hem görülen hem görülmeyen biçimde vardır; "eksik koşul" yalnız görülen, '
          '"fazladan koşul" ve "yanlış alan" yalnız görülmeyen gruptadır. 3b satırları SigmaHQ geçmişindeki gerçek hataların el ile verilmiş kategorisidir '
          '(testte ölçülebilen 13 görev); her kategoride 1–3 görev olduğundan yalnızca örnek niteliğindedir. Yerel modeller 3 tekrar, referans 1 tekrar.\n')
# ikincil olcutler ve kotulesen kural
GB = ['1. grup geri b.', '2. grup geri b.', '3a geri b.', '3b geri b.']
s = ['| Model | ' + ' | '.join(f'{c.replace(" geri b.", "")} B | {c.replace(" geri b.", "")} G (n) | {c.replace(" geri b.", "")} kötüleşen' for c in GB) + ' |',
     '|---|' + '---:|' * (3 * len(GB))]
for m in MODELLER:
    h = []
    for c in GB:
        x = T[m, c]; h += [v(x['B']), '–' if x['G'] is None else f'{v(x["G"])} ({x["nG"]})', f'{x["kotulesen"]}/{x["n_kural"]}']
    s.append(f'| {m} | ' + ' | '.join(h) + ' |')
md.append('\n**Tablo 7.5. İkincil ölçütler, geri bildirim koşulu: B (geçersiz çıktı = 0), G (yalnız geçerli çıktılar; n = geçerli çıktısı olan kural) '
          've başlangıç kuralına göre kötüleştirilen kural sayısı (ölçüt A)**\n\n' + '\n'.join(s) + '\n')
md.append('\nB, uçtan uca kullanımda geçersiz bir çıktının hiçbir olayı yakalamadığını varsayar; G, modelleri farklı alt kümelerde ölçtüğü için '
          'modeller arası karşılaştırmada dikkatle okunmalıdır. "Kötüleşen": kuralın ortalama A-F1\'i başlangıç kuralınınkinden düşük.\n')
open('belgeler/tez/tablolar/tablolar_bolum7.md', 'w', encoding='utf-8').write('\n'.join(md))
json.dump(dict(ana={f'{m}|{c}': x for (m, c), x in T.items()}, hata_turu=HTJ, destek=destek, karsilastirilan_hucre=kont),
          open('belgeler/tez/tablolar/tablolar_bolum7.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\n'.join(md))

# --- sekiller (static PNG; dataviz: sabit kategorik sira, ince isaretler, dogrudan etiket, tek eksen)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#c9c9c9', 'axes.labelcolor': '#191919',
                     'xtick.color': '#666666', 'ytick.color': '#666666', 'text.color': '#191919'})
RENK = ['#257de0', '#f47230', '#00b894', '#f2a600']
from matplotlib.ticker import FuncFormatter
VIRGUL = FuncFormatter(lambda x, _: f'{x:.1f}'.replace('.', ','))
def eksen(ax):
    ax.yaxis.set_major_formatter(VIRGUL)
    for k in ('top', 'right'): ax.spines[k].set_visible(False)
    ax.yaxis.grid(True, color='#ececec', lw=0.8); ax.set_axisbelow(True)

# Sekil 7.1: gorulen -> gorulmeyen -> gercek (geri bildirim, A)
gruplar = [('1. grup geri b.', 'Görülen bozmalar\n(1. grup, 12 kural)'), ('2. grup geri b.', 'Görülmeyen bozmalar\n(2. grup, 16 kural)'),
           ('3a geri b.', 'Güncel kural hataları\n(3a, 6 kural)'), ('3b geri b.', 'Geçmiş kural hataları\n(3b, 6 kural)')]
seri = [('Llama 3.1 8B', 'Llama 3.1 8B (taban)'), ('Llama-LoRA (sentetik)', 'Llama-LoRA (sentetik bozmalar)'),
        ('Llama-LoRA (K-53, gerçek örnekli)', 'Llama-LoRA (+ gerçek hata örnekleri)'), ('Claude Sonnet 5.5 (referans)', 'Claude Sonnet 5.5 (referans)')]
fig, ax = plt.subplots(figsize=(10, 5.4), dpi=200)
w = 0.19; x0 = np.arange(len(gruplar))
for i, (m, et) in enumerate(seri):
    ys = [T[m, c]['A'] for c, _ in gruplar]
    xs = x0 + (i - 1.5) * (w + 0.01)
    ax.bar(xs, ys, w, color=RENK[i], label=et, edgecolor='white', linewidth=1)
    for xx, yy in zip(xs, ys): ax.text(xx, yy + 0.015, f'{yy:.2f}'.replace('.', ','), ha='center', va='bottom', fontsize=7.5, color='#444444')
for j, (c, _) in enumerate(gruplar):
    s0 = T['Llama 3.1 8B', c]['S']
    ax.hlines(s0, j - 0.45, j + 0.45, colors='#666666', linestyles=(0, (3, 2)), lw=1)
ax.plot([], [], color='#666666', ls=(0, (3, 2)), lw=1, label='Başlangıç (bozuk) kural')
ax.set_xticks(x0, [g for _, g in gruplar]); ax.set_ylim(0, 1.08); ax.set_ylabel('Test makro-F1 (ölçüt A)')
ax.set_title('Onarım başarısı: görülen bozmalardan gerçek hatalara (geri bildirim koşulu; yerel 3 tekrar, referans 1 tekrar)', fontsize=10.5, loc='left')
eksen(ax); ax.legend(frameon=False, fontsize=8.5, ncol=3, loc='upper center', bbox_to_anchor=(0.5, -0.17))
fig.tight_layout(); fig.savefig('belgeler/tez/sekiller/sekil_7_1_aktarim.png'); plt.close(fig)

# Sekil 7.2: gecerlilik ve dogruluk ayri (katki 2): her nokta bir model x grup (geri bildirim)
fig, ax = plt.subplots(figsize=(7.5, 5), dpi=200)
aile = lambda m: 0 if m in ('Llama 3.1 8B', 'Phi-4-mini', 'Gemma 3 4B') else 2 if m.startswith('Claude') else 1
AE = ['Taban küçük modeller', 'İnce ayarlı (LoRA) modeller', 'Güçlü referans (Claude Sonnet 5.5)']
SEK = {'1. grup geri b.': ('o', '1. grup'), '2. grup geri b.': ('s', '2. grup'), '3b geri b.': ('^', '3b')}
for m in MODELLER:
    for c, (mk_, _) in SEK.items():
        x = T[m, c]
        if x['G'] is None: continue   # gecerli ciktisi olmayan nokta cizilmez
        ax.scatter(x['gecerlilik'], x['G'], s=55, marker=mk_, color=RENK[aile(m)], edgecolor='white', linewidth=1.5, zorder=3)
        if aile(m) == 0: ax.annotate(m.split()[0], (x['gecerlilik'], x['G']), xytext={'o': (5, 3), 's': (5, -9), '^': (5, -3)}[mk_], textcoords='offset points', fontsize=6.5, color='#666666')
for i, e in enumerate(AE): ax.scatter([], [], s=55, color=RENK[i], label=e)
for c, (mk_, e) in SEK.items(): ax.scatter([], [], s=55, marker=mk_, color='#9a9a9a', label=e)
ax.set_xlim(0, 1.03); ax.set_ylim(0, 1.03); ax.set_xlabel('Geçerli çıktı oranı'); ax.set_ylabel('Geçerli çıktıların test makro-F1\'i (ölçüt G)')
ax.set_title('Geçerlilik tespit doğruluğu demek değildir', fontsize=11, loc='left')
ax.annotate('LoRA modelleri: neredeyse tamamı geçerli,\nama görülmeyen bozmalarda F1 düşük', xy=(0.99, 0.30), xytext=(0.45, 0.62), fontsize=8,
            color='#444444', arrowprops=dict(arrowstyle='-', color='#9a9a9a', lw=0.8))
eksen(ax); ax.xaxis.set_major_formatter(VIRGUL); ax.xaxis.grid(True, color='#ececec', lw=0.8); ax.legend(frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(0, 0.93))
fig.tight_layout(); fig.savefig('belgeler/tez/sekiller/sekil_7_2_gecerlilik_dogruluk.png'); plt.close(fig)

# Sekil 7.3: hata turu isi haritasi (iyilestirilen cikti orani)
satirlar = [k for k in sira if k in HT and k[1] in ('görülen', 'görülmeyen')]
Z = np.array([[np.mean([x[0] for x in HT[k][m]]) for m in HT_MODEL] for k in satirlar])
cmap = LinearSegmentedColormap.from_list('mavi', ['#f4f8fd', '#9dc8f7', '#338ced', '#1757ac', '#0e3d7e'])
fig, ax = plt.subplots(figsize=(9.4, 5.8), dpi=200)
ax.imshow(Z, cmap=cmap, vmin=0, vmax=1, aspect='auto')
for i in range(Z.shape[0]):
    for j in range(Z.shape[1]):
        ax.text(j, i, f'%{100 * Z[i, j]:.0f}', ha='center', va='center', fontsize=8.5, color='white' if Z[i, j] > 0.55 else '#191919')
ax.set_xticks(range(len(HT_MODEL)), [mk[m].replace(' (', '\n(') for m in HT_MODEL], fontsize=8.5)
ax.set_yticks(range(len(satirlar)), [f'{k[0]}  [{k[1]}, {len(set(HT[k]["_gorev"]))} görev]' for k in satirlar], fontsize=8.2)
ax.axhline(sum(k[1] == 'görülen' for k in satirlar) - 0.5, color='#555555', lw=1.5, zorder=5)
ax.set_xticks(np.arange(-.5, len(HT_MODEL)), minor=True); ax.set_yticks(np.arange(-.5, len(satirlar)), minor=True)
ax.grid(which='minor', color='white', lw=2); ax.tick_params(which='both', length=0)
ax.axhline(sum(k[1] == 'görülen' for k in satirlar) - 0.5, color='#555555', lw=1.5, zorder=5)
for k in ax.spines.values(): k.set_visible(False)
ax.set_title('Hata türüne göre iyileştirilen çıktı oranı (geri bildirim; yerel 3 tekrar, referans 1 tekrar)', fontsize=10.5, loc='left')
fig.tight_layout(); fig.savefig('belgeler/tez/sekiller/sekil_7_3_hata_turu.png'); plt.close(fig)
print('sekiller yazildi')

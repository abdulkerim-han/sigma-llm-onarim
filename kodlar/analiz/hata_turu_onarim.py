# BENIOKU: Is listesi adim 7. Kontrollu bozma turune gore onarim basarisi (mevcut 5 kosu; model yeniden calismaz).
# Her cikti, bozulmamis SigmaHQ kuralinin test sonucuyla karsilastirilir. Yalniz OLCULEBILIR gorevler F1 sonuclarina girer:
# bozmanin test F1'ini dusurdugu ve test destegi > 0 olan gorevler. Liste degerlerinin sirasi metin karsilastirmasinda onemsiz.
#   tam onarim (metin): tespit blogu orijinalle ayni | test sonucu geri geldi: TP/FP/FN orijinalle ayni ya da F1 >= orijinal
# Kullanim: py -3.13 kodlar\analiz\hata_turu_onarim.py > sonuclar_loglar\hata_turu_onarim.txt
import collections, json, sys
import numpy as np, yaml
sys.stdout.reconfigure(encoding='utf-8')
S = 'sonuclar_loglar/yeni_deney_'
KOSULAR = {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'],
           'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}
AD = {('deger_sil', 'daraltir'): 'Eksik deger (asiri daraltma)', ('deger_sil', 'genisletir'): 'Eksik |all degeri (asiri genisletme)',
      ('modifier_sil', 'daraltir'): 'Yanlis operator: contains->esit (daraltma)', ('alan_sil', 'genisletir'): 'Eksik kosul (asiri genisletme)',
      ('hepsi_birine', 'genisletir'): 'Yanlis baglac: all->1 of (genisletme)', ('filtre_sil', 'genisletir'): 'Filtre silme (genisletme)'}
G = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8'))}
say = lambda t: (t['TP'], t['FP'], t['FN'])
f1 = lambda t: 2 * t['TP'] / max(1, 2 * t['TP'] + t['FP'] + t['FN'])
def kume(x):
    if isinstance(x, dict): return {k: kume(v) for k, v in x.items()}
    if isinstance(x, list): return sorted((json.dumps(kume(v), sort_keys=True) for v in x))
    return str(x)
tespit = lambda s: kume(yaml.safe_load(s)['detection'])
cikti, gorevler = [], {}
for m, ks in KOSULAR.items():
    D = collections.defaultdict(list)
    for k in ks:
        for l in open(f'{S}{k}/kayit.jsonl', encoding='utf-8'):
            r = json.loads(l)
            if r['tur_grubu'] != 'kontrollu_bozma': continue
            tur = AD[r['bozma']['op'], r['bozma']['yon']]
            h, b = r['hazir_test'], r['baslangic']['test']
            olc = h['TP'] + h['FN'] > 0 and f1(b) < f1(h) - 1e-9
            gorevler[r['is_id']] = (tur, r['kural_id'], olc)
            D[tur, r['kosul']].append((r, olc))
    for (tur, kosul), v in sorted(D.items()):
        metin = sum(r['gecerli'] and tespit(r['kural']) == tespit(G[r['is_id']]['orijinal_yaml']) for r, _ in v)
        o = [r for r, x in v if x]
        y = collections.Counter()
        for r in o:
            if not r['gecerli']: y['gecersiz'] += 1; continue
            a, b, h = f1(r['test']), f1(r['baslangic']['test']), f1(r['hazir_test'])
            y['geri_geldi'] += say(r['test']) == say(r['hazir_test']) or a >= h - 1e-9
            y['iyilesti'] += a > b + 1e-9; y['ayni'] += abs(a - b) <= 1e-9; y['kotulesti'] += a < b - 1e-9
        cikti.append(dict(model=m, tur=tur, kosul=kosul, deneme=len(v), gecerli=sum(r['gecerli'] for r, _ in v), metin_tam=metin,
                          olculebilir=len(o), bas_F1=float(np.mean([f1(r['baslangic']['test']) for r in o])) if o else None,
                          son_F1=float(np.mean([f1(r['test'] if r['gecerli'] else r['baslangic']['test']) for r in o])) if o else None,
                          hazir_F1=float(np.mean([f1(r['hazir_test']) for r in o])) if o else None, **{k: y[k] for k in ('geri_geldi', 'iyilesti', 'ayni', 'kotulesti', 'gecersiz')}))
print('Gorevler (45; 3 tekrar):')
for tur in sorted({g[0] for g in gorevler.values()}):
    v = [g for g in gorevler.values() if g[0] == tur]
    print(f'  {tur:45} gorev={len(v):>2} kural={len({g[1] for g in v}):>2} olculebilir={sum(g[2] for g in v):>2} (kural {len({g[1] for g in v if g[2]})})')
y = lambda v: '   - ' if v is None else f'{v:.3f}'
for tur in sorted({c['tur'] for c in cikti}):
    print(f'\n== {tur}\n  {"model":11}{"kosul":15}{"gecerli":>9}{"metin tam":>10} | {"olc.":>5}{"bas F1":>8}{"son F1":>8}{"hazir":>8}{"geri geldi":>12}{"iyi":>5}{"ayni":>6}{"kotu":>6}{"gecersiz":>10}')
    for c in cikti:
        if c['tur'] == tur:
            print(f'  {c["model"]:11}{c["kosul"]:15}{str(c["gecerli"]) + "/" + str(c["deneme"]):>9}{c["metin_tam"]:>10} | {c["olculebilir"]:>5}{y(c["bas_F1"]):>8}{y(c["son_F1"]):>8}{y(c["hazir_F1"]):>8}{c["geri_geldi"]:>12}{c["iyilesti"]:>5}{c["ayni"]:>6}{c["kotulesti"]:>6}{c["gecersiz"]:>10}')
json.dump(cikti, open('sonuclar_loglar/hata_turu_onarim.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

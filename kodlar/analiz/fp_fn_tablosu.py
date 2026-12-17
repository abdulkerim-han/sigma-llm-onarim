# BENIOKU: Duzeltme gorevlerinde baslangic kurali ile duzeltilmis kuralin test TP/FP/FN sayilarini yan yana verir.
# Yalniz gecerli ciktilar; her gecerli cikti kendi gorevinin baslangic kuraliyla eslestirilir (toplamlar).
# Kullanim (PROJE_NIHAI klasorunden): py -3 kodlar\analiz\fp_fn_tablosu.py
import json, os, collections

KOSULAR = {
    'Llama': ['sonuclar_loglar/yeni_deney_20261113_000755', 'sonuclar_loglar/yeni_deney_20261113_044152'],
    'Phi': ['sonuclar_loglar/yeni_deney_20261113_094924'],
    'Gemma': ['sonuclar_loglar/yeni_deney_20261113_195155'],
}
print('GRUP TABLOSU: grup | kosul | model | gecerli/deneme | baslangic TP FP FN -> duzeltilmis TP FP FN (gecerli ciktilarin toplami)')
detay = collections.defaultdict(dict)
for m, klasorler in KOSULAR.items():
    top = collections.defaultdict(lambda: dict(n=0, g=0, b=collections.Counter(), d=collections.Counter()))
    for k in klasorler:
        for l in open(os.path.join(k, 'kayit.jsonl'), encoding='utf-8'):
            r = json.loads(l)
            if r['gorev'] != 'duzeltme':
                continue
            t = top[(r['tur_grubu'], r['kosul'])]
            t['n'] += 1
            b = r['baslangic']['test']
            if r['tur_grubu'] == 'gercek_hata':
                x = detay[r['kural_id']].setdefault('bas', (b['TP'], b['FP'], b['FN']))
                detay[r['kural_id']].setdefault((m, r['kosul']), []).append(
                    (r['test']['TP'], r['test']['FP'], r['test']['FN']) if r['gecerli'] else None)
            if r['gecerli']:
                t['g'] += 1
                for a in ('TP', 'FP', 'FN'):
                    t['b'][a] += b[a]
                    t['d'][a] += r['test'][a]
    for (grup, kosul), t in sorted(top.items()):
        print(f"  {grup:<16} {kosul:<14} {m:<6} {t['g']:>3}/{t['n']:<3}  "
              f"{t['b']['TP']:>4} {t['b']['FP']:>4} {t['b']['FN']:>4}  ->  {t['d']['TP']:>4} {t['d']['FP']:>4} {t['d']['FN']:>4}")

print('\nGERCEK HATA, KURAL BAZINDA: kural | baslangic TP/FP/FN | model kosul: her tekrarin TP/FP/FN (x = gecersiz)')
for kural, v in sorted(detay.items()):
    print(f"  {kural}  baslangic {v['bas']}")
    for anahtar in sorted(a for a in v if a != 'bas'):
        print(f"    {anahtar[0]:<6} {anahtar[1]:<14} " + '  '.join('x' if c is None else '/'.join(map(str, c)) for c in v[anahtar]))

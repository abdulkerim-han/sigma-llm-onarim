# BENIOKU: Prototip kosusunun sonuc tablosunu cikarir.
"""Bir kosunun kayit.jsonl dosyasini ozetler: kosul x model bazinda gecerlilik, test F1 ort/sapma,
orijinali geri kazanma orani ve gorev bazli eslestirilmis farklar (geri_bildirim - amac)."""
import json, os, statistics as st, sys
from collections import defaultdict

kosu = sys.argv[1]
satirlar = [json.loads(l) for l in open(os.path.join(kosu, 'kayit.jsonl'), encoding='utf-8')]
gorevler = {g['gorev_id']: g for g in json.load(open(os.path.join(kosu, 'gorevler.json'), encoding='utf-8'))}

def f1(s): return (s.get('test') or {}).get('f1') or 0.0   # gecersiz kural F1=0 sayilir (raporda ayrica belirtilir)

grup = defaultdict(list)
for s in satirlar: grup[(s['model'], s['kosul'])].append(s)
print(f"{'model':16} {'kosul':14} {'n':>3} {'gecerli%':>8} {'test F1 ort':>11} {'sapma':>6} {'orijinale donus%':>16} {'ort deneme':>10}")
for (m, k), ss in sorted(grup.items()):
    f = [f1(s) for s in ss]
    print(f"{m:16} {k:14} {len(ss):3d} {100*sum(s['gecerli'] for s in ss)/len(ss):8.0f} {st.mean(f):11.3f} "
          f"{(st.stdev(f) if len(f)>1 else 0):6.3f} {100*sum(bool(s.get('test_orijinalle_ayni')) for s in ss)/len(ss):16.0f} "
          f"{st.mean(s['deneme_sayisi'] for s in ss):10.2f}")
bas = [g['bozuk_test']['f1'] or 0 for g in gorevler.values()]
print(f"{'(bozuk kural)':16} {'baslangic':14} {len(bas):3d} {'':8} {st.mean(bas):11.3f}")

print('\nGorev bazli eslestirilmis fark (geri_bildirim - amac, tekrar ortalamalari):')
for m in sorted({s['model'] for s in satirlar}):
    farklar = []
    for gid in gorevler:
        a = [f1(s) for s in satirlar if s['model']==m and s['gorev_id']==gid and s['kosul']=='amac']
        b = [f1(s) for s in satirlar if s['model']==m and s['gorev_id']==gid and s['kosul']=='geri_bildirim']
        if a and b: farklar.append(st.mean(b) - st.mean(a))
    if farklar:
        print(f"  {m}: n={len(farklar)} ort fark={st.mean(farklar):+.3f}  kazanan/esit/kaybeden="
              f"{sum(x>0 for x in farklar)}/{sum(x==0 for x in farklar)}/{sum(x<0 for x in farklar)}")
print('\nNot: Bu bir prototip ozeti; istatistiksel test tam deneyde (analiz plani) yapilacak.')

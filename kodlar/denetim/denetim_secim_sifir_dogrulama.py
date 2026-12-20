# BENIOKU: Hoca denetimi 11 bulgu 1. Dogrulamada hedefi olmayan kurallarda secilen turun en erken gecerli turdan farkli oldugu kayitlari sayar. Kullanim: py -3.13 -X utf8 kodlar\denetim\denetim_secim_sifir_dogrulama.py
import json,glob,collections as C
dosyalar=sorted(glob.glob('sonuclar_loglar/kaggle_k53_20261219/olcum/*/kayit.jsonl')+glob.glob('sonuclar_loglar/kaggle_k53_ablasyon_20261220/olcum/*/kayit.jsonl')+glob.glob('sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/*/kayit.jsonl')+glob.glob('sonuclar_loglar/kaggle_k54_20261220/olcum/*/kayit.jsonl'))
# validation target per rule from records: dogrulama TP+FN
vh={}
tot=C.Counter()
for p in dosyalar:
    for l in open(p,encoding='utf8'):
        r=json.loads(l)
        d=r.get('dogrulama') or (r.get('baslangic') or {}).get('dogrulama')
        if d: vh.setdefault(r['kural_id'],d['TP']+d['FN'])
sifir={k for k,v in vh.items() if v==0}
print('dogrulamada hedefi olmayan kurallar:',sorted(sifir))
for p in dosyalar:
    for l in open(p,encoding='utf8'):
        r=json.loads(l)
        if r['kural_id'] not in sifir or not r.get('gecerli'): continue
        gec=[t['tur'] for t in r['turlar'] if t.get('kural')]
        tot['gecerli_kayit']+=1
        if len(gec)>1: tot['birden_cok_aday']+=1
        fp=r['dogrulama']['FP']>0
        if fp: tot['secilen_dogrulamada_FP']+=1
        if fp and gec and r['secilen_tur']!=min(gec): tot['FP_ve_erken_degil']+=1
        if r['secilen_tur']!=min(gec): tot['erken_tur_secilmedi']+=1
print(dict(tot))

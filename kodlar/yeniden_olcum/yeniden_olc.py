# BENIOKU: Ana deneyin (kahin_20261018_184730) mevcut onarim ciktilarini, modeli yeniden calistirmadan,
# kurala ozgu bagimsiz etiketlerle (etiketle.py) yeniden olcer. Her deneme icin test bolumunde
# Precision, Recall, F1, gecerlilik ve onarim kazanci (onarilmis kuralin F1'i - baslangic (bozuk) kuralin F1'i)
# hesaplanir. Ayrica hazir SigmaHQ kuralinin ve bozuk kuralin ayni etiketlerle basarimi verilir.
# Olcum birimi davranistir (bolum, Image, CommandLine); sarmalayici satirlar olcume girmez.
# Kullanim (CALISMAMIZ klasorunden):  py -3 kodlar\yeniden_olcum\yeniden_olc.py
#   --motor yedek : pySigma yerine Python yedek motoru (yalnizca deneme amacli)
import argparse, csv, gzip, json, os, statistics, sys, collections

KOD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(KOD, '..', 'hat'))
from degerlendir import Degerlendirici, DonusturmeHatasi

ap = argparse.ArgumentParser()
ap.add_argument('--kok', default='.')
ap.add_argument('--kosu', default='sonuclar_loglar/kahin_20261018_184730')
ap.add_argument('--etiketler', default='veriler/yeniden_olcum/etiketler.json.gz')
ap.add_argument('--cikti', default='sonuclar_loglar/yeniden_olcum')
ap.add_argument('--motor', default='pysigma', choices=['pysigma', 'yedek'])
a = ap.parse_args()
yol = lambda p: os.path.join(a.kok, p)

satirlar = json.load(open(yol('veriler/kahin/degerlendirme_olaylari.json'), encoding='utf-8'))
for i, s in enumerate(satirlar):
    s['event_id'] = f'r{i}'
anahtar_bilgi = {}
for s in satirlar:
    anahtar_bilgi.setdefault(s['anahtar'], (s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or ''))
gorevler = {g['gorev_id']: g for g in json.load(open(yol('veriler/kahin/gorevler.json'), encoding='utf-8'))}
kayit = [json.loads(l) for l in open(yol(os.path.join(a.kosu, 'kayit.jsonl')), encoding='utf-8')]
E = json.load(gzip.open(yol(a.etiketler), 'rt', encoding='utf-8'))['etiketler']

GIZLI = {'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'}
deg = Degerlendirici(satirlar, a.motor, None, os.path.join(yol(a.cikti), 'tmp'), alanlar='hepsi', gizli_alanlar=GIZLI)

def anahtarlar(kural_yaml):
    m = deg.calistir(kural_yaml)
    return {satirlar[int(eid[1:])]['anahtar'] for eid, v in m.items() if v}

def olc(eslesen, hedef, disari, bolum):
    H = {k for k in hedef if anahtar_bilgi[k][0] == bolum}
    M = {k for k in eslesen if anahtar_bilgi[k][0] == bolum and k not in disari}
    tp, fp, fn = len(M & H), len(M - H), len(H - M)
    p = tp / (tp + fp) if tp + fp else None
    r = tp / (tp + fn) if tp + fn else None
    f = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None
    return dict(TP=tp, FP=fp, FN=fn, precision=p, recall=r, F1=f)

sonuc, hazir = [], {}
for kural, liste in E.items():
    et = {(s['bolum'], s['Image'].lower(), s['CommandLine']): s['etiket'] for s in liste}
    hedef = {k for k, b in anahtar_bilgi.items() if et.get(b) == 'hedef'}
    disari = {k for k, b in anahtar_bilgi.items() if et.get(b) == 'sarmalayici'}
    satir_k = [r for r in kayit if r['kural_id'] == kural]
    if not satir_k:
        continue
    gorev_ids = sorted({r['gorev_id'] for r in satir_k})
    orj = anahtarlar(gorevler[gorev_ids[0]]['orijinal_yaml'])
    hazir[kural] = {b: olc(orj, hedef, disari, b) for b in ('duzeltme', 'dogrulama', 'test')}
    hazir[kural]['hedef_sayisi'] = {b: sum(1 for k in hedef if anahtar_bilgi[k][0] == b) for b in ('duzeltme', 'dogrulama', 'test')}
    bozuk = {gid: olc(anahtarlar(gorevler[gid]['bozuk_yaml']), hedef, disari, 'test') for gid in gorev_ids}
    for r in satir_k:
        x = dict(kural_id=kural, gorev_id=r['gorev_id'], bozma=f"{r['bozma']['op']}/{r['bozma']['yon']}",
                 kosul=r['kosul'], tekrar=r['tekrar'], gecerli=bool(r['gecerli'] and r.get('kural')),
                 bozuk_F1=bozuk[r['gorev_id']]['F1'], hazir_F1=hazir[kural]['test']['F1'])
        if x['gecerli']:
            try:
                m = olc(anahtarlar(r['kural']), hedef, disari, 'test')
            except DonusturmeHatasi:
                m = None; x['gecerli'] = False
        else:
            m = None
        if m:
            x.update(TP=m['TP'], FP=m['FP'], FN=m['FN'], precision=m['precision'], recall=m['recall'], F1=m['F1'])
            if m['F1'] is not None and x['bozuk_F1'] is not None:
                x['onarim_kazanci'] = m['F1'] - x['bozuk_F1']
        sonuc.append(x)

os.makedirs(yol(a.cikti), exist_ok=True)
alan = ['kural_id', 'gorev_id', 'bozma', 'kosul', 'tekrar', 'gecerli', 'TP', 'FP', 'FN', 'precision', 'recall', 'F1',
        'bozuk_F1', 'hazir_F1', 'onarim_kazanci']
with open(yol(os.path.join(a.cikti, 'denemeler.csv')), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=alan, extrasaction='ignore'); w.writeheader(); w.writerows(sonuc)

def ort(v):
    v = [x for x in v if x is not None]
    return (round(statistics.mean(v), 3) if v else None, len(v))

ozet = {'motor': a.motor, 'hazir_kural_test': hazir, 'kural_kosul': {}, 'kosul': {}}
for anahtar_, grup in (('kural_kosul', lambda x: (x['kural_id'], x['kosul'])), ('kosul', lambda x: x['kosul'])):
    g = collections.defaultdict(list)
    for x in sonuc:
        g[grup(x)].append(x)
    for k, xs in sorted(g.items()):
        gec = [x for x in xs if x['gecerli']]
        ozet[anahtar_]['|'.join(k) if isinstance(k, tuple) else k] = dict(
            deneme=len(xs), gecerli=len(gec), gecerlilik=round(len(gec) / len(xs), 3),
            precision=ort(x.get('precision') for x in gec), recall=ort(x.get('recall') for x in gec),
            F1=ort(x.get('F1') for x in gec), bozuk_F1=ort(x['bozuk_F1'] for x in xs),
            onarim_kazanci=ort(x.get('onarim_kazanci') for x in gec))
json.dump(ozet, open(yol(os.path.join(a.cikti, 'ozet.json')), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

f2 = lambda v: '-' if v is None else f'{v:.2f}'
print(f'motor: {a.motor}; {len(sonuc)} deneme, {len(hazir)} kural\n')
print('Hazir SigmaHQ kurali, test bolumu (bagimsiz etiketlerle):')
for k, h in hazir.items():
    t = h['test']
    print(f"  {k:44} hedef={h['hedef_sayisi']['test']:3} TP={t['TP']:3} FP={t['FP']:3} FN={t['FN']:3} "
          f"P={f2(t['precision'])} R={f2(t['recall'])} F1={f2(t['F1'])}")
print('\nOnarim ciktilari, test bolumu (P/R/F1/kazanc gecerli ciktilar uzerinden ortalama):')
for k, o in list(ozet['kural_kosul'].items()) + [('', None)] + list(ozet['kosul'].items()):
    if o is None:
        print(); continue
    print(f"  {k:58} gecerli={o['gecerli']:2}/{o['deneme']:2}  P={f2(o['precision'][0])} R={f2(o['recall'][0])} "
          f"F1={f2(o['F1'][0])}  bozuk_F1={f2(o['bozuk_F1'][0])}  kazanc={f2(o['onarim_kazanci'][0])} (n={o['onarim_kazanci'][1]})")

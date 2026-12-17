# BENIOKU: 17 degerlendirme kuralinin SigmaHQ gecmisindeki eski surumlerini etiketli olaylarda olcer (3. test grubu icin uygunluk).
# Model calismaz. Cikti: konsol. Kullanim: py -3.13 kodlar\gercek_hata\test_surumleri.py > sonuclar_loglar\gercek_hata_test_surumleri.txt
import collections, gzip, json, os, sys, tempfile
import yaml
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'kodlar/hat')
from degerlendir import Degerlendirici
C = json.load(gzip.open('veriler/gercek_hata/surum_ciftleri.json.gz', 'rt', encoding='utf-8'))['ciftler']
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
G = {}
for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')): G.setdefault(g['kural_id'], g['orijinal_yaml'])
for k in E: G.setdefault(k, None); G[k] = G[k] or open(f'veriler/sigmahq/{k}.yml', encoding='utf-8').read()
satir = json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8'))
for i, s in enumerate(satir): s['event_id'] = f'r{i}'
by = {s['event_id']: s['anahtar'] for s in satir}; bil = {}
for s in satir: bil.setdefault(s['anahtar'], (s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or ''))
deg = Degerlendirici(satir, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'})
top = collections.Counter()
for k in E:
    et = {(s['bolum'], s['Image'].lower(), s['CommandLine']): s['etiket'] for s in E[k]}
    H = {a for a, b in bil.items() if et.get(b) == 'hedef'}; X = {a for a, b in bil.items() if et.get(b) == 'sarmalayici'}
    def olc(y):
        m = {by[e] for e, v in deg.calistir(y).items() if v} - X; o = {}
        for b in ('duzeltme', 'dogrulama', 'test'):
            mb, hb = {a for a in m if bil[a][0] == b}, {a for a in H if bil[a][0] == b}; o[b] = (len(mb & hb), len(mb - hb), len(hb - mb))
        return o
    f1 = lambda t: 2 * t[0] / (2 * t[0] + t[1] + t[2]) if sum(t) else float('nan')
    son = olc(G[k]); sid = yaml.safe_load(G[k])['id']; gor = set(); L = []
    for c in C:
        if c['sigma_id'] != sid and c['kural_id'] != k: continue
        for y in (c['eski_yaml'], c['yeni_yaml']):
            d = json.dumps(yaml.safe_load(y)['detection'], sort_keys=True, default=str)
            if d in gor or d == json.dumps(yaml.safe_load(G[k])['detection'], sort_keys=True, default=str): continue
            gor.add(d)
            try: L.append((c['tarih'], c['mesaj'][:50], olc(y)))
            except Exception as h: top['calismayan surum'] += 1
    L.sort(key=lambda x: x[0]); dus = [x for x in L if any(f1(x[2][b]) < f1(son[b]) - 1e-9 for b in son)]
    top['farkli surum'] += len(L); top['testte dusuk F1'] += sum(f1(x[2]['test']) < f1(son['test']) - 1e-9 for x in L)
    top['herhangi bolumde dusuk F1'] += len(dus); top['en az bir uygun surumu olan kural'] += bool(dus)
    print(f'\n{k}: {len(L)} eski surum | bugunku F1 ' + ' '.join(f'{b}={f1(t):.2f}' for b, t in son.items()))
    for t, m, o in L: print(f'   {t} ' + ' '.join(f'{b[:4]}={f1(v):.2f}{v}' for b, v in o.items()) + f' | {m}')
print('\nTOPLAM', dict(top))

# BENIOKU: 3b test grubunu kurar (K-50 ve eki): 17 kuralin SigmaHQ gecmisindeki, bugunkunden dusuk F1 veren eski surumleri.
# Model calismaz. Kullanim: py -3.13 kodlar\gercek_hata\gorev_kur.py > sonuclar_loglar\gercek_hata_gorevler.txt
#   -> veriler/kahin/gorevler_gercek_gecmis.json
import collections, copy, gzip, hashlib, json, sys, tempfile
import yaml
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'kodlar/hat')
from degerlendir import Degerlendirici
from bozma import model_icin_yaml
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
B = ('duzeltme', 'dogrulama', 'test'); egitim = open('veriler/ince_ayar/egitim.jsonl', encoding='utf-8').read() + open('veriler/ince_ayar/dogrulama.jsonl', encoding='utf-8').read()
f1 = lambda t: 2 * t[0] / (2 * t[0] + t[1] + t[2]) if sum(t) else None
def degerler(x):
    if isinstance(x, dict): return set().union(set(), *(degerler(v) for k, v in x.items() if k != 'condition'))
    return set().union(set(), *map(degerler, x)) if isinstance(x, list) else {str(x)}
# K-50 eki: hata kategorisi ve kapsam isareti, model kosusundan once elle verildi (16.12.2026). kapsam=True: fark kismen kapsam tercihi olabilir.
HATA = {'fd32c6': ('eksik deger', False), '3ec0b6': ('eksik deger', False), 'b3327f': ('eksik deger', False),
        '5df9d7': ('eksik deger + eksik filtre', True), '02efc1': ('eksik filtre + fazla deger', True), '79f91a': ('fazla genis filtre + fazla deger', True),
        'ddac71': ('yanlis deger + eksik deger', False), 'e9f400': ('yanlis deger + eksik deger', False), 'fb22d7': ('eksik deger', False),
        '090bc2': ('yanlis alan', True), 'dd7d8e': ('fazla secim + eksik deger', True), '14d45f': ('fazla secim + eksik deger', True), '3959f6': ('fazla secim + eksik deger', True),
        'b56a98': ('yanlis operator (all)', False), '4b989b': ('eksik deger', False), '9409ed': ('yanlis operator (contains yok)', False), '90049c': ('eksik secim', False),
        '7a9d34': ('yanlis operator (endswith)', False)}
gorev, say = [], collections.Counter()
for k in E:
    et = {(s['bolum'], s['Image'].lower(), s['CommandLine']): s['etiket'] for s in E[k]}
    H = {a for a, b in bil.items() if et.get(b) == 'hedef'}; X = {a for a, b in bil.items() if et.get(b) == 'sarmalayici'}
    kume = lambda y: frozenset({by[e] for e, v in deg.calistir(y).items() if v} - X)
    def olc(m):
        o = {}
        for b in B: mb, hb = {a for a in m if bil[a][0] == b}, {a for a in H if bil[a][0] == b}; o[b] = (len(mb & hb), len(mb - hb), len(hb - mb))
        return o
    ms = kume(G[k]); son = olc(ms); sid = yaml.safe_load(G[k])['id']; sec = {}
    # surum tarihi: eski surumun SON kullanildigi an = onu degistiren commit; en yeni surum = en gec degistirilen
    ilgili = sorted((c for c in C if c['sigma_id'] == sid or c['kural_id'] == k), key=lambda c: c['tarih'])
    # once ara surumler (yeni_yaml; dal birlestirmelerinde eski_yaml olarak hic gorunmeyebilir), sonra eski surumler: ayni kumede eski_yaml kaydi kazanir
    for c in [dict(c, eski_yaml=c['yeni_yaml'], mesaj='[bu commit ile gelen surum] ' + c['mesaj']) for c in ilgili] + ilgili:
        try: m = kume(c['eski_yaml'])
        except Exception as h: say['calismayan surum'] += 1; continue
        o = olc(m)
        if m != ms and any(f1(o[b]) is not None and f1(son[b]) is not None and f1(o[b]) < f1(son[b]) - 1e-9 for b in B): sec[m] = (c, o)
    for m, (c, o) in sec.items():
        e = yaml.safe_load(c['eski_yaml']); d0, d1 = e['detection'], yaml.safe_load(G[k])['detection']; a, b = degerler(d0), degerler(d1)
        fp, fn = sum(v[1] for v in o.values()) - sum(v[1] for v in son.values()), sum(v[2] for v in o.values()) - sum(v[2] for v in son.values())
        my = model_icin_yaml(e) if not isinstance(model_icin_yaml(e), tuple) else model_icin_yaml(e)[0]
        g = dict(gorev_id=f"gecmis__{k}__{hashlib.sha1(json.dumps(d0, sort_keys=True, default=str).encode()).hexdigest()[:6]}", kural_id=k, sigmahq_id=sid, tur='gercek_gecmis',
                 bozma=dict(op='gecmis_surum', commit=c['commit'], tarih=c['tarih'], mesaj=c['mesaj'], yon='dar ve genis' if fp > 0 and fn > 0 else 'dar (FN)' if fn > 0 else 'genis (FP)',
                            eksik_deger=sorted(b - a), fazla_deger=sorted(a - b), kosul=[str(d0.get('condition')), str(d1.get('condition'))]),
                 orijinal_yaml=G[k], bozuk_yaml=c['eski_yaml'], model_yaml=my, olcum={x: o[x] for x in B}, bugunku={x: son[x] for x in B},
                 gelistirmede_hata=o['duzeltme'][1] + o['duzeltme'][2], testte_olculur=f1(o['test']) is not None and f1(son['test']) is not None and abs(f1(o['test']) - f1(son['test'])) > 1e-9)
        g['hata_kategorisi'], g['kapsam_tercihi_olabilir'] = HATA[g['gorev_id'][-6:]]
        assert kume(my) == m, ('model yaml farkli eslesiyor', g['gorev_id']); gorev.append(g)
        dm = yaml.safe_dump(d0, sort_keys=False, allow_unicode=True).strip(); say['egitim metninde var'] += json.dumps(my, ensure_ascii=False)[1:-1] in egitim
for g in gorev:
    z = g['bozma']; print(f"\n{g['gorev_id']} | {z['tarih']} | {z['yon']} | gelistirme hata {g['gelistirmede_hata']} | testte olculur {g['testte_olculur']} | {g['hata_kategorisi']}{' | kapsam?' if g['kapsam_tercihi_olabilir'] else ''} | {z['mesaj'][:60]}")
    print('   eski', g['olcum'], '| bugun', g['bugunku']); print('   eksik:', str(z['eksik_deger'])[:230], '\n   fazla:', str(z['fazla_deger'])[:230], '\n   kosul:', z['kosul'])
json.dump(gorev, open('veriler/kahin/gorevler_gercek_gecmis.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nGOREV', len(gorev), dict(collections.Counter(g['kural_id'] for g in gorev)), '| testte olculur', sum(g['testte_olculur'] for g in gorev), '| gelistirmede hatasi olan', sum(g['gelistirmede_hata'] > 0 for g in gorev), dict(say))

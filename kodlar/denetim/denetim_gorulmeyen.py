# BENIOKU: 2. test grubunun (K-46) denetimi: kumeler yedek/sql yerine bagimsiz TP/FP/FN ile; egitimle cakisma; sure tahmini.
import collections, gzip, json, sys, tempfile
import numpy as np, yaml
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'kodlar/hat')
from degerlendir import Degerlendirici
G = json.load(open('veriler/kahin/gorevler_gorulmeyen.json', encoding='utf-8'))
sat = json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8'))
for i, s in enumerate(sat): s['event_id'] = str(i)
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
deg = Degerlendirici(sat, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'})
dav = lambda s: (s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or '')
def f1(y, k, b):
    et = {(e['bolum'], e['Image'].lower(), e['CommandLine']): e['etiket'] for e in E[k] if e['bolum'] == b}
    m = {dav(sat[int(i)]) for i, v in deg.calistir(y).items() if v and sat[int(i)]['bolum'] == b}
    H = {d for d, e in et.items() if e == 'hedef'}; m = {d for d in m if et.get(d) != 'sarmalayici'}
    return 2 * len(m & H) / max(1, len(m) + len(H))
print('gorev', len(G), '| benzersiz kimlik', len({g['gorev_id'] for g in G}), '| en fazla 1/kural-tur:', max(collections.Counter((g['kural_id'], g['bozma']['op']) for g in G).values()) == 1)
g1 = {json.dumps(yaml.safe_load(g['model_yaml'])['detection'], sort_keys=True) for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8'))}
print('1. grupla ayni bozuk kural:', sum(json.dumps(yaml.safe_load(g['model_yaml'])['detection'], sort_keys=True) in g1 for g in G))
egt = ''.join(open(f'veriler/ince_ayar/{f}.jsonl', encoding='utf-8').read() for f in ('egitim', 'dogrulama'))
print('bozuk kural metni egitim verisinde:', sum(json.dumps(g['model_yaml'].split('detection:')[1].strip(), ensure_ascii=False)[1:-1] in egt for g in G))
ops = collections.Counter()
for f in ('egitim', 'dogrulama'):
    for l in open(f'veriler/ince_ayar/{f}.jsonl', encoding='utf-8'):
        o = json.loads(l)
        if o['tur'].startswith('duzeltme'):
            for e in json.loads(o['messages'][2]['content']).get('edits', []): ops[e['op']] += 1
print('egitim cevaplarindaki duzenleme islemleri:', dict(ops))
say = collections.defaultdict(list)
for g in G:
    k = g['kural_id']; a = [f1(y, k, b) for y in (g['model_yaml'], g['orijinal_yaml']) for b in ('duzeltme', 'test')]
    say[g['bozma']['op']].append(a)
    if a[1] >= a[3] - 1e-9 or a[0] >= a[2] - 1e-9: print('  F1 dusmeyen:', k, g['bozma']['op'], 'gelistirme %.2f/%.2f test %.2f/%.2f (bozuk/hazir)' % (a[0], a[2], a[1], a[3]))
for t, v in say.items(): v = np.array(v); print(f'  {t:17} gorev={len(v):>2} test F1: bozuk {v[:,1].mean():.3f} hazir {v[:,3].mean():.3f} | olculebilir {int((v[:,1] < v[:,3] - 1e-9).sum())}')
print('\nSure tahmini (1. grup kayitlarindan, ayni calisma duzeni):')
for m, ks in {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'], 'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}.items():
    d = collections.defaultdict(list)
    for x in ks:
        for l in open(f'sonuclar_loglar/yeni_deney_{x}/kayit.jsonl', encoding='utf-8'):
            r = json.loads(l)
            if r['tur_grubu'] == 'kontrollu_bozma': d[r['kosul']].append(r['sure_sn'])
    print(f'  {m:11}', {k: round(float(np.mean(v)), 1) for k, v in d.items()}, 'sn/deneme -> toplam %.1f saat' % (sum(np.mean(v) for v in d.values()) * len(G) * 3 / 3600))

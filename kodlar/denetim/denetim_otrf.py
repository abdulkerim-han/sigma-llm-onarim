# BENIOKU: OTRF olcumunun (K-48) ikinci betikle denetimi. Sigma eslestirmesini kendi Python motoruyla yapar (pySigma/SQLite YOK),
# davranis kumesini ve makro F1 tablosunu bastan hesaplar, otrf_dis_dogrulama.json ile karsilastirir.
import base64, collections, gzip, json, re, sys
import yaml
src = open('kodlar/yeniden_olcum/etiketle.py', encoding='utf-8').read(); ns = dict(re=re, base64=base64, collections=collections)
exec(src[src.index('def ad(d):'):src.index('etiketler, say = {}')], ns); OL = ns['OLCUTLER']


def desen(v, m):
    v = str(v)
    if 're' in m: return re.compile(v, re.I if 'i' in m else 0).search
    p, i = '', 0
    while i < len(v):
        c = v[i]
        if c == '\\' and i + 1 < len(v) and v[i + 1] in '*?\\': p += re.escape(v[i + 1]); i += 2; continue
        p += '.*' if c == '*' else '.' if c == '?' else re.escape(c); i += 1
    p = ('.*' if 'contains' in m or 'endswith' in m else '') + p + ('.*' if 'contains' in m or 'startswith' in m else '')
    return re.compile(p, re.S | (0 if 'cased' in m else re.I)).fullmatch


def alan(k, v):
    a, *m = k.split('|'); vs = v if isinstance(v, list) else [v]
    if set(m) - {'contains', 'startswith', 'endswith', 'all', 're', 'i', 'cased', 'windash'}: raise NotImplementedError(k)
    ds = []
    for x in vs:
        if x is None: ds.append([lambda s: s == '']); continue
        y = [str(x)]
        if 'windash' in m: y = [re.sub(r'(^|\s)[-/–—―](?=\w)', lambda q: q.group(1) + t, str(x)) for t in '-/–—―'] + y
        ds.append([desen(z, m) for z in y])
    f = all if 'all' in m else any
    return lambda e: f(any(d(str(e.get(a) or '')) for d in g) for g in ds)


def secim(s):
    if isinstance(s, dict): p = [alan(k, v) for k, v in s.items()]; return lambda e: all(q(e) for q in p)
    if isinstance(s, list) and all(isinstance(x, dict) for x in s): p = [secim(x) for x in s]; return lambda e: any(q(e) for q in p)
    raise NotImplementedError('anahtar kelime')


def kural(y):
    d = dict(yaml.safe_load(y)['detection']); c = d.pop('condition'); S = {k: secim(v) for k, v in d.items() if k != 'timeframe'}
    if isinstance(c, list): c = ' or '.join(f'({x})' for x in c)
    def cok(m):
        n = list(S) if m.group(2) == 'them' else [k for k in S if re.fullmatch(m.group(2).replace('*', '.*'), k)]
        if m.group(2) == 'them': n = [k for k in n if not k.startswith('_')]
        return f"{'all' if m.group(1) == 'all' else 'any'}([{','.join(f'S[{k!r}](e)' for k in n)}])"
    parca = re.split(r'((?:1|any|all) of [\w*]+)', c); out = ''
    for p in parca:
        m = re.fullmatch(r'(1|any|all) of ([\w*]+)', p)
        out += cok(m) if m else re.sub(r'[A-Za-z_]\w*', lambda q: q.group().lower() if q.group().lower() in ('and', 'or', 'not') else f'S[{q.group()!r}](e)', p)
    k = compile(out, 'kosul', 'eval'); return lambda e: bool(eval(k, {'S': S, 'e': e, 'all': all, 'any': any}))


gor = {(e.get('CommandLine') or '').strip().lower() for e in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')) if e['bolum'] != 'test'} - {''}
g = collections.OrderedDict()
for e in json.load(gzip.open('veriler/otrf/olaylar.json.gz', 'rt', encoding='utf-8')):
    if e.get('Image'): g.setdefault((e['Image'].lower(), e.get('CommandLine') or ''), []).append(e)
E = [dict({k: v or '' for k, v in es[0].items()}, EventID='1', kullanicilar={x.get('User') or '' for x in es}) for (i, c), es in g.items() if c.strip().lower() not in gor]
H = {k: {i for i, e in enumerate(E) if f(e)[0] == 'hedef'} for k, f in OL.items()}
W = {k: {i for i, e in enumerate(E) if f(e)[0] == 'sarmalayici'} for k, f in OL.items()}   # olcume girmez (K-03)
bel, yapilamayan = {}, collections.Counter()
def es(y):
    if y not in bel:
        try: k = kural(y); bel[y] = {i for i, e in enumerate(E) if k(e)}
        except Exception as h: bel[y] = None; yapilamayan[f'{type(h).__name__}: {h}'[:90]] += 1
    return bel[y]
def f1(y, k):
    s = es(y)
    if s is None: return None
    s = s - W[k]; tp = len(s & H[k]); return 2 * tp / (len(s) + len(H[k]))
J = json.load(open('sonuclar_loglar/otrf_dis_dogrulama.json', encoding='utf-8'))
print('davranis', len(E), '| hedef sayilari ayni:', J['hedef'] == {k: len(v) for k, v in H.items()})
G = json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')); hz = {}; bz = {x['gorev_id']: x['bozuk_yaml'] for x in G}
for x in G: hz.setdefault(x['kural_id'], x['orijinal_yaml'])
for k in OL: hz.setdefault(k, None) or hz.update({k: open(f'veriler/sigmahq/{k}.yml', encoding='utf-8').read()}) if not hz.get(k) else None
print('hazir kurallarda fark:', [(k, J['hazir'][k], s) for k in OL if (s := [len(es(hz[k]) & H[k]), len(es(hz[k]) - H[k] - W[k]), len(H[k] - es(hz[k]))]) != J['hazir'][k]] or 'yok')
KOS = {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'], 'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}
eslesmeyen, atl, enb, n = [], 0, 0, 0; T = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
for m, q in KOS.items():
    for d in q:
        for l in open(f'sonuclar_loglar/yeni_deney_{d}/kayit.jsonl', encoding='utf-8'):
            r = json.loads(l); k = r['kural_id']
            if not H[k]: continue
            duz = r['gorev'] == 'duzeltme'; b = None
            if duz:
                if r['tur_grubu'] == 'gercek_hata': b = f1(hz[k], k)
                else:
                    a = [i for i in bz if r['is_id'] == i or r['is_id'].endswith(i)]; assert len(a) == 1, (r['is_id'], a); b = f1(bz[a[0]], k)
            v = f1(r['kural'], k) if r['gecerli'] else (b if duz else 0.0)
            if v is None: atl += 1
            T[f"{m}|{r['tur_grubu']}|{r['kosul']}"][k][r['is_id']].append((v, v if r['gecerli'] else 0.0, b))
ort = lambda x: sum(x) / len(x)
for ad, ks in T.items():
    for j, s in ((0, 'OTRF_A'), (1, 'OTRF_B'), (2, 'bas_OTRF')):
        if s == 'bas_OTRF' and '|uretim|' in ad: continue
        kf = [ort([ort([z[j] for z in v]) for v in gv.values()]) if all(z[j] is not None for v in gv.values() for z in v) else None for gv in ks.values()]
        if None in kf: print('  karsilastirilamadi:', ad, s, '(denetim motoru bazi kurallari islemiyor)'); continue
        n += 1; f = abs(ort(kf) - J['sonuc'][ad][s]); enb = max(enb, f)
        if f > 1e-9: eslesmeyen.append((ad, s, round(ort(kf), 4), round(J['sonuc'][ad][s], 4)))
print(f'makro F1: {n} hucre karsilastirildi, en buyuk fark {enb:.4f}, farkli: {len(eslesmeyen)}'); [print('  ', x) for x in eslesmeyen]
print('denetim motorunun islemedigi benzersiz kural:', sum(v is None for v in bel.values()), '/', len(bel), dict(yapilamayan.most_common(8)), '| etkilenen deneme', atl)

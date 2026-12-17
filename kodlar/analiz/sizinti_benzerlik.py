# BENIOKU: Is listesi adim 8, anlamsal sizinti analizi. Model yeniden calismaz.
#  1) Egitimdeki kurallar ile 17 test kurali: karakter n-gram TF-IDF kosinusu (tespit degerleri; baslik+aciklama) ve ATT&CK
#  2) Test davranislari ile gelistirme davranislari: normallestirilmis esitlik ve karakter 3-gram Jaccard
#  3) Kaynak dosya kumelerinin bolumler arasi ortusmesi
#  4) Gelistirmeye cok benzeyen test davranislari cikarilinca makro-F1 (K-44, A varsayimi) ne kadar degisiyor
# Kullanim: py -3.13 kodlar\analiz\sizinti_benzerlik.py > sonuclar_loglar\sizinti_benzerlik.txt
import collections, gzip, json, os, re, sys, tempfile
import numpy as np, yaml
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'kodlar/hat')
from degerlendir import Degerlendirici
ESIK = (0.95, 0.80, 0.60)
out = {}
# ---------------- 1) kurallar
L = json.load(open('veriler/ince_ayar/kural_listesi.json', encoding='utf-8'))
am = list(yaml.safe_load(open('kodlar/yeni_deney/amaclar.yml', encoding='utf-8')))
K = {}
for f in os.listdir('veriler/sigmahq_depo/process_creation'):
    ad = f[len('proc_creation_win_'):-4] if f.startswith('proc_creation_win_') else f[:-4]
    try: k = yaml.safe_load(open(f'veriler/sigmahq_depo/process_creation/{f}', encoding='utf-8'))
    except yaml.YAMLError: continue
    if isinstance(k, dict) and isinstance(k.get('detection'), dict): K[ad] = k
egitim = [k for k in L['egitim_kurallari'] + L['dogrulama_kurallari'] if k in K]
akraba = [k for k in L['akraba'] if k in K]; test = [k for k in am if k in K]
print('Test kurali:', len(test), '/', len(am), 'depoda | egitim+dogrulama kurali:', len(egitim), '| akraba diye cikarilan:', len(akraba))
print('Depoda bulunmayan test kurallari:', sorted(set(am) - set(test)))
def degerler(x):
    if isinstance(x, dict):
        for a, v in x.items():
            if a not in ('condition', 'timeframe'): yield from degerler(v)
    elif isinstance(x, list):
        for v in x: yield from degerler(v)
    elif x is not None: yield str(x)
def mitre(k): return {t for t in map(str, k.get('tags') or []) if re.match(r'attack\.t\d', t)}
GEN = {'tespit': lambda k: ' | '.join(degerler(k['detection'])), 'metin': lambda k: f"{k.get('title')} {k.get('description')}"}
def tfidf(metinler, n=(3, 4, 5)):
    S = [collections.Counter(t[i:i + m] for m in n for i in range(len(t) - m + 1)) for t in (re.sub(r'\s+', ' ', x.lower()) for x in metinler)]
    df = collections.Counter(g for s in S for g in s); ix = {g: i for i, g in enumerate(g for g, c in df.items() if c > 1)}
    M = np.zeros((len(S), len(ix)), np.float32)
    for r, s in enumerate(S):
        for g, c in s.items():
            if g in ix: M[r, ix[g]] = (1 + np.log(c)) * np.log(len(S) / df[g])
    return M / np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9)
hep = test + egitim + akraba; nt, ne = len(test), len(egitim)
B = {}
for ad, fn in GEN.items():
    M = tfidf([fn(K[k]) for k in hep]); B[ad] = M[:nt] @ M.T
    icE = M[nt:nt + ne] @ M[nt:nt + ne].T; np.fill_diagonal(icE, 0)
    e, a = B[ad][:, nt:nt + ne].max(1), B[ad][:, nt + ne:].max(1)
    print(f'\n[{ad}] en yakin komsu kosinusu, ortanca (en buyuk): test->egitim {np.median(e):.2f} ({e.max():.2f}) | test->cikarilan akraba {np.median(a):.2f} ({a.max():.2f}) | egitim->egitim {np.median(icE.max(1)):.2f}')
out['kurallar'] = {}
print('\nTest kurali -> egitimdeki en benzer kural (tespit degerleri) | ayni ATT&CK teknigini tasiyan egitim kurali sayisi')
for i, k in enumerate(test):
    s = B['tespit'][i, nt:nt + ne]; j = int(s.argmax()); s2 = B['metin'][i, nt:nt + ne]; j2 = int(s2.argmax())
    t = mitre(K[k]); ayni = sum(bool(t & mitre(K[x])) for x in egitim)
    out['kurallar'][k] = dict(tespit=[egitim[j], float(s[j])], metin=[egitim[j2], float(s2[j2])], teknik=sorted(t), ayni_teknik=int(ayni))
    print(f'  {k:44} {s[j]:.2f} {egitim[j]:52} | metin {s2[j2]:.2f} {egitim[j2]:48} | {ayni}')
# ---------------- 2) davranislar
satir = json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8'))
for i, s in enumerate(satir): s['event_id'] = f'r{i}'
tem = {}
for s in satir: tem.setdefault(s['anahtar'], s)
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
bil = {a: (s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or '') for a, s in tem.items()}
H, X = {}, {}
for k in am:
    et = {(s['bolum'], s['Image'].lower(), s['CommandLine']): s['etiket'] for s in E[k]}
    H[k] = {a for a, b in bil.items() if et.get(b) == 'hedef'}; X[k] = {a for a, b in bil.items() if et.get(b) == 'sarmalayici'}
def norm(c):
    c = c.lower(); c = re.sub(r'\{?[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\}?', '<guid>', c)
    c = re.sub(r'(?<=temp\\)[^\\"\s]+', '<gecici>', c); c = re.sub(r'\b[0-9a-f]{8,}\b', '<hex>', c); c = re.sub(r'\d+', '0', c)
    return re.sub(r'\s+', ' ', c).strip()
T = [a for a in tem if bil[a][0] == 'test']; D = [a for a in tem if bil[a][0] == 'duzeltme']
gr = lambda c: {c[i:i + 3] for i in range(max(1, len(c) - 2))}
nT, nD = [norm(bil[a][2]) for a in T], [norm(bil[a][2]) for a in D]
ix = {}
for c in nD + nT:
    for g in gr(c): ix.setdefault(g, len(ix))
def mat(cs):
    M = np.zeros((len(cs), len(ix)), np.float32)
    for i, c in enumerate(cs): M[i, [ix[g] for g in gr(c)]] = 1
    return M
MT, MD = mat(nT), mat(nD); ort = MT @ MD.T; J = ort / (MT.sum(1)[:, None] + MD.sum(1)[None] - ort)
enb = dict(zip(T, J.max(1))); esit = {a for a, c in zip(T, nT) if c in set(nD)}
hedefT = set().union(*(H[k] for k in am)) & set(T)
print(f'\nDavranis: gelistirme {len(D)}, test {len(T)}')
for ad, kume in (('tum test davranislari', set(T)), ('test hedefleri (en az bir kural)', hedefT)):
    print(f'  {ad:34} n={len(kume)}: normallestirilince ayni {len(kume & esit)}; ' + '; '.join(f'Jaccard>={e}: {sum(enb[a] >= e for a in kume)} (%{100 * sum(enb[a] >= e for a in kume) / len(kume):.0f})' for e in ESIK))
print('  Test hedefleri, kural bazinda (n | normal ayni | J>=.8 | en buyuk J ortancasi):')
out['davranis'] = {}
for k in am:
    h = H[k] & set(T)
    out['davranis'][k] = dict(n=len(h), ayni=len(h & esit), j80=sum(enb[a] >= .8 for a in h))
    print(f'    {k:44} {len(h):>3} | {len(h & esit):>3} | {sum(enb[a] >= .8 for a in h):>3} | ' + (f'{np.median([enb[a] for a in h]):.2f}' if h else '-'))
# ---------------- 3) kaynak dosyalar
bolme = json.load(open('veriler/kahin/bolme.json', encoding='utf-8')); kay = collections.defaultdict(set)
for e, b in bolme.items(): kay[b].add(e.split('_')[0])
print('\nKaynak dosya sayisi:', {b: len(v) for b, v in kay.items()}, '| birden cok bolumde gecen:', sum(sum(f in v for v in kay.values()) > 1 for f in set().union(*kay.values())), '| adlandirilmis bolumler arasinda:', sum(sum(f in v for b, v in kay.items() if b) > 1 for f in set().union(*kay.values())))
# ---------------- 4) yakin kopyalar olmadan
S = 'sonuclar_loglar/yeni_deney_'
KOS = {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'], 'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}
GIZLI = {'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'}
ts = [s for s in satir if s['bolum'] == 'test']; by = {s['event_id']: s['anahtar'] for s in ts}
deg = Degerlendirici(ts, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar=GIZLI); bellek = {}
def es(y):
    if y not in bellek: bellek[y] = {by[e] for e, v in deg.calistir(y).items() if v}
    return bellek[y]
def say(y, k, dis):
    h = (H[k] & set(T)) - dis; m = es(y) - X[k] - dis
    return len(m & h), len(m - h), len(h - m)
kume = {'tam': set(), 'J>=.95 haric': {a for a in T if enb[a] >= .95}, 'J>=.8 haric': {a for a in T if enb[a] >= .8}}
res = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list))); hata = 0
for m, ks in KOS.items():
    for r in (json.loads(l) for k in ks for l in open(f'{S}{k}/kayit.jsonl', encoding='utf-8')):
        k = r['kural_id']; y = r['kural'] if r['gecerli'] else None
        for ad, dis in kume.items():
            if not (H[k] & set(T)) - dis: continue
            if y is None:
                if r['gorev'] == 'duzeltme': continue
                v = 0.0
            else:
                tp, fp, fn = say(y, k, dis); v = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
                if ad == 'tam' and r['gecerli']:
                    t = r['test']; hata += (tp, fp, fn) != (t['TP'], t['FP'], t['FN'])
            res[m, r['tur_grubu'], r['kosul']][ad][k].append(v)
print('\nKayitla uyusmayan yeniden olcum:', hata)
print('Makro-F1; duzeltmede yalniz gecerli ciktilar, uretimde gecersiz = 0. Parantez: hedefi kalan kural sayisi')
out['yakin_kopyasiz'] = {}
for g, v in res.items():
    o = {ad: (float(np.mean([np.mean(x) for x in kk.values()])), len(kk)) for ad, kk in v.items()}; out['yakin_kopyasiz']['|'.join(g)] = o
    ortak = set(v['J>=.8 haric']) if 'J>=.8 haric' in v else set()
    tam_ortak = np.mean([np.mean(v['tam'][k]) for k in ortak]) if ortak else float('nan')
    print(f'  {"/".join(g):44} ' + ' | '.join(f'{ad}: {a:.3f} ({n})' for ad, (a, n) in o.items()) + f' | ayni kurallarda tam: {tam_ortak:.3f}')
json.dump(out, open('sonuclar_loglar/sizinti_benzerlik.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)

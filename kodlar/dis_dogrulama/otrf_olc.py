# BENIOKU: OTRF dis dogrulama olcumu (K-48). Model calismaz; kayitli gecerli kurallar ve hazir SigmaHQ kurallari OTRF
# surec olaylarinda calistirilir. Etiketler program etiketidir (gecici; bagimsiz kontrol bekliyor).
# Kullanim: otrf_hazirla.py sonrasi  py -3.13 kodlar\dis_dogrulama\otrf_olc.py > sonuclar_loglar\otrf_dis_dogrulama.txt
import base64, collections, csv, gzip, json, re, sys, tempfile
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'kodlar/hat')
from degerlendir import Degerlendirici
src = open('kodlar/yeniden_olcum/etiketle.py', encoding='utf-8').read()
ns = dict(re=re, base64=base64, collections=collections)
exec(src[src.index('def ad(d):'):src.index('etiketler, say = {}')], ns)
OL = ns['OLCUTLER']
KOS = {'Llama': ['20261113_000755', '20261113_044152'], 'Phi': ['20261113_094924'], 'Gemma': ['20261113_195155'],
       'Phi-LoRA': ['20261128_220515'], 'Llama-LoRA': ['20261129_152229']}
splunk = collections.defaultdict(set)
for e in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')):
    splunk[e['bolum']].add((e.get('CommandLine') or '').strip().lower())
ham = json.load(gzip.open('veriler/otrf/olaylar.json.gz', 'rt', encoding='utf-8'))
dav, bos = {}, 0
for e in ham:
    if not e.get('Image'): bos += 1; continue
    k = (e['Image'].lower(), e.get('CommandLine') or '')
    d = dav.setdefault(k, dict({a: e.get(a) or '' for a in e}, kullanicilar=set(), kaynaklar=set(), n=0))
    d['kullanicilar'].add(e.get('User') or ''); d['kaynaklar'].add(e['kaynak']); d['n'] += 1
hepsi = len(dav); cl = lambda d: d['CommandLine'].strip().lower()
gorulen = splunk['duzeltme'] | splunk['dogrulama']
cikan = [d for d in dav.values() if cl(d) and cl(d) in gorulen]
D = [d for d in dav.values() if not (cl(d) and cl(d) in gorulen)]
for i, d in enumerate(D): d['event_id'] = f'otrf_{i}'
print(f'{len(ham)} olay ({bos} bos), {hepsi} davranis; {len(cikan)} davranis gelistirme/dogrulamada gectigi icin cikti, {len(D)} kaldi; '
      f'{sum(bool(cl(d)) and cl(d) in splunk["test"] for d in D)} tanesi Splunk testinde de var')
H, SAR, liste = {}, {}, []
for k, f in OL.items():
    H[k], SAR[k] = set(), set()
    for d in D:
        et, ger = f(d)
        if et == 'kapsam_disi': continue
        (H if et == 'hedef' else SAR)[k].add(d['event_id'])
        liste.append([k, et, d['event_id'], ger, d['n'], d['Image'], d['CommandLine'], ' | '.join(sorted(x.split('/')[-1] for x in d['kaynaklar']))])
print('Cikan davranislar icinde hedef:', {k: n for k, f in OL.items() if (n := sum(f(d)[0] == 'hedef' for d in cikan))})
# Uzun base64 yukleri kisaltilir: Windows Defender acik metin listeyi zararli icerik diye engelledi (16.12.2026). Tam hali olaylar.json.gz'de.
kisalt = lambda s: re.sub(r'[A-Za-z0-9+/=]{40,}', lambda m: f'<base64 {len(m.group())} karakter>', s)
with open('veriler/otrf/etiket_listesi_kisaltilmis.csv', 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.writer(fp); w.writerow(['kural', 'etiket', 'olay', 'gerekce', 'olay_sayisi', 'Image', 'CommandLine', 'kaynak'])
    w.writerows([[kisalt(str(c)) for c in x] for x in liste])
alan = {a for e in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')) for a in e} - {'olay_sayisi', 'ornek_olay'}
GIZLI = {'bolum', 'event_id', 'anahtar'}
satir = [dict({a: '' for a in alan}, **{a: v for a, v in d.items() if a in alan}, EventID='1', bolum='test', anahtar=d['event_id'], event_id=d['event_id']) for d in D]
deg = Degerlendirici(satir, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar=GIZLI)
bel = {}
def es(y):
    if y not in bel: bel[y] = {e for e, v in deg.calistir(y).items() if v}
    return bel[y]
def f1(tp, fp, fn): return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
def say(y, k, dis=frozenset()): s = es(y) - SAR[k] - dis; h = H[k] - dis; return len(s & h), len(s - h), len(h - s)   # sarmalayici olcume girmez (K-03)

G = {}
for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')): G.setdefault(g['kural_id'], g['orijinal_yaml'])
print(f'\n{"kural":46}{"hedef":>6}{"sarm.":>6} | hazir SigmaHQ: TP FP FN  F1')
hazir = {}
for k in OL:
    y = G[k] if k in G else open(f'veriler/sigmahq/{k}.yml', encoding='utf-8').read()
    hazir[k] = say(y, k); print(f'{k:46}{len(H[k]):6}{len(SAR[k]):6} | {hazir[k]}  ' + (f'{f1(*hazir[k]):.3f}' if H[k] else '-'))
kurallar = [k for k in OL if H[k]]
print('Hedefi olan kural:', len(kurallar), '| hazir kurallarin makro F1:', round(float(np.mean([f1(*hazir[k]) for k in kurallar])), 3))

print('\nHazir kurallarin yanlis alarmlari (ilk 60):')
DD = {d['event_id']: d for d in D}; fp_say = collections.Counter()
for k in OL:
    for e in sorted(es(G[k] if k in G else open(f'veriler/sigmahq/{k}.yml', encoding='utf-8').read()) - H[k]):
        fp_say[k, e in SAR[k]] += 1
        if sum(fp_say.values()) <= 60: print('  ', k[:30], 'SARMALAYICI' if e in SAR[k] else '', kisalt(DD[e]['CommandLine'])[:130])

GOREV = {g['gorev_id']: g for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8'))}
hz = lambda k: G[k] if k in G else open(f'veriler/sigmahq/{k}.yml', encoding='utf-8').read()
def baslangic(r):
    if r['tur_grubu'] == 'gercek_hata': return hz(r['kural_id'])
    return next(g for i, g in GOREV.items() if r['is_id'] in (i, 'bozma__' + i) or r['is_id'].endswith(i))['bozuk_yaml']
t3 = lambda t: (t['TP'], t['FP'], t['FN'])
V = collections.defaultdict(lambda: collections.defaultdict(list)); YA = collections.defaultdict(lambda: collections.defaultdict(list))
for m, ks in KOS.items():
    for q in ks:
        for l in open(f'sonuclar_loglar/yeni_deney_{q}/kayit.jsonl', encoding='utf-8'):
            r = json.loads(l); k = r['kural_id']; g = (m, r['tur_grubu'], r['kosul']); duz = r['gorev'] == 'duzeltme'
            if not H[k]:
                if r['gecerli']: YA[g][k].append(len(es(r['kural']) - SAR[k]))
                continue
            by = f1(*say(baslangic(r), k)) if duz else None
            bs = f1(*t3(r['baslangic']['test'])) if duz else None
            if r['gecerli']: o = (f1(*say(r['kural'], k)), f1(*t3(r['test'])))
            else: o = (None, None)
            A = [o[i] if o[i] is not None else ((by, bs)[i] if duz else 0.0) for i in (0, 1)]
            V[g][k, r['is_id']].append(A + [x or 0.0 for x in o] + ([by, bs] if duz else [np.nan, np.nan]))
out = {}
print(f'\nMakro F1, hedefi olan kurallar ({len(kurallar)}). Splunk sutunu: AYNI kurallarin Splunk test F1 degeri')
print(f'{"model":11}{"grup":31}{"kural":>6}{"bas.OTRF":>10}{"OTRF A":>8}{"OTRF B":>8} |{"bas.Spl":>9}{"Splunk A":>9}{"Splunk B":>9}')
for g, d in V.items():
    K = collections.defaultdict(list)
    for (k, _), v in d.items(): K[k].append(np.mean(v, 0))
    s = np.mean([np.mean(v, 0) for v in K.values()], 0)
    out['|'.join(g)] = dict(n_kural=len(K), OTRF_A=s[0], Splunk_A=s[1], OTRF_B=s[2], Splunk_B=s[3], bas_OTRF=s[4], bas_Splunk=s[5], kural={k: [float(x) for x in np.mean(v, 0)] for k, v in K.items()})
    print(f'{g[0]:11}{"/".join(g[1:]):31}{len(K):6}{s[4]:10.3f}{s[0]:8.3f}{s[2]:8.3f} |{s[5]:9.3f}{s[1]:9.3f}{s[3]:9.3f}')
print('\nHedefi olmayan kurallar: gecerli kural basina ortalama yanlis alarm (davranis)')
for g, d in YA.items(): print(f'{g[0]:11}{"/".join(g[1:]):31}{len(d):4} kural  {np.mean([np.mean(v) for v in d.values()]):.2f}')
json.dump(dict(hazir=hazir, hedef={k: len(v) for k, v in H.items()}, sonuc=out), open('sonuclar_loglar/otrf_dis_dogrulama.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=float)

# ---- Yakin kopyalar: OTRF hedefleri ile Splunk gelistirme+dogrulama komutlari (sizinti_benzerlik.py ile ayni olcu, Jaccard >= 0.80)
def norm(c):
    c = c.lower(); c = re.sub(r'\{?[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\}?', '<guid>', c)
    c = re.sub(r'(?<=temp\\)[^\\"\s]+', '<gecici>', c); c = re.sub(r'\b[0-9a-f]{8,}\b', '<hex>', c); c = re.sub(r'\d+', '0', c)
    return re.sub(r'\s+', ' ', c).strip()
gr = lambda c: {c[i:i + 3] for i in range(max(1, len(c) - 2))}
DG = [gr(x) for x in {norm(c) for c in gorulen if c}]
enb = {}
for e in set().union(*H.values()):
    g = gr(norm(DD[e]['CommandLine'])); enb[e] = max(len(g & x) / len(g | x) for x in DG)
YK = {e for e, v in enb.items() if v >= .8}
print('\nGelistirme/dogrulamaya yakin kopya OTRF hedefleri (Jaccard >= 0.80):', {k: f'{len(H[k] & YK)}/{len(H[k])}' for k in kurallar})
kalan = [k for k in kurallar if H[k] - YK]
print(f'Yakin kopyalar cikarilinca hedefi kalan kural: {len(kalan)}; asagida AYNI kurallarda OTRF makro F1 (A): tam -> yakin kopyasiz')
Y = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
for m, ks in KOS.items():
    for q in ks:
        for l in open(f'sonuclar_loglar/yeni_deney_{q}/kayit.jsonl', encoding='utf-8'):
            r = json.loads(l); k = r['kural_id']
            if k not in kalan: continue
            duz = r['gorev'] == 'duzeltme'; y = r['kural'] if r['gecerli'] else (baslangic(r) if duz else None)
            f = lambda z, d: f1(*say(z, k, d)) if z else 0.0
            Y[m, r['tur_grubu'], r['kosul']][k][r['is_id']].append((f(y, frozenset()), f(y, YK), f(baslangic(r), YK) if duz else np.nan))
yk = {}
for g, d in Y.items():
    s = np.mean([np.mean([np.mean(v, 0) for v in i.values()], 0) for i in d.values()], 0); yk['|'.join(g)] = [len(d), *map(float, s)]
    print(f'{g[0]:11}{"/".join(g[1:]):31}{len(d):3} kural  {s[0]:.3f} -> {s[1]:.3f}   (baslangic, yakin kopyasiz: {s[2]:.3f})')
J = json.load(open('sonuclar_loglar/otrf_dis_dogrulama.json', encoding='utf-8')); J['yakin_kopyasiz'] = yk; J['yakin_kopya'] = {k: len(H[k] & YK) for k in kurallar}
json.dump(J, open('sonuclar_loglar/otrf_dis_dogrulama.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---- Kor ek liste (K-48 madde 4): hedef + sarmalayici + hedefe en benzer kapsam disi satirlar. Secimde kural eslesmesi KULLANILMAZ.
import os, random, yaml
sys.path.insert(0, 'kodlar/yeniden_olcum'); import cift_etiketleme as C
tan = yaml.safe_load(open('kodlar/yeniden_olcum/hedef_tanimlari.yml', encoding='utf-8'))
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
GO = {d['event_id']: gr(norm(d['CommandLine'])) for d in D}; sat = []
for k in OL:
    ref = [GO[e] for e in H[k]] or [gr(norm(s['CommandLine'])) for s in E[k] if s['etiket'] == 'hedef' and s['bolum'] != 'test']
    b = {e: max(len(g & x) / len(g | x) for x in ref) for e, g in GO.items() if e not in H[k] | SAR[k]}
    sat += [(k, e) for e in sorted(H[k]) + sorted(SAR[k]) + sorted(b, key=lambda e: (-b[e], e))[:5]]
sat = [x for x in sat if not (x[0] == 'powershell_base64_invoke' and '<base64' in kisalt(DD[x[1]]['CommandLine']))]
random.Random(20261216).shuffle(sat); os.makedirs('veriler/otrf/bagimsiz', exist_ok=True); os.makedirs('veriler/otrf/bagimsiz_anahtar', exist_ok=True)
liste2 = [[i, k, tan[k]['hedef'], tan[k]['kapsam_disi'], ', '.join(sorted(DD[e]['kullanicilar'])), DD[e]['Image'].split('\\')[-1], kisalt(DD[e]['CommandLine']), '', ''] for i, (k, e) in enumerate(sat, 1)]
C.TALIMAT[:] = [re.sub(r'Satir sayisi: 268.*', f'Satir sayisi: {len(sat)}.', x) for x in C.TALIMAT] + ['Komutlardaki <base64 N karakter> ifadesi, N karakterlik bir base64 verisinin kisaltilmis halidir.']
for h, t_ in (('A', 1), ('B', 2)):
    s = list(liste2); random.Random(20261216 + t_).shuffle(s); C.xlsx_yaz(f'veriler/otrf/bagimsiz/otrf_degerlendirici_{h}.xlsx', s)
with open('veriler/otrf/bagimsiz_anahtar/anahtar.csv', 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.writer(fp); w.writerow(['no', 'kural', 'olay', 'program_etiketi']); w.writerows([i, k, e, 'hedef' if e in H[k] else 'sarmalayici' if e in SAR[k] else 'kapsam_disi'] for i, (k, e) in enumerate(sat, 1))
print('\nKor ek liste:', len(sat), 'satir', dict(collections.Counter('hedef' if e in H[k] else 'sarmalayici' if e in SAR[k] else 'kapsam_disi' for k, e in sat)))

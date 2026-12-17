# BENIOKU: Varyasyon alt gruplari olcumu (K-45). Kayitli gecerli kurallar ve hazir SigmaHQ kurallari; model yeniden calismaz.
# Kullanim: once olaylar_v2.py, sonra py -3.13 kodlar\varyasyon\alt_grup_olc.py > sonuclar_loglar\varyasyon_alt_grup.txt
import base64, collections, json, os, re, sys, tempfile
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
HEDEF = ['temel', 'sira', 'harf', 'yol', 'bosluk', 'kodlama', 'zincir']
olay = json.load(open('veriler/varyasyon/olaylar_v2.json', encoding='utf-8'))
atla = set()
print('Olcut-niyet uyusmazligi (sayima girmez):')
for x in olay:
    et, ger = OL[x['niyet_kural']](dict(Image=x['Image'], CommandLine=x['CommandLine'],
                                        OriginalFileName=x['OriginalFileName'], kullanicilar={x['User']}))
    if et != x['niyet_etiket']:
        atla.add(x['anahtar'])
        print('  ', x['anahtar'], x['niyet_kural'], x['alt_grup'], x['niyet_etiket'], '->', et, '|', ger, '|', x['CommandLine'][:80])
if not atla:
    print('   yok')
alanlar = {a for e in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')) for a in e}
alanlar -= {'olay_sayisi', 'ornek_olay'}
GIZLI = {'niyet_kural', 'niyet_etiket', 'varyasyon', 'anahtar', 'bolum', 'event_id', 'alt_grup', 'surum'}
satir = [dict({a: '' for a in alanlar}, **{k: v for k, v in x.items() if k != 'alt_grup'}, event_id=x['anahtar']) for x in olay]
deg = Degerlendirici(satir, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar=GIZLI)
bellek = {}


def es(y):
    if y not in bellek:
        bellek[y] = {e for e, v in deg.calistir(y).items() if v}
    return bellek[y]


def grup(v2, alt, k):
    return [x['anahtar'] for x in olay if x['niyet_kural'] == k and alt in x['alt_grup']
            and x['anahtar'] not in atla and (x['surum'] == 'v2' or not v2)]


ALT = HEDEF + ['benzer_zararsiz']
SET = {(v, a): {k: g for k in OL if (g := grup(v, a, k))} for v in (True, False) for a in ALT}
print('\nOlay sayisi (kural sayisi):')
for v in (True, False):
    print('  ', 'eslestirilmis v2:' if v else 'v1+v2:', {a: f'{sum(map(len, SET[v, a].values()))} ({len(SET[v, a])})' for a in ALT if SET[v, a]})
V = collections.defaultdict(lambda: collections.defaultdict(list))
G = {}
for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')):
    G.setdefault(g['kural_id'], g['orijinal_yaml'])
for k in OL:
    p = f'veriler/sigmahq/{k}.yml'
    V['Hazir SigmaHQ', ''][k].append(G[k] if k in G else open(p, encoding='utf-8').read())
for m, ks in KOS.items():
    for k in ks:
        for l in open(f'sonuclar_loglar/yeni_deney_{k}/kayit.jsonl', encoding='utf-8'):
            r = json.loads(l)
            if r['gecerli']:
                V[m, r['gorev']][r['kural_id']].append(r['kural'])


def oran(d, s):
    v = [float(np.mean([len(es(y) & set(s[k])) / len(s[k]) for y in d[k]])) for k in s if k in d]
    return (float(np.mean(v)), len(v)) if v else None


out = {}
for v, ad in ((True, 'Eslestirilmis v2: duyarlilik (temel sutunuyla karsilastirin); parantez: kural sayisi'),
              (False, 'v1+v2: duyarlilik; son sutun: benzer zararsiz komutlarda yanlis alarm orani')):
    alt = [a for a in ALT if SET[v, a]]
    print(f'\n== {ad}\n  {"":24}' + ''.join(f'{a[:12]:>13}' for a in alt))
    for key, d in V.items():
        s = [oran(d, SET[v, a]) for a in alt]
        out[' '.join(key) + ('|v2' if v else '|hepsi')] = dict(zip(alt, s))
        print(f'  {" ".join(key):24}' + ''.join(f'{"-" if x is None else f"{x[0]:.3f} ({x[1]})":>13}' for x in s))
print('\n== Eslestirilmis v2, ayni kurallar uzerinde: alt grup duyarliligi - temel duyarliligi')
for key, d in V.items():
    s = []
    for a in HEDEF[1:]:
        ks = SET[True, a]
        x, b = oran(d, ks), oran(d, {k: SET[True, 'temel'][k] for k in ks})
        s.append(None if x is None else x[0] - b[0])
        out[' '.join(key) + '|fark'] = dict(zip(HEDEF[1:], s))
    print(f'  {" ".join(key):24}' + ''.join(f'{"-" if x is None else f"{a}:{x:+.3f}":>16}' for a, x in zip(HEDEF[1:], s)))
print('\nHazir kurallarin kacirdigi v2 olaylari:')
for x in olay:
    if x['surum'] == 'v2' and x['anahtar'] not in atla and x['anahtar'] not in es(V['Hazir SigmaHQ', ''][x['niyet_kural']][0]):
        print('  ', x['niyet_kural'], x['alt_grup'][0], '|', x['CommandLine'][:100])
# K-45 eki: 'kodlama' iki parcaya ayrilir. Program adi OriginalFileName ile ayni degilse ad degistirme (T1036.003), yoksa komut gizleme (T1027.010)
tabani = lambda x: x['Image'].lower().rsplit('\\', 1)[-1]
for ad, sec in (('ad_degistirme (T1036.003)', lambda x: tabani(x) != x['OriginalFileName'].lower()), ('komut_gizleme (T1027.010)', lambda x: tabani(x) == x['OriginalFileName'].lower())):
    S = {}
    for x in olay:
        if x['surum'] == 'v2' and 'kodlama' in x['alt_grup'] and x['anahtar'] not in atla and sec(x): S.setdefault(x['niyet_kural'], []).append(x['anahtar'])
    print(f"\n== v2 kodlama icinde {ad}: {sum(map(len, S.values()))} olay, {len(S)} kural | duyarlilik, ayni kurallarda temel")
    for key, d in V.items():
        x, b = oran(d, S), oran(d, {k: SET[True, 'temel'][k] for k in S})
        out[' '.join(key) + '|' + ad] = (x, b)
        print(f"  {' '.join(key):24} {x[0]:.3f} ({x[1]})   temel {b[0]:.3f}" if x else f"  {' '.join(key):24} -")
json.dump(out, open('sonuclar_loglar/varyasyon_alt_grup.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

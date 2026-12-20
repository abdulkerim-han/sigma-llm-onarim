# BENIOKU: veriler/ince_ayar_v2 setinin bagimsiz denetimi (K-53). veri_hazirla_v2.py ve fark_duzenleme.py'den kod almaz.
# Kullanim: py -3.13 -X utf8 kodlar\denetim\denetim_ince_ayar_v2.py > sonuclar_loglar\denetim_ince_ayar_v2.txt
import collections, gzip, json, re, sys, tempfile, yaml
sys.path.insert(0, 'kodlar/hat')
from degerlendir import Degerlendirici
import duzenleme
J = lambda p: json.load((gzip.open if p.endswith('.gz') else open)(p, 'rt', encoding='utf-8')); hata = 0
def kontrol(ad, n, beklenen=0):
    global hata; ok = n == beklenen; hata += not ok; print('TAMAM' if ok else 'HATA ', ad, '->', n)
T = {b: [json.loads(l) for l in open(f'veriler/ince_ayar_v2/{b}.jsonl', encoding='utf-8')] for b in ('egitim', 'dogrulama')}
V = {b: [json.loads(l) for l in open(f'veriler/ince_ayar/{b}.jsonl', encoding='utf-8')] for b in T}; hep = T['egitim'] + T['dogrulama']; yeni = [o for o in hep if o['tur'].startswith('gercek')]
KN = J('veriler/ince_ayar_v2/kaynak.json'); kay = {i: k for k in KN for i in k['ornekler']}; S = J('veriler/ince_ayar_v2/setler.json'); KL = J('veriler/ince_ayar/kural_listesi.json')
print({b: dict(collections.Counter(o['tur'] for o in T[b])) for b in T})
# 1) eski set aynen icinde, ayni bolumde
s = lambda o: json.dumps([o['tur'], o['messages']], sort_keys=True)
for b in T: kontrol(f'eski {b} ornegi yeni sette eksik/fazla', sum(((collections.Counter(map(s, V[b])) - collections.Counter(s(o) for o in T[b] if not o['tur'].startswith('gercek'))) + (collections.Counter(s(o) for o in T[b] if not o['tur'].startswith('gercek')) - collections.Counter(map(s, V[b])))).values()))
kontrol('yeni ornegi olmayan kaynak ya da kaynagi olmayan ornek', len({o['id'] for o in yeni} ^ set(kay)))
# 2) cevap, gosterilen kurala uygulaninca gelistirme VE test olaylarinda (salt denetim) gelistiricinin surumu gibi eslesmeli
C = {(c['commit'], c['kural_id']): c for c in J('veriler/gercek_hata/surum_ciftleri.json.gz')['ciftler']}
olay = {}
for r in J('veriler/kahin/degerlendirme_olaylari.json'): olay.setdefault((r['bolum'], r['anahtar']), r)
olay = list(olay.values())
for i, r in enumerate(olay): r['event_id'] = f'd{i}'
deg = Degerlendirici(olay, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'})
es = lambda y: {e for e, v in deg.calistir(y).items() if v}; yz = lambda d: yaml.safe_dump(d, sort_keys=False, allow_unicode=True, width=1000)
say = collections.Counter(); bol = {r['event_id']: r['bolum'] for r in olay}
for o in yeni:
    if o['tur'] == 'gercek_dogru': continue
    i = o['messages'][1]['content']; k = yaml.safe_load(re.search(r'Current rule:\n```yaml\n(.*?)\n```', i, re.S).group(1)); c = C[kay[o['id']]['commit'], o['kural']]
    ed, g = duzenleme.cikar_json(o['messages'][2]['content']); son = duzenleme.uygula(k, ed); a, b, h = es(yz(k)), es(yz(son)), es(c['yeni_yaml'])
    say['hedef farkli'] += b != h; say['baslangic farkli'] += a != es(c['eski_yaml']); say['bos duzenleme'] += not ed; say['uzun gerekce'] += len(g) > 600; say['None/True metni'] += bool(re.search(r'"(None|True|False)"|\\u0000', o['messages'][2]['content']))
    fark = {e for e in a ^ h if bol[e] == 'duzeltme'}; say['geri bildirim var ama gelistirmede fark yok'] += o['tur'] == 'gercek_gb' and not fark
    say['kimlik/kaynak sizdiran istem'] += bool(re.search(r'^(id|references|author|date|modified):', i, re.M))
for a in ('hedef farkli', 'baslangic farkli', 'bos duzenleme', 'uzun gerekce', 'None/True metni', 'geri bildirim var ama gelistirmede fark yok', 'kimlik/kaynak sizdiran istem'): kontrol(a, say[a])
DG = [o for o in yeni if o['tur'] == 'gercek_dogru']; cd = lambda y: json.dumps(yaml.safe_load(y)['detection'], sort_keys=True); gk = lambda o: re.search(r'Current rule:\n```yaml\n(.*?)\n```', o['messages'][1]['content'], re.S).group(1)
kontrol('degisiklik gerekmez: bos olmayan liste', sum(bool(json.loads(o['messages'][2]['content'])['edits']) for o in DG)); kontrol('degisiklik gerekmez: kural gelistiricinin yeni surumu gibi eslesmiyor', sum(es(gk(o)) != es(C[kay[o['id']]['commit'], o['kural']]['yeni_yaml']) for o in DG))
boz = {cd(gk(o)) for o in yeni if o['tur'] != 'gercek_dogru'}; kontrol('degisiklik gerekmez denen kural baska ornekte bozuk', sum(cd(gk(o)) in boz for o in DG))
# 3) sizinti: kural
hid = {yaml.safe_load(open(f'veriler/sigmahq_depo/process_creation/proc_creation_win_{k}.yml', encoding='utf-8'))['id'] for k in KL['haric']}
kontrol('test/haric kurali ya da akrabasi (ad veya kimlik)', sum(k['kural_id'] in set(KL['haric']) | set(KL['akraba']) or k['sigma_id'] in hid for k in KN))
def deger(x):
    if isinstance(x, dict): return {(a.split('|')[0], w) for a, v in x.items() if a != 'condition' for w in (deger(v) if isinstance(v, (dict, list)) and any(isinstance(z, dict) for z in (v if isinstance(v, list) else [v])) else [str(z).strip().lower() for z in (v if isinstance(v, list) else [v])])}
    return {w for z in x for w in deger(z)}
duz = lambda d: {v for p in deger(d) for v in [p[1] if isinstance(p[1], str) else p[1][1]] if len(v) >= 5 and (p[0] if isinstance(p[1], str) else p[1][0]) not in ('Image', 'OriginalFileName')}
tarihi = set()
for g in C.values():
    if g['kural_id'] in KL['haric'] or g['sigma_id'] in hid:
        for t in ('eski_yaml', 'yeni_yaml'): tarihi |= duz(yaml.safe_load(g[t])['detection'])
ortak = lambda o: bool(duz(yaml.safe_load(re.findall(r'```yaml\n(.*?)\n```', o['messages'][1]['content'] + '\n' + o['messages'][2]['content'], re.S)[-1])['detection']) & tarihi) if '```yaml' in o['messages'][1]['content'] + o['messages'][2]['content'] else False
kontrol('yeni ornek: test kurallarinin tarihi surumleriyle ortak tespit degeri', sum(map(ortak, yeni)))
e2 = {o['kural'] for o in hep if not o['tur'].startswith('gercek') and ortak(o)}; print('BILGI eski setin tarihi surumlerle ortak degeri olan kurallari:', len(e2), sorted(e2))
# 4) sizinti: olay (20+ karakter komut; gelistirme olaylarinda alt dizgi olarak gecenler haric)
gl = '\n'.join((r.get('CommandLine') or '') + '\n' + (r.get('ParentCommandLine') or '') for r in olay if r['bolum'] == 'duzeltme')
H = {'splunk dogrulama/test': [r for r in olay if r['bolum'] != 'duzeltme'], 'otrf': J('veriler/otrf/olaylar.json.gz'), 'varyasyon': J('veriler/varyasyon/olaylar_v2.json'), 'yeni kategori': [x['olay'] for x in J('veriler/yeni_kategori/olaylar.json.gz') if x['bolum'] != 'duzeltme']}
bm = '\n'.join(o['messages'][1]['content'] for o in yeni); be = '\n'.join(o['messages'][1]['content'] for o in hep if not o['tur'].startswith('gercek'))
for ad, l in H.items():
    k = {r[a] for r in l for a in ('CommandLine', 'TargetObject', 'TargetFilename') if len(r.get(a) or '') >= 20 and r[a] not in gl}; v = sum(x in be for x in k)
    kontrol(f'yeni ornek isteminde {ad} metni ({len(k)} farkli)', sum(x in bm for x in k)); print('BILGI eski ornekte ayni sayim:', v)
# 5) bolum ve setler
z = {b: {kay[o['id']]['zincir'] for o in T[b] if o['id'] in kay} for b in T}; kontrol('iki bolumde birden gecen zincir', len(z['egitim'] & z['dogrulama']))
ad = {b: {o['kural'] for o in T[b]} for b in T}; kontrol('iki bolumde birden gecen kural adi', len(ad['egitim'] & ad['dogrulama'])); tur = {o['id']: o['tur'] for o in hep}
YOK = {'yalniz_uretim': r'duzeltme|gercek|uretim_dongu', 'yalniz_duzeltme': r'uretim', 'geri_bildirimsiz': r'.*_gb|uretim_dongu', 'bozmasiz': r'duzeltme_amac|duzeltme_gb|uretim_dongu', 'gercek_yok': r'gercek'}
for k, d in YOK.items(): kontrol(f'set {k}: olmamasi gereken tur / eksik ornek', sum(bool(re.match(d, tur[i])) for b in S[k].values() for i in b) + sum(not re.match(d, tur[i]) for i in tur) - sum(map(len, S[k].values())) + 0)
kontrol('v1_boyu ornek sayisi - eski set (yuvarlama, en cok 5)', max(0, abs(len(S['v1_boyu']['egitim']) - len(V['egitim'])) - 5)); kontrol('%50, v1_boyu nun alt kumesi degil', len(set(S['veri_50']['egitim']) - set(S['v1_boyu']['egitim']))); kontrol('%25, %50 nin alt kumesi degil', len(set(S['veri_25']['egitim']) - set(S['veri_50']['egitim']))); kontrol('sette tekrar', sum(len(v) - len(set(v)) for d in S.values() for v in d.values()))
H2 = collections.defaultdict(set)
for o in yeni: H2[o['messages'][1]['content']].add(o['messages'][2]['content'])
kontrol('ayni isteme farkli cevap', sum(len(v) > 1 for v in H2.values())); print('\nSONUC:', 'HATA YOK' if not hata else f'{hata} HATA')

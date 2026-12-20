# BENIOKU: K-53 egitim verisi: eski set (1.957 ornek, aynen) + SigmaHQ gecmisinden gercek hata onarimi ornekleri + ablasyon setleri.
# Eski dosyalara dokunmaz. Kullanim: py -3.13 -X utf8 kodlar\ince_ayar\veri_hazirla_v2.py > sonuclar_loglar\ince_ayar_v2_veri.txt
#   -> veriler/ince_ayar_v2/{egitim.jsonl, dogrulama.jsonl, setler.json, kaynak.json}. setler.json her set icin ornek kimliklerini verir.
import collections, gzip, hashlib, json, os, random, re, sys, tempfile
import numpy as np, yaml
sys.path[:0] = ['kodlar/hat', 'kodlar/ince_ayar']
from degerlendir import Degerlendirici
from istem import istem_kur, yapisal_denetim
from bozma import model_icin_yaml, yaml_yaz
import duzenleme
from fark_duzenleme import _kucuk, cevir, ad_koru, yazim_koru, es_anlamli, norm
TOHUM, ORNEK, ZINCIR_ENCOK, BENZERLIK, DOGRULAMA = 20261217, 5, 2, 0.80, 0.05
J = lambda p: json.load((gzip.open if p.endswith('.gz') else open)(p, 'rt', encoding='utf-8'))
oku = yaml.safe_load; say = collections.Counter(); rnd = random.Random(TOHUM)

# ---------------- gelistirme olaylari
satir = J('veriler/kahin/degerlendirme_olaylari.json'); tem = {}
for s in satir:
    if s['bolum'] == 'duzeltme': tem.setdefault(s['anahtar'], s)
gel = list(tem.values())
for i, s in enumerate(gel): s['event_id'] = f'g{i}'
deg = Degerlendirici(gel, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'})
es = lambda y: {gel[int(e[1:])]['anahtar'] for e, v in deg.calistir(y).items() if v}

# ---------------- test kurallari (bugunku + tarihi surumler) ve eski set
KL = J('veriler/ince_ayar/kural_listesi.json'); HARIC = set(KL['haric']); depo = lambda k: open(f'veriler/sigmahq_depo/process_creation/proc_creation_win_{k}.yml', encoding='utf-8').read()
testler = {k: oku(depo(k)) for k in HARIC}; hid = {d['id'] for d in testler.values()}
C = J('veriler/gercek_hata/surum_ciftleri.json.gz')['ciftler']
hsur = list(testler.values()) + [oku(c[t]) for c in C if c['kural_id'] in HARIC or c['sigma_id'] in hid for t in ('eski_yaml', 'yeni_yaml')]
gorev = [g for a in ('gorevler', 'gorevler_gorulmeyen', 'gorevler_gercek_gecmis') for g in J(f'veriler/kahin/{a}.json')]
hsur += [oku(g[t]) for g in gorev for t in ('orijinal_yaml', 'bozuk_yaml')]
def degerler(x):
    if isinstance(x, dict): return [v for a, b in x.items() if a not in ('condition', 'timeframe') for v in degerler(b)]
    return [v for b in x for v in degerler(b)] if isinstance(x, list) else [str(x)]
metin = lambda d: re.sub(r'\s+', ' ', ' | '.join(degerler(d['detection'])).lower())
def benzerlik(A, B, n=(3, 4, 5)):      # sizinti_benzerlik.py ile ayni olcu: karakter n-gram TF-IDF kosinusu (metin benzerligi)
    S = [collections.Counter(t[i:i + m] for m in n for i in range(len(t) - m + 1)) for t in A + B]
    df = collections.Counter(g for s in S for g in s); ix = {g: i for i, g in enumerate(g for g, c in df.items() if c > 1)}
    M = np.zeros((len(S), len(ix)), np.float32)
    for r, s in enumerate(S):
        for g, c in s.items():
            if g in ix: M[r, ix[g]] = (1 + np.log(c)) * np.log(len(S) / df[g])
    M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); return M[:len(A)] @ M[len(A):].T
hm = sorted({metin(d) for d in hsur})

# ---------------- gercek hata ciftleri -> duzenleme listesi
m = lambda y: oku(model_icin_yaml(oku(y)))
AD = J('veriler/gercek_hata/egitim_adaylari.json.gz'); akraba_id = {oku(depo(k))['id'] for k in KL['akraba'] if os.path.exists(f'veriler/sigmahq_depo/process_creation/proc_creation_win_{k}.yml')}
uygun = []
for c in AD:
    e, y = m(c['eski_yaml']), m(c['yeni_yaml'])
    if c['sigma_id'] in hid | akraba_id or c['kural_id'] in HARIC | set(KL['akraba']): say['bugunku akraba listesinde'] += 1; continue
    if any((d.get('logsource') or {}).get(a) != b for d in (e, y) for a, b in (('category', 'process_creation'), ('product', 'windows'))): say['logsource farkli'] += 1; continue
    if 'timeframe' in e['detection'] or 'timeframe' in y['detection']: say['timeframe'] += 1; continue
    if es_anlamli(e, y): say['yalniz ad/harf/yazim degisikligi'] += 1; continue
    hedef = yazim_koru(e, ad_koru(e, y))
    try: ed, neden = cevir(e, hedef)
    except (AttributeError, TypeError) as h: ed, neden = None, 'yapi desteklenmiyor'
    if ed is None: say[neden] += 1; continue
    if any(len(v.strip()) < 2 and v.strip() not in '-' for x in ed for v in [x.get('value', '--')] + x.get('values', []) + [w for l in x.get('fields', {}).values() for w in l]) or any(x.get('value') == '' for x in ed): say['bos deger ekliyor'] += 1; continue
    son = duzenleme.uygula(e, ed)
    if yapisal_denetim(yaml_yaz(son))[0] or yapisal_denetim(yaml_yaz(e))[0]: say['yapisal denetim'] += 1; continue
    es_e, es_y = es(yaml_yaz(e)), es(yaml_yaz(son))
    assert es_y == es(c['yeni_yaml']), ('hedef gelistiricinin surumuyle ayni eslesmiyor', c['kural_id'])
    uygun.append(dict(c, e=e, son=son, ed=ed, fp=sorted(es_e - es_y), fn=sorted(es_y - es_e), ad_korundu=set(hedef['detection']) != set(y['detection'])))
# geri alinan degisiklik: ayni zincirde daha sonra (ya da ayni gun) eski icerige donulmusse gelistirici bu degisikligi dogru saymamis demektir
iz = lambda d: (sorted(_kucuk(d['detection']).items()), ' '.join(str(d['detection']['condition']).split()))
donus = collections.defaultdict(list)
for c in AD:
    if 'condition' in m(c['yeni_yaml'])['detection']: donus[c['zincir']].append((c['tarih'], c['commit'], iz(m(c['yeni_yaml']))))
geri = [c for c in uygun if any(t >= c['tarih'] and k != c['commit'] and i == iz(m(c['eski_yaml'])) for t, k, i in donus[c['zincir']])]
say['sonradan geri alinmis'] = len(geri); uygun = [c for c in uygun if all(c is not g for g in geri)]
B = benzerlik([metin(c['e']) for c in uygun] + [metin(c['son']) for c in uygun], hm).max(1); B = np.maximum(B[:len(uygun)], B[len(uygun):])
yakin = {c['zincir'] for c, b in zip(uygun, B) if b >= BENZERLIK}; print('test kurallarina metin benzerligi >=', BENZERLIK, 'olan zincirler:', sorted({c['kural_id'] for c in uygun if c['zincir'] in yakin}))
for c, b in zip(uygun, B): c['benzerlik'] = float(b)
say['test kuraliyla metin benzerligi yuksek'] = sum(c['zincir'] in yakin for c in uygun)
Z = collections.defaultdict(list)
for c in uygun:
    if c['zincir'] not in yakin: Z[c['zincir']].append(c)
print('aday', len(AD), '| cikarilan', dict(say), '| uygun cift', sum(map(len, Z.values())), '| zincir', len(Z))
sec = []
for z in sorted(Z):     # zincir basina en cok 2: once gelistirmede fark gosteren, sonra en yeni
    sec += sorted(Z[z], key=lambda c: (bool(c['fp'] or c['fn']), c['tarih'], c['commit']), reverse=True)[:ZINCIR_ENCOK]

# ---------------- ornek metinleri
def amac_yaz(k):        # veri_hazirla.py ile ayni
    d = re.sub(r'^Detects?\b', 'Detect', ' '.join(str(k.get('description') or k.get('title') or '').split()))
    return d if d.startswith('Detect') else ('Detect ' + d[0].lower() + d[1:] if d else 'Detect ' + str(k.get('title', '')))
def sebep(e, ed):
    o = []
    for x in ed:
        s, a, p = x.get('selection'), x.get('field'), x['op']
        var = s in e['detection'] and any(a in h for h in (e['detection'][s] if isinstance(e['detection'][s], list) else [e['detection'][s]]))
        o.append({'add_value': lambda: f"'{x['value']}' is missing from {a} in {s}", 'remove_value': lambda: f"'{x['value']}' does not belong in {a} of {s}",
                  'set_field': lambda: f'{a} in {s} has the wrong values' if var else f'{s} does not check {a}', 'remove_field': lambda: f'{s} should not check {a}',
                  'rename_field': lambda: f"{a} in {s} uses the wrong field or modifier; it should be {x['new_field']}", 'add_selection': lambda: f'the selection {s} is missing',
                  'remove_selection': lambda: f'the selection {s} should not be part of the rule', 'set_condition': lambda: 'the condition does not combine the selections correctly'}[p]())
    t = 'The rule does not match the detection goal: ' + '; '.join(o[:3]) + ('; and related changes.' if len(o) > 3 else '.')
    return t if len(t) <= 600 else t[:596] + '...'
def ornek(tur, c, istem):
    cevap = json.dumps({'reason': sebep(c['e'], c['ed']), 'edits': c['ed']}, ensure_ascii=False)
    assert norm(duzenleme.uygula(c['e'], duzenleme.cikar_json(cevap)[0])['detection']) == norm(c['son']['detection'])
    return dict(id=f"{tur}__{c['kural_id']}__{c['commit'][:8]}", tur=tur, kural=c['kural_id'], zincir=c['zincir'],
                messages=[dict(role='system', content=duzenleme.SISTEM_DUZENLEME_JSON), dict(role='user', content=istem), dict(role='assistant', content=cevap)])
istem = lambda kosul, c, fp=(), fn=(): istem_kur(kosul, yaml_yaz(c['e']), amac_yaz(oku(c['yeni_yaml'])), fp, fn, None, kip='kahin') + '\n\n' + duzenleme.ISTEM_SONU_JSON
eski = {b: [json.loads(l) for l in open(f'veriler/ince_ayar/{b}.jsonl', encoding='utf-8')] for b in ('egitim', 'dogrulama')}
enuzun = max(sum(len(x['content']) for x in o['messages']) for b in eski.values() for o in b)
for b in eski:
    for i, o in enumerate(eski[b]): o['id'] = f"v1_{b}_{i:04d}"
# bolum: eski setin dogrulama kurallarinin zinciri dogrulamaya, egitim kurallarininki egitime; kalan zincirlerin %5'i dogrulamaya
v1id = {b: {oku(depo(k))['id'] for k in KL[f'{b}_kurallari']} for b in ('egitim', 'dogrulama')}
zb = {}
for z, cs in Z.items():
    i = {c['sigma_id'] for c in cs} | {z}; k = {c['kural_id'] for c in cs}
    d, e = i & v1id['dogrulama'] or k & set(KL['dogrulama_kurallari']), i & v1id['egitim'] or k & set(KL['egitim_kurallari'])
    zb[z] = 'cakisma' if d and e else 'dogrulama' if d else 'egitim' if e else None
bos = sorted(z for z in zb if zb[z] is None); rnd.shuffle(bos)
for i, z in enumerate(bos): zb[z] = 'dogrulama' if i < round(len(bos) * DOGRULAMA) else 'egitim'
yeni = {'egitim': [], 'dogrulama': []}; kaynak = []; gorulen = set()
for c in sec:
    if zb[c['zincir']] == 'cakisma': say['iki bolume birden dusen zincir'] += 1; continue
    r = random.Random(f"{TOHUM}|{c['zincir']}|{c['commit']}"); al = lambda x: [tem[a] for a in sorted(r.sample(x, min(ORNEK, len(x))))]
    ek = [ornek('gercek_amac', c, istem('amac', c))]
    if c['fp'] or c['fn']: ek.append(ornek('gercek_gb', c, istem('geri_bildirim', c, al(c['fp']), al(c['fn']))))
    h = hashlib.sha1(ek[0]['messages'][1]['content'].encode()).hexdigest()
    if h in gorulen: say['ayni istem (baska dal)'] += 1; continue
    gorulen.add(h)
    ek2 = [o for o in ek if sum(len(x['content']) for x in o['messages']) <= enuzun]; say['cok uzun istem'] += len(ek) - len(ek2)
    yeni[zb[c['zincir']]] += ek2
    if ek2: kaynak.append({k: c[k] for k in ('kural_id', 'sigma_id', 'zincir', 'commit', 'tarih', 'mesaj', 'ad_korundu', 'benzerlik')} | dict(bolum=zb[c['zincir']], islem=[x['op'] for x in c['ed']], fp=len(c['fp']), fn=len(c['fn']), ornekler=[o['id'] for o in ek2],
        operator=any(x['op'] == 'rename_field' and x['field'].split('|')[0] == x['new_field'].split('|')[0] for x in c['ed']), alan=any(x['op'] == 'rename_field' and x['field'].split('|')[0] != x['new_field'].split('|')[0] for x in c['ed'])))
# K-53 eki: "degisiklik gerekmez" ornekleri. Zincirin EN SON surumu (sonradan degismemis); pay eski setteki onarim orneklerindekiyle ayni
son_iz = {}
for z, l in donus.items(): son_iz[z] = max(l, key=lambda x: x[:2])[2]
istemler = {re.search(r'```yaml\n(.*?)\n```', o['messages'][1]['content'], re.S).group(1) for b in yeni.values() for o in b}
for b in yeni:
    du, on = sum(o['tur'] == 'duzeltme_dogru' for o in eski[b]), sum(o['tur'].startswith('duzeltme') for o in eski[b]); hedefn = round(len(yeni[b]) * du / (on - du)); uy = {}
    for c in sec:
        if zb[c['zincir']] == b and iz(c['son']) == son_iz[c['zincir']] and yaml_yaz(c['son']).strip() not in istemler: uy[c['zincir']] = c
    for z in sorted(random.Random(f'{TOHUM}|dogru|{b}').sample(sorted(uy), hedefn)):
        c = uy[z]; i = istem_kur('amac', yaml_yaz(c['son']), amac_yaz(oku(c['yeni_yaml'])), (), (), None, kip='kahin') + '\n\n' + duzenleme.ISTEM_SONU_JSON
        o = dict(id=f"gercek_dogru__{c['kural_id']}__{c['commit'][:8]}", tur='gercek_dogru', kural=c['kural_id'], zincir=z, messages=[dict(role='system', content=duzenleme.SISTEM_DUZENLEME_JSON), dict(role='user', content=i),
                 dict(role='assistant', content=json.dumps({'reason': 'The rule already matches the detection goal; no change is needed.', 'edits': []}, ensure_ascii=False))])
        yeni[b].append(o); next(k for k in kaynak if k['commit'] == c['commit'] and k['kural_id'] == c['kural_id'])['ornekler'].append(o['id'])
T = {b: eski[b] + yeni[b] for b in eski}
assert len({o['id'] for b in T.values() for o in b}) == sum(map(len, T.values())), 'kimlik tekrari'
rnd.shuffle(T['egitim'])

# ---------------- setler
BOZMA = {'duzeltme_amac', 'duzeltme_gb', 'uretim_dongu'}; GB = {'duzeltme_gb', 'uretim_dongu', 'gercek_gb'}
KUR = {'tam': lambda o: True, 'gercek_yok': lambda o: not o['tur'].startswith('gercek'), 'yalniz_uretim': lambda o: o['tur'] in ('uretim_aciklama', 'uretim_ornekli'),
       'yalniz_duzeltme': lambda o: not o['tur'].startswith('uretim'), 'geri_bildirimsiz': lambda o: o['tur'] not in GB, 'bozmasiz': lambda o: o['tur'] not in BOZMA}
S = {k: {b: [o['id'] for o in T[b] if f(o)] for b in T} for k, f in KUR.items()}
tur = {o['id']: o['tur'] for b in T.values() for o in b}; pay = collections.defaultdict(list)
for o in T['egitim']: pay[o['tur']].append(o['id'])
for ad, p in (('v1_boyu', len(eski['egitim']) / len(T['egitim'])), ('veri_50', .5), ('veri_25', .25)):      # tur icinde tabakali ve ic ice; v1_boyu = eski setle ayni ornek sayisi
    tut = {i for l in pay.values() for i in l[:round(len(l) * p)]}; S[ad] = dict(egitim=[o['id'] for o in T['egitim'] if o['id'] in tut], dogrulama=S['tam']['dogrulama'])
os.makedirs('veriler/ince_ayar_v2', exist_ok=True)
for b in T:
    with open(f'veriler/ince_ayar_v2/{b}.jsonl', 'w', encoding='utf-8', newline='\n') as f: f.writelines(json.dumps({k: o[k] for k in ('id', 'tur', 'kural', 'messages')}, ensure_ascii=False) + '\n' for o in T[b])
json.dump(S, open('veriler/ince_ayar_v2/setler.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0); json.dump(kaynak, open('veriler/ince_ayar_v2/kaynak.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('secim sonrasi:', {k: v for k, v in say.items() if k in ('iki bolume birden dusen zincir', 'ayni istem (baska dal)', 'cok uzun istem')}, '| secilen cift', len(kaynak), '| zincir', len({k['zincir'] for k in kaynak}), '| tarih', min(k['tarih'] for k in kaynak), '-', max(k['tarih'] for k in kaynak))
for k, v in S.items(): print(f"{k:36} egitim {len(v['egitim']):5} dogrulama {len(v['dogrulama']):4} {dict(sorted(collections.Counter(tur[i] for i in v['egitim']).items()))}")
print('gercek orneklerde islem geciyor (cift sayisi):', dict(collections.Counter(p for k in kaynak for p in set(k['islem'])).most_common()), '| operator degisimi', sum(k['operator'] for k in kaynak), '| alan degisimi', sum(k['alan'] for k in kaynak), '| ad korunan', sum(k['ad_korundu'] for k in kaynak))
A = [(o, json.loads(o['messages'][2]['content'])['edits']) for o in T['egitim'] if o['tur'] in ('gercek_amac', 'gercek_gb', 'duzeltme_amac', 'duzeltme_gb')]
ekl = lambda ed: [v for x in ed if x['op'] in ('add_value', 'set_field', 'add_selection') for v in [x.get('value', '')] + x.get('values', []) + [w for l in x.get('fields', {}).values() for w in l] if v]
for g in ('gercek', 'duzeltme'):
    l = [any(v.lower() not in o['messages'][1]['content'].lower() for v in ekl(ed)) for o, ed in A if o['tur'].startswith(g)]; print(f'eklenen en az bir degeri istemde gecmeyen egitim ornegi ({g}): {sum(l)}/{len(l)}')
print('iki surumu gelistirme olaylarinda ayni eslesen cift:', sum(not k['fp'] and not k['fn'] for k in kaynak), '/', len(kaynak))
print('test kurallarina en yuksek benzerlik (secilen): ortanca %.2f, en buyuk %.2f' % (np.median([k['benzerlik'] for k in kaynak]), max(k['benzerlik'] for k in kaynak)))

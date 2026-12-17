# BENIOKU: 2. test grubunu kurar (K-46): egitimde gorulmeyen bozma turleri. Model calistirmaz.
# Kullanim: py -3.13 kodlar\yeni_deney\gorulmeyen_gorevler.py -> veriler/kahin/gorevler_gorulmeyen.json
import collections, hashlib, json, os, random, sys, tempfile
import yaml
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'kodlar/hat')
from bozma import mutantlar, model_icin_yaml, yaml_yaz
from bozma_gorulmeyen import mutantlar_gorulmeyen
from degerlendir import Degerlendirici
from istem import yapisal_denetim
from calistir import sigma_check
TOHUM, CIKTI = 20261216, 'veriler/kahin/gorevler_gorulmeyen.json'
TURLER = ['yanlis_operator', 'yanlis_alan', 'fazladan_kosul', 'baglac_degisimi', 'deger_kisaltma', 'yazim_hatasi']
if os.path.exists(CIKTI): sys.exit(f'{CIKTI} zaten var; uzerine yazilmadi')
satir = json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8'))
for i, s in enumerate(satir): s['event_id'] = f'r{i}'
bol = {s['anahtar']: s['bolum'] for s in reversed(satir)}
deg = Degerlendirici(satir, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'olay_sayisi', 'ornek_olay', 'anahtar', 'event_id'})
def es(y):
    m = {satir[int(e[1:])]['anahtar'] for e, v in deg.calistir(y).items() if v}
    return {b: frozenset(a for a in m if bol[a] == b) for b in ('duzeltme', 'test')}
O = {}
for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')): O.setdefault(g['kural_id'], g['orijinal_yaml'])
out, tablo = [], {}
for k in yaml.safe_load(open('kodlar/yeni_deney/amaclar.yml', encoding='utf-8')):
    if k == 'sysinternals_sysmon_config_update': continue
    orj = O.get(k) or open(f'veriler/sigmahq/{k}.yml', encoding='utf-8').read()
    kural = yaml.safe_load(orj); e0 = es(yaml_yaz(kural))
    imza = lambda m: json.dumps(m['detection'], sort_keys=True, ensure_ascii=False)
    gorulen = {imza(m) for m, _ in mutantlar(kural)} | {imza(kural)}
    uygun, neden = collections.defaultdict(list), collections.Counter()
    for m, b in mutantlar_gorulmeyen(kural):
        if imza(m) in gorulen: neden['gorulen bozmayla ayni'] += 1; continue
        y = model_icin_yaml(m)
        if yapisal_denetim(y)[0] or sigma_check('modul', y, deg.tmp)[0] is False: neden['gecersiz'] += 1; continue
        try: e = es(y)
        except Exception: neden['cevrilemedi'] += 1; continue
        if e['duzeltme'] == e0['duzeltme'] or e['test'] == e0['test']: neden['fark yok'] += 1; continue
        b['yon'] = {(True, False): 'genisletir', (False, True): 'daraltir', (True, True): 'ikisi'}[bool(e['test'] - e0['test']), bool(e0['test'] - e['test'])]
        uygun[b['op']].append((m, b, y))
    tablo[k] = {t: len(uygun[t]) for t in TURLER}; print(f'{k:44}', tablo[k], dict(neden))
    for t in TURLER:
        if uygun[t]:
            m, b, y = random.Random(f'{TOHUM}|{k}|{t}').choice(uygun[t])
            gid = f'gorulmeyen__{k}__{t}__{hashlib.sha1(imza(m).encode()).hexdigest()[:6]}'
            out.append(dict(gorev_id=gid, kural_id=k, sigmahq_id=kural.get('id'), bozma=b, orijinal_yaml=orj, bozuk_yaml=yaml_yaz(m), model_yaml=y))
json.dump(out, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'gorev,', len({g['kural_id'] for g in out}), 'kural ->', CIKTI)
print('tur:', dict(collections.Counter(g['bozma']['op'] for g in out))); print('yon:', dict(collections.Counter(g['bozma']['yon'] for g in out)))
for g in out: print('  ', g['kural_id'][:30], '|', {x: y for x, y in g['bozma'].items()})

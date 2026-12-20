# BENIOKU: K-56. Yeni kategorilerin kontrollu bozma gorevlerini kurar. Model calistirmaz.
# Bozma turleri egitimde gorulenler (bozma.mutantlar); secim gorulmeyen_gorevler.py (K-46) ile ayni: gecerli olan, gelistirme ve test
# eslesmesini degistiren bozmalardan her kural ve tur icin tohumla bir tane.
# Kullanim: py -3.13 -X utf8 kodlar\yeni_kategori\gorev_kur_kategori.py > sonuclar_loglar\yeni_kategori_gorevler.txt
import collections, hashlib, json, os, random, sys, tempfile
import yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kategori_ortak as KO
from bozma import mutantlar, model_icin_yaml, yaml_yaz
from degerlendir import Degerlendirici
from istem import yapisal_denetim
from calistir import sigma_check
TOHUM, CIKTI = 20261219, 'veriler/yeni_kategori/gorevler.json'
TURLER = ['deger_sil', 'modifier_sil', 'alan_sil', 'filtre_sil', 'hepsi_birine']
if os.path.exists(CIKTI): sys.exit(f'{CIKTI} zaten var; uzerine yazilmadi')
satir, hedef, _, _ = KO.olaylar()
bol = {s['anahtar']: s['bolum'] for s in satir}
deg = Degerlendirici(satir, 'pysigma', None, tempfile.mkdtemp(), alanlar='hepsi', gizli_alanlar={'bolum', 'anahtar', 'event_id'})
def es(y):
    m = KO.eslesen_anahtarlar(deg, satir, y)
    return {b: frozenset(a for a in m if bol[a] == b) for b in ('duzeltme', 'test')}
out = []
for k in KO.KURALLAR:
    orj = KO.sigmahq_metni(k); kural = yaml.safe_load(orj); e0 = es(yaml_yaz(kural))
    imza = lambda m: json.dumps(m['detection'], sort_keys=True, ensure_ascii=False)
    uygun, neden = collections.defaultdict(list), collections.Counter()
    for m, b in mutantlar(kural):
        y = model_icin_yaml(m)
        if yapisal_denetim(y)[0] or sigma_check('modul', y, deg.tmp)[0] is False: neden['gecersiz'] += 1; continue
        try: e = es(y)
        except Exception: neden['cevrilemedi'] += 1; continue
        if e['duzeltme'] == e0['duzeltme'] or e['test'] == e0['test']: neden['fark yok'] += 1; continue
        b['yon'] = {(True, False): 'genisletir', (False, True): 'daraltir', (True, True): 'ikisi'}[bool(e['test'] - e0['test']), bool(e0['test'] - e['test'])]
        uygun[b['op']].append((m, b, y))
    print(f'{k:68}', {t: len(uygun[t]) for t in TURLER}, dict(neden))
    for t in TURLER:
        if uygun[t]:
            m, b, y = random.Random(f'{TOHUM}|{k}|{t}').choice(uygun[t])
            gid = f'kategori__{k}__{t}__{hashlib.sha1(imza(m).encode()).hexdigest()[:6]}'
            out.append(dict(gorev_id=gid, kural_id=k, sigmahq_id=kural.get('id'), bozma=b, orijinal_yaml=orj, bozuk_yaml=yaml_yaz(m), model_yaml=y))
json.dump(out, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'gorev,', len({g['kural_id'] for g in out}), 'kural ->', CIKTI)
print('tur:', dict(collections.Counter(g['bozma']['op'] for g in out))); print('yon:', dict(collections.Counter(g['bozma']['yon'] for g in out)))
for g in out: print('  ', g['kural_id'][:40], '|', {x: y for x, y in g['bozma'].items()})

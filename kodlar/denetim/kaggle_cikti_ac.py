# BENIOKU: Kaggle'dan indirilen cikti zip'ini guvenli acar ve kayit sayilarini basar (20.12.2026).
# Yalniz .jsonl/.json dosyalari, yalniz izin verilen ust klasorler (olcum/, sigma_kategori/) acilir; yol kacisi (.., mutlak yol) reddedilir.
# Hedef klasor var ise durur (eski ciktinin uzerine yazmaz). kayit.jsonl icerigi ekrana basilmaz, yalniz satir sayisi ve model adlari.
# Kullanim (PROJE_NIHAI'den, -I ile):
#   py -3.13 -X utf8 -I kodlar\denetim\kaggle_cikti_ac.py <zip> sonuclar_loglar\kaggle_k54_20261220_v3
#   py -3.13 -X utf8 -I kodlar\denetim\kaggle_cikti_ac.py <zip> sonuclar_loglar\kaggle_k56_20261220
import json, os, sys, zipfile
zp, hedef = sys.argv[1], sys.argv[2]
IZIN = ('olcum/', 'sigma_kategori/')
assert not os.path.exists(hedef), f'hedef klasor zaten var: {hedef}'
alinan, atlanan = 0, 0
with zipfile.ZipFile(zp) as z:
    for i in z.infolist():
        ad = i.filename.replace('\\', '/')
        if i.is_dir():
            continue
        if ad.startswith('/') or '..' in ad.split('/') or ':' in ad or not ad.startswith(IZIN) or not ad.endswith(('.jsonl', '.json')):
            atlanan += 1
            continue
        yol = os.path.join(hedef, *ad.split('/'))
        assert os.path.abspath(yol).startswith(os.path.abspath(hedef) + os.sep)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with z.open(i) as k, open(yol, 'wb') as c:
            c.write(k.read())
        alinan += 1
print(f'acilan {alinan} dosya, atlanan {atlanan} -> {hedef}')
for kok, _, dosyalar in sorted(os.walk(hedef)):
    if 'kayit.jsonl' in dosyalar:
        n, modeller, bozuk = 0, set(), 0
        for l in open(os.path.join(kok, 'kayit.jsonl'), encoding='utf-8'):
            try:
                modeller.add(json.loads(l).get('model')); n += 1
            except ValueError:
                bozuk += 1
        print(f'  {os.path.relpath(kok, hedef):60} {n:>4} kayit  model={sorted(map(str, modeller))}  bozuk_satir={bozuk}'
              f"  ozet.json={'var' if 'ozet.json' in dosyalar else 'yok'}")

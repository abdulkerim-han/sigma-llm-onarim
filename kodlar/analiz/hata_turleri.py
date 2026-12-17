# BENIOKU: Model cagrilarinin hata mesajlarini kategorilere ayirip sayar (rapordaki hata analizi icin).
# Kullanim (PROJE_NIHAI klasorunden): py -3 kodlar\analiz\hata_turleri.py
import json, os, collections, re

KOSULAR = {
    'Llama': ['sonuclar_loglar/yeni_deney_20261113_000755', 'sonuclar_loglar/yeni_deney_20261113_044152'],
    'Phi': ['sonuclar_loglar/yeni_deney_20261113_094924'],
    'Gemma': ['sonuclar_loglar/yeni_deney_20261113_195155'],
}
KATEGORI = [
    ('yinelenen anahtar', r'duplicate key'),
    ('YAML sozdizimi', r'YAML parse error|while scanning|mapping values are not allowed|could not find expected'),
    ('detection/condition eksik', r'detection must be|condition'),
    ('duzenleme listesi: olmayan secim/alan', r'does not exist|no such selection|not found'),
    ('JSON/duzenleme bicimi', r'JSON|edit \d+|op '),
    ('pySigma/donusturme', r'pySigma|Sigma|modifier|backend|convert'),
    ('kural bulunamadi (YAML blogu yok)', r'no yaml|YAML block|bulunamad'),
]

def kategori(h):
    for ad, desen in KATEGORI:
        if re.search(desen, h, re.I):
            return ad
    return 'diger'

for m, klasorler in KOSULAR.items():
    say = {g: collections.Counter() for g in ('duzeltme', 'uretim')}
    for k in klasorler:
        for l in open(os.path.join(k, 'kayit.jsonl'), encoding='utf-8'):
            r = json.loads(l)
            for t in r['turlar']:
                for d in t['denemeler']:
                    h = d.get('hata')
                    say[r['gorev']][kategori(h) if h else 'gecerli'] += 1
    print(f'== {m}')
    for g, c in say.items():
        top = sum(c.values())
        print(f'  {g} (model cagrisi={top}): ' + ', '.join(f'{a} {v} (%{100 * v / top:.0f})' for a, v in c.most_common()))

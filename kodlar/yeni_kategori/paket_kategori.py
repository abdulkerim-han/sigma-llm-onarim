# BENIOKU: K-56. Kaggle icin yeni kategori paketini (colab/sigma_kategori_paketi.bin; gizli veri kumesi sigma-kategori-paketi) ve defteri
# (colab/sigma_kategori_kaggle.ipynb) uretir. Kurulum ve model hucreleri D-16 kosusunun defterinden (colab/sigma_kosu_kaggle.ipynb) aynen alinir.
#   py -3.13 -X utf8 kodlar\yeni_kategori\paket_kategori.py
import hashlib, io, json, zipfile
DOSYALAR = ['kodlar/hat/' + f for f in ('bozma.py', 'calistir.py', 'degerlendir.py', 'duzenleme.py', 'istem.py', 'metrikler.py', 'model.py', 'ozet.py', 'yedek_motor.py')] + \
           ['kodlar/yeni_kategori/' + f for f in ('kategori_ortak.py', 'deney_kategori.py', 'amaclar_kategori.yml', 'kosu_kategori_kaggle.py', 'gorev_kur_kategori.py')] + \
           ['veriler/yeni_kategori/' + f for f in ('olaylar.json.gz', 'kural_adaylari.json.gz', 'gorevler.json')]
b = io.BytesIO()
with zipfile.ZipFile(b, 'w', zipfile.ZIP_STORED) as z:   # .gz zaten sikisik
    for f in DOSYALAR:
        i = zipfile.ZipInfo(f, (2026, 12, 19, 0, 0, 0)); z.writestr(i, open(f, 'rb').read())
v = b.getvalue(); open('colab/sigma_kategori_paketi.bin', 'wb').write(v); oz = hashlib.sha256(v).hexdigest()
col = json.load(open('colab/sigma_kosu_kaggle.ipynb', encoding='utf-8'))['cells']
kod = lambda s: dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=s.splitlines(True))
paket = ''.join(col[1]['source'])
H = [dict(cell_type='markdown', metadata={}, source=['# Sigma: K-56 yeni olay kategorileri (Registry, Network, File, Service), beş model\n',
                                                      'Girdiler: **sigma-kosu-paketi**, **sigma-lora** (LoRA GGUF dosyaları) ve **sigma-kategori-paketi**. '
                                                      'Ayarlar: **GPU T4 x2**, **Internet On**. `Save Version > Save & Run All`.']),
     kod(paket + f'''
# K-56 paketi: yeni kategori kodu ve verisi, temel paketin uzerine acilir
K = glob.glob('/kaggle/input/**/sigma_kategori_paketi.bin', recursive=True); assert K, 'sigma-kategori-paketi veri kumesi ekli degil'
KV = open(K[0], 'rb').read(); assert hashlib.sha256(KV).hexdigest() == '{oz}', 'kategori paketi bu deftere ait degil'
zipfile.ZipFile(io.BytesIO(KV)).extractall('/tmp/proje'); print('KATEGORI PAKETI HAZIR')
'''),
     col[2], col[3],
     kod("# 4) Kosular: 5 model x yeni kategori gorevleri; 11,3 saatte durur ki cikti kaydedilsin\n"
         "!python -u kodlar/yeni_kategori/kosu_kategori_kaggle.py --cikti /kaggle/working/sigma_kategori --bitis {BASLANGIC + 11.3 * 3600} --kart {len(KART)}\n")]
for h in H[2:4]: h['outputs'], h['execution_count'] = [], None
json.dump(dict(cells=H, metadata=dict(kernelspec=dict(name='python3', display_name='Python 3', language='python'), language_info=dict(name='python')),
               nbformat=4, nbformat_minor=5), open('colab/sigma_kategori_kaggle.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('paket', len(v), 'bayt, sha256', oz); print('defter: colab/sigma_kategori_kaggle.ipynb')

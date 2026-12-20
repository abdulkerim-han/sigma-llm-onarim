# BENIOKU: K-53 olcum defterini uretir: colab/sigma_olcum_k53_kaggle.ipynb (tam) ve colab/sigma_olcum_k53_kaggle_deneme.ipynb (1 model, kisa).
# Girdiler (Kaggle "Add Input"): (1) gizli veri kumesi sigma-kosu-paketi (2. grup ve 3b kosusundaki paketin aynisi), (2) egitim defterinin
# (notebook13bc8a432c) ciktisi: lora/<set>/adaptor ve paketler.txt. Yeni betikler deftere gomulur.
# Kullanim: py -3.13 kodlar\ince_ayar\defter_olcum_k53.py
import base64, hashlib, io, json, lzma, tarfile
PAKET_OZ = hashlib.sha256(open('colab/sigma_kosu_kaggle_paketi.bin', 'rb').read()).hexdigest()
assert PAKET_OZ.startswith('1a01765aa06e'), 'paket 2. grup kosusundakiyle ayni olmali'
D = {'kodlar/ince_ayar/olcum_k53_kaggle.py': 'olcum_k53_kaggle.py', 'kodlar/ince_ayar/donustur_kaggle.py': 'donustur_kaggle.py'}
b = io.BytesIO()
with tarfile.open(fileobj=b, mode='w') as t:
    for p, h in D.items(): v = open(p, 'rb').read(); i = tarfile.TarInfo(h); i.size = len(v); t.addfile(i, io.BytesIO(v))
x = lzma.compress(b.getvalue(), preset=9 | lzma.PRESET_EXTREME); m = base64.b85encode(x).decode(); oz = hashlib.sha256(x).hexdigest()
kod = lambda s: dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=s.strip('\n').splitlines(True))


def defter(deneme):
    return [dict(cell_type='markdown', metadata={}, source=[('# Sigma: K-54 Gemma 3 1B/4B/12B ölçümü' if deneme == 'k54' else '# Sigma: K-53 modellerinin ölçümü' + (' – KISA DENEME (sonuçları kullanılmaz)' if deneme else '')) + '\n',
        'Girdiler: **sigma-kosu-paketi** ve **sigma-lora** veri kümeleri, **eğitim defterinin çıktısı** (notebook13bc8a432c). Ayarlar: **GPU T4 x2**, **Internet On**. `Save Version > Save & Run All`.']),
     kod(f'''
# 1) Paketler: proje kodu ve verisi (2. grup ve 3b kosusuyla ayni), yeni betikler, egitilmis adaptorler
import base64, glob, hashlib, io, json, lzma, os, shutil, subprocess, sys, tarfile, time, zipfile
BASLANGIC = time.time()
P = glob.glob('/kaggle/input/**/sigma_kosu_kaggle_paketi.bin', recursive=True); assert P, 'sigma-kosu-paketi veri kumesi ekli degil'
V = open(P[0], 'rb').read(); assert hashlib.sha256(V).hexdigest() == '{PAKET_OZ}', 'paket farkli'
os.makedirs('/tmp/proje', exist_ok=True); zipfile.ZipFile(io.BytesIO(V)).extractall('/tmp/proje')
Y = base64.b85decode({m!r}); assert hashlib.sha256(Y).hexdigest() == '{oz}'
os.makedirs('/tmp/k53', exist_ok=True); tarfile.open(fileobj=io.BytesIO(lzma.decompress(Y))).extractall('/tmp/k53', filter='data')
B = glob.glob('/kaggle/input/**/lora/*/bitti.json', recursive=True)
print('egitim ciktisi:', len(B), 'adaptor'); assert len(B) >= 11, 'egitim defterinin (notebook13bc8a432c) ciktisi girdi olarak ekli degil'
PK = glob.glob('/kaggle/input/**/paketler.txt', recursive=True); assert PK, 'egitim ortaminin paketler.txt dosyasi yok'
SURUM = {{l.split('==')[0].lower(): l.split('==')[1] for l in open(PK[0]).read().split() if '==' in l}}
print('Egitim surumleri:', {{k: SURUM.get(k) for k in ('unsloth', 'unsloth-zoo', 'unsloth_zoo', 'transformers', 'trl', 'peft', 'bitsandbytes', 'torch')}})
print('Disk /tmp:', shutil.disk_usage('/tmp').free // 2**30, 'GB bos')
'''),
     kod('''
# 2) Kurulum: egitimdeki Unsloth surumleri (donusum icin), sonra olcum ortami (2. grup kosusuyla ayni)
K = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'], capture_output=True, text=True).stdout.split('\\n')[:-1]
assert K and all('T4' in k for k in K), f'T4 gerekli, bulunan: {K}'
zoo = SURUM.get('unsloth-zoo') or SURUM.get('unsloth_zoo'); uns = SURUM['unsloth']; assert zoo and uns, 'unsloth surumu okunamadi'
sabit = ' '.join(f'"{p}=={SURUM[p]}"' for p in ('transformers', 'trl', 'peft', 'bitsandbytes', 'accelerate', 'datasets') if p in SURUM)
!pip -q install --no-deps "unsloth_zoo=={zoo}" xformers triton cut_cross_entropy
!pip -q install sentencepiece protobuf huggingface_hub hf_transfer msgspec json5 structlog tyro "torchao>=0.13.0" {sabit}
!pip -q install --no-deps "unsloth=={uns}"
!pip -q install pySigma==2.0.1 pySigma-backend-sqlite==2.1.1 PyYAML==6.0.3 click==8.5.0 colorama==0.4.6 prettytable==3.18.0
!pip -q install --no-deps sigma-cli==3.1.0
!apt-get -qq update; apt-get -qq install -y zstd pciutils cmake > /dev/null
!curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.40.22 sh
import urllib.request
d = subprocess.run([sys.executable, '-c', "from importlib.metadata import version as v; import sigma.cli.main, sigma.backends.sqlite, unsloth; print('SURUMLER', v('pySigma'), v('pySigma-backend-sqlite'), v('sigma-cli'), v('PyYAML'), unsloth.__version__)"], capture_output=True, text=True)
print(d.stdout, d.stderr[-1500:])
sv = [l.split()[1:] for l in d.stdout.splitlines() if l.startswith('SURUMLER ')]   # Unsloth kendi satirlarini da basar
assert sv and sv[-1] == ['2.0.1', '2.1.1', '3.1.0', '6.0.3', uns], f'kurulum hatali: {sv}'
for i in range(len(K)):   # her karta ayri Ollama sunucusu; model klasoru ortak
    subprocess.Popen(['ollama', 'serve'], stdout=open(f'/tmp/ollama_{i}.log', 'w'), stderr=subprocess.STDOUT,
                     env=dict(os.environ, OLLAMA_HOST=f'127.0.0.1:{11434 + i}', CUDA_VISIBLE_DEVICES=str(i), OLLAMA_MODELS='/tmp/ollama_modeller'))
for i in range(len(K)):
    for _ in range(60):
        try: s = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{11434 + i}/api/version').read())['version']; break
        except OSError: time.sleep(1)
    assert s == '0.40.22', f'Ollama surumu farkli: {s}'
os.makedirs('/kaggle/working', exist_ok=True); subprocess.run(f'{sys.executable} -m pip freeze > /kaggle/working/paketler_olcum.txt', shell=True)
print('KURULUM TAMAM, Ollama', s, '| unsloth', SURUM['unsloth'])
'''),
     kod("# 3) Olcum: oturum siniri 12 saat; 11,3 saatte durur ki cikti kaydedilsin\n"
         "!python -u /tmp/k53/olcum_k53_kaggle.py --proje /tmp/proje --cikti /kaggle/working/olcum --bitis {BASLANGIC + 11.3 * 3600} --kart {len(K)}"
         + (' --takim k54' if deneme == 'k54' else ' --yalniz gercek_yok,v1_boyu --sinir 1' if deneme else ''))]


for ad, dn in (('sigma_olcum_k53_kaggle', False), ('sigma_olcum_k53_kaggle_deneme', True), ('sigma_olcum_k54_gemma_kaggle', 'k54')):
    s = json.dumps(dict(cells=defter(dn), metadata=dict(kernelspec=dict(name='python3', display_name='Python 3', language='python'), language_info=dict(name='python'),
        kaggle=dict(accelerator='nvidiaTeslaT4', isGpuEnabled=True, isInternetEnabled=True, language='python', sourceType='notebook', dataSources=[])), nbformat=4, nbformat_minor=4), ensure_ascii=False, indent=1)
    open(f'colab/{ad}.ipynb', 'w', encoding='utf-8', newline='\n').write(s); print(ad, len(s.encode()) // 1024, 'KB', oz[:12])

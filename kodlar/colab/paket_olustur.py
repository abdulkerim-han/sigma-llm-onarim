# BENIOKU: Colab paketini (colab/sigma_kosu_paketi.zip) ve defteri (colab/sigma_kosu.ipynb) uretir.
import glob, hashlib, json, os, zipfile
D = sorted([p for p in glob.glob('kodlar/hat/*.py') if 'onceki' not in p] + ['kodlar/yeni_deney/deney.py', 'kodlar/yeni_deney/amaclar.yml', 'kodlar/colab/kosu_colab.py'] + glob.glob('veriler/sigmahq/*.yml')
           + [f'veriler/kahin/{x}.json' for x in ('degerlendirme_olaylari', 'gorevler', 'gorevler_gorulmeyen', 'gorevler_gercek_gecmis')] + ['veriler/yeniden_olcum/etiketler.json.gz']
           + glob.glob('modeller/Modelfile_*'))
os.makedirs('colab', exist_ok=True)
with zipfile.ZipFile('colab/sigma_kosu_paketi.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for p in D: z.write(p, p.replace('\\', '/'))
oz = hashlib.sha256(open('colab/sigma_kosu_paketi.zip', 'rb').read()).hexdigest()
md = lambda s: dict(cell_type='markdown', metadata={}, source=s.splitlines(True))
kod = lambda s: dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=s.strip('\n').splitlines(True))
H = [md('''# Sigma: 2. ve 3. test grubu koşuları (K-47, K-50)
**Önce:** Çalışma zamanı > Çalışma zamanı türünü değiştir > **T4 GPU**. Sonra hücreleri sırayla çalıştır.

Oturum koparsa yeniden bağlan ve **bütün hücreleri baştan** çalıştır; koşu Drive'daki kayıttan devam eder.'''),
kod(f'''
# 1) Drive ve paket
import os, glob, hashlib, shutil, zipfile
from google.colab import drive, files
drive.mount('/content/drive')
DRIVE = '/content/drive/MyDrive/sigma_kosu'; os.makedirs(DRIVE, exist_ok=True)
PAKET, OZET = DRIVE + '/sigma_kosu_paketi.zip', '{oz}'
if not os.path.exists(PAKET):
    print('sigma_kosu_paketi.zip dosyasini sec'); y = files.upload(); shutil.copy(next(iter(y)), PAKET)
assert hashlib.sha256(open(PAKET, 'rb').read()).hexdigest() == OZET, 'Paket bu deftere ait degil: Drive > sigma_kosu icindeki zip dosyasini yenisiyle degistir'
os.makedirs('/content/proje', exist_ok=True); zipfile.ZipFile(PAKET).extractall('/content/proje')
os.chdir('/content/proje'); print('PAKET HAZIR')
'''), kod('''
# 2) Kurulum (surumler bilgisayardakiyle ayni)
!nvidia-smi -L || echo "GPU YOK: calisma zamani turunu T4 yap"
# sigma-cli 3.1.0 resmi olarak pySigma<2 ister; bilgisayardaki bilesim pySigma 2.0.1 oldugu icin --no-deps ile kurulur
!pip -q install pySigma==2.0.1 pySigma-backend-sqlite==2.1.1 PyYAML==6.0.3 click==8.5.0 colorama==0.4.6 prettytable==3.18.0
!pip -q install --no-deps sigma-cli==3.1.0
!apt-get -qq update; apt-get -qq install -y zstd pciutils > /dev/null
!curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.40.22 sh
import subprocess, time, urllib.request, json
import sys
d = subprocess.run([sys.executable, '-c', "from importlib.metadata import version as v; import sigma.cli.main, sigma.backends.sqlite; print(v('pySigma'), v('pySigma-backend-sqlite'), v('sigma-cli'), v('PyYAML'))"], capture_output=True, text=True)
assert d.stdout.split() == ['2.0.1', '2.1.1', '3.1.0', '6.0.3'], 'Paket kurulumu hatali: ' + d.stdout + d.stderr[-800:]
subprocess.Popen('nohup ollama serve > /content/ollama.log 2>&1 &', shell=True)
for _ in range(60):
    try: s = json.loads(urllib.request.urlopen('http://localhost:11434/api/version').read())['version']; break
    except OSError: time.sleep(1)
assert s == '0.40.22', f'Ollama surumu farkli: {s}'
print('KURULUM TAMAM, Ollama', s)
'''), kod('''
# 3) Modeller: taban modeller indirilir, LoRA modelleri egitimden kalan Drive dosyalarindan kurulur. Ozetler denetlenir.
TABAN = {'llama3.1:8b': '46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e',
         'phi4-mini:latest': '78fad5d182a7c33065e153a5f8ba210754207ba9d91973f57dffa7f487363753',
         'gemma3:4b': '68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7'}
LORA = {'llama3.1-sigma': ('llama_sigma', 4920739008, '5867358e78ba443e040a071d3c403cb0f32f6eea5e082de5b878d9daca616cc6'),
        'phi4-mini-sigma': ('phi_sigma', 2493840224, '027c114d8149be373b2cdd4fe4e6d315464eac212f676e05afd315dfa8b34987')}
def ozet(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
    return h.hexdigest()
for ad, (klasor, boyut, oz) in LORA.items():
    hedef = f'modeller/{ad}.Q4_K_M.gguf'
    if not os.path.exists(hedef):
        aday = [p for p in glob.glob(f'/content/drive/MyDrive/sigma_lora/{klasor}/**/*.gguf', recursive=True) + glob.glob(DRIVE + '/*.gguf') if os.path.getsize(p) == boyut]
        assert aday, f'{ad}: GGUF Drive\\'da yok. Bilgisayardaki PROJE_NIHAI/modeller/{ad}.Q4_K_M.gguf dosyasini Drive > sigma_kosu klasorune yukle'
        print(ad, 'kopyalaniyor:', aday[0]); shutil.copy(aday[0], hedef)
    assert ozet(hedef) == oz, f'{ad}: dosya bilgisayardaki modelle ayni degil'
    assert subprocess.run(['ollama', 'create', ad, '-f', f'Modelfile_{ad}'], cwd='modeller').returncode == 0
for ad in TABAN: assert subprocess.run(['ollama', 'pull', ad]).returncode == 0
var = {m['name']: m['digest'] for m in json.loads(urllib.request.urlopen('http://localhost:11434/api/tags').read())['models']}
for ad, oz in TABAN.items(): assert var[ad] == oz, f'{ad}: surum farkli ({var[ad][:12]}); kosuyu baslatma, Claude\\'a yaz'
print('MODELLER HAZIR')
'''), kod('''
# 4) Kosular. Bitenler atlanir; oturum koparsa butun hucreleri yeniden calistir.
!python kodlar/colab/kosu_colab.py --drive {DRIVE}
'''), kod('''
# 5) Sonuclari indir (4. hucre "TUM KOSULAR BITTI" dedikten sonra)
with zipfile.ZipFile('/content/colab_sonuclar.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for p in glob.glob(DRIVE + '/yeni_deney_colab_*/*'): z.write(p, os.path.relpath(p, DRIVE))
files.download('/content/colab_sonuclar.zip')
''')]
json.dump(dict(cells=H, metadata=dict(accelerator='GPU', colab=dict(gpuType='T4', provenance=[]), kernelspec=dict(name='python3', display_name='Python 3')), nbformat=4, nbformat_minor=0),
          open('colab/sigma_kosu.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(D), 'dosya,', os.path.getsize('colab/sigma_kosu_paketi.zip') // 1024, 'KB', oz[:12])
# Tek dosyalik defter: paket base64 olarak 1. hucrede; ayri zip secmek gerekmez.
import base64, copy
H2 = copy.deepcopy(H); s = ''.join(H2[1]['source'])
a = "if not os.path.exists(PAKET):\n    print('sigma_kosu_paketi.zip dosyasini sec'); y = files.upload(); shutil.copy(next(iter(y)), PAKET)\n"
assert s.count(a) == 1
b64 = base64.b64encode(open('colab/sigma_kosu_paketi.zip', 'rb').read()).decode()
s = s.replace(a, "import base64\nopen(PAKET, 'wb').write(base64.b64decode(GOMULU))\n")
H2[1]['source'] = ['# 1a) Gomulu paket (otomatik uretildi)\n', f"GOMULU = '{b64}'"]
H2.insert(2, dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=s.splitlines(True)))
json.dump(dict(cells=H2, metadata=dict(accelerator='GPU', colab=dict(gpuType='T4', provenance=[]), kernelspec=dict(name='python3', display_name='Python 3')), nbformat=4, nbformat_minor=0),
          open('colab/sigma_kosu_tek_dosya.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

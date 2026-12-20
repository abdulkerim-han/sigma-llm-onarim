# BENIOKU: K-56 Colab defteri. Kaggle defteriyle (colab/sigma_kategori_kaggle.ipynb) ayni paketleri, ayni surumleri, ayni kosu betigini kullanir;
# fark: tek T4, paketler ve LoRA GGUF dosyalari Drive'dan, kayitlar dakikada bir Drive'a yedeklenir, oturum koparsa Drive'daki yedekten surer.
#   py -3.13 kodlar/yeni_kategori/colab_defteri_kategori.py   ->  colab/sigma_kategori_colab.ipynb
import json, hashlib
KAGGLE = json.load(open('colab/sigma_kategori_kaggle.ipynb', encoding='utf-8'))
KOSU = hashlib.sha256(open('colab/sigma_kosu_kaggle_paketi.bin', 'rb').read()).hexdigest()
KAT = hashlib.sha256(open('colab/sigma_kategori_paketi.bin', 'rb').read()).hexdigest()

md = """# Sigma: K-56 yeni olay kategorileri (Registry, Network, File, Service), beş model — Colab
**Önce:** Çalışma zamanı > Çalışma zamanı türünü değiştir > **T4 GPU**. Sonra **Tümünü çalıştır**.
Oturum koparsa yeniden bağlan ve bütün hücreleri baştan çalıştır; koşu Drive'daki `sigma_kategori/yedek` klasöründen sürer."""

h1 = f"""# 1) Drive ve paketler (Kaggle defteriyle ayni iki paket; ozetler denetlenir)
import glob, hashlib, os, shutil, time, zipfile
from google.colab import drive, files
drive.mount('/content/drive')
DRIVE = '/content/drive/MyDrive/sigma_kategori'; os.makedirs(DRIVE + '/yedek', exist_ok=True)
PAKETLER = {{'sigma_kosu_kaggle_paketi.bin': '{KOSU}',
            'sigma_kategori_paketi.bin': '{KAT}'}}
for ad, oz in PAKETLER.items():
    p = f'{{DRIVE}}/{{ad}}'
    if not os.path.exists(p):
        print(ad, 'dosyasini sec'); y = files.upload(); shutil.copy(next(iter(y)), p)
    assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == oz, f'{{ad}} bu deftere ait degil'
os.makedirs('/content/proje', exist_ok=True); os.chdir('/content/proje')
for ad in PAKETLER: zipfile.ZipFile(f'{{DRIVE}}/{{ad}}').extractall('/content/proje')
print('PAKETLER HAZIR')"""

# 2) kurulum: Kaggle hucresinin aynisi, tek kart
h2 = ''.join(KAGGLE['cells'][2]['source'])
assert "OLLAMA_MODELS='/tmp/ollama_modeller'" in h2
h2 = h2.replace("!apt-get -qq update; apt-get -qq install", "!apt-get -qq update; apt-get -qq install")

# 3) modeller: Kaggle hucresi, GGUF arama yeri Drive
h3 = ''.join(KAGGLE['cells'][3]['source'])
eski = "aday = [p for p in glob.glob('/kaggle/input/**/*.gguf', recursive=True) if os.path.getsize(p) == boyut]"
assert eski in h3
h3 = h3.replace(eski, "aday = [p for p in glob.glob('/content/drive/MyDrive/sigma_lora/**/*.gguf', recursive=True) + glob.glob(DRIVE + '/*.gguf') if os.path.getsize(p) == boyut]")
eski2 = "if not aday: print(f'[!] {ad}: GGUF veri kumesi ekli degil, bu model atlanacak'); continue"
assert eski2 in h3
h3 = h3.replace(eski2, "assert aday, f'{ad}: GGUF Drive\\'da yok (MyDrive/sigma_lora ya da MyDrive/sigma_kategori). Claude\\'a yaz'")

h4 = """# 4) Kosular: kayitlar /content'te tutulur, dakikada bir Drive'a yedeklenir; yeniden calistirinca yedekten surer
import threading, subprocess, sys
YEREL = '/content/sigma_kategori'
def yedekle():
    while True:
        time.sleep(60)
        if os.path.isdir(YEREL): shutil.copytree(YEREL, DRIVE + '/yedek', dirs_exist_ok=True)
threading.Thread(target=yedekle, daemon=True).start()
p = subprocess.Popen([sys.executable, '-u', 'kodlar/yeni_kategori/kosu_kategori_kaggle.py', '--cikti', YEREL, '--girdi', DRIVE + '/yedek',
                      '--bitis', str(time.time() + 48 * 3600), '--kart', '1'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for l in p.stdout: print(l, end='')
p.wait(); shutil.copytree(YEREL, DRIVE + '/yedek', dirs_exist_ok=True); print('DRIVE YEDEGI GUNCEL')"""

h5 = """# 5) Sonuclari indir (4. hucre "TUM KOSULAR BITTI" dedikten sonra)
shutil.make_archive('/content/k56_colab_sonuclar', 'zip', DRIVE + '/yedek'); files.download('/content/k56_colab_sonuclar.zip')"""

def hucre(s, t='code'):
    c = dict(cell_type=t, metadata={}, source=s.splitlines(True))
    if t == 'code': c.update(execution_count=None, outputs=[])
    return c
nb = dict(nbformat=4, nbformat_minor=5, metadata=dict(accelerator='GPU', colab=dict(gpuType='T4', provenance=[]), kernelspec=dict(name='python3', display_name='Python 3')),
          cells=[hucre(md, 'markdown')] + [hucre(x) for x in (h1, h2, h3, h4, h5)])
json.dump(nb, open('colab/sigma_kategori_colab.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('yazildi colab/sigma_kategori_colab.ipynb', KOSU[:12], KAT[:12])

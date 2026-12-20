# BENIOKU: Kaggle defterini (colab/sigma_kosu_kaggle.ipynb) uretir; paket ayri veri kumesi olur (Kaggle defter siniri 1 MB). Once paket_olustur.py calismali.
import hashlib, io, json, zipfile
b = io.BytesIO(open('colab/sigma_kosu_paketi.zip', 'rb').read())
with zipfile.ZipFile(b, 'a', zipfile.ZIP_DEFLATED) as z:
    z.write('kodlar/colab/kosu_kaggle.py')
    z.write('sonuclar_loglar/yeni_deney_colab_llama_aktarim_20261217/kayit.jsonl', 'onceki/yeni_deney_colab_llama/kayit.jsonl')   # K-47 ek 2: Colab'da kalan yer
v = b.getvalue(); open('colab/sigma_kosu_kaggle_paketi.bin', 'wb').write(v); oz = hashlib.sha256(v).hexdigest()
col = json.load(open('colab/sigma_kosu.ipynb', encoding='utf-8'))['cells']
kur = ''.join(col[2]['source']); mod = ''.join(col[3]['source'])
def degis(s, e, y):
    assert s.count(e) == 1, e; return s.replace(e, y)
kur = degis(kur, "subprocess.Popen('nohup ollama serve > /content/ollama.log 2>&1 &', shell=True)", '''import os
KART = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'], capture_output=True, text=True).stdout.split('\\n')[:-1]
assert KART and all('T4' in k for k in KART), f'T4 gerekli, bulunan: {KART}'
for i in range(len(KART)):   # her karta ayri Ollama sunucusu; model klasoru ortak
    subprocess.Popen(['ollama', 'serve'], stdout=open(f'/tmp/ollama_{i}.log', 'w'), stderr=subprocess.STDOUT,
                     env=dict(os.environ, OLLAMA_HOST=f'127.0.0.1:{11434 + i}', CUDA_VISIBLE_DEVICES=str(i), OLLAMA_MODELS='/tmp/ollama_modeller'))''')
mod = degis(mod, "        aday = [p for p in glob.glob(f'/content/drive/MyDrive/sigma_lora/{klasor}/**/*.gguf', recursive=True) + glob.glob(DRIVE + '/*.gguf') if os.path.getsize(p) == boyut]\n",
            "        aday = [p for p in glob.glob('/kaggle/input/**/*.gguf', recursive=True) if os.path.getsize(p) == boyut]\n")
bas = mod.index('        assert aday, '); son = mod.index('\n', bas)
mod = mod[:bas] + "        if not aday: print(f'[!] {ad}: GGUF veri kumesi ekli degil, bu model atlanacak'); continue" + mod[son:]
mod = degis(mod, "cwd='modeller').returncode == 0", "cwd='modeller').returncode == 0; os.remove(hedef)")
kod = lambda s: dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=s.splitlines(True))
H = [dict(cell_type='markdown', metadata={}, source=['# Sigma: 2. ve 3. test grubu koşuları (Kaggle, T4 x2)\n', 'Ayarlar: **GPU T4 x2**, **Internet On**. `Save Version > Save & Run All` ile arka planda çalışır.']),
     kod(f"# 1) Paket (gizli veri kumesi: sigma-kosu-paketi; Kaggle zip dosyalarini actigi icin uzanti .bin)\nimport glob, hashlib, io, os, shutil, time, zipfile\nBASLANGIC = time.time()\n"
         f"P = glob.glob('/kaggle/input/**/sigma_kosu_kaggle_paketi.bin', recursive=True); assert P, 'sigma-kosu-paketi veri kumesi ekli degil'\nV = open(P[0], 'rb').read()\n"
         f"assert hashlib.sha256(V).hexdigest() == '{oz}', 'paket bu deftere ait degil'\nos.makedirs('/tmp/proje', exist_ok=True); zipfile.ZipFile(io.BytesIO(V)).extractall('/tmp/proje'); os.chdir('/tmp/proje'); print('PAKET HAZIR')"),
     kod(kur), kod(mod),
     kod("# 4) Kosular: oturum siniri 12 saat; 11,3 saatte durur ki cikti kaydedilsin\n!python -u kodlar/colab/kosu_kaggle.py --cikti /kaggle/working/sigma_kosu --bitis {BASLANGIC + 11.3 * 3600} --kart {len(KART)}")]
json.dump(dict(cells=H, metadata=dict(kernelspec=dict(name='python3', display_name='Python 3', language='python'), language_info=dict(name='python'),
     kaggle=dict(accelerator='nvidiaTeslaT4', isGpuEnabled=True, isInternetEnabled=True, language='python', sourceType='notebook', dataSources=[])), nbformat=4, nbformat_minor=4),
     open('colab/sigma_kosu_kaggle.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('defter hazir', oz[:12])

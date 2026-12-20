# BENIOKU: Kaggle egitim defterini uretir (K-53). Veri ve betikler sikistirilip deftere gomulur; ayri veri kumesi gerekmez (Kaggle siniri 1 MB).
# Kullanim: py -3.13 kodlar\ince_ayar\defter_kaggle.py  -> colab/sigma_egitim_kaggle.ipynb (tam) ve colab/sigma_egitim_kaggle_deneme.ipynb (4 adimlik deneme)
import base64, hashlib, io, json, lzma, tarfile
D = {'veriler/ince_ayar_v2/egitim.jsonl': 'egitim.jsonl', 'veriler/ince_ayar_v2/dogrulama.jsonl': 'dogrulama.jsonl', 'veriler/ince_ayar_v2/setler.json': 'setler.json', 'kodlar/ince_ayar/egit_kaggle.py': 'egit_kaggle.py', 'kodlar/ince_ayar/kuyruk_kaggle.py': 'kuyruk_kaggle.py'}
b = io.BytesIO()
with tarfile.open(fileobj=b, mode='w') as t:
    for p, h in D.items(): v = open(p, 'rb').read(); i = tarfile.TarInfo(h); i.size = len(v); t.addfile(i, io.BytesIO(v))
x = lzma.compress(b.getvalue(), preset=9 | lzma.PRESET_EXTREME); m = base64.b85encode(x).decode(); oz = hashlib.sha256(x).hexdigest()
kod = lambda s: dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=s.strip('\n').splitlines(True))
def defter(deneme):
    return [dict(cell_type='markdown', metadata={}, source=['# Sigma: LoRA eğitimleri (K-53)' + (' – KISA DENEME' if deneme else '') + '\n', 'Ayarlar: **GPU T4 x2**, **Internet On**. `Save Version > Save & Run All`.']),
     kod(f"import base64, hashlib, io, lzma, os, subprocess, sys, tarfile, time\nBASLANGIC = time.time()\nV = base64.b85decode({m!r})\nassert hashlib.sha256(V).hexdigest() == '{oz}'\nos.makedirs('/tmp/egitim', exist_ok=True); tarfile.open(fileobj=io.BytesIO(lzma.decompress(V))).extractall('/tmp/egitim', filter='data'); os.chdir('/tmp/egitim'); print('PAKET HAZIR', os.listdir())"),
     kod('''
K = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader'], capture_output=True, text=True).stdout.split('\\n')[:-1]
assert K and all('T4' in k for k in K), f'T4 gerekli, bulunan: {K}'
# Kurulum, llama_sigma_lora.ipynb ile ayni (torch yeniden kurulmaz)
!pip -q install --no-deps bitsandbytes accelerate xformers peft trl triton cut_cross_entropy unsloth_zoo
!pip -q install sentencepiece protobuf "datasets>=3.4.1" huggingface_hub hf_transfer msgspec json5 structlog tyro "torchao>=0.13.0" "transformers<=5.17.0,>=4.52.4" "trl<=1.15.0,>=0.18.2"
!pip -q install --no-deps unsloth
d = subprocess.run([sys.executable, '-c', 'import unsloth; print("KURULUM TAMAM, unsloth", unsloth.__version__)'], capture_output=True, text=True); print(d.stdout, d.stderr[-1500:])
assert 'KURULUM TAMAM' in d.stdout
os.makedirs('/kaggle/working', exist_ok=True)
!pip freeze > /kaggle/working/paketler.txt'''),
     kod("!python -u kuyruk_kaggle.py --cikti /kaggle/working/lora --bitis {BASLANGIC + 11.3 * 3600} --kart {len(K)}" + (' --deneme' if deneme else ''))]
for ad, dn in (('sigma_egitim_kaggle', False), ('sigma_egitim_kaggle_deneme', True)):
    s = json.dumps(dict(cells=defter(dn), metadata=dict(kernelspec=dict(name='python3', display_name='Python 3', language='python'), language_info=dict(name='python'),
        kaggle=dict(accelerator='nvidiaTeslaT4', isGpuEnabled=True, isInternetEnabled=True, language='python', sourceType='notebook', dataSources=[])), nbformat=4, nbformat_minor=4), ensure_ascii=False, indent=1)
    open(f'colab/{ad}.ipynb', 'w', encoding='utf-8', newline='\n').write(s); print(ad, len(s.encode()) // 1024, 'KB', oz[:12])

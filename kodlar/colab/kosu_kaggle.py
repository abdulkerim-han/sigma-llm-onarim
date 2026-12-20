# BENIOKU: Kaggle'da (K-47 ek 2) kosulari her ekran kartinda bir is olacak sekilde dagitir. Her is kosu_colab.py ile yapilir.
# Onceki oturumun kayitlari /kaggle/input altindan alinir; sure dolunca isler durdurulur ve defter duzgun biter (cikti kaydedilsin diye).
#   python kodlar/colab/kosu_kaggle.py --cikti /kaggle/working/sigma_kosu --bitis <unix zamani> [--kart 2] [--sahte --sinir 1]
import argparse, glob, json, os, shutil, signal, subprocess, sys, threading, time, urllib.request
ap = argparse.ArgumentParser()
ap.add_argument('--cikti', required=True); ap.add_argument('--girdi', default='/kaggle/input'); ap.add_argument('--bitis', type=float, required=True)
ap.add_argument('--kart', type=int, default=2); ap.add_argument('--sahte', action='store_true'); ap.add_argument('--sinir', type=int, default=0)
ap.add_argument('--aralik', type=int, default=60)
a = ap.parse_args()
MODEL = {'llama': 'llama3.1:8b', 'llama-lora': 'llama3.1-sigma', 'gemma': 'gemma3:4b', 'phi': 'phi4-mini', 'phi-lora': 'phi4-mini-sigma'}
SIRA = ['llama', 'gemma', 'llama-lora', 'phi', 'phi-lora'] + [x + '-g3' for x in ('llama', 'gemma', 'llama-lora', 'phi', 'phi-lora')]


def satir(p):
    n = 0
    for l in open(p, encoding='utf-8'):
        try: json.loads(l)
        except ValueError: break
        n += 1
    return n


os.makedirs(a.cikti, exist_ok=True)
for ad in SIRA:
    hedef = f'{a.cikti}/yeni_deney_colab_{ad}'
    aday = [(satir(p), os.path.dirname(p)) for g in (a.girdi, 'onceki') for p in glob.glob(f'{g}/**/yeni_deney_colab_{ad}/kayit.jsonl', recursive=True)]
    if aday and not os.path.exists(hedef):
        n, k = max(aday); shutil.copytree(k, hedef); print(f'[i] {ad}: onceki oturumdan {n} kayit alindi', flush=True)

if a.sahte: var = None
else: var = {m['name'].removesuffix(':latest') for m in json.loads(urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=30).read())['models']}
kuyruk = []
for ad in SIRA:
    if var is not None and MODEL[ad.removesuffix('-g3')] not in var: print(f'[!] {ad} atlandi: model yok', flush=True)
    else: kuyruk.append(ad)
# Eski Llama kaydi bu oturuma eklenmediyse Llama sona kalir; bu arada kayit tasinabilir.
if 'llama' in kuyruk and not os.path.exists(f'{a.cikti}/yeni_deney_colab_llama/kayit.jsonl'): kuyruk.remove('llama'); kuyruk.append('llama')
kilit, durum = threading.Lock(), {}


def isci(kart):
    while time.time() < a.bitis:
        with kilit:
            if not kuyruk: return
            ad = kuyruk.pop(0)
        komut = [sys.executable, '-u', 'kodlar/colab/kosu_colab.py', '--drive', a.cikti, '--yalniz', ad, '--aralik', str(a.aralik)]
        if a.sahte: komut.append('--sahte')
        if a.sinir: komut += ['--sinir', str(a.sinir)]
        p = subprocess.Popen(komut, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', start_new_session=True,
                             env=dict(os.environ, OLLAMA_URL=f'http://127.0.0.1:{11434 + kart}', PYTHONIOENCODING='utf-8'))
        sure_doldu = threading.Event()
        def kes(p=p, o=sure_doldu):
            o.set(); os.killpg(p.pid, signal.SIGKILL)
        z = threading.Timer(max(1, a.bitis - time.time()), kes); z.start()
        for l in p.stdout: print(f'[kart{kart} {ad}] {l}', end='', flush=True)
        kod = p.wait(); z.cancel()
        durum[ad] = 'sure doldu' if sure_doldu.is_set() else 'bitti' if kod == 0 else f'HATA (cikis {kod})'


T = [threading.Thread(target=isci, args=(k,)) for k in range(a.kart)]
for t in T: t.start()
for t in T: t.join()
print('\n=== DURUM')
for ad in SIRA:
    p = f'{a.cikti}/yeni_deney_colab_{ad}/kayit.jsonl'
    print(f"{ad:14} {satir(p) if os.path.exists(p) else 0:>4}/{108 if ad.endswith('-g3') else 492}  {durum.get(ad, 'baslamadi')}")
print('TUM KOSULAR BITTI' if len(durum) == len(SIRA) and set(durum.values()) == {'bitti'} else 'EKSIK VAR: bu defterin ciktisini girdi olarak ekleyip yeniden calistir')

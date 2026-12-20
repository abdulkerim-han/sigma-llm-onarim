# BENIOKU: K-56. Yeni kategori kosularini Kaggle'da (T4 x2) her karta bir model dusecek sekilde yapar (K-47 ek 2 ile ayni duzen).
# Onceki oturumun kayitlari /kaggle/input altindan alinir; deney_kategori.py --devam ile kaldigi yerden surer. Sure dolunca durur.
#   python kodlar/yeni_kategori/kosu_kategori_kaggle.py --cikti /kaggle/working/sigma_kategori --bitis <unix zamani> [--kart 2] [--sahte --sinir 1]
import argparse, glob, json, os, shutil, signal, subprocess, sys, threading, time, urllib.request
ap = argparse.ArgumentParser()
ap.add_argument('--cikti', required=True); ap.add_argument('--girdi', default='/kaggle/input'); ap.add_argument('--bitis', type=float, required=True)
ap.add_argument('--kart', type=int, default=2); ap.add_argument('--sahte', action='store_true'); ap.add_argument('--sinir', type=int, default=0)
ap.add_argument('--tekrar', type=int, default=3)
a = ap.parse_args()
MODEL = {'llama': 'llama3.1:8b', 'llama-lora': 'llama3.1-sigma', 'gemma': 'gemma3:4b', 'phi': 'phi4-mini', 'phi-lora': 'phi4-mini-sigma'}
SIRA = ['llama', 'llama-lora', 'phi', 'phi-lora', 'gemma']


def satir(p):
    n = 0
    if not os.path.exists(p): return 0
    for l in open(p, encoding='utf-8'):
        try: json.loads(l)
        except ValueError: break
        if not l.endswith('\n'): break
        n += 1
    return n


def kirp(p):   # yarim kalmis son satiri at
    if not os.path.exists(p): return
    n = satir(p); s = open(p, encoding='utf-8').readlines()[:n]
    open(p, 'w', encoding='utf-8').writelines(s)


os.makedirs(a.cikti, exist_ok=True)
for ad in SIRA:
    hedef = f'{a.cikti}/kategori_{ad}'
    aday = [(satir(p), os.path.dirname(p)) for p in glob.glob(f'{a.girdi}/**/kategori_{ad}/kayit.jsonl', recursive=True)]
    if aday and not os.path.exists(hedef):
        n, k = max(aday); shutil.copytree(k, hedef); kirp(f'{hedef}/kayit.jsonl'); print(f'[i] {ad}: onceki oturumdan {n} kayit alindi', flush=True)

var = None if a.sahte else {m['name'].removesuffix(':latest'): m['digest'] for m in json.loads(urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=30).read())['models']}
kuyruk = [ad for ad in SIRA if var is None or MODEL[ad] in var]
for ad in SIRA:
    if ad not in kuyruk: print(f'[!] {ad} atlandi: model yok', flush=True)
kilit, durum = threading.Lock(), {}


def isci(kart):
    while time.time() < a.bitis:
        with kilit:
            if not kuyruk: return
            ad = kuyruk.pop(0)
        klasor = f'{a.cikti}/kategori_{ad}'; os.makedirs(klasor, exist_ok=True)
        if var is not None:
            json.dump(dict(model=MODEL[ad], ozet=var[MODEL[ad]], kart=kart, zaman=time.time()), open(f'{klasor}/ortam_{satir(klasor + "/kayit.jsonl")}.json', 'w'), indent=1)
        komut = [sys.executable, '-u', 'kodlar/yeni_kategori/deney_kategori.py', '--model', MODEL[ad], '--devam', klasor, '--tekrar', str(a.tekrar)]
        if a.sahte: komut.append('--sahte')
        if a.sinir: komut += ['--sinir', str(a.sinir)]
        sure_doldu = threading.Event(); kod = None
        for dene in range(5):   # K-49 ek 2: cokerse kaldigi yerden surer; ilerlemeden cokerse durur
            once = satir(f'{klasor}/kayit.jsonl')
            p = subprocess.Popen(komut, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', start_new_session=True,
                                 env=dict(os.environ, OLLAMA_URL=f'http://127.0.0.1:{11434 + kart}', PYTHONIOENCODING='utf-8'))
            def kes(p=p, o=sure_doldu):
                o.set(); os.killpg(p.pid, signal.SIGKILL)
            z = threading.Timer(max(1, a.bitis - time.time()), kes); z.start()
            for l in p.stdout: print(f'[kart{kart} {ad}] {l}', end='', flush=True)
            kod = p.wait(); z.cancel()
            if sure_doldu.is_set() or not kod or satir(f'{klasor}/kayit.jsonl') == once: break
            kirp(f'{klasor}/kayit.jsonl'); time.sleep(30)
        durum[ad] = 'sure doldu' if sure_doldu.is_set() else 'bitti' if kod == 0 else f'HATA (cikis {kod})'


T = [threading.Thread(target=isci, args=(k,)) for k in range(a.kart)]
for t in T: t.start()
for t in T: t.join()
print('\n=== DURUM')
for ad in SIRA:
    print(f"{ad:12} {satir(f'{a.cikti}/kategori_{ad}/kayit.jsonl'):>4} kayit  {durum.get(ad, 'baslamadi')}")
print('TUM KOSULAR BITTI' if len(durum) == len(SIRA) and set(durum.values()) == {'bitti'} else 'EKSIK VAR: bu defterin ciktisini girdi olarak ekleyip yeniden calistir')

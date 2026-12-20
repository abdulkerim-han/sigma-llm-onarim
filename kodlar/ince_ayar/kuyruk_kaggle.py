# BENIOKU: K-53 egitimlerini sabit sirayla kartlara dagitir. Onceki oturumun ciktisi /kaggle/input altindaysa oradan surer; sure dolunca duzgun biter.
#   python kuyruk_kaggle.py --cikti /kaggle/working/lora --bitis <unix> --kart 2 [--deneme] [--egit egit_kaggle.py]
import argparse, glob, json, os, shutil, signal, subprocess, sys, threading, time
ap = argparse.ArgumentParser(); ap.add_argument('--cikti', required=True); ap.add_argument('--girdi', default='/kaggle/input'); ap.add_argument('--bitis', type=float, required=True)
ap.add_argument('--kart', type=int, default=2); ap.add_argument('--deneme', action='store_true'); ap.add_argument('--egit', default='egit_kaggle.py'); a = ap.parse_args()
SIRA = [('gercek_yok', 16), ('v1_boyu', 16), ('tam', 16), ('geri_bildirimsiz', 16), ('bozmasiz', 16), ('yalniz_duzeltme', 16), ('yalniz_uretim', 16), ('veri_50', 16), ('veri_25', 16), ('tam', 8), ('tam', 32)]   # K-53 ekleri: sira sonuca gore degismez
ad = lambda s, r: s if r == 16 else f'{s}_r{r}'
if a.deneme: SIRA = SIRA[:a.kart]
os.makedirs(a.cikti, exist_ok=True)
for s, r in SIRA:
    for p in glob.glob(f'{a.girdi}/**/lora/{ad(s, r)}', recursive=True):
        if not os.path.exists(f'{a.cikti}/{ad(s, r)}'): shutil.copytree(p, f'{a.cikti}/{ad(s, r)}'); print('[i] onceki oturumdan alindi:', ad(s, r), flush=True)
kuyruk = list(SIRA); kilit = threading.Lock(); durum = {}
def isci(kart):
    while time.time() < a.bitis:
        with kilit:
            if not kuyruk: return
            s, r = kuyruk.pop(0)
        p = subprocess.Popen([sys.executable, '-u', a.egit, '--set', s, '--rank', str(r), '--cikti', a.cikti] + (['--deneme'] if a.deneme else []), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', start_new_session=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(kart), PYTHONIOENCODING='utf-8'))
        doldu = threading.Event()
        def kes(p=p, d=doldu): d.set(); os.killpg(p.pid, signal.SIGKILL)
        z = threading.Timer(max(1, a.bitis - time.time()), kes); z.start()
        for l in p.stdout: print(f'[kart{kart} {ad(s, r)}] {l}', end='', flush=True)
        k = p.wait(); z.cancel(); durum[ad(s, r)] = 'sure doldu, kontrol noktasindan surer' if doldu.is_set() else 'bitti' if k == 0 else f'HATA (cikis {k})'
T = [threading.Thread(target=isci, args=(k,)) for k in range(a.kart)]; [t.start() for t in T]; [t.join() for t in T]
for s, r in SIRA:      # biten egitimlerde kontrol noktalari silinir (yer); adaptor ve kayip kaydi kalir
    if os.path.exists(f'{a.cikti}/{ad(s, r)}/bitti.json'): [shutil.rmtree(p) for p in glob.glob(f'{a.cikti}/{ad(s, r)}/checkpoint-*')]
print('\n=== DURUM'); [print(f'{ad(s, r):20}', durum.get(ad(s, r), 'baslamadi')) for s, r in SIRA]
print('TUM EGITIMLER BITTI' if all(durum.get(ad(s, r)) == 'bitti' for s, r in SIRA) else 'EKSIK VAR: bu ciktiyi girdi olarak ekleyip yeniden calistir')

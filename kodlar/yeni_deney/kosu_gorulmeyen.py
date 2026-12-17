# BENIOKU: 2. test grubunu (K-46, K-49) bes modelle yerelde sirayla kosar. Kesilirse ayni komut kaldigi yerden surer.
# Kullanim: py -3.13 kodlar\yeni_deney\kosu_gorulmeyen.py   -> sonuclar_loglar/yeni_deney_gorulmeyen_<ad>/
import datetime, os, subprocess, sys, time
for ad, model in [('llama-lora', 'llama3.1-sigma'), ('phi-lora', 'phi4-mini-sigma'), ('phi', 'phi4-mini'), ('gemma', 'gemma3:4b'), ('llama', 'llama3.1:8b')]:
    k = f'sonuclar_loglar/yeni_deney_gorulmeyen_{ad}'; os.makedirs(k, exist_ok=True); y = f'{k}/kayit.jsonl'
    say = lambda: sum(1 for _ in open(y, encoding='utf-8')) if os.path.exists(y) else 0
    if say() >= 492 and os.path.exists(f'{k}/ozet.json'): print(ad, 'zaten bitmis', flush=True); continue
    for dene in range(6):   # K-49 ek 2: cokerse 2 dk sonra kaldigi yerden surer; hic ilerlemeden iki kez cokerse durur
        once = say(); print(f'=== {datetime.datetime.now():%d.%m %H:%M} {ad}: {once}/492', flush=True)
        r = subprocess.run([sys.executable, 'kodlar/yeni_deney/deney.py', '--model', model, '--devam', k, '--gorevler', 'veriler/kahin/gorevler_gorulmeyen.json']).returncode
        print(f'=== {datetime.datetime.now():%d.%m %H:%M} {ad}: cikis {r}, {say()}/492', flush=True)
        if not r and say() >= 492: break
        bos = bos + 1 if dene and say() == once else int(say() == once)
        if bos >= 2: break
        time.sleep(120)
    if r or say() < 492: sys.exit(f'{ad} durdu')
print('TUM KOSULAR BITTI')

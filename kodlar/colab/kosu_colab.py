# BENIOKU: Colab'da (K-47) 2. test grubu kosularini sirayla yapar. Sonuclari dakikada bir Drive'a kopyalar; oturum koparsa
# ayni komut kaldigi yerden surer. Proje paketinin kok klasorunden calisir.
#   python kodlar/colab/kosu_colab.py --drive /content/drive/MyDrive/sigma_kosu [--yalniz llama-lora,llama] [--sahte --sinir 2]
import argparse, json, os, shutil, subprocess, sys, threading, time, urllib.request
ap = argparse.ArgumentParser()
ap.add_argument('--drive', required=True); ap.add_argument('--yalniz', default='')
ap.add_argument('--sahte', action='store_true'); ap.add_argument('--sinir', type=int, default=0)
ap.add_argument('--aralik', type=int, default=60)
a = ap.parse_args()
G2 = ['--gorevler', 'veriler/kahin/gorevler_gorulmeyen.json']
G3 = ['--gorevler', 'veriler/kahin/gorevler_gercek_gecmis.json']   # K-50: 3b, 18 gorev
MODEL = [('llama', 'llama3.1:8b'), ('llama-lora', 'llama3.1-sigma'), ('gemma', 'gemma3:4b'), ('phi', 'phi4-mini'), ('phi-lora', 'phi4-mini-sigma')]
ISLER = [(ad, m, G2, 492) for ad, m in MODEL] + [(ad + '-g3', m, G3, 108) for ad, m in MODEL]   # K-47 eki: esitlik, yerelde biten iki LoRA kosusuyla
if a.yalniz:
    ist = a.yalniz.split(','); assert set(ist) <= {i[0] for i in ISLER}, 'bilinmeyen is adi'
    ISLER = [i for i in ISLER if i[0] in ist]


def tam_satirlar(p):
    """Yarim kalmis son satiri atarak okur (kopyalama yazma anina denk gelebilir)."""
    if not os.path.exists(p): return []
    out = []
    for l in open(p, encoding='utf-8'):
        try: json.loads(l)
        except ValueError: break
        if not l.endswith('\n'): break
        out.append(l)
    return out


def kopyala(yerel, uzak):
    os.makedirs(uzak, exist_ok=True)
    for f in os.listdir(yerel):
        if os.path.isfile(os.path.join(yerel, f)):
            if f == 'kayit.jsonl':
                s = tam_satirlar(os.path.join(yerel, f))
                if len(s) < len(tam_satirlar(os.path.join(uzak, f))): continue   # Drive'daki daha uzun kaydi ezme
                with open(os.path.join(uzak, f + '.yeni'), 'w', encoding='utf-8') as h: h.writelines(s)
            else:
                shutil.copy(os.path.join(yerel, f), os.path.join(uzak, f + '.yeni'))
            os.replace(os.path.join(uzak, f + '.yeni'), os.path.join(uzak, f))


def ortam():
    o = {}
    for ad, k in (('gpu', ['nvidia-smi', '--query-gpu=name,driver_version,memory.total', '--format=csv,noheader']), ('paketler', [sys.executable, '-m', 'pip', 'freeze'])):
        try: o[ad] = subprocess.run(k, capture_output=True, text=True).stdout.strip()
        except OSError: o[ad] = None
    if not a.sahte:
        al = lambda y: json.loads(urllib.request.urlopen(os.environ.get('OLLAMA_URL', 'http://localhost:11434') + '/api/' + y, timeout=30).read())
        o['ollama'] = al('version')['version']; o['modeller'] = {m['name']: m['digest'] for m in al('tags')['models']}
    return o


for ad, model, ek, toplam in ISLER:
    if a.sinir: toplam = a.sinir * 6
    yerel, uzak = f'sonuclar_loglar/yeni_deney_colab_{ad}', os.path.join(a.drive, f'yeni_deney_colab_{ad}')
    os.makedirs(yerel, exist_ok=True)
    s, u = tam_satirlar(f'{yerel}/kayit.jsonl'), tam_satirlar(f'{uzak}/kayit.jsonl')
    if len(u) > len(s): s = u
    if len(s) >= toplam and os.path.exists(f'{uzak}/ozet.json'):
        print(f'=== {ad}: zaten bitmis ({len(s)}/{toplam})', flush=True); continue
    with open(f'{yerel}/kayit.jsonl', 'w', encoding='utf-8') as h: h.writelines(s)
    with open(f'{yerel}/ortam_{len(s)}.json', 'w', encoding='utf-8') as h: json.dump(ortam(), h, indent=1)
    print(f'=== {ad} ({model}): {len(s)}/{toplam} hazir, surduruluyor', flush=True)
    dur = threading.Event()
    def bekci(y=yerel, z=uzak, d=dur):
        while not d.wait(a.aralik):
            try: kopyala(y, z)
            except OSError as x: print('    [!] Drive kopyasi alinamadi, yeniden denenecek:', x, flush=True)
    t = threading.Thread(target=bekci, daemon=True); t.start()
    komut = [sys.executable, 'kodlar/yeni_deney/deney.py', '--model', model, '--devam', yerel] + ek
    if a.sahte: komut.append('--sahte')
    if a.sinir: komut += ['--sinir', str(a.sinir)]
    for dene in range(5):   # K-49 ek 2: cokerse kaldigi yerden surer; ilerlemeden cokerse durur
        once = len(tam_satirlar(f'{yerel}/kayit.jsonl')); kod = subprocess.run(komut).returncode
        if not kod or len(tam_satirlar(f'{yerel}/kayit.jsonl')) == once: break
        time.sleep(30)
    dur.set(); t.join(); kopyala(yerel, uzak)
    n = len(tam_satirlar(f'{uzak}/kayit.jsonl'))
    if kod or n < toplam: sys.exit(f'[!] {ad} durdu (cikis {kod}, {n}/{toplam}). Ayni hucreyi yeniden calistir; kaldigi yerden surer.')
    print(f'=== {ad} BITTI: {n}/{toplam}', flush=True)
print('TUM KOSULAR BITTI. Drive klasoru:', a.drive)

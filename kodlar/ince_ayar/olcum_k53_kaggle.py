# BENIOKU: K-53 ile egitilen 11 modelin olcumu (Kaggle, T4 x2). Her kartta bir isci: model sirayla donusturulur (donustur_kaggle.py),
# Ollama'ya eklenir, uc test grubunda kosulur (deney.py; kod ve veri 2. grup ve 3b kosusuyla ayni paket), sonra silinir (disk).
# Donusum ayni anda tek kartta yapilir (bellek). Onceki oturumun ciktisi /kaggle/input altindaysa oradan surer; sure dolunca duzgun biter.
#   python olcum_k53_kaggle.py --proje /tmp/proje --lora <adaptor kok> --cikti /kaggle/working/olcum --bitis <unix> --kart 2 [--sinir 1] [--yalniz tam] [--sahte]
import argparse, glob, json, os, shutil, signal, subprocess, sys, threading, time, urllib.request
ap = argparse.ArgumentParser()
ap.add_argument('--proje', required=True); ap.add_argument('--lora', default='/kaggle/input'); ap.add_argument('--cikti', required=True)
ap.add_argument('--girdi', default='/kaggle/input'); ap.add_argument('--bitis', type=float, required=True); ap.add_argument('--kart', type=int, default=2)
ap.add_argument('--sinir', type=int, default=0); ap.add_argument('--yalniz', default=''); ap.add_argument('--sahte', action='store_true')
ap.add_argument('--takim', default='k53', choices=['k53', 'k54'])
ap.add_argument('--donustur', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'donustur_kaggle.py'))
a = ap.parse_args()
# K-53 ekleri: sira sonuca gore degismez; ana aile (gercek_yok, v1_boyu, tam) once
SIRA = ['gercek_yok', 'v1_boyu', 'tam', 'geri_bildirimsiz', 'bozmasiz', 'yalniz_duzeltme', 'yalniz_uretim', 'veri_50', 'veri_25', 'tam_r8', 'tam_r32', 'taban', 'kasim_lora']
# K-53 dorduncu eki: taban Llama ve Kasim LoRA yalniz 1. grupta (2. grup ve 3b bu ortamda zaten koşuldu); egitilmez, donusturulmez
HAZIR = {'taban': ('llama3.1:8b', '46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e'),
         'kasim_lora': ('llama3.1-sigma', '22c4d086e5d22c08a0a72ec88003a78d95f53b594d3bd44ede43a1ce88caea23')}   # ozetler: 2. grup Kaggle kaydi}
# K-54 (K-55 ile geri alindi): Gemma 3 1B/4B/12B, ince ayarsiz, ayni paket ve istem. 4B'nin 2. grup ve 3b olcumu Kaggle'da var (D-16) -> yalniz 1. grup.
# Ozetler K-54'te kayitli manifest ozetlerinin basi; cekilen model farkliysa koşulmaz.
K54 = {'gemma3_1b': ('gemma3:1b', '97558784bdc9'), 'gemma3_12b': ('gemma3:12b', 'b92b218582c5'), 'gemma3_4b': ('gemma3:4b', '68ceab7e468a')}
if a.takim == 'k54': SIRA, HAZIR = list(K54), dict(K54)
GRUP = [('g1', [], 459), ('g2', ['--gorevler', 'veriler/kahin/gorevler_gorulmeyen.json'], 492), ('g3', ['--gorevler', 'veriler/kahin/gorevler_gercek_gecmis.json'], 108)]
if a.yalniz: SIRA = [s for s in SIRA if s in a.yalniz.split(',')]
if a.sinir: GRUP = [(g, e, None) for g, e, _ in GRUP]   # deneme: sayi kontrolu yok, deney.py bitince is biter
modelfile_sablon = open(f'{a.proje}/modeller/Modelfile_llama3.1-sigma', encoding='utf-8').read()
assert modelfile_sablon.count('FROM ./llama3.1-sigma.Q4_K_M.gguf') == 1


def satirlar(p):
    out = []
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            try: json.loads(l)
            except ValueError: break
            if not l.endswith('\n'): break
            out.append(l)
    return out


def klasor(s, g): return f'{a.cikti}/yeni_deney_k53_{s}_{g}'
def gruplar(s): return GRUP[:1] if s in ('taban', 'kasim_lora', 'gemma3_4b') else GRUP
def bitmis(s, g, n): return os.path.exists(klasor(s, g) + '/ozet.json') and (n is None or len(satirlar(klasor(s, g) + '/kayit.jsonl')) >= n)


os.makedirs(a.cikti, exist_ok=True)
for s in SIRA:   # onceki oturum: en uzun kayit alinir
    for g, _, _ in GRUP:
        if g not in [x[0] for x in gruplar(s)]: continue
        aday = [(len(satirlar(p)), os.path.dirname(p)) for p in glob.glob(f'{a.girdi}/**/yeni_deney_k53_{s}_{g}/kayit.jsonl', recursive=True)]
        if aday and len(satirlar(klasor(s, g) + '/kayit.jsonl')) < max(aday)[0]:
            shutil.rmtree(klasor(s, g), ignore_errors=True); shutil.copytree(max(aday)[1], klasor(s, g)); print(f'[i] {s} {g}: onceki oturumdan {max(aday)[0]} kayit', flush=True)
adaptor = {}
for s in [x for x in SIRA if x not in HAZIR]:
    p = [x for x in glob.glob(f'{a.lora}/**/lora/{s}/adaptor/adapter_config.json', recursive=True)]
    assert a.sahte or len(p) == 1, f'{s}: adaptor bulunamadi ya da birden fazla: {p}'
    adaptor[s] = os.path.dirname(p[0]) if p else None
    b = glob.glob(f'{a.lora}/**/lora/{s}/bitti.json', recursive=True)
    assert a.sahte or (b and not json.load(open(b[0]))['deneme']), f'{s}: egitim bitmemis ya da deneme egitimi'
kuyruk = [s for s in SIRA if not all(bitmis(s, g, n) for g, _, n in gruplar(s))]
print('Olculecek:', kuyruk, '| bitmis:', [s for s in SIRA if s not in kuyruk], flush=True)
kilit, donusum_kilidi, durum = threading.Lock(), threading.Lock(), {}


def calistir(komut, kart, etiket, env=None, cwd=None):
    """Sure dolunca surec grubunu oldurur. Donus: (cikis kodu, sure doldu mu)."""
    p = subprocess.Popen(komut, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', start_new_session=True,
                         env=dict(os.environ, PYTHONIOENCODING='utf-8', **(env or {})), cwd=cwd)
    doldu = threading.Event()
    def kes(): doldu.set(); os.killpg(p.pid, signal.SIGKILL)
    z = threading.Timer(max(1, a.bitis - time.time()), kes); z.start()
    for l in p.stdout: print(f'[kart{kart} {etiket}] {l}', end='', flush=True)
    k = p.wait(); z.cancel(); return k, doldu.is_set()


def ollama(kart, *arg):
    return subprocess.run(['ollama', *arg], env=dict(os.environ, OLLAMA_HOST=f'127.0.0.1:{11434 + kart}'), capture_output=True, text=True)


def ortam(kart, model):
    o = {'gpu': subprocess.run(['nvidia-smi', '--query-gpu=name,driver_version,memory.total', '--format=csv,noheader'], capture_output=True, text=True).stdout.strip()}
    if not a.sahte:
        al = lambda y: json.loads(urllib.request.urlopen(f'http://127.0.0.1:{11434 + kart}/api/{y}', timeout=30).read())
        o['ollama'] = al('version')['version']; o['modeller'] = {m['name']: m['digest'] for m in al('tags')['models'] if m['name'].startswith(model)}
    return o


def model_hazirla(s, kart):
    if s in HAZIR: return hazir_model(s, kart)
    ad = f'llama3.1-k53-{s.replace("_", "-")}'
    if a.sahte: return ad, None
    d = f'/tmp/donusum/{s}'
    with donusum_kilidi:    # tek seferde bir donusum (birlesik model RAM'de ~16 GB)
        if not os.path.exists(f'{d}/donusum.json'):
            k, doldu = calistir([sys.executable, '-u', a.donustur, '--adaptor', adaptor[s], '--cikti', d], kart, s + ' donusum', env=dict(CUDA_VISIBLE_DEVICES=str(kart)), cwd='/tmp/donusum_calisma')
            if doldu or k: return None, 'sure doldu' if doldu else f'DONUSUM HATASI (cikis {k})'
    os.makedirs(f'{a.cikti}/donusum', exist_ok=True); shutil.copy(f'{d}/donusum.json', f'{a.cikti}/donusum/{s}_{int(time.time())}.json')   # oturum basina ayri kayit
    open(f'{d}/Modelfile', 'w', encoding='utf-8').write(modelfile_sablon.replace('FROM ./llama3.1-sigma.Q4_K_M.gguf', 'FROM ./model.Q4_K_M.gguf').replace(
        '# llama3.1-sigma:', f'# {ad} (K-53, set {s}; sablon llama3.1-sigma ile ayni):', 1))
    r = subprocess.run(['ollama', 'create', ad, '-f', 'Modelfile'], cwd=d, env=dict(os.environ, OLLAMA_HOST=f'127.0.0.1:{11434 + kart}'), capture_output=True, text=True)
    if r.returncode: return None, f'OLLAMA CREATE HATASI: {r.stderr[-300:]}'
    os.remove(f'{d}/model.Q4_K_M.gguf')   # Ollama kendi kopyasini tutar
    return ad, None


def ozet(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
    return h.hexdigest()


def hazir_model(s, kart):
    ad, oz = HAZIR[s]
    if a.sahte: return ad, None
    with donusum_kilidi:
        if s != 'kasim_lora':
            if ollama(kart, 'pull', ad).returncode: return None, 'PULL HATASI'
            var = {m['name']: m['digest'] for m in json.loads(urllib.request.urlopen(f'http://127.0.0.1:{11434 + kart}/api/tags', timeout=30).read())['models']}
            d = var.get(ad) or var.get(ad + ':latest') or ''
            if not d.startswith(oz): return None, f'{s} ozeti farkli: {d}'
        else:
            aday = sorted(glob.glob(f'{a.girdi}/**/llama3.1-sigma.Q4_K_M.gguf', recursive=True))
            if not aday: return None, 'Kasim LoRA GGUF girdisi (sigma-lora veri kumesi) ekli degil'
            d = '/tmp/donusum/kasim_lora'; os.makedirs(d, exist_ok=True)
            os.symlink(aday[0], f'{d}/llama3.1-sigma.Q4_K_M.gguf') if not os.path.exists(f'{d}/llama3.1-sigma.Q4_K_M.gguf') else None
            shutil.copy(f'{a.proje}/modeller/Modelfile_llama3.1-sigma', f'{d}/Modelfile')
            r = subprocess.run(['ollama', 'create', ad, '-f', 'Modelfile'], cwd=d, env=dict(os.environ, OLLAMA_HOST=f'127.0.0.1:{11434 + kart}'), capture_output=True, text=True)
            if r.returncode: return None, f'OLLAMA CREATE HATASI: {r.stderr[-300:]}'
            var = {m['name']: m['digest'] for m in json.loads(urllib.request.urlopen(f'http://127.0.0.1:{11434 + kart}/api/tags', timeout=30).read())['models']}
            if var.get(ad + ':latest') != oz: return None, f'Kasim LoRA ozeti farkli: {var.get(ad + ":latest")}'
    return ad, None


def isci(kart):
    os.makedirs('/tmp/donusum_calisma', exist_ok=True)
    while time.time() < a.bitis:
        with kilit:
            if not kuyruk: return
            s = kuyruk.pop(0)
        ad, hata = model_hazirla(s, kart)
        if hata: durum[s] = hata; continue
        for g, ek, n in gruplar(s):
            if bitmis(s, g, n): continue
            y = klasor(s, g); os.makedirs(y, exist_ok=True)
            _s = satirlar(f'{y}/kayit.jsonl'); open(f'{y}/kayit.jsonl', 'w', encoding='utf-8').writelines(_s)   # 20.12: once oku, sonra yaz (K-54 eki)
            json.dump(ortam(kart, ad), open(f'{y}/ortam_{len(satirlar(y + "/kayit.jsonl"))}.json', 'w'), indent=1)
            komut = [sys.executable, '-u', 'kodlar/yeni_deney/deney.py', '--model', ad, '--devam', y] + ek + (['--sahte'] if a.sahte else []) + (['--sinir', str(a.sinir)] if a.sinir else [])
            for _ in range(5):    # K-49 ek 2: cokerse kaldigi yerden surer; ilerlemeden cokerse durur
                once = len(satirlar(y + '/kayit.jsonl'))
                k, doldu = calistir(komut, kart, f'{s} {g}', env=dict(OLLAMA_URL=f'http://127.0.0.1:{11434 + kart}'), cwd=a.proje)
                if doldu or not k or len(satirlar(y + '/kayit.jsonl')) == once: break
                time.sleep(30)
            if doldu: durum[s] = 'sure doldu'; return
            if k or not bitmis(s, g, n): durum[s] = f'{g} HATA (cikis {k}, {len(satirlar(y + "/kayit.jsonl"))} kayit)'; break
            print(f'=== {s} {g} BITTI: {len(satirlar(y + "/kayit.jsonl"))}', flush=True)
        else:
            durum[s] = 'bitti'
        if not a.sahte and s not in HAZIR: ollama(kart, 'rm', ad)


T = [threading.Thread(target=isci, args=(k,)) for k in range(a.kart)]
for t in T: t.start()
for t in T: t.join()
print('\n=== DURUM')
for s in SIRA:
    print(f'{s:18}', ' '.join(f'{g}={len(satirlar(klasor(s, g) + "/kayit.jsonl"))}' for g, _, _ in gruplar(s)), ' ', durum.get(s, 'bitmisti' if all(bitmis(s, g, n) for g, _, n in gruplar(s)) else 'baslamadi'))
tamam = all(bitmis(s, g, n) for s in SIRA for g, _, n in gruplar(s))
print('TUM OLCUMLER BITTI' if tamam else 'EKSIK VAR: bu defterin ciktisini girdi olarak ekleyip yeniden calistir')

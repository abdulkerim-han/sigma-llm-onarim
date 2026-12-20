# BENIOKU: K-53 adaptorunu Llama 3.1 8B ile birlestirip q4_k_m GGUF yapar (K-40 ile ayni yol: Unsloth save_pretrained_gguf).
# Kullanim: python donustur_kaggle.py --adaptor <.../lora/<ad>/adaptor> --cikti <klasor>   -> <klasor>/model.Q4_K_M.gguf ve donusum.json
import argparse, glob, hashlib, json, os, shutil, time
ap = argparse.ArgumentParser(); ap.add_argument('--adaptor', required=True); ap.add_argument('--cikti', required=True); a = ap.parse_args()
T0 = time.time(); os.makedirs(a.cikti, exist_ok=True)
from unsloth import FastLanguageModel
import unsloth, transformers, peft
cfg = json.load(open(f'{a.adaptor}/adapter_config.json'))
assert 'Meta-Llama-3.1-8B-Instruct' in cfg['base_model_name_or_path'], cfg['base_model_name_or_path']
model, tokenizer = FastLanguageModel.from_pretrained(model_name=a.adaptor, max_seq_length=4096, load_in_4bit=True, dtype=None)
gecici = f'{a.cikti}/gecici'
model.save_pretrained_gguf(gecici, tokenizer, quantization_method='q4_k_m')
aday = [p for p in glob.glob(f'{gecici}*/**/*.gguf', recursive=True) + glob.glob(f'{gecici}*/*.gguf') if 'q4_k_m' in p.lower()]
assert len(set(aday)) == 1, f'beklenen tek q4_k_m GGUF, bulunan: {sorted(set(aday))}'
hedef = f'{a.cikti}/model.Q4_K_M.gguf'; shutil.move(aday[0], hedef)
for p in glob.glob(f'{gecici}*'): shutil.rmtree(p, ignore_errors=True)
h = hashlib.sha256()
with open(hedef, 'rb') as f:
    for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
ad_oz = {os.path.basename(f): hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in sorted(glob.glob(f'{a.adaptor}/adapter_*'))}
import subprocess
lc = {d: subprocess.run(['git', '-C', d, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip() for d in glob.glob('llama.cpp') + glob.glob(os.path.expanduser('~/.unsloth/llama.cpp'))}
json.dump(dict(adaptor=a.adaptor, adaptor_ozet=ad_oz, llama_cpp=lc, r=cfg.get('r'), alpha=cfg.get('lora_alpha'), taban=cfg['base_model_name_or_path'], boyut=os.path.getsize(hedef), sha256=h.hexdigest(),
               sure_sn=round(time.time() - T0), surum=dict(unsloth=unsloth.__version__, transformers=transformers.__version__, peft=peft.__version__)),
          open(f'{a.cikti}/donusum.json', 'w'), indent=1)
print('DONUSUM TAMAM', hedef, os.path.getsize(hedef) // 2**20, 'MB', h.hexdigest()[:12], round((time.time() - T0) / 60), 'dk', flush=True)

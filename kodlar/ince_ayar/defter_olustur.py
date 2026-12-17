# BENIOKU: Colab egitim defterlerini uretir (K-37, K-38). Iki model, ayni veri:
#   phi_sigma_lora.ipynb   : Phi-4-mini-instruct -> adaptor modele birlestirilir, GGUF (q4_k_m, ~2,5 GB) olarak Drive'a
#   llama_sigma_lora.ipynb : Llama 3.1 8B Instruct -> ayni yol, birlesik GGUF (q4_k_m, ~4,9 GB) (K-40)
# Kayip yalniz cevap (assistant) kismindan; egitimden once bunu dogrulayan bir kontrol hucresi vardir.
# Kullanim: py -3.13 kodlar\ince_ayar\defter_olustur.py
import json, os

MODELLER = {
    'phi': dict(
        baslik='Phi-4-mini (3,8B)', model_id='unsloth/Phi-4-mini-instruct', sablon=None,   # tokenizer'in kendi sablonu
        kullanici='<|user|>', asistan='<|assistant|>', cikti='phi_sigma', sure='yaklaşık 45–60 dk', gguf=True),
    'llama': dict(
        baslik='Llama 3.1 8B', model_id='unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit', sablon='llama-3.1',
        kullanici='<|start_header_id|>user<|end_header_id|>\\n\\n', asistan='<|start_header_id|>assistant<|end_header_id|>\\n\\n',
        cikti='llama_sigma', sure='yaklaşık 2–3 saat', gguf=True, boyut='~4,9 GB'),   # K-40: Phi ile ayni yol
}

def defter(m):
    H = []
    md = lambda t: H.append(dict(cell_type='markdown', metadata={}, source=t.strip('\n')))
    kod = lambda t: H.append(dict(cell_type='code', metadata={}, execution_count=None, outputs=[], source=t.strip('\n')))
    indir = ('5. GGUF dosyasını Drive\'dan indir (`sigma_lora/' + m['cikti'] + '/gguf/` içindeki `.gguf`, ' + m.get('boyut', '~2,5 GB') + ')'
             if m['gguf'] else f"5. Adaptörü indir: `{m['cikti']}.zip`")
    md(f"""
# Sigma kural üretimi ve onarımı: {m['baslik']} LoRA ince ayarı (K-37, K-38)

**Önce:** Çalışma zamanı → Çalışma zamanı türünü değiştir → **T4 GPU**.

Sırayla çalıştır:
1. Kütüphaneler ve Drive
2. Veri: `egitim.jsonl` ve `dogrulama.jsonl` dosyalarını seç
3. Model ve **maske kontrolü**: "MASKE TAMAM" yazmalı; yazmazsa durup bana çıktıyı ilet
4. Eğitim ({m['sure']}). Oturum koparsa bu hücreyi yeniden çalıştır, kaldığı yerden sürer
{indir}

Eğitim verisinde testte kullanılan kural ve olaylar yoktur (sızıntı denetimli). Ayrıntı: `belgeler/Ince_Ayar_Plani.md`.
""")
    md("""## 1. Kurulum
**GPU'yu bu hücreden ÖNCE seç.** Çalışma zamanı türünü sonradan değiştirmek kurulumu siler. Kurulum 2–4 dk sürer;
sonunda "KURULUM TAMAM" yazmalı.""")
    kod("""
import subprocess, torch
assert torch.cuda.is_available(), 'GPU yok: Calisma zamani > Calisma zamani turunu degistir > T4 GPU, sonra bu hucreyi tekrar calistir'
print('GPU:', torch.cuda.get_device_name(0))
# Unsloth'un Colab icin onerdigi kurulum (torch'u yeniden kurmadan)
!pip install --no-deps bitsandbytes accelerate xformers peft trl triton cut_cross_entropy unsloth_zoo
# Surum sabitleri: Phi egitiminde (2026-11-28) unsloth-zoo 2026.11.12 ile cikan uyumsuzluklar
!pip install sentencepiece protobuf "datasets>=3.4.1" huggingface_hub hf_transfer msgspec json5 structlog tyro "torchao>=0.13.0" "transformers<=5.17.0,>=4.52.4" "trl<=1.15.0,>=0.18.2"
!pip install --no-deps unsloth
import unsloth
print('KURULUM TAMAM, unsloth', unsloth.__version__)
""")
    kod(f"""
from google.colab import drive, files
drive.mount('/content/drive')          # kontrol noktalari Drive'a yazilir
import os, json, glob
CIKTI = '/content/drive/MyDrive/sigma_lora/{m['cikti']}'
os.makedirs(CIKTI, exist_ok=True)
""")
    md("## 2. Veri\nBilgisayarındaki `PROJE_NIHAI/veriler/ince_ayar/` klasöründen **egitim.jsonl** ve **dogrulama.jsonl** dosyalarını seç.")
    kod("""
# Oturum koparsa yeniden yukleme gerekmesin: ilk yuklemede dosyalar Drive'a da kopyalanir (29.11.2026)
import shutil
ADLAR = ['egitim.jsonl', 'dogrulama.jsonl']
DRIVEDA = all(os.path.exists(CIKTI + '/' + a) for a in ADLAR)
if not DRIVEDA: yuklenen = files.upload()
for a in ADLAR: shutil.copy(CIKTI + '/' + a, a) if DRIVEDA else shutil.copy(a, CIKTI + '/' + a)
print('VERI HAZIR, Drive kopyasindan:', DRIVEDA)
""")
    md("## 3. Model ve maske kontrolü")
    sablon = (f"from unsloth.chat_templates import get_chat_template\ntokenizer = get_chat_template(tokenizer, chat_template='{m['sablon']}')"
              if m['sablon'] else "# modelin kendi sohbet sablonu kullanilir (Ollama'daki sablonla ayni bicim)")
    kod(f"""
from unsloth import FastLanguageModel
import torch
MAKS = 4096
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name='{m['model_id']}', max_seq_length=MAKS, load_in_4bit=True, dtype=None)
model = FastLanguageModel.get_peft_model(
    model, r=16, lora_alpha=16, lora_dropout=0, bias='none',
    target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'],
    use_gradient_checkpointing='unsloth', random_state=20261128)
{sablon}
""")
    kod("""
from datasets import Dataset
def oku(ad):
    satir = [json.loads(l) for l in open(ad, encoding='utf-8')]
    metin = [tokenizer.apply_chat_template(o['messages'], tokenize=False, add_generation_prompt=False) for o in satir]
    uzun = [len(tokenizer(m).input_ids) for m in metin]
    tut = [m for m, n in zip(metin, uzun) if n <= MAKS]
    print(ad, 'ornek', len(metin), '| token ort/max', sum(uzun)//len(uzun), max(uzun), '| atilan (>MAKS)', len(metin) - len(tut))
    return Dataset.from_dict({'text': tut}), satir
egitim, egitim_ham = oku('egitim.jsonl')
dogrulama, _ = oku('dogrulama.jsonl')
print(egitim[0]['text'][:400])
""")
    kod(f"""
from trl import SFTTrainer, SFTConfig
from unsloth.chat_templates import train_on_responses_only
trainer = SFTTrainer(
    model=model, tokenizer=tokenizer, train_dataset=egitim, eval_dataset=dogrulama,
    args=SFTConfig(
        dataset_text_field='text', max_seq_length=MAKS, packing=False,
        per_device_train_batch_size=2, gradient_accumulation_steps=4,
        num_train_epochs=2, learning_rate=2e-4, warmup_steps=10, lr_scheduler_type='linear',
        optim='adamw_8bit', weight_decay=0.01, seed=20261128,
        logging_steps=10, eval_strategy='steps', eval_steps=50,
        save_strategy='steps', save_steps=50, save_total_limit=3,
        load_best_model_at_end=True, metric_for_best_model='eval_loss', greater_is_better=False,
        output_dir=CIKTI, report_to='none'))
trainer = train_on_responses_only(trainer, instruction_part='{m['kullanici']}', response_part='{m['asistan']}')

# MASKE KONTROLU: kayba giren (maskelenmemis) tokenlar yalniz asistan cevabi olmali.
ornek = trainer.train_dataset[0]
acik = [t for t, e in zip(ornek['input_ids'], ornek['labels']) if e != -100]
cevap_kismi = tokenizer.decode(acik)
print('--- kayba giren kisim (ilk 500) ---'); print(cevap_kismi[:500])
bekl = [o for o in egitim_ham if o['messages'][2]['content'][:60] in cevap_kismi]
assert acik and len(acik) < len(ornek['input_ids']) * 0.9, 'maske hatali: kayba neredeyse tum metin giriyor'
assert 'Available log fields' not in cevap_kismi and 'Current rule:' not in cevap_kismi, 'maske hatali: soru metni kayba giriyor'
print('MASKE TAMAM')
""")
    md("## 4. Eğitim\nKayıp yalnız modelin cevabı üzerinden hesaplanır. En iyi kontrol noktası, eğitimde görülmeyen kuralların kaybına (eval_loss) göre seçilir.")
    kod("""
son = sorted(glob.glob(CIKTI + '/checkpoint-*'), key=lambda p: int(p.rsplit('-', 1)[1]))
istatistik = trainer.train(resume_from_checkpoint=son[-1] if son else None)
print(istatistik)
print('dogrulama:', trainer.evaluate())
""")
    md("## 5. Hızlı kontrol ve dışa aktarma")
    kod("""
FastLanguageModel.for_inference(model)
o = json.loads(open('dogrulama.jsonl', encoding='utf-8').readline())
girdi = tokenizer.apply_chat_template(o['messages'][:2], tokenize=True, add_generation_prompt=True, return_tensors='pt').to('cuda')
cikti = model.generate(input_ids=girdi, max_new_tokens=600, temperature=0.7, do_sample=True)
print(tokenizer.decode(cikti[0][girdi.shape[1]:], skip_special_tokens=True))
print('--- beklenen ---'); print(o['messages'][2]['content'])
""")
    ad = m['cikti']
    if m['gguf']:
        kod(f"""
# Adaptor modele birlestirilir ve q4_k_m GGUF olarak Drive'a yazilir (llama.cpp derlenir, ~10-20 dk).
model.save_pretrained('{ad}_lora'); tokenizer.save_pretrained('{ad}_lora')
!cp -r {ad}_lora $CIKTI/
model.save_pretrained_gguf('{ad}_gguf', tokenizer, quantization_method='q4_k_m')
# Unsloth .gguf dosyasini '{ad}_gguf_gguf/' altina yazar ('{ad}_gguf/' birlesik safetensors; kopyalanmaz)
!mkdir -p $CIKTI/gguf && cp {ad}_gguf_gguf/*.gguf $CIKTI/gguf/ && (cp {ad}_gguf_gguf/Modelfile $CIKTI/gguf/ || true)
!ls -la $CIKTI/gguf
print('Drive > sigma_lora/{ad}/gguf icindeki .gguf dosyasini indir ve PROJE_NIHAI/modeller/ altina koy.')
""")
    else:
        kod(f"""
model.save_pretrained('{ad}_lora'); tokenizer.save_pretrained('{ad}_lora')
!cp -r {ad}_lora $CIKTI/
!zip -r {ad}.zip {ad}_lora
files.download('{ad}.zip')       # ~150-200 MB; PROJE_NIHAI/modeller/ altina ac
""")
        md("### Yedek (yalnız istenirse)\nOllama adaptörü kabul etmezse bu hücreyi çalıştır: birleşik GGUF (~4,9 GB) Drive'a yazılır.")
        kod(f"""
model.save_pretrained_gguf('{ad}_gguf', tokenizer, quantization_method='q4_k_m')
!cp -r {ad}_gguf $CIKTI/
""")
    nb = dict(nbformat=4, nbformat_minor=5, cells=H,
              metadata=dict(accelerator='GPU', colab=dict(provenance=[], gpuType='T4'),
                            kernelspec=dict(name='python3', display_name='Python 3'), language_info=dict(name='python')))
    for c in nb['cells']:
        c['source'] = [l + '\n' for l in c['source'].split('\n')]
        c['source'][-1] = c['source'][-1].rstrip('\n')
    return nb

klasor = os.path.dirname(os.path.abspath(__file__))
for k, m in MODELLER.items():
    yol = os.path.join(klasor, f"{m['cikti']}_lora.ipynb")
    json.dump(defter(m), open(yol, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('->', yol)

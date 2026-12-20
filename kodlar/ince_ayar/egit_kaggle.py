# BENIOKU: Tek bir egitim setiyle Llama 3.1 8B QLoRA egitimi (K-53). Ayarlar llama_sigma_lora.ipynb (K-40) ile ayni; yalniz set ve rank degisir.
# Kaggle defteri her karta bir surec acar. Kullanim: python egit_kaggle.py --set v1_boyu --rank 16 --cikti /kaggle/working/lora [--deneme]
import argparse, glob, json, os, time
ap = argparse.ArgumentParser(); ap.add_argument('--set', required=True); ap.add_argument('--rank', type=int, default=16); ap.add_argument('--cikti', required=True)
ap.add_argument('--veri', default='.'); ap.add_argument('--deneme', action='store_true'); a = ap.parse_args()
AD = a.set if a.rank == 16 else f'{a.set}_r{a.rank}'; CIKTI = f'{a.cikti}/{AD}'; MAKS = 4096; T0 = time.time()
if os.path.exists(f'{CIKTI}/bitti.json'): print(AD, 'zaten bitmis'); raise SystemExit
os.makedirs(CIKTI, exist_ok=True)
from unsloth import FastLanguageModel
from unsloth.chat_templates import get_chat_template, train_on_responses_only
import torch, unsloth, trl, transformers
from datasets import Dataset
from trl import SFTTrainer, SFTConfig
model, tokenizer = FastLanguageModel.from_pretrained(model_name='unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit', max_seq_length=MAKS, load_in_4bit=True, dtype=None)
model = FastLanguageModel.get_peft_model(model, r=a.rank, lora_alpha=a.rank, lora_dropout=0, bias='none',
    target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'], use_gradient_checkpointing='unsloth', random_state=20261128)
tokenizer = get_chat_template(tokenizer, chat_template='llama-3.1')
S = json.load(open(f'{a.veri}/setler.json', encoding='utf-8'))[a.set]; atilan = {}
def oku(b):
    O = {o['id']: o for o in map(json.loads, open(f'{a.veri}/{b}.jsonl', encoding='utf-8'))}
    metin = [tokenizer.apply_chat_template(O[i]['messages'], tokenize=False, add_generation_prompt=False) for i in S[b]]
    uzun = [len(tokenizer(m).input_ids) for m in metin]; tut = [m for m, n in zip(metin, uzun) if n <= MAKS]; atilan[b] = [i for i, n in zip(S[b], uzun) if n > MAKS]
    print(AD, b, 'ornek', len(metin), '| token ort/max', sum(uzun) // len(uzun), max(uzun), '| atilan', len(atilan[b]), flush=True)
    return Dataset.from_dict({'text': tut[:16] if a.deneme else tut})
egitim, dogrulama = oku('egitim'), oku('dogrulama')
ek = dict(max_steps=4, eval_steps=2, save_steps=2, logging_steps=1) if a.deneme else dict(num_train_epochs=2, eval_steps=50, save_steps=50, logging_steps=10)
trainer = SFTTrainer(model=model, tokenizer=tokenizer, train_dataset=egitim, eval_dataset=dogrulama, args=SFTConfig(
    dataset_text_field='text', max_seq_length=MAKS, packing=False, per_device_train_batch_size=2, gradient_accumulation_steps=4,
    learning_rate=2e-4, warmup_steps=10, lr_scheduler_type='linear', optim='adamw_8bit', weight_decay=0.01, seed=20261128,
    eval_strategy='steps', save_strategy='steps', save_total_limit=2, load_best_model_at_end=True, metric_for_best_model='eval_loss', greater_is_better=False,
    output_dir=CIKTI, report_to='none', **ek))
trainer = train_on_responses_only(trainer, instruction_part='<|start_header_id|>user<|end_header_id|>\n\n', response_part='<|start_header_id|>assistant<|end_header_id|>\n\n')
for o in [trainer.train_dataset[i] for i in range(min(8, len(trainer.train_dataset)))]:     # maske: kayba yalniz cevap girer
    acik = [t for t, e in zip(o['input_ids'], o['labels']) if e != -100]; m = tokenizer.decode(acik)
    assert acik and len(acik) < len(o['input_ids']) * 0.9 and 'Available log fields' not in m and 'Current rule:' not in m, 'maske hatali'
print(AD, 'MASKE TAMAM', flush=True)
son = sorted(glob.glob(CIKTI + '/checkpoint-*'), key=lambda p: int(p.rsplit('-', 1)[1])); son = [p for p in son if os.path.exists(p + '/trainer_state.json')]
r = trainer.train(resume_from_checkpoint=son[-1] if son else None)
model.save_pretrained(f'{CIKTI}/adaptor'); tokenizer.save_pretrained(f'{CIKTI}/adaptor')
json.dump(dict(set=a.set, rank=a.rank, deneme=a.deneme, ornek=len(egitim), dogrulama=len(dogrulama), atilan=atilan, adim=r.global_step, en_iyi=trainer.state.best_model_checkpoint, en_iyi_kayip=trainer.state.best_metric,
    kayip=trainer.state.log_history, sure_sn=round(time.time() - T0), surdurulen=bool(son), surum=dict(unsloth=unsloth.__version__, trl=trl.__version__, transformers=transformers.__version__, torch=torch.__version__)), open(f'{CIKTI}/bitti.json', 'w'), indent=1)
print(AD, 'BITTI', round((time.time() - T0) / 60), 'dk | en iyi eval_loss', trainer.state.best_metric, flush=True)

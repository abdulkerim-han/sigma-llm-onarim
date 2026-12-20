# BENIOKU: K-56 analizi (yeni olay kategorileri: Registry, Network, File, Service; bes model). Yontem K-56 ve K-56 ekinde, model ciktisi
# gorulmeden yazildi: BETIMSEL; anlamlilik testi ve Holm yok. A (gecersiz duzeltme = baslangic kurali, gecersiz uretim = 0) birincil, B (gecersiz = 0) ek;
# "yalniz gecerli" ortalamasi tek basina verilmez. Kural duzeyinde: once gorevin tekrarlari, sonra kuralin gorevleri, sonra kurallar arasi.
# LoRA - taban farki (Llama-LoRA - Llama, Phi-LoRA - Phi) kural duzeyinde, %95 bootstrap GA (tohum 20261114) yalniz aralik olarak verilir.
# Logsource'u kuralin olay kimligine bakmayan gecerli cikti sayisi ayrica verilir (K-56 eki). S1'de aday secimi gelistirme F1'iyle (K-56 eki).
# K-56 eki 3: Gemma 141 kayda ulasmazsa raporlanmaz (dort model). Kaynak: her model icin sonuclar_loglar altindaki en uzun `kategori_<model>/kayit.jsonl` (Colab yedegi: llama, llama-lora; Kaggle notebooke8f46f69e8: phi, phi-lora, gemma).
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\istatistik_k56.py > sonuclar_loglar\istatistik_k56.txt
import collections, glob, json, os, sys
import numpy as np, yaml
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, 'kodlar/yeni_kategori')
import kategori_ortak as KO

MODEL = {'llama': 'llama3.1:8b', 'llama-lora': 'llama3.1-sigma', 'phi': 'phi4-mini', 'phi-lora': 'phi4-mini-sigma', 'gemma': 'gemma3:4b'}
AD = {'llama': 'Llama 3.1 8B', 'llama-lora': 'Llama-LoRA', 'phi': 'Phi-4-mini', 'phi-lora': 'Phi-LoRA', 'gemma': 'Gemma 3 4B'}
BEKLENEN = 141
KOD = {k: v['kod'] for k, v in KO.KURALLAR.items()}
TOHUM, B = 20261114, 10000
oku = lambda p: [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]

V, KAYNAK = {}, {}
for m in MODEL:
    aday = [p for p in glob.glob(f'sonuclar_loglar/**/kategori_{m}/kayit.jsonl', recursive=True)]
    if aday:
        p = max(aday, key=lambda p: sum(1 for _ in open(p, encoding='utf-8')))
        V[m], KAYNAK[m] = oku(p), p
print('kaynaklar:', {m: (KAYNAK.get(m), len(V.get(m, []))) for m in MODEL})
eksik = {m: len(V.get(m, [])) for m in MODEL if len(V.get(m, [])) != BEKLENEN}
# K-56 eki 3 (20.12.2026, Gemma sonuclari gorulmeden): Gemma (betimsel, LoRA cifti yok) eksikse raporlanmaz; dort modelin tamligi zorunlu.
if 'gemma' in eksik:
    print(f"NOT: Gemma 3 4B eksik ({eksik.pop('gemma')}/{BEKLENEN}); K-56 eki 3'e gore raporlanmaz.")
    for d in (MODEL, AD, V, KAYNAK): d.pop('gemma', None)
assert not eksik, f'Eksik model ya da kayit: {eksik}. Analiz Llama, Llama-LoRA, Phi, Phi-LoRA 141 kaydi tamken yapilir.'
for m, R in V.items():
    assert {r['model'] for r in R} == {MODEL[m]}, (m, {r['model'] for r in R})
    assert len({(r['is_id'], r['kosul'], r['tekrar']) for r in R}) == BEKLENEN, f'{m}: yinelenen deneme'
isler = {m: sorted({(r['is_id'], r['kosul'], r['tekrar']) for r in R}) for m, R in V.items()}
assert len({tuple(v) for v in isler.values()}) == 1, 'modellerin deneme kumeleri farkli'

destek = {}
for R in V.values():
    for r in R:
        for t in (r.get('test'), (r.get('baslangic_olcum') or r.get('baslangic') or {}).get('test') if isinstance(r.get('baslangic'), dict) else None):
            if t:
                assert destek.setdefault(r['kural_id'], t['TP'] + t['FN']) == t['TP'] + t['FN'], r['kural_id']
print('test destegi:', {KOD[k]: v for k, v in destek.items()})

def f1(t):
    tp, fp, fn = t
    return 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 0.0
ucl = lambda t: (t['TP'], t['FP'], t['FN'])

def baslangic_test(r):
    b = r.get('baslangic')
    return ucl(b['test']) if isinstance(b, dict) and b.get('test') else None

def sayim(r, kip):
    if kip == 'S':
        return baslangic_test(r)
    if r['gecerli'] and r.get('test'):
        return ucl(r['test'])
    if kip == 'A' and r['gorev'] == 'duzeltme':
        return baslangic_test(r)
    return 0, 0, destek[r['kural_id']]

def kural_f1(R, sec, kip):
    gorev = collections.defaultdict(list)
    for r in R:
        if not sec(r) or not destek.get(r['kural_id']):
            continue
        s = sayim(r, kip)
        if s is not None:
            gorev[r['kural_id'], r['is_id']].append(f1(s))
    kural = collections.defaultdict(list)
    for (k, _), v in gorev.items():
        kural[k].append(np.mean(v))
    return {k: float(np.mean(v)) for k, v in kural.items()}

def ls_uyumlu(r):
    metin = r.get('kural') or ''
    cikti, _ = KO.logsource_olaylari(metin)
    ref, _ = KO.logsource_olaylari(yaml.safe_dump({'logsource': KO.KURALLAR[r['kural_id']]['logsource']}))
    return bool(cikti & ref)

GRUP = [('gercek_hata', ('amac', 'geri_bildirim')), ('kontrollu_bozma', ('amac', 'geri_bildirim')), ('uretim', ('aciklama', 'ornekli', 'dongu'))]
cikti = {'kaynak': KAYNAK, 'destek': destek}
F = {}
print('\n' + '#' * 100 + '\n# K-56: yeni olay kategorileri (betimsel; 3 tekrar). LoRA modelleri yalniz process_creation ile egitildi.\n' + '#' * 100)
print(f'\n{"model":12}{"grup/kosul":30}{"gecerli":>9}{"ls uyumsuz":>11}{"basl.":>7}{"makroA":>8}{"kazancA":>9}{"makroB":>8}{"kotulesen":>10}')
for tg, koslar in GRUP:
    for kos in koslar:
        for m in MODEL:
            sec = lambda r, tg=tg, kos=kos: r['tur_grubu'] == tg and r['kosul'] == kos
            rs = [r for r in V[m] if sec(r)]
            for kip in ('A', 'B', 'S') if tg != 'uretim' else ('A', 'B'):
                F[m, tg, kos, kip] = kural_f1(V[m], sec, kip)
            A = F[m, tg, kos, 'A']; S_ = F.get((m, tg, kos, 'S'), {})
            o = dict(deneme=len(rs), gecerli=sum(r['gecerli'] for r in rs), ls_uyumsuz=sum(1 for r in rs if r['gecerli'] and not ls_uyumlu(r)),
                     n_kural=len(A), makroA=float(np.mean(list(A.values()))) if A else None,
                     makroB=float(np.mean(list(F[m, tg, kos, 'B'].values()))) if F[m, tg, kos, 'B'] else None,
                     makroS=float(np.mean(list(S_.values()))) if S_ else None,
                     kotulesen=sum(A[k] < S_[k] - 1e-12 for k in A) if S_ else None)
            o['kazancA'] = o['makroA'] - o['makroS'] if S_ else None
            cikti.setdefault('olcutler', {})[f'{m}|{tg}|{kos}'] = o
            fmt = lambda x: '   -  ' if x is None else f'{x:6.3f}'
            print(f'{AD[m]:12}{tg + "/" + kos:30}{o["gecerli"]:>4}/{o["deneme"]:<4}{o["ls_uyumsuz"]:>11} {fmt(o["makroS"])}{o["makroA"]:8.3f}'
                  f'{"" if o["kazancA"] is None else f"{o["kazancA"]:+9.3f}":>9}{o["makroB"]:8.3f}{"" if o["kotulesen"] is None else f"{o["kotulesen"]}/{o["n_kural"]}":>10}')
        print()

print('=== KURAL DUZEYINDE A-F1 (betimsel; destek = test hedef sayisi) ===')
for tg, koslar in GRUP:
    for kos in koslar:
        print(f'  {tg}/{kos}')
        kurallar = sorted({k for m in MODEL for k in F[m, tg, kos, 'A']}, key=lambda k: KOD[k])
        bas = '    ' + 'kural'.ljust(8) + 'destek'.rjust(7) + ('basl.'.rjust(8) if tg != 'uretim' else '') + ''.join(AD[m].rjust(13) for m in MODEL)
        print(bas)
        for k in kurallar:
            s = F['llama', tg, kos, 'S'].get(k) if tg != 'uretim' else None
            print('    ' + KOD[k].ljust(8) + str(destek[k]).rjust(7) + (f'{s:8.3f}' if s is not None else ('    -   ' if tg != 'uretim' else ''))
                  + ''.join((f'{F[m, tg, kos, "A"][k]:13.3f}' if k in F[m, tg, kos, 'A'] else '-'.rjust(13)) for m in MODEL))
            cikti.setdefault('kural', {})[f'{tg}|{kos}|{KOD[k]}'] = {m: F[m, tg, kos, 'A'].get(k) for m in MODEL} | {'baslangic': s, 'destek': destek[k]}

print('\n=== LoRA - TABAN (kural duzeyinde, A; %95 bootstrap GA yalniz aralik olarak, yorumlanmaz; test yok) ===')
for tg, koslar in GRUP:
    for kos in koslar:
        for lo, ta in (('llama-lora', 'llama'), ('phi-lora', 'phi')):
            a, b = F[ta, tg, kos, 'A'], F[lo, tg, kos, 'A']
            ortak = sorted(set(a) & set(b)); f = np.array([b[k] - a[k] for k in ortak])
            bs = f[np.random.default_rng(TOHUM).integers(0, len(f), (B, len(f)))].mean(1); alt, ust = np.percentile(bs, [2.5, 97.5])
            x = dict(n=len(f), taban=float(np.mean([a[k] for k in ortak])), lora=float(np.mean([b[k] for k in ortak])), fark=float(f.mean()), alt=float(alt), ust=float(ust),
                     iyi=int((f > 1e-12).sum()), kotu=int((f < -1e-12).sum()))
            cikti.setdefault('lora_taban', {})[f'{lo}-{ta}|{tg}|{kos}'] = x
            print(f'  {AD[lo] + " - " + AD[ta]:26}{tg + "/" + kos:30} n={x["n"]} {x["taban"]:.3f}->{x["lora"]:.3f} fark={x["fark"]:+.3f} '
                  f'[{x["alt"]:+.3f}; {x["ust"]:+.3f}] iyi/kotu={x["iyi"]}/{x["kotu"]}')
json.dump(cikti, open('sonuclar_loglar/istatistik_k56.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
print('\n-> sonuclar_loglar/istatistik_k56.json')

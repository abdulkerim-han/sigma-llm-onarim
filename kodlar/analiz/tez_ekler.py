# Tez Ekleri (belgeler/tez/12_Ekler.md) bu betikle uretilir; elle yazilan sayi yoktur.
# Kaynaklar: belgeler/Tekrarlanabilirlik.md (tablolar), veriler/kahin/gorevler.json + veriler/sigmahq/*.yml (17 kural metni),
# sonuclar_loglar/istatistik_K44.txt ve istatistik_grup2_3b.txt (denetlenmis: D-8, D-16), K-53 donusum kayitlari.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\tez_ekler.py
import glob, hashlib, json, os, re

CIKTI = 'belgeler/tez/12_Ekler.md'
DEPO = 'https://github.com/abdulkerim-han/sigma-llm-onarim'
tek = open('belgeler/Tekrarlanabilirlik.md', encoding='utf-8').read()

# 17 kural: Tekrarlanabilirlik.md tablosundaki sira ve ozetler
kural_satir = re.findall(r'^\| `([a-z0-9_]+)` \| ([0-9a-f-]{36}) \| (\S+) \| `([0-9a-f]{16})` \| (\S+) \|$', tek, re.M)
assert len(kural_satir) == 17, len(kural_satir)
metin = {}
for g in json.load(open('veriler/kahin/gorevler.json', encoding='utf-8')):
    metin.setdefault(g['kural_id'], g['orijinal_yaml'])
for f in glob.glob('veriler/sigmahq/*.yml'):
    metin[os.path.basename(f)[:-4]] = open(f, encoding='utf-8').read()
for k, _, _, ozet, _ in kural_satir:
    assert hashlib.sha256(metin[k].encode('utf-8')).hexdigest()[:16] == ozet, k

# mikro-F1 (A): denetlenmis cikti satirlarindan
def satirlar(yol, desen):
    return [m.groups() for m in re.finditer(desen, open(yol, encoding='utf-8').read(), re.M)]
k44 = satirlar('sonuclar_loglar/istatistik_K44.txt',
               r'^(Llama|Phi|Gemma|Phi-LoRA|Llama-LoRA)\s+(\S+)\s+(\d+/\d+)\s+([\d.]+)\s+([\d.]+)\s+(?:[\d.]+|-)\s+\(\d+\)\s+([\d.]+)\s+([\d.]+)\s+(?:[\d.]+|-)$')
blok2 = open('sonuclar_loglar/istatistik_grup2_3b.txt', encoding='utf-8').read()
blok2 = blok2[blok2.index('# 2. TEST GRUBU'):blok2.index('=== BIRINCIL')]
g2 = [m.groups() for m in re.finditer(r'^(Llama|Phi|Gemma|Phi-LoRA|Llama-LoRA)\s+(amac|geri_bildirim)\s+(\d+/\d+)\s+[\d.]+\s+([\d.]+)\s+[+-][\d.]+\s+[\d.]+\s+\S+\s+([\d.]+)\s+\d+$', blok2, re.M)]
assert len(k44) == 35 and len(g2) == 10, (len(k44), len(g2))

def kesit(yol, bas, son):
    s = open(yol, encoding='utf-8').read(); i = s.index(bas); j = s.index(son, i + len(bas))
    return s[i:j].rstrip()

# K-53 GGUF ozetleri (analizde kullanilan oturumlar)
gguf = {}
for klasor in ('kaggle_k53_20261219', 'kaggle_k53_ablasyon_20261220'):
    for f in sorted(glob.glob(f'sonuclar_loglar/{klasor}/olcum/donusum/*.json')):
        ad = re.sub(r'_\d+\.json$', '', os.path.basename(f))
        gguf.setdefault(ad, set()).add(json.load(open(f, encoding='utf-8'))['sha256'][:12])

tr = lambda x: x.replace('.', ',')
c = []
c += ['# Ekler (Appendices)', '',
      '<!-- Bu dosya kodlar/analiz/tez_ekler.py ile uretilir; elle degistirmeyin. -->', '',
      '## Ek A. Tekrarlanabilirlik bilgileri', '',
      f'Kod, veri hazırlama ve analiz betikleri, karar kaydı (`belgeler/KARARLAR.md`) ve denetim betikleri {DEPO} adresindeki depodadır.',
      'Bütün tablolar deneme kayıtlarından betiklerle üretilir; denetim betikleri her sayıyı kayıtlardan bağımsız olarak yeniden hesaplar.', '',
      '| Öğe | Değer |', '|---|---|',
      '| Olay kaynağı | Splunk Attack Data, Sysmon Event ID 1; havuz özeti `3807bf1dd02adcc2…` (depo commit\'i kaydedilmedi) |',
      '| Veri bölmesi | kaynak dosya düzeyinde %60/%20/%20, tohum 42; davranış = (bölüm, Image, CommandLine) |',
      '| SigmaHQ (eğitim kuralları) | commit `ddf1d4f87fd283513ac1dbf7e178c8a4064047df` |',
      '| SigmaHQ (3b ve K-53 geçmiş taraması) | HEAD `f4a212d3…` (K-50) |',
      '| Yazılım | Python 3.13, pySigma 2.0.1, pySigma-backend-sqlite 2.1.1, sigma-cli 3.1.0; Ollama 0.40.22 (Kaggle ve Colab kayıtlarında; yerel ortamda 15.12.2026\'da okundu, Kasım koşularının tarihinde kaydedilmemişti) |',
      '| Üretim ayarları | sıcaklık 0,7; bağlam 8.192; en fazla 1.500 belirteç; 3 tekrar; deneme tohumu `sha1(iş|tekrar)` ilk 8 onaltılık hane |',
      '| İnce ayar | QLoRA, r = 16, alpha = 16, 2 epok, lr 2·10⁻⁴, tohum 20261128; Kasım: Colab T4; K-53: Kaggle T4 x2, Unsloth 2026.12.10 |',
      '| İstatistik | kesin Wilcoxon, Holm (aile içinde), yüzdelik bootstrap B = 10.000, numpy `default_rng(20261114)` |', '',
      '**Tablo A.1. Model özetleri**', '', '| Model | Özet |', '|---|---|']
for m, oz in (('llama3.1:8b', '46e0c10c039e'), ('phi4-mini', '78fad5d182a7'), ('gemma3:1b', '97558784bdc9'),
              ('gemma3:4b', '68ceab7e468a'), ('gemma3:12b', 'b92b218582c5'), ('llama3.1-sigma (sentetik Llama-LoRA)', '22c4d086e5d2'),
              ('phi4-mini-sigma (sentetik Phi-LoRA)', '9ee5de82658f')):
    c.append(f'| `{m}` | Ollama `{oz}` |')
for ad in sorted(gguf):
    c.append(f'| K-53 `{ad}` | GGUF sha256 ' + ', '.join(f'`{x}…`' for x in sorted(gguf[ad])) + ' |')
cok = [a for a in gguf if len(gguf[a]) > 1]
c += ['', ('Birden çok özeti olan satır, modelin iki ölçüm oturumunda ayrı ayrı dönüştürüldüğünü gösterir. ' if cok else
           'İki oturumda dönüştürülen modellerin (ör. `bozmasiz`, `yalniz_duzeltme`) özetleri iki oturumda aynıdır. ') +
      '`tam_r8` ölçümü tamamlanmadığı için raporlanmadı.', '']

c += ['## Ek B. Test kurallarının tam metinleri', '',
      'Ana deneyde kullanılan 17 SigmaHQ kuralı (13.11.2026 metinleri). "Özet", YAML metninin SHA-256 değerinin ilk 16 hanesidir; "commit ile aynı",',
      'tespit bloğunun eğitim kurallarının alındığı SigmaHQ commit\'iyle aynı olup olmadığını gösterir.', '',
      '**Tablo B.1. Test kuralları**', '', '| Kural | Sigma kimliği | Son değişiklik | Özet | Commit ile aynı |', '|---|---|---|---|---|']
for k, sid, tarih, oz, ayni in kural_satir:
    c.append(f'| `{k}` | `{sid}` | {tarih} | `{oz}` | {ayni} |')
c += ['', '`reg_dumping_sensitive_hives` depoda 13.11.2026\'da güncellendi; ölçümler kullanılan (eski) sürümle yapıldı.', '']
for i, (k, *_r) in enumerate(kural_satir, 1):
    c += [f'### B.{i} `{k}`', '', '```yaml', metin[k].rstrip(), '```', '']

c += ['## Ek C. Mikro-F1', '',
      'Mikro-F1, bir grubun bütün denemelerindeki TP, FP ve FN toplamlarından hesaplanır; olayı çok olan kurallar (ör. 89 hedefli',
      '`csc_susp_dynamic_compilation`) sonucu baskılar. Bu yüzden birincil ölçüt makro-F1\'dir (Bölüm 3.6). Ölçüt A ve B tanımları makro-F1\'deki gibidir.', '',
      '**Tablo C.1. 1. grup, 3a ve üretim: makro-F1 ve mikro-F1 (A ve B)**', '',
      '| Model | Grup / koşul | Geçerli | Makro A | Makro B | Mikro A | Mikro B |', '|---|---|---:|---:|---:|---:|---:|']
ad_grup = {'kontrollu_bozma': '1. grup', 'gercek_hata': '3a', 'uretim': 'üretim'}
for m, gk, gec, ma, mb, mia, mib in k44:
    g, k = gk.split('/')
    c.append(f'| {m} | {ad_grup[g]} / {k.replace("_", " ")} | {gec} | {tr(ma)} | {tr(mb)} | {tr(mia)} | {tr(mib)} |')
c += ['', '**Tablo C.2. 2. grup: makro-F1 ve mikro-F1 (A)**', '', '| Model | Koşul | Geçerli | Makro A | Mikro A |', '|---|---|---:|---:|---:|']
for m, k, gec, ma, mia in g2:
    c.append(f'| {m} | {k.replace("_", " ")} | {gec} | {tr(ma)} | {tr(mia)} |')
c += ['', 'Kaynak: `istatistik_K44.txt` (D-8) ve `istatistik_grup2_3b.txt` (D-16). 1. grup, 3a ve üretim yerel ölçümdür.', '']

c += ['## Ek D. Ek test aileleri (K-44)', '',
      'Bölüm 7.2\'deki LoRA − taban ailesi dışındaki K-44 aileleri: (a) taban modellerde koşul, (b) taban modeller arası, (d) LoRA modellerinde',
      'koşul; birincil ölçüt A, her aile kendi içinde Holm ile düzeltilmiştir. Satır biçimi: karşılaştırma, kural sayısı, ortalamalar, fark',
      've %95 bootstrap GA, sıfır olmayan fark sayısı, r, kesin Wilcoxon p, işaret testi p ve Holm p. Ana iddialar bu ailelere dayanmaz.', '',
      '**D.1. 1. grup, 3a ve üretim (`istatistik_K44.txt`)**', '', '```text']
s = kesit('sonuclar_loglar/istatistik_K44.txt', '-- a) Taban modeller: kosul (12 test)', '=== UCTAN UCA')
s = re.sub(r'\n-- c\) LoRA - taban.*?(?=\n-- d\))', '', s, flags=re.S)
c += [s, '```', '', '**D.2. 2. grup (`istatistik_grup2_3b.txt`)**', '', '```text']
s2 = open('sonuclar_loglar/istatistik_grup2_3b.txt', encoding='utf-8').read()
i = s2.index('-- ek a) taban modellerde kosul'); j = s2.index('\n===', i)
c += [s2[i:j].rstrip(), '```', '']

open(CIKTI, 'w', encoding='utf-8').write('\n'.join(c) + '\n')
print(CIKTI, len(c), 'satir;', len(kural_satir), 'kural;', len(k44) + len(g2), 'mikro satiri;', len(gguf), 'GGUF')

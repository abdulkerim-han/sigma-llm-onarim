# BENIOKU: Kaggle olcum kosusunun (K-47 ikinci eki, defter notebook4c426e6959 surum 2) denetimi.
# Ham kayit.jsonl dosyalarindan bagimsiz sayim; kosunun kendi ozet.json degerleriyle karsilastirir.
# Kural, istem ya da komut metni yazdirmaz (Defender).
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\denetim\denetim_kaggle_olcum.py > sonuclar_loglar\denetim_kaggle_olcum.txt
import collections, json, glob, os, sys
sys.stdout.reconfigure(encoding='utf-8')
K = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/yeni_deney_colab_'
G2 = json.load(open('veriler/kahin/gorevler_gorulmeyen.json', encoding='utf-8'))
G3 = json.load(open('veriler/kahin/gorevler_gercek_gecmis.json', encoding='utf-8'))
MODEL = {'llama': 'llama3.1:8b', 'gemma': 'gemma3:4b', 'phi': 'phi4-mini', 'llama-lora': 'llama3.1-sigma', 'phi-lora': 'phi4-mini-sigma'}
hata = []
def kontrol(kosul, mesaj):
    print(('  TAMAM  ' if kosul else '  HATA   ') + mesaj)
    if not kosul:
        hata.append(mesaj)

def oku(is_):
    return [json.loads(l) for l in open(K + is_ + '/kayit.jsonl', encoding='utf-8')]

def f1(t):
    return 2 * t['TP'] / (2 * t['TP'] + t['FP'] + t['FN']) if t['TP'] + t['FP'] + t['FN'] else None

tohumlar = collections.defaultdict(set)
ozet_tablo = {}
for m, ad in MODEL.items():
    for son, gorev, beklenen, grup in (('', G2, 492, 'gorulmeyen_bozma'), ('-g3', G3, 108, 'gercek_gecmis')):
        is_ = m + son
        print(f'\n=== {is_} ===')
        R = oku(is_)
        anahtar = [(r['is_id'], r['kosul'], r['tekrar']) for r in R]
        kontrol(len(R) == beklenen, f'kayit sayisi {len(R)} (beklenen {beklenen})')
        kontrol(len(set(anahtar)) == len(R), f'benzersiz (gorev, kosul, tekrar) {len(set(anahtar))}')
        kontrol({r['model'] for r in R} == {ad}, f'model alani {sorted({r["model"] for r in R})}')
        kontrol({r['tur_grubu'] for r in R} == {grup}, f'tur_grubu {sorted({r["tur_grubu"] for r in R})}')
        kontrol({r['gorev'] for r in R} == {'duzeltme'}, 'yalniz duzeltme gorevi')
        kontrol({r['is_id'] for r in R} == {g['gorev_id'] for g in gorev}, f'gorev kumesi gorev dosyasiyla ayni ({len({r["is_id"] for r in R})} gorev)')
        sayac = collections.Counter((r['kosul'], r['tekrar']) for r in R)
        kontrol(set(sayac.values()) == {len(gorev)} and len(sayac) == 6, f'her kosul x tekrar icin {len(gorev)} kayit: {dict(sorted(sayac.items()))}')
        for r in R:
            tohumlar[r['is_id'], r['kosul'], r['tekrar']].add(r['tohum'])
        # gecerli ciktilarda test sayilari var mi, gecersizde F1 hesaplanmamis mi
        kontrol(all(r.get('test') for r in R if r['gecerli']), 'her gecerli ciktida test sayimi var')
        kontrol(all(r['baslangic'] and r['baslangic'].get('test') for r in R), 'her kayitta baslangic kuralinin test sayimi var')
        kontrol(all(len(r.get('turlar') or []) <= 3 for r in R), 'geri bildirim turu en fazla 3')
        # sizinti (geri bildirim yalniz gelistirme bolumunden): 1. turdaki FP/FN sayilari baslangic kuralinin gelistirme sayimiyla ayni olmali,
        # gosterilen ornek sayisi bunu asmamali, test sayimiyla farkliysa ayirt edilebilir olmali
        gb = [r for r in R if r['kosul'] == 'geri_bildirim' and r.get('turlar')]
        t1 = [(r['turlar'][0], r['baslangic']['duzeltme'], r['baslangic']['test']) for r in gb]
        kontrol(all(t['gelistirme_fp'] == d['FP'] and t['gelistirme_fn'] == d['FN'] for t, d, _ in t1), f'geri bildirim 1. tur FP/FN = baslangic kuralinin gelistirme sayimi ({len(t1)} deneme)')
        kontrol(all(t['fp_gosterilen'] <= t['gelistirme_fp'] and t['fn_gosterilen'] <= t['gelistirme_fn'] for r in gb for t in r['turlar']), 'gosterilen FP/FN ornegi gelistirmedeki sayiyi asmiyor (butun turlar)')
        ayirt = sum((d['FP'], d['FN']) != (te['FP'], te['FN']) for _, d, te in t1)
        print(f'  BILGI  bu kontrolun ayirt edebildigi deneme (gelistirme ve test FP/FN farkli): {ayirt}/{len(t1)}')
        kontrol(all(len(r.get('turlar') or []) <= 1 and all(t.get('fp_gosterilen', 0) + t.get('fn_gosterilen', 0) == 0 for t in (r.get('turlar') or [])) for r in R if r['kosul'] == 'amac'), 'amac kosulunda FP/FN ornegi gosterilmiyor')
        kontrol(all(r.get('secilen_tur') in (None, 0, 1, 2, 3) for r in R), 'secilen tur 0-3 arasi')
        # ozet.json ile bagimsiz sayim karsilastirmasi (kosul basina gecerli sayisi)
        oz = json.load(open(K + is_ + '/ozet.json', encoding='utf-8'))
        for kos in ('amac', 'geri_bildirim'):
            rs = [r for r in R if r['kosul'] == kos]
            gec = sum(r['gecerli'] for r in rs)
            ozet_tablo[is_, kos] = (gec, len(rs))
            ozk = oz['gruplar'].get(f'{grup}|{kos}', {})
            f1g = [f1(r['test']) for r in rs if r['gecerli'] and f1(r['test']) is not None]
            f1b = [f1(r['baslangic']['test']) for r in rs if f1(r['baslangic']['test']) is not None]
            ort = lambda x: round(sum(x) / len(x), 3) if x else None
            kontrol(ozk.get('gecerli') == gec and ozk.get('deneme') == len(rs), f'{kos}: gecerli {gec}/{len(rs)} (ozet.json {ozk.get("gecerli")}/{ozk.get("deneme")})')
            kontrol(ozk.get('F1') is not None and abs(ozk['F1'] - ort(f1g)) < 0.0015, f'{kos}: gecerli ciktilarin ortalama F1 {ort(f1g)} (ozet.json {ozk.get("F1")})')
            kontrol(abs(ozk.get('baslangic_F1', -9) - ort(f1b)) < 0.0015, f'{kos}: baslangic F1 {ort(f1b)} (ozet.json {ozk.get("baslangic_F1")})')

print('\n=== CAPRAZ KONTROLLER ===')
kontrol(all(len(v) == 1 for v in tohumlar.values()), f'ayni (gorev, kosul, tekrar) her modelde ayni tohum ({len(tohumlar)} anahtar)')
digest = {}
for f in sorted(glob.glob(K + '*/ortam_*.json')):
    o = json.load(open(f, encoding='utf-8'))
    kontrol(o['ollama'] == '0.40.22', f'{os.path.basename(os.path.dirname(f))}: Ollama {o["ollama"]}, GPU {o["gpu"].splitlines()[0].split(",")[0]}')
    d = o['modeller'] if isinstance(o['modeller'], dict) else eval(o['modeller'])
    for k, v in d.items():
        digest.setdefault(k, set()).add(v)
kontrol(all(len(v) == 1 for v in digest.values()), 'model ozetleri butun islerde ayni: ' + ', '.join(f'{k} {list(v)[0][:12]}' for k, v in sorted(digest.items())))
# Llama'nin Colab'dan tasinan 418 kaydi (K-47 ikinci eki uygulama notu)
L = oku('llama')
aktarim = [json.loads(l) for l in open('sonuclar_loglar/yeni_deney_colab_llama_aktarim_20261217/kayit.jsonl', encoding='utf-8')]
ak = {(r['is_id'], r['kosul'], r['tekrar']): r for r in aktarim}
ayni = sum(1 for r in L if (r['is_id'], r['kosul'], r['tekrar']) in ak and ak[r['is_id'], r['kosul'], r['tekrar']].get('test') == r.get('test') and ak[r['is_id'], r['kosul'], r['tekrar']]['gecerli'] == r['gecerli'])
kontrol(len(ak) == 418 and ayni == 418, f'Llama: Colab kaydi {len(ak)}, Kaggle kaydinda birebir korunan {ayni}; Kaggle\'da yeni koşulan {len(L) - ayni}')

print('\n=== GECERLILIK (bagimsiz sayim) ===')
for (is_, kos), (g, n) in ozet_tablo.items():
    print(f'  {is_:16}{kos:15}{g:>4}/{n:<4} {g / n:6.1%}')
print('\nSONUC:', 'HATA YOK' if not hata else f'{len(hata)} HATA: ' + ' | '.join(hata))

# BENIOKU: Ince ayar karsilastirmasi (K-37, K-38): Phi-4-mini taban ile Phi-4-mini + LoRA (phi4-mini-sigma).
# Yontem K-36 ile birebir aynidir: istatistik.py'deki fonksiyonlar oradan alinir (kopyalanmaz).
# Ek: kural duzeyinde gecerlilik orani karsilastirmasi. Llama ile karsilastirma yalniz betimseldir.
# Kullanim (PROJE_NIHAI klasorunden):
#   py -3.13 kodlar\analiz\istatistik_ince_ayar.py > sonuclar_loglar\istatistik_ince_ayar_phi.txt
import os, collections, statistics, random
kaynak = open(os.path.join('kodlar', 'analiz', 'istatistik.py'), encoding='utf-8').read()
exec(kaynak.split('\nveri = ', 1)[0])   # KOSULAR, oku, deger, kural_degerleri, wilcoxon_kesin, bootstrap, karsilastir

KOSULAR = {
    'Llama': ['sonuclar_loglar/yeni_deney_20261113_000755', 'sonuclar_loglar/yeni_deney_20261113_044152'],
    'Phi': ['sonuclar_loglar/yeni_deney_20261113_094924'],
    'Phi-LoRA': ['sonuclar_loglar/yeni_deney_20261128_220515'],
}
GRUPLAR = [('kontrollu_bozma', 'amac'), ('kontrollu_bozma', 'geri_bildirim'), ('gercek_hata', 'amac'),
           ('gercek_hata', 'geri_bildirim'), ('uretim', 'aciklama'), ('uretim', 'ornekli'), ('uretim', 'dongu')]

def gecerlilik(kayit, tur_grubu, kosul):
    """kural -> gecerli cikti orani (tum tekrarlar ve isler)."""
    k = collections.defaultdict(list)
    for r in kayit:
        if r['tur_grubu'] == tur_grubu and r['kosul'] == kosul:
            k[r['kural_id']].append(1.0 if r['gecerli'] else 0.0)
    return {a: statistics.mean(v) for a, v in k.items()}

veri = {m: oku(k) for m, k in KOSULAR.items()}
print('Kayit sayilari:', {m: len(v) for m, v in veri.items()})

print('=' * 20, 'GECERLILIK ORANI (kural duzeyi; fark = Phi-LoRA - Phi)', '=' * 20)
G = {m: {g: gecerlilik(v, *g) for g in GRUPLAR} for m, v in veri.items()}
for g in GRUPLAR:
    karsilastir(f'Gecerlilik {g[0]}/{g[1]}', G['Phi'][g], G['Phi-LoRA'][g])
print()

for birincil in (True, False):
    print('=' * 20, 'BIRINCIL F1 (gecersiz: duzeltme=baslangic, uretim=0)' if birincil else 'IKINCIL F1 (yalniz gecerli ciktilar)', '=' * 20)
    D = {m: {g: kural_degerleri(v, g[0], g[1], birincil) for g in GRUPLAR} for m, v in veri.items()}
    print('Ana karsilastirma (fark = Phi-LoRA - Phi):')
    for g in GRUPLAR:
        etiket = ' (betimsel, 6 kural)' if g[0] == 'gercek_hata' else ''
        karsilastir(f'{g[0]}/{g[1]}{etiket}', D['Phi'][g], D['Phi-LoRA'][g])
    print('Betimsel (fark = Phi-LoRA - Llama):')
    for g in GRUPLAR:
        karsilastir(f'{g[0]}/{g[1]}', D['Llama'][g], D['Phi-LoRA'][g])
    print('Kosul karsilastirmalari Phi-LoRA icinde (fark = ikinci - birinci):')
    karsilastir('kontrollu  geri_bildirim - amac', D['Phi-LoRA'][('kontrollu_bozma', 'amac')], D['Phi-LoRA'][('kontrollu_bozma', 'geri_bildirim')])
    karsilastir('uretim  ornekli - aciklama', D['Phi-LoRA'][('uretim', 'aciklama')], D['Phi-LoRA'][('uretim', 'ornekli')])
    karsilastir('uretim  dongu - ornekli', D['Phi-LoRA'][('uretim', 'ornekli')], D['Phi-LoRA'][('uretim', 'dongu')])
    print()

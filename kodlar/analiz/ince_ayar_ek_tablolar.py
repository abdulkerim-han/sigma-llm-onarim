# BENIOKU: fp_fn_tablosu.py ve hata_turleri.py'yi ince ayarli kosular icin calistirir (betikler degistirilmez;
# yalniz KOSULAR sozlugu ince ayarli kosularla degistirilir). Yontem ayni (K-39, K-41).
# Kullanim (PROJE_NIHAI'den):
#   py -3 kodlar\analiz\ince_ayar_ek_tablolar.py > sonuclar_loglar\ince_ayar_ek_tablolar.txt
import os, re
YENI = """KOSULAR = {
    'Phi-LoRA': ['sonuclar_loglar/yeni_deney_20261128_220515'],
    'Llama-LoRA': ['sonuclar_loglar/yeni_deney_20261129_152229'],
}
"""
for ad in ('fp_fn_tablosu.py', 'hata_turleri.py'):
    src = open(os.path.join('kodlar', 'analiz', ad), encoding='utf-8').read()
    src2, n = re.subn(r"KOSULAR = \{.*?\n\}\n", YENI, src, count=1, flags=re.S)
    assert n == 1, ad
    print('=' * 30, ad, '=' * 30)
    exec(compile(src2, ad, 'exec'), {'__name__': '__main__'})
    print()

# D-24 Sayı denetimi: tez bölümleri 06, 08, 09, 10, 11 ve 01 (1.4–1.7)

Hiçbir proje dosyası değiştirilmedi. Kontrol betiği: `scratchpad\d24\kontrol.py` (geçerlilik yüzdeleri, deneme sayıları, farklar). Hiçbir kayit.jsonl açılmadı.

## Kapsam
Yaklaşık 650 sayı kontrol edildi:
- Tablo 8.1–8.6 hücrelerinin hepsi (yaklaşık 390)
- Tablo 6.1–6.5 (özetler, ayarlar, deneme sayıları, aile büyüklükleri)
- Metindeki sayıların hepsi: farklar, Holm p'ler, "n kuralın k'sı" sayımları, yüzdeler, eğitim örneği sayıları

Kaynak dosyalar:
- istatistik_k53_ablasyon.txt, k53.txt, k54.txt, k56.txt, grup2_3b.txt, K44.txt
- otrf_dis_dogrulama.txt, denetim_referans_tablo.json
- 07_Sonuclar.md (Tablo 7.1, 7.3, 7.5)
- KARARLAR.md, Tekrarlanabilirlik.md

Bütün geçerlilik yüzdeleri kayıt sayılarından yeniden hesaplandı:
- Tablo 8.3'teki 22 oran
- Tablo 8.1 notundaki %76–82, %79–81 ve %94–100
- Tablo 8.5'teki kesirler
- %0,24 (5/2.065)

Hepsi tutuyor.

## Hatalı sayılar
1. **10_Tartisma.md:71**, metin "yerel modeller %0–36 arasında kalmıştır". Doğrusu **%0–29**. Kaynak: Tablo 7.3 ve 07_Sonuclar.md:234 ("yerel modeller %0–29 arasında kaldı").
   - Anılan türlerin (eksik değer, eksik koşul, fazladan koşul, yanlış alan) en yüksek yerel değeri %29'dur (yanlış operatör değil; eksik değer gerçek örnekli %29).
   - %36, içerik türü olmayan "aşırı daraltma (yazım hatası)" satırından gelir.
   - 3b satırları da katılırsa üst sınır %33 olur, yine 36 değil.
   - Referans aralığı %78–100 doğrudur.
2. **10_Tartisma.md:41**, metin "geçerli çıktı oranını %95–100'e çıkarması". Doğrusu **%94–100**. Kaynak: Tablo 7.1 / istatistik_K44.txt ve istatistik_k53.txt.
   - Phi-LoRA 3a geri bildirim 17/18 = %94,4.
   - K-53 tam 3a geri bildirim 17/18 = %94,4.
   - Bölüm 8.1 ve 8.3'te aynı alt sınır doğru olarak "%94–100" yazılmış.
3. **06_Deney_Duzeni.md:87–88**, metin "K-53'ün üç modeli, altı ablasyon modeli ve Gemma 1B ile 12B de … 1.059'ar deneme koştu". **12B için 1.058** (3b 107/108). Kaynak: istatistik_k54.txt satır 1.
   - Bir sonraki paragraf bunu açıklıyor, ama cümle tek başına yanlış.
   - Öneri: 12B'yi cümleden çıkarmak ya da "(12B 3b: 107)" eklemek.

## Kaynaksız sayılar
- **09_Gecerlilik_Tehditleri.md:68**, "D-22'de yalnız test bölümünde geçen 607 komut satırı istemlerde arandı". İzin verilen kaynakların hiçbirinde (ve projedeki .md/.txt dosyalarında) 607 sayısı ya da D-22 sızıntı sayımı yok. KARARLAR yalnız "31 hücre + 24 test, fark 0" diyor. Sayı ya DENETIM.md/KARARLAR'a işlenmeli ya da metinden çıkarılmalı.
- (Bilgi) 06:24–30'daki model özetleri:
  - Gemma 1B (97558784bdc9) ve 12B (b92b218582c5) özetleri Tekrarlanabilirlik.md'de yok, KARARLAR.md'de var. Kabul edildi.
  - Öteki beş özet Tekrarlanabilirlik.md ile aynı.

## Sayı doğru ama ifade daha dikkatli olmalı (düzeltme isteğe bağlı)
- **10_Tartisma.md:15–16**: "kontrollü bozma örnekleri çıkarılınca … gerçek hatalardaki değerler ise düşmedi".
  - 3a'da çok az düştü: amaç 0,906→0,898; geri bildirim 0,844→0,837 (istatistik_k53_ablasyon).
  - 3b'de ve 2. grupta yükseldi.
  - Öneri: "belirgin biçimde düşmedi".
- **10_Tartisma.md:36**: "eğitim setlerinde bu tür örneklerin payı küçüktür (%7,3)". KARARLAR K-53 eki'ne göre %7,3 **onarım örnekleri** içindeki paydır.
- **10_Tartisma.md:49** ve **01_Giris.md:120**: "0,22–0,35". Yalnız **geri bildirim** koşulunda, beş LoRA modelinin G değerleriyle tutar (0,218–0,354; Tablo 7.5). Amaç koşulunda Phi-LoRA 0,202'dir. Metne "geri bildirim koşulunda" eklenebilir.
- **10_Tartisma.md:82**: "Modellerin hepsi bazı kuralları kötüleştirmiştir". Referans model geri bildirimde 0 kural kötüleştirdi (Tablo 7.5; 10.5 de bunu söylüyor). "Yerel modellerin hepsi" denmeli.
- **08_Ablasyon_Genelleme.md:73**: kontrollü bozmasız modelin "2. grupta ve 3b'de tamdan biraz daha yüksek" olduğu söyleniyor. 3b amaçta 0,456'ya karşı 0,442 ile bu doğru, ama yalnız geri bildirim değerleri veriliyor. Sorun yok.

## Doğrulanan başlıca bloklar
- **Tablo 8.1:** 60 hücre.
- **Tablo 8.2:** 96 değer (ortalamalar, fark, GA, r, p, Holm; 0,0547→0,055 ve 0,0635→0,064 doğru yuvarlanmış).
- **8.1 metni:**
  - 0/12 iyileşme ve "9–10 kuralda" (kötü 9 ve 10)
  - 2. grup Holm ≥ 0,92 (en küçüğü 0,9229)
  - −0,085 ve +0,036
  - geri bildirim aralığı 0,266–0,386
  - 3a aralığı 0,586–0,858
  - boyut etkisi: +0,049, 0,000, −0,029, +0,017, +0,108, +0,118, −0,029, −0,054
  - eğitim örneği sayıları: 2.531, 871, 1.599, 2.251, 1.607, 1.265, 632, 1.862 (KARARLAR)
- **Tablo 8.3 ve 8.4, B ölçütü notu:** 0,0034→0,003; 0,0005→<0,001.
- **Tablo 8.5 ve 8.3 metni:**
  - +0,097, +0,118, +0,046, +0,053
  - geri bildirimde 0 kötü kural
  - amaçta 1 kural (R1, 0,002'ye 0,001)
  - "beş kuralın dördü" (kötüleşen 4/5)
  - "beşinde" (iyi 5/0)
  - 7/15
- **Tablo 8.6:** bütün değerler ve farklar yeniden hesaplandı (0,454; 0,315; 0,118; 0,031; 0,275; −0,036; −0,119); Holm 0,010, 0,965, 0,875, 0,026.
- **06:**
  - deneme sayıları: 459 = (45+6)×2 + 17×3, sonra ×3; 492; 108; 141; toplam 1.059; referans 353 deneme, 709 çağrı
  - aile büyüklükleri: 14, 4, 8, 16+16, 8
  - ayarlar, sürümler ve tohum 20261114
- **09:**
  - 91 ve 5 düzenleme; −0,014, −0,023, −0,041; +0,091, +0,097
  - 5/2.065 = %0,24; 26 kural
  - 0,961; 0,125 (4 kuralda); 0,070; 0,064; 0,048; 0,043
  - 107/108 ve 18/141
- **11 ve 01 (1.4–1.7):**
  - 0,254→0,708, Holm 0,010
  - +0,44, Holm 0,006
  - Holm 0,965
  - +0,09 ve +0,10, Holm 0,016 ve 0,026
  - Holm 0,008
  - 12, 16, 6'şar ve 17 kural

## Genel hüküm
Tablolardaki ve sonuç sayılarının hepsi kaynaklarla birebir tutuyor; model, grup, koşul ya da A/B/G ölçütü karıştırılmamış. Düzeltilmesi gereken 3 hata var:
- 10:71'deki %0–36 (doğrusu %0–29)
- 10:41'deki %95–100 (doğrusu %94–100)
- 06:88'deki 12B için 1.059 (doğrusu 1.058)

Ayrıca 09:68'deki "607 komut satırı"nın kaynağı yok. Bunlar düzeltilince bölümler sayı açısından **GEÇER**.

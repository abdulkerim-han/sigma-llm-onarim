# D-24 eki: takip sayı denetimi

Hiçbir proje dosyası değiştirilmedi.

Kontrol betikleri:
- `scratchpad\d24\ekler.py`: 12_Ekler.md'yi kaynaklarla satır satır karşılaştırır.
- `scratchpad\d24\kontrol.py`

Değişen cümleler `.yedek_*_d13` dosyalarıyla karşılaştırılarak bulundu.

## Kapsam
Yaklaşık 1.030 sayı kontrol edildi.

**12_Ekler.md: 721 kontrol, 0 fark.**
- **Tablo B.1:** 17 kural. Kimlik, tarih, özet ve "commit ile aynı" sütunları Tekrarlanabilirlik.md ile birebir aynı. Betik ayrıca YAML SHA-256 değerlerini kendisi doğruluyor.
- **Tablo C.1:** 35 satır × 5 değer, istatistik_K44.txt ile aynı.
- **Tablo C.2:** 10 satır, istatistik_grup2_3b.txt ile aynı.
- **Ek D:** kod bloklarının her satırı kaynak dosyalarda birebir var.
- **Tablo A.1:** 10 K-53 GGUF özeti, donusum/*.json dosyalarıyla aynı.
- **Ek A tablosu:**
  - havuz özeti `3807bf1dd02adcc2`
  - SigmaHQ commit'i
  - yazılım sürümleri
  - r/alfa 16, 2 devir, öğrenme oranı 2e-4, tohum 20261128
  - Unsloth 2026.12.10 ve tohum 20261114
  
  Hepsi Tekrarlanabilirlik.md ve KARARLAR.md ile tutuyor.

**08 §8.4, Tablo 8.6: yaklaşık 125 sayı, hepsi doğru.**
- 28 hücrede kapısız → kapılı değerler ve (kapılı; kapısız) kötüleşen sayıları, gelistirme_kapisi.txt'nin geri bildirim satırlarıyla aynı.
- "Tek istisna Llama-LoRA 1. grup (0 → 1)" sayımla doğru.
- 3b aralığı 0,532–0,550 doğru.
- 1. grup bedeli −0,013 ile −0,028 doğru (v1 −0,013, tam −0,017, Llama-LoRA −0,028).
- D-26 "858 kontrol" doğru (D26_rapor.md).

**08 §8.5, Tablo 8.7: yaklaşık 100 sayı, hepsi doğru.**
- 6 satır × 7 sütun, değer ve kural sayısı, varyasyon_alt_grup.txt'nin "eşleştirilmiş v2" bloğuyla aynı.
- Kodlama düşüşü 0,17–0,44 doğru (−0,170 … −0,440).
- Ad değiştirme 0,636 (11 olay) ve komut gizleme 0 (4 olay) doğru.
- 50 zararsız olay (17 kural): hazır kurallarda %7,8; LoRA %9,4–22,2; taban %22,0–32,9. Hepsi doğru (v1+v2 bloğu).
- Zincirde 4 kural ve 3 atlanan olay doğru.
- D-25 "396 + 396" doğru.

**09 §9.2: yaklaşık 30 sayı, hepsi doğru.**
- **Yakın kopyalar:**
  - 149 hedefin 108'i (%72,5 → %72) ve 53'ü normalleştirilince aynı
  - csc 89/89, powershell_encode 15/16, base64_invoke 13/13; öteki kuralların çoğunda yakın kopya yok (11 kuralda 0)
  - 0,703 → 0,680 ve 0,208 → 0,201 ("aynı kurallarda tam" sütunu, geri bildirim)
- **Benzerlik:** 793 ve 245; 0,28 (en büyük 0,85, net_user_add); 0,47 (0,99); 0,42; 1–48 kural. Hepsi sizinti_benzerlik.txt ile aynı.
- **D-22, 607 komut satırı:** artık kaynaklı (D22_rapor.md:17; 140 eşleşme, hepsi alt dizgi yanlış pozitifi). "Gerçek bir eşleşme bulunmadı" ifadesi doğru.
- **D-23, 9.275 olay bloğu:** doğru (D23_rapor.md:24–25).

**03 §3.6 yeni paragraf:** yalnız tanımlar içeriyor, kontrol edilecek sayı yok.

**01, 06, 09, 10 ve 11'de değişen cümleler:**
- 06: "Gemma 12B 1.058" doğru.
- 10: %94–100 doğru; %0–29 doğru; "geri bildirim koşulunda 0,22–0,35" doğru; 0,414'e 0,446 doğru (Phi-LoRA ve 12B, 1. grup geri bildirim).
- Tablo 7.5 ve 8.8 atıfları yeni numaralarla tutuyor.
- 1.7 ve 11: Holm 0,965, 0,016, 0,026 ve 0,008 doğru. "Kontrollü bozma ve geri bildirim örneklerinin etkisi Holm sonrası anlamsız" doğru (0,064 ve 0,425). Kapı ve boyut cümleleri doğru.

## Hatalı sayılar
Yok.

## Kaynaksız sayılar
Yok. Önceki turdaki "607" artık D22_rapor.md'ye dayanıyor.

## Küçük ifade notları (sayı hatası değil, düzeltme isteğe bağlı)
1. **08:250 ve Tablo 8.7:**
   - Kaynakta "Phi-LoRA üretim" satırı var (0,549 / 0,572 / … / 0,458) ama tabloda yok.
   - Not yalnız "Phi ve Gemma"nın üretim satırı olmadığını söylüyor.
   - 08:260'taki LoRA aralığının üst sınırı %22,2 bu tabloda olmayan Phi-LoRA üretim satırından geliyor.
   - Öneri: satırı eklemek ya da nota "Phi-LoRA üretim satırı kaynak dosyadadır" yazmak.
2. **08:237** "(10–17)": zincir türü (4 kural) hariç tutulduğunda doğru. Temel sütunda modeller 12–17 kuralda ölçülüyor.
3. **12_Ekler.md, Tablo A.1 notu:**
   - Not, K-53 satırlarında birden çok özet bulunabileceğini söylüyor; şu an hiçbir satırda birden çok özet yok.
   - `tam_r32` listede yok, `tam_r8` var. Not yalnız r8'i açıklıyor.
4. **06:158** "(karar kaydında D-1 … D-23)": artık D-26'ya kadar denetim var.

## Hüküm
**GEÇTİ.** Yeni ve değişen metinlerdeki sayıların hepsi denetimli kaynaklarla birebir tutuyor. Önceki 4 bulgunun düzeltildiği doğrulandı.

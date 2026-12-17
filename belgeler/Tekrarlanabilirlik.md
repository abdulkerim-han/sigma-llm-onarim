# Tekrarlanabilirlik bilgileri (15.12.2026)

Danışman değerlendirmesinin tekrarlanabilirlik maddesi için toplandı. Değerler kod, kayıt ve dosyalardan okundu.

## Veri
- **Kaynak:** Splunk Attack Data (Atomic Red Team koşularının Sysmon kayıtları). İndirilen 358 dosyanın 245'inden 41.405 süreç oluşturma olayı (Sysmon Event ID 1) çıktı (kaynak: `arka_plan/Ara_Rapor.md` §2.1; bugün yeniden sayılmadı).
- **Bölme:** Aynı ProcessGuid'i paylaşan kaynak dosyalar tek bölüme kondu; %60/%20/%20, tohum 42. Bir bölümde geçen komut satırı sonraki bölümlerden çıkarıldı (10.852 olay).
- **Ölçüm birimi:** davranış = (bölüm, Image, CommandLine). Geliştirme 2.432, doğrulama 1.083, test 632.
- **Etiketler:** `kodlar/yeniden_olcum/etiketle.py`, tanımlar `hedef_tanimlari.yml`.
- **Açık nokta:** Splunk Attack Data deposunun indirilen sürümü (commit) bu toplamada bulunamadı; veri `havuz.jsonl.gz` özetiyle sabitlenir.

| Dosya | SHA-256 |
|---|---|
| `veriler/havuz.jsonl.gz` | `3807bf1dd02adcc25ab0f869483fa21bf4a597c8651681811bbfa30d78257da1` |
| `veriler/kahin/bolme.json` | `ad9ec40dfc4ed58f438e038d98ed4e567292a8633b1fd6c8f4be0f57b1f8a4fc` |
| `veriler/kahin/gorevler.json` | `6f637063204b84bd76ac752cb3b742ffd2627daf403688540f5487fd91696e9f` |
| `veriler/yeniden_olcum/etiketler.json.gz` | `d50ef60ec826efb8b2972d051a04796ffc946ed638a353ffebe64669c4db3e8f` |
| `veriler/ince_ayar/egitim.jsonl` | `a1a9e6fe7235f520ad0351a52cd118bbbd427371012681b441e8cc7f28d11b77` |
| `veriler/ince_ayar/dogrulama.jsonl` | `b3600a01abc3639b553838306750f3f622c2bc6d36d55bf4d16b9613263778bd` |

## Sigma kuralları
- **Eğitim kuralları:** SigmaHQ commit `ddf1d4f87fd283513ac1dbf7e178c8a4064047df`.
- **17 test kuralı:** 13.11.2026'da kullanılan metinler. Son sütun, tespit bloğunun yukarıdaki commit ile aynı olup olmadığını gösterir. Özet, kullanılan YAML metninin SHA-256'sının ilk 16 hanesidir.

| Kural | Sigma kimliği | Son değişiklik | Özet | Commit ile aynı |
|---|---|---|---|---|
| `net_user_add` | cd219ff3-fa99-45d4-8380-a7d15116c6dc | 2023-02-21 | `577d73782b481749` | evet |
| `regedit_import_keys` | 73bba97f-a82d-42ce-b315-9182e76c57b1 | 2024-03-13 | `de2d7e8c7319ae17` | evet |
| `schtasks_creation` | 92626ddd-662c-49e3-ac59-f6535f12d189 | 2025-10-22 | `6faa68a03960875c` | evet |
| `sc_stop_service` | 81bcb81b-5b1f-474b-b373-52c871aaa7b1 | 2024-01-18 | `119c07422f5a7ce5` | evet |
| `powershell_encode` | fb843269-508c-4b76-8b8d-88679db22ce7 | 2023-01-05 | `c97bb2495a532775` | evet |
| `powershell_base64_invoke` | 6385697e-9f1b-40bd-8817-f4a91f40508e | 2023-04-06 | `b8a14b33e8c404ab` | evet |
| `powershell_set_policies_to_unsecure_level` | 87e3c4e8-a6a8-4ad9-bb4f-46e7ff99a180 | 2025-10-07 | `ef984ac6d7a76499` | evet |
| `sysinternals_sysmon_config_update` | 87911521-7098-470b-a459-9a57fc80bdfd | 2026-06-29 | `2036312f99a11de3` | evet |
| `susp_local_system_owner_account_discovery` | 502b42de-4306-40b4-9596-6f590c81f073 | 2025-10-20 | `b697d26024419640` | evet |
| `powershell_download_iex` | 85b0b087-eddf-4a2b-b033-d771fa2b9775 | 2025-07-18 | `8ba76de2f23ec4c1` | evet |
| `cmd_del_execution` | 379fa130-190e-4c3f-b7bc-6c8e834485f3 | 2024-03-05 | `e4ec32bad06e9e7c` | evet |
| `sc_create_service` | 85ff530b-261d-48c6-a441-facaa2e81e48 | 2025-09-01 | `2d0a0fbc835f177b` | evet |
| `certutil_download` | 19b08b1c-861d-4e75-a1ef-ea0c1baf202b | 2025-12-01 | `1262c65c22592b28` | evet |
| `bitsadmin_download` | d059842b-6b9d-4ed1-b5c3-5b89143c6ede | 2023-02-15 | `26747eb1e298fb92` | evet |
| `csc_susp_dynamic_compilation` | dcaa3f04-70c3-427a-80b4-b870d73c94c4 | 2026-03-23 | `1387bb4c83061260` | evet |
| `hostname_execution` | 7be5fb68-f9ef-476d-8b51-0256ebece19e | 2022-01-01 | `68a20aca7def5223` | evet |
| `reg_dumping_sensitive_hives` | fd877b94-9bb5-4191-bb25-d79cbd93c167 | 2023-12-13 | `ba93ca6e6c001483` | HAYIR |

`reg_dumping_sensitive_hives` farkı: depo bu kuralı 13.11.2026'da güncellemiş. Yeni sürüm, kovan adının HKLM kökünü doğrudan izlemesini istiyor; kullandığımız sürümdeki çıplak `\system` ifadesi `C:\Windows\System32\reg.exe` yolunu da eşleştirebiliyor. Ölçümler eski sürümle yapıldı.

## Yazılım ve donanım
- Windows 11, Python 3.13.13, NVIDIA RTX 3050 Laptop 6 GB (sürücü 560.94).
- pySigma 2.0.1, pySigma-backend-sqlite 2.1.1, sigma-cli 3.1.0, PyYAML 6.0.3, numpy 2.5.4.
- **Not:** sigma-cli 3.1.0 resmî olarak pySigma < 2 ister. Bütün koşular bu desteklenmeyen bileşimle (pySigma 2.0.1) yapıldı; `sigma check` çalışıyor. Kurmak için sigma-cli `--no-deps` ile yüklenmeli.
- Ollama 0.40.22. Bu sürümler 15.12.2026'da okundu; koşu tarihlerindeki sürümler kaydedilmemişti.

## Modeller (Ollama)
| Model | Kimlik | Parametre | Nicemleme |
|---|---|---|---|
| llama3.1:8b | 46e0c10c039e | 8,0B | Q4_K_M |
| phi4-mini | 78fad5d182a7 | 3,8B | Q4_K_M |
| gemma3:4b | 68ceab7e468a | 3,9B | Q4_K_M |
| llama3.1-sigma (LoRA) | 22c4d086e5d2 | 8,0B | Q4_K_M |
| phi4-mini-sigma (LoRA) | 9ee5de82658f | 3,8B | Q4_K_M |

**Üretim ayarları:** sıcaklık 0,7; bağlam 8.192; en fazla 1.500 belirteç; her iş 3 tekrar; en fazla 3 geri bildirim turu; en fazla 2 sözdizimi denemesi; FP ve FN'den en fazla 5'er örnek. Tohum = `sha1(is_id|tekrar)` değerinin ilk 8 onaltılık hanesi; koşullar ve modeller arasında aynı.

## İnce ayar (Llama defteri)
- Taban `unsloth/Meta-Llama-3.1-8B-Instruct-bnb-4bit`, QLoRA 4 bit, Colab T4.
- r = 16, alfa = 16, dropout 0; hedef modüller q, k, v, o, gate, up, down.
- 2 devir, yığın 2 × 4 biriktirme, öğrenme oranı 2e-4 (doğrusal, 10 ısınma adımı), AdamW 8 bit, ağırlık azaltma 0,01, en fazla 4.096 belirteç, tohum 20261128. Doğrulama kaybı en düşük kayıt noktası seçildi.
- 1.863 eğitim + 94 doğrulama örneği, 793 kuraldan. Kayıp yalnız asistan cevabından hesaplandı.
- Kütüphane sürümleri defterde aralık olarak verilmiştir (transformers ≤ 5.17.0, trl ≤ 1.15.0); yeniden eğitimde kesin sürümler kaydedilmeli.

## Koşular (her model 459 deneme)
| Model | Klasör (`sonuclar_loglar/yeni_deney_…`) |
|---|---|
| Llama | `20261113_000755` (228) + `20261113_044152` (231) |
| Phi | `20261113_094924` |
| Gemma | `20261113_195155` |
| Phi-LoRA | `20261128_220515` |
| Llama-LoRA | `20261129_152229` |

## Analizleri yeniden üretme (model gerekmez)
`kodlar/analiz/istatistik_v2.py`, `kodlar/analiz/hata_turu_onarim.py`, `kodlar/analiz/sizinti_benzerlik.py`, `kodlar/varyasyon/olaylar_v2.py`, `kodlar/varyasyon/alt_grup_olc.py`. Hepsi `py -3.13` ile, bu klasörden çalışır. Bootstrap: 10.000 örnek, tohum 20261114.

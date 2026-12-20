# BENIOKU: Tez Sekil 4.1 - sistem ve deney akis diyagrami (danisman oncelik 10). Cikti: belgeler/tez/sekiller/sekil_4_1_akis.png
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family': 'DejaVu Sans', 'text.color': '#191919'})
fig, ax = plt.subplots(figsize=(12, 6.2), dpi=200); ax.set_xlim(0, 120); ax.set_ylim(-3, 62); ax.axis('off')
VERI, MODEL, DENET, OLC = ('#e8f1fc', '#257de0'), ('#fdece3', '#f47230'), ('#e3f6f1', '#00a383'), ('#f3f3f3', '#666666')
def kutu(x, y, w, h, baslik, alt, renk):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.4,rounding_size=1.2', fc=renk[0], ec=renk[1], lw=1.3))
    ax.text(x + w / 2, y + h - 2.2, baslik, ha='center', va='top', fontsize=9.2, weight='bold')
    ax.text(x + w / 2, y + h - 5.6, alt, ha='center', va='top', fontsize=7.4, color='#333333', linespacing=1.35)
def ok(x1, y1, x2, y2, et='', renk='#555555', ls='-', rad=0.0, dx=0, dy=1.2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', color=renk, lw=1.2, ls=ls, connectionstyle=f'arc3,rad={rad}'))
    if et: ax.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, et, ha='center', fontsize=7, color=renk)
# sutun 1: veri
kutu(2, 45, 24, 13, 'Olay havuzu', 'Splunk Attack Data\nSysmon EID 1 (süreç oluşturma)\nek: OTRF (dış doğrulama)', VERI)
kutu(2, 25, 24, 14, 'Kuraldan bağımsız etiket', 'hedef davranış tanımı → her olay\n"hedef" / "kapsam dışı"\n(kural eşleşmesine bakılmadan)', VERI)
kutu(2, 3, 24, 16, 'Bölümler', 'geliştirme: örnek + geri bildirim\ndoğrulama: aday seçimi\ntest: yalnız nihai ölçüm\n(modele hiç gösterilmez)', VERI)
ok(14, 45, 14, 39.4); ok(14, 25, 14, 19.4)
# sutun 2: gorevler
kutu(33, 45, 25, 13, 'Görev 1: üretim', 'amaç + log alanları\n(+ örnek olaylar)\n→ model tam kural yazar (YAML)', MODEL)
kutu(33, 24, 25, 15, 'Görev 2: onarım', 'bozuk/hatalı kural + amaç\n(+ FP/FN örnekleri)\n→ model düzenleme listesi verir\n(JSON, 8 işlem, ≤10 düzenleme)', MODEL)
kutu(33, 3, 25, 15, 'Test grupları (onarım)', '1. grup: görülen bozmalar\n2. grup: görülmeyen bozmalar\n3a: güncel kural hataları\n3b: SigmaHQ geçmişi', OLC)
ok(45.5, 18.4, 45.5, 24)
# sutun 3: model
kutu(65, 33, 22, 25, 'Dil modeli', 'Llama 3.1 8B, Phi-4-mini,\nGemma 3 4B (Ollama, Q4_K_M)\n\nLoRA (QLoRA → GGUF, aynı hat):\nLlama-LoRA, Phi-LoRA (sentetik)\nK-53: + gerçek hata örnekleri\n(test kuralları çıkarılmış)\n\nReferans: Claude Sonnet 5.5', MODEL)
ok(58.4, 52, 65, 52); ok(58.4, 32, 65, 40)
# sutun 4: gecerlilik
kutu(94, 33, 24, 25, 'Geçerlilik denetimi', '1) yinelenen anahtar\n2) yapısal denetim\n3) sigma check (pySigma)\n4) SQLite sorgusuna dönüşüm\n\ngeçersiz → hata mesajıyla\nen çok 2 yeniden deneme', DENET)
ok(87.4, 46, 94, 46, 'aday kural')
# alt: olcum
kutu(65, 3, 53, 21, 'Değerlendirme (pySigma + SQLite)', 'kural olaylar üzerinde çalıştırılır → TP / FP / FN (kuraldan bağımsız etiketlere göre)\n\ngeri bildirim döngüsü: geliştirmedeki FP/FN (en çok 5 + 5) modele geri gider\n(onarım: en çok 3 tur; üretim döngüsü: örnekli çıktı + en çok 2 tur)\naday seçimi: doğrulama F1 en yüksek tur  •  nihai ölçüm: test bölümü\nölçütler: makro-F1 (A, B, G), geçerlilik, onarım kazancı, kötüleşen kural', OLC)
ok(106, 33, 106, 24.4, 'geçerli kural', dx=6)
ok(78, 24.4, 76, 33, 'FP / FN (geliştirme)', '#f47230', ls=(0, (4, 2)), dx=-9.5)
ok(26.4, 31, 33, 31, '', '#257de0')
ax.plot([14, 14, 91], [2.6, -1.2, -1.2], color='#666666', lw=1.2); ok(91, -1.2, 91, 2.6)
ax.text(52, -0.4, 'olaylar ve etiketler (geliştirme, doğrulama, test)', fontsize=7, color='#666666', ha='center')
ax.text(29.7, 32.2, 'etiket', fontsize=7, color='#257de0', ha='center')
ok(26.4, 51, 33, 51, '', '#257de0')
fig.tight_layout(); fig.savefig('belgeler/tez/sekiller/sekil_4_1_akis.png'); print('ok')

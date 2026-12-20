# -*- coding: utf-8 -*-
"""K-53 ablasyon istatistiklerinin bağımsız yeniden hesabı (denetçi).

istatistik_k53_ablasyon.py ve istatistik_k53.py içe aktarılmaz/kopyalanmaz. Tanımlar:
belgeler/Olcut_Tanimlari.md, KARARLAR.md K-44, K-53 eki, K-53 beşinci eki.
Ekrana yalnız sayı basılır (kural metni, istem, olay metni basılmaz).
Çalıştırma (PROJE_NIHAI klasöründen): py -3.13 -X utf8 kodlar/denetim/denetim_k53_ablasyon_istatistik.py
"""
import json, itertools, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from fractions import Fraction

KOK = Path(__file__).resolve().parents[2]
OLC = KOK / "sonuclar_loglar/kaggle_k53_ablasyon_20261220/olcum"
YAZAR = KOK / "sonuclar_loglar/istatistik_k53_ablasyon.json"
CIKTI = KOK / "sonuclar_loglar/denetim_k53_ablasyon_istatistik.txt"
SETLER = ["tam", "yalniz_uretim", "yalniz_duzeltme", "geri_bildirimsiz", "bozmasiz", "veri_50", "veri_25"]
BEKLENEN = {"g1": 459, "g2": 492, "g3": 108}
G1 = "1. grup (kontrollu bozma)"
G2 = "2. grup (gorulmeyen bozma)"
G3A = "3a (1. grubun gercek hata gorevleri)"
G3B = "3b (SigmaHQ gecmisi, olculebilen gorevler)"
KOSUL = ["amac", "geri_bildirim"]
TOHUM = 20261114
TOL = 1e-9

satirlar = []
def yaz(*a):
    s = " ".join(str(x) for x in a)
    satirlar.append(s)
    print(s)

def f1(tp, fp, fn):
    # kesin rasyonel: kayan nokta yakın-bağlarını önler (Wilcoxon sıraları ve sıfır farklar kesin olur)
    d = 2 * tp + fp + fn
    return Fraction(0) if d == 0 else Fraction(2 * tp, d)

def oku(s, g):
    p = OLC / f"yeni_deney_k53_{s}_{g}" / "kayit.jsonl"
    rs = [json.loads(l) for l in p.open(encoding="utf8") if l.strip()]
    assert len(rs) == BEKLENEN[g], (s, g, len(rs))
    return rs

# ---- veri
VERI = {(s, g): oku(s, g) for s in SETLER for g in BEKLENEN}

# destek: her kural için test TP+FN; bütün sayımlardan topla ve tutarlılığını sına
destek_kume = defaultdict(set)
for rs in VERI.values():
    for r in rs:
        if r.get("baslangic") and r["baslangic"].get("test"):
            t = r["baslangic"]["test"]; destek_kume[r["kural_id"]].add(t["TP"] + t["FN"])
        if r.get("gecerli") and r.get("test"):
            t = r["test"]; destek_kume[r["kural_id"]].add(t["TP"] + t["FN"])
tutarsiz = [k for k, v in destek_kume.items() if len(v) != 1]
DESTEK = {k: next(iter(v)) for k, v in destek_kume.items() if len(v) == 1}

gg = json.load((KOK / "veriler/kahin/gorevler_gercek_gecmis.json").open(encoding="utf8"))
OLCULUR = {d["gorev_id"] for d in gg if d.get("testte_olculur") is True}

def secim(s, grup, kosul):
    if grup == G1:
        return [r for r in VERI[(s, "g1")] if r["tur_grubu"] == "kontrollu_bozma" and r["kosul"] == kosul]
    if grup == G2:
        return [r for r in VERI[(s, "g2")] if r["kosul"] == kosul]
    if grup == G3A:
        return [r for r in VERI[(s, "g1")] if r["tur_grubu"] == "gercek_hata" and r["kosul"] == kosul]
    if grup == G3B:
        return [r for r in VERI[(s, "g3")] if r["is_id"] in OLCULUR and r["kosul"] == kosul]
    raise ValueError

def cikti_f1(r, kip):
    """Kayıt düzeyi F1; kip G'de geçersizse None."""
    dest = DESTEK[r["kural_id"]]
    if r["gecerli"]:
        t = r["test"]; return f1(t["TP"], t["FP"], t["FN"])
    if kip == "G":
        return None
    if kip == "A" and r["gorev"] == "duzeltme":
        t = r["baslangic"]["test"]; return f1(t["TP"], t["FP"], t["FN"])
    return f1(0, 0, dest)  # B, ya da A'da geçersiz üretim

def bas_f1(r):
    t = r["baslangic"]["test"]; return f1(t["TP"], t["FP"], t["FN"])

def kural_duzeyi(rs, fn):
    """fn(r) -> değer ya da None; önce görev (is_id) içinde, sonra kural içinde ortalama."""
    gorev = defaultdict(list)
    for r in rs:
        if DESTEK[r["kural_id"]] == 0:
            continue
        v = fn(r)
        if v is not None:
            gorev[(r["kural_id"], r["is_id"])].append(v)
    kural = defaultdict(list)
    for (k, _), v in gorev.items():
        kural[k].append(sum(v, Fraction(0)) / len(v))
    return {k: sum(v, Fraction(0)) / len(v) for k, v in kural.items()}

def ort(vs):
    vs = list(vs); return float(sum(vs, Fraction(0)) / len(vs))

def wilcoxon_kesin(dq):
    dq = [x for x in dq if x != 0]          # kesin sıfırlar atılır
    n = len(dq)
    if n == 0:
        return 1.0, 0.0, 0.0
    a = np.array([abs(x) for x in dq], dtype=object)
    d = np.array([float(x) for x in dq])
    # ortalama sıra (bağlar)
    sira = np.empty(n)
    o = np.array(sorted(range(n), key=lambda i: a[i])); sa = [a[i] for i in o]
    i = 0
    while i < n:
        j = i
        while j + 1 < n and sa[j + 1] == sa[i]:
            j += 1
        sira[o[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    W = float(np.sum(np.sign(d) * sira))
    say = 0
    for isaret in itertools.product((1, -1), repeat=n):
        if abs(float(np.dot(isaret, sira))) >= abs(W) - 1e-9:
            say += 1
    rpos = float(sira[d > 0].sum()); rneg = float(sira[d < 0].sum())
    r = (rpos - rneg) / (rpos + rneg)
    return say / 2 ** n, W, r

def isaret_cevirme(dq):
    d = np.asarray([float(x) for x in dq if x != 0], dtype=float)
    n = len(d)
    if n == 0:
        return 1.0
    T = abs(d.sum()); say = 0
    for isaret in itertools.product((1, -1), repeat=n):
        if abs(float(np.dot(isaret, d))) >= T - 1e-12:
            say += 1
    return say / 2 ** n

def bootstrap(d):
    d = np.asarray(d, dtype=float); n = len(d)
    rng = np.random.default_rng(TOHUM)
    idx = rng.integers(0, n, (10000, n))
    m = d[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))

def holm(ps, m):
    ps = list(ps) + [1.0] * (m - len(ps))
    o = sorted(range(len(ps)), key=lambda i: ps[i])
    adj = [0.0] * len(ps); onceki = 0.0
    for j, i in enumerate(o):
        v = min(1.0, (m - j) * ps[i]); onceki = max(onceki, v); adj[i] = onceki
    return adj

def karsilastir(k1, k2, testli=True):
    ortak = sorted(set(k1) & set(k2))
    dq = [k2[k] - k1[k] for k in ortak]
    d = np.array([float(x) for x in dq])
    alt, ust = bootstrap(d) if len(d) else (float("nan"),) * 2
    e = {"n": len(ortak), "ort1": ort(k1[k] for k in ortak),
         "ort2": ort(k2[k] for k in ortak), "fark": ort(dq),
         "alt": alt, "ust": ust, "iyi": int((d > 0).sum()), "kotu": int((d < 0).sum())}
    if testli:
        p, W, r = wilcoxon_kesin(dq)
        e.update({"n0": int((d != 0).sum()), "p_wilcoxon": p, "p_isaret": isaret_cevirme(d), "r": r})
    return e

# ---- hesap
benim = {"olcutler": {}, "uretim": {}, "ablasyon": {}, "gercek_hata": []}
KURAL = {}  # (s, grup, kosul, kip) -> {kural: F1}
for grup in [G1, G2, G3A, G3B]:
    for s in SETLER:
        for kosul in KOSUL:
            rs = secim(s, grup, kosul)
            ka = kural_duzeyi(rs, lambda r: cikti_f1(r, "A"))
            kb = kural_duzeyi(rs, lambda r: cikti_f1(r, "B"))
            kg = kural_duzeyi(rs, lambda r: cikti_f1(r, "G"))
            ks = kural_duzeyi(rs, bas_f1)
            for kip, kk in (("A", ka), ("B", kb), ("G", kg), ("S", ks)):
                KURAL[(s, grup, kosul, kip)] = kk
            kot = sum(1 for k in ka if ka[k] < ks[k])                      # kesin
            kot_ham = sum(1 for k in ka if float(ka[k]) < float(ks[k]))    # kayan nokta ile
            benim["olcutler"][f"{s}|{grup}|{kosul}"] = {
                "deneme": len(rs), "gecerli": sum(1 for r in rs if r["gecerli"]),
                "n_kural": len(ka), "n_kural_G": len(kg),
                "makroA": ort(ka.values()), "makroB": ort(kb.values()),
                "makroG": ort(kg.values()), "makroS": ort(ks.values()),
                "kotulesen": kot, "kazancA": ort(ka.values()) - ort(ks.values()),
                "_kotulesen_esiksiz": kot_ham}

for s in SETLER:
    for kosul in ["aciklama", "ornekli", "dongu"]:
        rs = [r for r in VERI[(s, "g1")] if r["gorev"] == "uretim" and r["kosul"] == kosul]
        ka = kural_duzeyi(rs, lambda r: cikti_f1(r, "A"))
        benim["uretim"][f"{s}|{kosul}"] = {"gecerli": sum(1 for r in rs if r["gecerli"]), "deneme": len(rs),
                                           "makroA": ort(ka.values()), "n": len(ka)}

for kip in ["A", "B", "G"]:
    for grup in [G1, G2]:
        lst = []
        for s in SETLER[1:]:
            for kosul in KOSUL:
                e = karsilastir(KURAL[("tam", grup, kosul, kip)], KURAL[(s, grup, kosul, kip)])
                e["ad"] = f"{s} - tam | {kosul}"; lst.append(e)
        ps = [e["p_wilcoxon"] for e in lst]
        for e, h16, h12 in zip(lst, holm(ps, 16), holm(ps, 12)):
            e["holm"] = h16; e["holm12"] = h12
        benim["ablasyon"][f"{kip}|{grup}"] = lst

for grup, kisa in ((G3A, "3a"), (G3B, "3b")):
    for s in SETLER[1:]:
        for kosul in KOSUL:
            e = karsilastir(KURAL[("tam", grup, kosul, "A")], KURAL[(s, grup, kosul, "A")], testli=False)
            e["ad"] = f"{s} - tam | {kisa}  | {kosul}"; benim["gercek_hata"].append(e)

# ---- karşılaştırma
yazar = json.loads(YAZAR.read_text(encoding="utf8"))
hucre = 0; uyusmaz = []
def kar(yol, a, b):
    global hucre
    hucre += 1
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None or not np.isfinite(a) or abs(a - b) > TOL:
            uyusmaz.append((yol, a, b))
    elif a != b:
        uyusmaz.append((yol, a, b))

yaz("K-53 ablasyon istatistikleri, bağımsız denetim (", "tohum", TOHUM, ", tolerans", TOL, ")")
yaz("Kayıt sayıları:", {f"{s}_{g}": len(v) for (s, g), v in VERI.items()} == {f"{s}_{g}": BEKLENEN[g] for s in SETLER for g in BEKLENEN})
yaz("Destek tutarsız kural sayısı:", len(tutarsiz), "; destek bilinen kural:", len(DESTEK),
    "; destek 0 olan:", sum(1 for v in DESTEK.values() if v == 0))
yd = yazar.get("destek", {})
yaz("Yazarın destek sözlüğü ile ortak kural:", len(set(yd) & set(DESTEK)), "/", len(yd),
    "; farklı değer:", sum(1 for k in yd if k in DESTEK and DESTEK[k] != yd[k]))
yaz("3b ölçülen görev kimliği:", len(OLCULUR), "; g3 kayıtlarında eşleşen is_id:",
    len({r['is_id'] for r in VERI[('tam', 'g3')]} & OLCULUR))

for key, e in benim["olcutler"].items():
    if key not in yazar["olcutler"]:
        uyusmaz.append(("olcutler|" + key, "eksik(yazar)", None)); continue
    y = yazar["olcutler"][key]
    for f in ["deneme", "gecerli", "n_kural", "n_kural_G", "makroA", "makroB", "makroG", "makroS", "kotulesen", "kazancA"]:
        kar(f"olcutler|{key}|{f}", e[f], y.get(f))
    if e["kotulesen"] != e["_kotulesen_esiksiz"]:
        yaz("Not: eşiksiz kötüleşen farklı:", key, e["kotulesen"], e["_kotulesen_esiksiz"])
for key in yazar["olcutler"]:
    if key not in benim["olcutler"]:
        uyusmaz.append(("olcutler|" + key, None, "fazla(yazar)"))
for key, e in benim["uretim"].items():
    y = yazar["uretim"].get(key, {})
    for f in ["gecerli", "deneme", "makroA", "n"]:
        kar(f"uretim|{key}|{f}", e[f], y.get(f))
ALAN = ["n", "ort1", "ort2", "fark", "alt", "ust", "iyi", "kotu", "n0", "p_wilcoxon", "p_isaret", "r", "holm", "holm12"]
for key, lst in benim["ablasyon"].items():
    ylst = {e["ad"]: e for e in yazar["ablasyon"].get(key, [])}
    for e in lst:
        y = ylst.get(e["ad"], {})
        for f in ALAN:
            kar(f"ablasyon|{key}|{e['ad']}|{f}", e[f], y.get(f))
ygh = {e["ad"]: e for e in yazar["gercek_hata"]}
for e in benim["gercek_hata"]:
    y = ygh.get(e["ad"], {})
    for f in ["n", "ort1", "ort2", "fark", "alt", "ust", "iyi", "kotu"]:
        kar(f"gercek_hata|{e['ad']}|{f}", e[f], y.get(f))

yaz("")
yaz("Karşılaştırılan hücre:", hucre)
yaz("Uyuşmayan hücre (|fark| >", TOL, "):", len(uyusmaz))
for yol, a, b in uyusmaz:
    yaz("  UYUSMAZ", yol, "denetci=", a, "yazar=", b)

yaz("")
yaz("Ablasyon özeti (A; fark, n, p_wilcoxon, holm16, holm12, %95 GA):")
for grup in [G1, G2]:
    for e in benim["ablasyon"][f"A|{grup}"]:
        yaz(f"  {grup[:7]} | {e['ad']}: fark={e['fark']:+.4f} n={e['n']} p={e['p_wilcoxon']:.5f} "
            f"holm={e['holm']:.5f} holm12={e['holm12']:.5f} GA=[{e['alt']:+.4f}, {e['ust']:+.4f}]")
yaz("")
yaz("Birincil Holm (16) ile anlamlı (<0.05) test sayısı, kip A:",
    {g[:7]: sum(1 for e in benim['ablasyon'][f'A|{g}'] if e['holm'] < 0.05) for g in [G1, G2]})
yaz("")
yaz("Not (denetçi): F1 ve kural ortalamaları kesin rasyonel (Fraction) hesaplandı. Aynı hesap kayan noktayla ve")
yaz("tam eşitlik sınamasıyla yapılınca 10 hücre (veri_50/veri_25 - tam | geri_bildirim; p_wilcoxon ve r) farklı çıkıyordu:")
yaz("1/18, 1/15, 2/15 gibi eşit mutlak farklar 1e-16 düzeyinde farklı göründüğü için bağlı sıra sayılmıyordu.")
yaz("Yazarın değerleri kesin (bağlı) hesapla uyuşuyor; holm/holm12 her iki yolda da aynı (ilgili testlerde 1).")
CIKTI.write_text("\n".join(satirlar) + "\n", encoding="utf8")

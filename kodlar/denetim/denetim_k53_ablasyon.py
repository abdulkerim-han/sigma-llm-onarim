# BENIOKU: D-18. denetim_k53.py'nin kopyasi; K-53 ikinci Kaggle oturumu (notebook083974b84e, ablasyon) ciktisina uygulanir. tam_r8 yarim oldugu icin alinmaz (K-55).
# Ham kayit.jsonl dosyalarindan sayar; kosunun ozet.json, ortam ve donusum kayitlariyla karsilastirir; K-53 ana ailesinin
# (dorduncu ek) makro-F1 farklarini ve kesin Wilcoxon + Holm degerlerini istatistik_k53.py'den bagimsiz hesaplar.
# Kural, istem ya da olay metni yazdirmaz (Defender); yalniz sayilar.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\denetim\denetim_k53_ablasyon.py > sonuclar_loglar\denetim_k53_ablasyon.txt
import collections, glob, hashlib, itertools, json, os, re, sys
import yaml
sys.stdout.reconfigure(encoding='utf-8')

O = 'sonuclar_loglar/kaggle_k53_ablasyon_20261220/olcum/'
D16 = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/'
YEREL_G1 = 'sonuclar_loglar/yeni_deney_20261129_152229/kayit.jsonl'   # K-44 Llama-LoRA 1. grup (yerel); gorev listesi referansi
SETLER = ['gercek_yok', 'v1_boyu', 'tam', 'geri_bildirimsiz', 'bozmasiz', 'yalniz_duzeltme', 'yalniz_uretim', 'veri_50', 'veri_25']
BEKLENEN = {'g1': 459, 'g2': 492, 'g3': 108}
YARIM = {('bozmasiz', 'g2'): 176, ('yalniz_duzeltme', 'g2'): 214}
KOSULLAR = {'duzeltme': ['amac', 'geri_bildirim'], 'uretim': ['aciklama', 'ornekli', 'dongu']}

hata, sayac = [], [0]
def kontrol(kosul, mesaj):
    sayac[0] += 1
    print(('  TAMAM  ' if kosul else '  HATA   ') + mesaj)
    if not kosul:
        hata.append(mesaj)

def oku(p):
    return [json.loads(l) for l in open(p, encoding='utf-8')]

def jload(p):
    return json.load(open(p, encoding='utf-8'))

# ------------------------------------------------------------ beklenen gorev listeleri (deney.py sirasi)
AM = list(yaml.safe_load(open('kodlar/yeni_deney/amaclar.yml', encoding='utf-8')))
G1 = jload('veriler/kahin/gorevler.json')
G2 = jload('veriler/kahin/gorevler_gorulmeyen.json')
G3 = jload('veriler/kahin/gorevler_gercek_gecmis.json')
yerel = oku(YEREL_G1)
yerel_gercek = {r['is_id'] for r in yerel if r['tur_grubu'] == 'gercek_hata'}
g1_isler = [(f'gercek__{k}', 'duzeltme') for k in AM if f'gercek__{k}' in yerel_gercek] + \
           [(g['gorev_id'], 'duzeltme') for g in G1 if g['kural_id'] in AM] + [(f'uretim__{k}', 'uretim') for k in AM]
def sira(isler, tekrar=3):
    return [(i, k, t) for i, gorev in isler for k in KOSULLAR[gorev] for t in range(tekrar)]
BEK_SIRA = {'g1': sira(g1_isler),
            'g2': sira([(g['gorev_id'], 'duzeltme') for g in G2 if g['kural_id'] in AM]),
            'g3': sira([(g['gorev_id'], 'duzeltme') for g in G3 if g['kural_id'] in AM])}
print(f'Beklenen deneme: g1 {len(BEK_SIRA["g1"])} (gercek hata {len(yerel_gercek)}, bozma {sum(g["kural_id"] in AM for g in G1)}, uretim {len(AM)} kural), '
      f'g2 {len(BEK_SIRA["g2"])}, g3 {len(BEK_SIRA["g3"])}')

# ------------------------------------------------------------ olay metni -> bolum (sizinti denetimi icin)
ALAN = ['Image', 'OriginalFileName', 'CommandLine', 'ParentImage', 'ParentCommandLine', 'User', 'IntegrityLevel', 'CurrentDirectory']
def olay_metni(ev):
    def kisalt(v):
        v = str(v if v is not None else '')
        return v if len(v) <= 400 else v[:400] + ' ...[truncated]'
    return '\n'.join(f'    {k}: {kisalt(ev.get(k, ""))}' for k in ALAN)
satirlar = jload('veriler/kahin/degerlendirme_olaylari.json')
temsilci = {}
for s in satirlar:
    temsilci.setdefault(s['anahtar'], s)
metin_bolum = collections.defaultdict(set)
for a_, s in temsilci.items():
    metin_bolum[olay_metni(s)].add(s['bolum'])
OLAY_RE = re.compile(r'(?:^|\n)  - event \d+:\n')
def bloklar(istem):
    """istemdeki olay bloklari: (bolum kumesi ya da None, bolum basligi). Bolumler '\\n\\n' ile ayrilir."""
    out = []
    for parca in istem.split('\n\n'):
        bas = parca.split('\n', 1)[0]
        tur = 'FP' if 'MATCHES' in bas or 'MATCHED' in bas or 'must NOT match' in bas else ('FN' if 'MISS' in bas or 'MUST match' in bas else '?')
        konum = [m.end() for m in OLAY_RE.finditer(parca)]
        bas_konum = [m.start() for m in OLAY_RE.finditer(parca)]
        for i, e in enumerate(konum):
            son = bas_konum[i + 1] if i + 1 < len(bas_konum) else len(parca)
            out.append((metin_bolum.get(parca[e:son]), tur))
    return out

# ------------------------------------------------------------ yardimcilar
def olcut(t):
    tp, fp, fn = t['TP'], t['FP'], t['FN']
    return (tp / (tp + fp) if tp + fp else None, tp / (tp + fn) if tp + fn else None,
            2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None)
def esit(a, b):
    return (a is None and b is None) or (a is not None and b is not None and abs(a - b) < 1e-9)
def olcut_dogru(t):
    p, r, f = olcut(t)
    return esit(p, t['precision']) and esit(r, t['recall']) and esit(f, t['F1'])
def tohum(i, t):
    return int(hashlib.sha1(f'{i}|{t}'.encode()).hexdigest()[:8], 16)
def ort3(v):
    v = [x for x in v if x is not None]
    return round(sum(v) / len(v), 3) if v else None

VERI = {}
baslangic_ref = {}   # is_id -> (baslangic, hazir_test) ilk gorulen
bas_fark = collections.Counter()
model_ozet = collections.defaultdict(set)

for s in SETLER:
    for g in ('g1', 'g2', 'g3'):
        k = f'{O}yeni_deney_k53_{s}_{g}'
        if not os.path.isdir(k):
            continue
        print(f'\n=== {s} / {g} ===')
        R = oku(k + '/kayit.jsonl')
        VERI[s, g] = R
        bek = YARIM.get((s, g), BEKLENEN[g])
        anahtar = [(r['is_id'], r['kosul'], r['tekrar']) for r in R]
        # 1. sayim, teklik, eksik/fazla
        kontrol(len(R) == bek, f'kayit sayisi {len(R)} (beklenen {bek}{", yarim set" if (s, g) in YARIM else ""})')
        kontrol(len(set(anahtar)) == len(R), f'tekil (is_id, kosul, tekrar) {len(set(anahtar))}')
        fazla = set(anahtar) - set(BEK_SIRA[g])
        kontrol(not fazla, f'gorev listesinde olmayan deneme {len(fazla)}')
        if (s, g) in YARIM:
            kontrol(anahtar == BEK_SIRA[g][:len(R)], f'yarim set deney.py sirasinin ilk {len(R)} denemesi (atlanan yok)')
        else:
            eksik = set(BEK_SIRA[g]) - set(anahtar)
            kontrol(not eksik, f'eksik deneme {len(eksik)} (beklenen {len(BEK_SIRA[g])})')
            kontrol(anahtar == BEK_SIRA[g], 'kayit sirasi deney.py sirasiyla ayni')
        # 2. model adi ve ortam
        ad = f'llama3.1-k53-{s.replace("_", "-")}'   # olcum_k53_kaggle.py adlandirmasi (Ollama adi: alt cizgi yerine tire)
        kontrol({r['model'] for r in R} == {ad}, f'model alani tek ve sete uygun ({len({r["model"] for r in R})} ad)')
        ay = jload(k + '/ayarlar.json')
        kontrol(ay['model'] == ad and ay['tekrar'] == 3 and ay['tur'] == 3 and ay['ornek'] == 5 and ay['sinir'] == 0 and not ay['sahte'],
                'ayarlar.json: model, tekrar 3, tur 3, ornek 5, sinir 0, sahte degil')
        bek_gorev = {'g1': '', 'g2': 'veriler/kahin/gorevler_gorulmeyen.json', 'g3': 'veriler/kahin/gorevler_gercek_gecmis.json'}[g]
        kontrol(ay['gorevler'].replace('\\', '/') == bek_gorev, f'ayarlar.json gorev dosyasi gruba uygun')
        ortamlar = sorted(glob.glob(k + '/ortam_*.json'))
        for f in ortamlar:
            o = jload(f)
            kontrol(o['ollama'] == '0.40.22' and set(o['modeller']) == {ad + ':latest'} and o['gpu'].startswith('Tesla T4'),
                    f'{os.path.basename(f)}: Ollama 0.40.22, Tesla T4, yalniz {ad} (ozet {list(o["modeller"].values())[0][:12]})')
            model_ozet[s].update(o['modeller'].values())
        # 3. tohum
        kontrol(all(r['tohum'] == tohum(r['is_id'], r['tekrar']) for r in R), 'tohum == sha1(is_id|tekrar)[:8]')
        # tur grubu
        tg = collections.Counter(r['tur_grubu'] for r in R)
        bek_tg = {'g1': {'gercek_hata', 'kontrollu_bozma', 'uretim'}, 'g2': {'gorulmeyen_bozma'}, 'g3': {'gercek_gecmis'}}[g]
        kontrol(set(tg) <= bek_tg, f'tur_grubu {dict(tg)}')
        # 4. olcutler
        dz = [r for r in R if r['gorev'] == 'duzeltme']
        kontrol(all(r['gecerli'] == bool(r.get('test')) for r in R), 'gecerli=True <=> test sayimi var')
        kontrol(all(olcut_dogru(r['test']) for r in R if r.get('test')), 'test P/R/F1 TP/FP/FN ile ayni')
        kontrol(all(olcut_dogru(r[b]) for r in R if r['gecerli'] for b in ('gelistirme', 'dogrulama')), 'secilen aday gelistirme/dogrulama P/R/F1 tutarli')
        kontrol(all(r.get('baslangic') and all(olcut_dogru(r['baslangic'][b]) for b in ('duzeltme', 'dogrulama', 'test')) for r in dz),
                'baslangic (3 bolum) P/R/F1 tutarli, her duzeltme kaydinda var')
        kontrol(all(r['hazir_test'] is None or olcut_dogru(r['hazir_test']) for r in R), 'hazir_test P/R/F1 tutarli')
        def kazanc_dogru(r):
            if not r['gecerli'] or r['test']['F1'] is None or r['baslangic']['test']['F1'] is None:
                return 'onarim_kazanci' not in r
            return 'onarim_kazanci' in r and abs(r['onarim_kazanci'] - (r['test']['F1'] - r['baslangic']['test']['F1'])) < 1e-9
        kontrol(all(kazanc_dogru(r) for r in dz), 'onarim_kazanci = test F1 - baslangic test F1 (tanimsizsa yok)')
        kontrol(all(r.get('secilen_tur') is None or 1 <= r['secilen_tur'] <= len(r['turlar']) for r in R), 'secilen_tur 1..tur sayisi')
        kontrol(all(len(r['turlar']) <= 3 for r in R), 'tur sayisi en fazla 3')
        # 5. baslangic determinizmi (setler arasi)
        for r in dz:
            v = (r['baslangic'], r['hazir_test'])
            if r['is_id'] in baslangic_ref:
                bas_fark[r['is_id'] != '' and baslangic_ref[r['is_id']] != v] += 1
            else:
                baslangic_ref[r['is_id']] = v
        # 6. sizinti
        gb = [r for r in dz if r['kosul'] == 'geri_bildirim' and r['turlar']]
        kontrol(all(r['turlar'][0]['gelistirme_fp'] == r['baslangic']['duzeltme']['FP'] and r['turlar'][0]['gelistirme_fn'] == r['baslangic']['duzeltme']['FN'] for r in gb),
                f'geri bildirim 1. tur FP/FN = baslangic gelistirme sayimi ({len(gb)} deneme)')
        ayirt = sum((r['baslangic']['duzeltme']['FP'], r['baslangic']['duzeltme']['FN']) != (r['baslangic']['test']['FP'], r['baslangic']['test']['FN']) for r in gb)
        print(f'  BILGI  gelistirme ve test FP/FN sayimi farkli (ayirt edilebilir) deneme: {ayirt}/{len(gb)}')
        kontrol(all(t['fp_gosterilen'] <= min(5, t.get('gelistirme_fp', 5)) and t['fn_gosterilen'] <= min(5, t.get('gelistirme_fn', 5)) for r in R for t in r['turlar']),
                'gosterilen FP/FN en fazla 5 ve gelistirmedeki sayiyi asmiyor')
        kontrol(all(t['fp_gosterilen'] + t['fn_gosterilen'] == 0 and len(r['turlar']) <= 1 for r in R if r['kosul'] in ('amac', 'aciklama', 'ornekli') for t in r['turlar']),
                'amac/aciklama/ornekli kosullarinda FP/FN gosterilmiyor, tek tur')
        # istem metnindeki olay bloklari -> degerlendirme_olaylari bolumu
        say = collections.Counter(); sayi_uyum = [0, 0]
        for r in R:
            for t in r['turlar']:
                for d in t['denemeler']:
                    bl = bloklar(d['istem'])
                    for bs, tur in bl:
                        if bs is None:
                            say['eslesmeyen'] += 1
                        elif bs == {'duzeltme'}:
                            say['duzeltme'] += 1
                        elif 'duzeltme' in bs:
                            say['belirsiz'] += 1
                        else:
                            say['dogrulama/test'] += 1
                    if r['gorev'] == 'duzeltme':
                        sayi_uyum[1] += 1
                        nfp = sum(1 for _, tu in bl if tu == 'FP'); nfn = sum(1 for _, tu in bl if tu == 'FN')
                        sayi_uyum[0] += (nfp, nfn) == (t['fp_gosterilen'], t['fn_gosterilen'])
        kontrol(say['dogrulama/test'] == 0 and say['eslesmeyen'] == 0,
                f'istemlerdeki olay bloklari: duzeltme {say["duzeltme"]}, belirsiz {say["belirsiz"]}, dogrulama/test {say["dogrulama/test"]}, eslesmeyen {say["eslesmeyen"]}')
        if dz:
            kontrol(sayi_uyum[0] == sayi_uyum[1], f'duzeltme istemlerinde FP/FN blok sayisi = kayittaki gosterilen sayi ({sayi_uyum[0]}/{sayi_uyum[1]} istem)')
        # 7. ozet.json
        if not os.path.exists(k + '/ozet.json'):
            print('  BILGI  ozet.json yok (yarim set); bagimsiz ozet asagida')
        oz = jload(k + '/ozet.json')['gruplar'] if os.path.exists(k + '/ozet.json') else None
        gr = collections.defaultdict(list)
        for r in R:
            gr[(r['tur_grubu'] if r['gorev'] == 'duzeltme' else 'uretim') + '|' + r['kosul']].append(r)
        for key in sorted(gr):
            ys = gr[key]; gec = [r for r in ys if r['gecerli']]
            f1 = ort3([r['test']['F1'] for r in gec])
            if oz is None:
                print(f'  BILGI  {key}: gecerli {len(gec)}/{len(ys)}, F1 {f1}')
                continue
            o = oz.get(key, {})
            ok = o.get('deneme') == len(ys) and o.get('gecerli') == len(gec) and esit(o.get('F1'), f1) \
                and esit(o.get('precision'), ort3([r['test']['precision'] for r in gec])) and esit(o.get('recall'), ort3([r['test']['recall'] for r in gec]))
            if not key.startswith('uretim'):
                ok = ok and esit(o.get('baslangic_F1'), ort3([r['baslangic']['test']['F1'] for r in ys])) \
                    and esit(o.get('onarim_kazanci'), ort3([r.get('onarim_kazanci') for r in gec]))
            kontrol(ok, f'ozet.json {key}: gecerli {len(gec)}/{len(ys)} (ozet {o.get("gecerli")}/{o.get("deneme")}), F1 {f1} (ozet {o.get("F1")})')

# ------------------------------------------------------------ capraz
print('\n=== CAPRAZ KONTROLLER ===')
kontrol(bas_fark[True] == 0, f'ayni is_id icin baslangic (3 bolum) ve hazir_test butun K-53 setlerinde ayni ({bas_fark[False]} karsilastirma, {len(baslangic_ref)} is)')
d16 = [r for p in sorted(glob.glob(D16 + 'yeni_deney_colab_llama*/kayit.jsonl')) for r in oku(p)]
fk = [(r['baslangic'], r['hazir_test']) != baslangic_ref[r['is_id']] for r in d16 if r['is_id'] in baslangic_ref]
kontrol(len(fk) > 0 and not any(fk), f'D-16 Llama kayitlariyla baslangic ve hazir_test ayni ({len(fk)} kayit, farkli {sum(fk)})')
yk = [r for r in yerel if r['gorev'] == 'duzeltme' and r['is_id'] in baslangic_ref]
yfark = sum((r['baslangic'], r['hazir_test']) != baslangic_ref[r['is_id']] for r in yk)
print(f'  BILGI  yerel K-44 Llama-LoRA 1. grup kaydiyla (farkli ortam) baslangic/hazir_test farkli kayit: {yfark}/{len(yk)}')
uk = collections.defaultdict(set)
for (s, g), R in VERI.items():
    for r in R:
        if r['gorev'] == 'uretim':
            uk[r['is_id']].add(json.dumps(r['hazir_test'], sort_keys=True))
kontrol(all(len(v) == 1 for v in uk.values()), f'uretim kayitlarinda hazir_test setler arasi ayni ({len(uk)} is)')
kontrol(all(len(v) == 1 for v in model_ozet.values()), 'her setin Ollama ozeti g1/g2/g3 ortam kayitlarinda tek: ' +
        ', '.join(f'{s} {list(v)[0][:12]}' for s, v in model_ozet.items()))
kontrol(len({list(v)[0] for v in model_ozet.values()}) == len(model_ozet), 'setlerin Ollama ozetleri birbirinden farkli')
for s in SETLER:
    ds = sorted(glob.glob(f'{O}donusum/{s}_*.json'))
    kontrol(len(ds) == 1, f'{s}: donusum kaydi {len(ds)} (tek oturum, tek GGUF)')
    for f in ds:
        d = jload(f)
        kontrol(d['adaptor'].rstrip('/').split('/')[-2] == s and d['r'] == d['alpha'] == 16 and d['surum']['unsloth'] == '2026.12.10' and len(d['sha256']) == 64,
                f'{os.path.basename(f)}: adaptor yolu sete uygun, r=alpha=16, Unsloth 2026.12.10, GGUF {d["sha256"][:12]} ({d["boyut"]} bayt)')
gg = [jload(f)['sha256'] for f in glob.glob(f'{O}donusum/*.json')]
kontrol(len(set(gg)) == len(gg), f'GGUF ozetleri setler arasi farkli ({len(gg)})')
ad = [json.dumps(jload(f)['adaptor_ozet'], sort_keys=True) for f in glob.glob(f'{O}donusum/*.json')]
kontrol(len(set(ad)) == len(ad), 'adaptor dosya ozetleri setler arasi farkli')
print('  BILGI  donusum kayitlarinda llama.cpp surumu bos; GGUF sha256 ile Ollama manifest ozeti dogrudan eslenemez (biri dosya, biri manifest).')

# ------------------------------------------------------------ 8. K-53 ana aile (dorduncu ek), bagimsiz
print('\n=== K-53 ANA AILE: makro-F1 (kural duzeyi, olcut A), kesin Wilcoxon, Holm ===')
def kural_f1(R, grup_suz, kosul):
    gorev = collections.defaultdict(list); kural_of = {}
    for r in R:
        if r['gorev'] != 'duzeltme' or r['kosul'] != kosul or not grup_suz(r):
            continue
        b = r['baslangic']['test']
        if b['TP'] + b['FN'] == 0:
            continue
        t = r['test'] if r['gecerli'] else b
        f = 2 * t['TP'] / (2 * t['TP'] + t['FP'] + t['FN'])
        gorev[r['is_id']].append(f); kural_of[r['is_id']] = r['kural_id']
    kural = collections.defaultdict(list)
    for i, v in gorev.items():
        kural[kural_of[i]].append(sum(v) / len(v))
    return {k: sum(v) / len(v) for k, v in kural.items()}, gorev

def wilcoxon_kesin(d):
    d = [x for x in d if abs(x) > 1e-12]
    n = len(d)
    if n == 0:
        return 1.0, 0
    a = sorted(range(n), key=lambda i: round(abs(d[i]), 12))
    rank = [0.0] * n; i = 0
    while i < n:
        j = i
        while j + 1 < n and round(abs(d[a[j + 1]]), 12) == round(abs(d[a[i]]), 12):
            j += 1
        for m in range(i, j + 1):
            rank[a[m]] = (i + j) / 2 + 1
        i = j + 1
    orta = n * (n + 1) / 4
    gozlenen = abs(sum(rank[i] for i in range(n) if d[i] > 0) - orta)
    uc = 0
    for isaret in itertools.product((0, 1), repeat=n):
        if abs(sum(r for r, s in zip(rank, isaret) if s) - orta) >= gozlenen - 1e-9:
            uc += 1
    return uc / 2 ** n, n

GRUP = {'g1': lambda r: r['tur_grubu'] == 'kontrollu_bozma', 'g2': lambda r: True}
testler = []
for g in ('g1', 'g2'):
    for kos in ('amac', 'geri_bildirim'):
        ref, gref = kural_f1(VERI['gercek_yok', g], GRUP[g], kos)
        for s in ('v1_boyu', 'tam'):
            yeni, gyeni = kural_f1(VERI[s, g], GRUP[g], kos)
            kontrol(set(ref) == set(yeni) and all(len(gref[i]) == 3 for i in gref) and all(len(gyeni[i]) == 3 for i in gyeni),
                    f'{s}-gercek_yok {g} {kos}: ayni kural kumesi ({len(ref)}), her gorevde 3 tekrar ({len(gref)} gorev)')
            ks = sorted(set(ref) & set(yeni))
            m1 = sum(ref[k] for k in ks) / len(ks); m2 = sum(yeni[k] for k in ks) / len(ks)
            p, n0 = wilcoxon_kesin([yeni[k] - ref[k] for k in ks])
            testler.append(dict(set=s, grup=g, kosul=kos, n=len(ks), n0=n0, ort1=m1, ort2=m2, fark=m2 - m1, p=p))
# Holm
sirali = sorted(range(len(testler)), key=lambda i: testler[i]['p'])
onceki = 0
for j, i in enumerate(sirali):
    onceki = max(onceki, min(1.0, (len(testler) - j) * testler[i]['p']))
    testler[i]['holm'] = onceki
print(f'  {"set":8} {"grup":4} {"kosul":13} {"n":>3} {"n!=0":>4} {"gercek_yok":>10} {"set":>7} {"fark":>7} {"p":>7} {"Holm":>7}')
for t in testler:
    print(f'  {t["set"]:8} {t["grup"]:4} {t["kosul"]:13} {t["n"]:>3} {t["n0"]:>4} {t["ort1"]:10.4f} {t["ort2"]:7.4f} {t["fark"]:+7.4f} {t["p"]:7.4f} {t["holm"]:7.4f}')
json.dump(testler, open('sonuclar_loglar/denetim_k53_ablasyon_ana_aile.json', 'w', encoding='utf-8'), indent=1)

print(f'\nToplam kontrol: {sayac[0]}')
print('SONUC:', 'HATA YOK' if not hata else f'{len(hata)} HATA: ' + ' | '.join(hata))

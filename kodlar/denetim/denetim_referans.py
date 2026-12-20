# BENIOKU: Claude Sonnet 5.5 referans kosusunun (K-52, K-52 eki; tekrar 1) bagimsiz denetimi (D-19).
# Ham kayit.jsonl dosyalarindan sayar; ozet.json ile, yerel Llama kayitlariyla (K-44 1. grup, D-16 g2/g3) karsilastirir;
# istemlerde gosterilen olaylarin bolumunu D-17 yontemiyle esler; betimsel kural duzeyi makro-F1 tablosunu (A/B/G) hesaplar.
# Istatistik betiklerini kullanmaz. Kural, istem ya da olay metni yazdirmaz; yalniz sayilar.
# Maliyet denemesi (referans_maliyet_denemesi_*) hicbir hesaba girmez; yalniz kayitlarinin referans klasorlerine karismadigi denetlenir.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\denetim\denetim_referans.py > sonuclar_loglar\denetim_referans.txt
import collections, hashlib, json, os, re, sys
import yaml
sys.stdout.reconfigure(encoding='utf-8')

O = 'sonuclar_loglar/referans_sonnet_'
MALIYET = 'sonuclar_loglar/referans_maliyet_denemesi_20261219_143744/kayit.jsonl'
YEREL_G1 = 'sonuclar_loglar/yeni_deney_20261129_152229/kayit.jsonl'   # K-44 Llama-LoRA 1. grup (yerel)
D16 = 'sonuclar_loglar/kaggle_olcum_20261218/sigma_kosu/'
D16_YOL = {'g2': D16 + 'yeni_deney_colab_llama/kayit.jsonl', 'g3': D16 + 'yeni_deney_colab_llama-g3/kayit.jsonl'}
MODEL = 'claude-sonnet-5-5'
BEKLENEN = {'g1': 153, 'g2': 164, 'g3': 36}
KOSULLAR = {'duzeltme': ['amac', 'geri_bildirim'], 'uretim': ['aciklama', 'ornekli', 'dongu']}

hata, sayac = [], [0]
def kontrol(kosul, mesaj):
    sayac[0] += 1
    print(('  TAMAM  ' if kosul else '  HATA   ') + mesaj)
    if not kosul:
        hata.append(mesaj)

def jload(p):
    return json.load(open(p, encoding='utf-8'))
def oku(p):
    return [json.loads(l) for l in open(p, encoding='utf-8')]

# ------------------------------------------------------------ beklenen is sirasi (deney.py, --tekrar 1)
AM = list(yaml.safe_load(open('kodlar/yeni_deney/amaclar.yml', encoding='utf-8')))
G1 = jload('veriler/kahin/gorevler.json')
G2 = jload('veriler/kahin/gorevler_gorulmeyen.json')
G3 = jload('veriler/kahin/gorevler_gercek_gecmis.json')
yerel = oku(YEREL_G1)
yerel_gercek = {r['is_id'] for r in yerel if r['tur_grubu'] == 'gercek_hata'}
g1_isler = [(f'gercek__{k}', 'duzeltme') for k in AM if f'gercek__{k}' in yerel_gercek] + \
           [(g['gorev_id'], 'duzeltme') for g in G1 if g['kural_id'] in AM] + [(f'uretim__{k}', 'uretim') for k in AM]
def sira(isler):
    return [(i, k, 0) for i, gorev in isler for k in KOSULLAR[gorev]]
BEK_SIRA = {'g1': sira(g1_isler),
            'g2': sira([(g['gorev_id'], 'duzeltme') for g in G2 if g['kural_id'] in AM]),
            'g3': sira([(g['gorev_id'], 'duzeltme') for g in G3 if g['kural_id'] in AM])}
OLC3 = {g['gorev_id'] for g in G3 if g['testte_olculur']}   # istatistik_k53.py'deki OLC3 tanimi
print(f'Beklenen deneme: g1 {len(BEK_SIRA["g1"])}, g2 {len(BEK_SIRA["g2"])}, g3 {len(BEK_SIRA["g3"])}; 3b olculen gorev {len(OLC3)}')

# ------------------------------------------------------------ olay metni -> bolum (D-17 yontemi)
ALAN = ['Image', 'OriginalFileName', 'CommandLine', 'ParentImage', 'ParentCommandLine', 'User', 'IntegrityLevel', 'CurrentDirectory']
def olay_metni(ev):
    def kisalt(v):
        v = str(v if v is not None else '')
        return v if len(v) <= 400 else v[:400] + ' ...[truncated]'
    return '\n'.join(f'    {k}: {kisalt(ev.get(k, ""))}' for k in ALAN)
temsilci = {}
for s in jload('veriler/kahin/degerlendirme_olaylari.json'):
    temsilci.setdefault(s['anahtar'], s)
metin_bolum = collections.defaultdict(set)
for s in temsilci.values():
    metin_bolum[olay_metni(s)].add(s['bolum'])
OLAY_RE = re.compile(r'(?:^|\n)  - event \d+:\n')
def bloklar(istem):
    out = []
    for parca in istem.split('\n\n'):
        bas = parca.split('\n', 1)[0]
        tur = 'FP' if 'MATCHES' in bas or 'MATCHED' in bas or 'must NOT match' in bas else ('FN' if 'MISS' in bas or 'MUST match' in bas else '?')
        ms = list(OLAY_RE.finditer(parca))
        for i, m in enumerate(ms):
            son = ms[i + 1].start() if i + 1 < len(ms) else len(parca)
            out.append((metin_bolum.get(parca[m.end():son]), tur))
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
def ort3(v):
    v = [x for x in v if x is not None]
    return round(sum(v) / len(v), 3) if v else None
def cagrilar(r):
    return [d for t in r['turlar'] for d in t['denemeler']]

VERI = {}
for g in ('g1', 'g2', 'g3'):
    k = O + g
    print(f'\n=== referans_sonnet_{g} ===')
    # 0. yarim kayit (kota durmasi): her satir tam JSON, dosya satir sonuyla bitiyor, bos satir yok
    ham = open(k + '/kayit.jsonl', 'rb').read()
    satir = ham.split(b'\n')
    bozuk = 0
    for s in satir[:-1]:
        try:
            json.loads(s)
        except ValueError:
            bozuk += 1
    kontrol(ham.endswith(b'\n') and satir[-1] == b'' and bozuk == 0 and all(satir[:-1]),
            f'kayit.jsonl: {len(satir) - 1} satir, hepsi tam JSON, bos/yarim satir yok, dosya satir sonuyla bitiyor')
    R = oku(k + '/kayit.jsonl')
    VERI[g] = R
    anahtar = [(r['is_id'], r['kosul'], r['tekrar']) for r in R]
    # 1. sayim, teklik, sira, model
    kontrol(len(R) == BEKLENEN[g], f'kayit sayisi {len(R)} (beklenen {BEKLENEN[g]})')
    kontrol(len(set(anahtar)) == len(R), f'tekil (is_id, kosul, tekrar) {len(set(anahtar))}')
    fazla = set(anahtar) - set(BEK_SIRA[g]); eksik = set(BEK_SIRA[g]) - set(anahtar)
    kontrol(not fazla and not eksik, f'fazla deneme {len(fazla)}, eksik deneme {len(eksik)}')
    kontrol(anahtar == BEK_SIRA[g], 'kayit sirasi deney.py is sirasiyla ayni (tekrar 1)')
    kontrol(all(r['tekrar'] == 0 for r in R), 'butun kayitlarda tekrar = 0')
    kontrol({r['model'] for r in R} == {MODEL}, f'kayit model alani yalniz {MODEL}')
    cg = [d for r in R for d in cagrilar(r)]
    mod = collections.Counter(m for d in cg for m in d['yanit'].get('modeller') or ['(yok)'])
    kontrol(all(d['yanit'].get('modeller') and all(m.startswith(MODEL) for m in d['yanit']['modeller']) for d in cg),
            f'her cagrinin modelUsage listesi yalniz {MODEL}* ({dict(mod)})')
    kontrol(all(isinstance(d['yanit'].get('metin'), str) and d['yanit'].get('liste_fiyati_usd') is not None for d in cg),
            f'her cagri tamam (metin ve fiyat alani dolu; kota/hata cagrisi kayda girmemis) ({len(cg)} cagri)')
    kontrol(all(r['turlar'] and all(t['denemeler'] for t in r['turlar']) for r in R), 'her kayitta en az bir tur ve her turda en az bir cagri')
    kontrol(all(r['tohum'] == int(hashlib.sha1(f"{r['is_id']}|{r['tekrar']}".encode()).hexdigest()[:8], 16) for r in R), 'tohum == sha1(is_id|tekrar)[:8]')
    ay = jload(k + '/ayarlar.json')
    bek_gorev = {'g1': '', 'g2': 'veriler/kahin/gorevler_gorulmeyen.json', 'g3': 'veriler/kahin/gorevler_gercek_gecmis.json'}[g]
    kontrol(ay['model'] == MODEL and ay['tekrar'] == 1 and ay['tur'] == 3 and ay['ornek'] == 5 and ay['sinir'] == 0 and not ay['sahte']
            and ay['gorev'] == 'hepsi' and ay['gorevler'].replace('\\', '/') == bek_gorev,
            f'ayarlar.json: model, tekrar 1, tur 3, ornek 5, sinir 0, gorev dosyasi gruba uygun (devam={ay.get("devam")!r})')
    tg = collections.Counter(r['tur_grubu'] for r in R)
    bek_tg = {'g1': {'gercek_hata', 'kontrollu_bozma', 'uretim'}, 'g2': {'gorulmeyen_bozma'}, 'g3': {'gercek_gecmis'}}[g]
    kontrol(set(tg) == bek_tg, f'tur_grubu {dict(tg)}')
    # 2. hesap tutarliligi
    dz = [r for r in R if r['gorev'] == 'duzeltme']
    kontrol(all(r['gecerli'] == bool(r.get('test')) for r in R), 'gecerli=True <=> test sayimi var')
    kontrol(all(olcut_dogru(r['test']) for r in R if r.get('test')), 'test P/R/F1 TP/FP/FN ile ayni')
    kontrol(all(olcut_dogru(r[b]) for r in R if r['gecerli'] for b in ('gelistirme', 'dogrulama')), 'secilen aday gelistirme/dogrulama P/R/F1 tutarli')
    kontrol(all(r.get('baslangic') and all(olcut_dogru(r['baslangic'][b]) for b in ('duzeltme', 'dogrulama', 'test')) for r in dz),
            'baslangic (3 bolum) P/R/F1 tutarli, her duzeltme kaydinda var')
    hz = jload(k + '/hazir_kurallar.json')
    kontrol(all(r['hazir_test'] is None or olcut_dogru(r['hazir_test']) for r in R), 'hazir_test P/R/F1 tutarli')
    kontrol(all(r['hazir_test'] == hz.get(r['kural_id']) for r in R), 'hazir_test = hazir_kurallar.json degeri')
    def kazanc_dogru(r):
        if not r['gecerli'] or r['test']['F1'] is None or r['baslangic']['test']['F1'] is None:
            return 'onarim_kazanci' not in r
        return 'onarim_kazanci' in r and abs(r['onarim_kazanci'] - (r['test']['F1'] - r['baslangic']['test']['F1'])) < 1e-9
    kontrol(all(kazanc_dogru(r) for r in dz), 'onarim_kazanci = test F1 - baslangic test F1 (tanimsizsa yok)')
    kontrol(all(len(r['turlar']) <= 3 and (r.get('secilen_tur') is None or 1 <= r['secilen_tur'] <= len(r['turlar'])) for r in R),
            'tur sayisi <= 3, secilen_tur 1..tur sayisi')
    # 4. sizinti
    gb = [r for r in dz if r['kosul'] == 'geri_bildirim']
    kontrol(all(r['turlar'][0]['gelistirme_fp'] == r['baslangic']['duzeltme']['FP'] and r['turlar'][0]['gelistirme_fn'] == r['baslangic']['duzeltme']['FN'] for r in gb),
            f'geri bildirim 1. tur FP/FN = baslangic gelistirme sayimi ({len(gb)} deneme)')
    kontrol(all(t['fp_gosterilen'] <= min(5, t.get('gelistirme_fp', 5)) and t['fn_gosterilen'] <= min(5, t.get('gelistirme_fn', 5)) for r in R for t in r['turlar']),
            'gosterilen FP/FN en fazla 5 ve gelistirmedeki sayiyi asmiyor')
    kontrol(all(t['fp_gosterilen'] + t['fn_gosterilen'] == 0 and len(r['turlar']) <= 1 for r in R if r['kosul'] in ('amac', 'aciklama', 'ornekli') for t in r['turlar']),
            'amac/aciklama/ornekli kosullarinda FP/FN gosterilmiyor, tek tur')
    say = collections.Counter(); uyum = [0, 0]
    for r in R:
        for t in r['turlar']:
            for d in t['denemeler']:
                bl = bloklar(d['istem'])
                for bs, _ in bl:
                    say['eslesmeyen' if bs is None else 'duzeltme' if bs == {'duzeltme'} else 'belirsiz' if 'duzeltme' in bs else 'dogrulama/test'] += 1
                if r['gorev'] == 'duzeltme':
                    uyum[1] += 1
                    uyum[0] += (sum(tu == 'FP' for _, tu in bl), sum(tu == 'FN' for _, tu in bl)) == (t['fp_gosterilen'], t['fn_gosterilen'])
    kontrol(say['dogrulama/test'] == 0 and say['eslesmeyen'] == 0,
            f'istemlerdeki olay bloklari: duzeltme {say["duzeltme"]}, belirsiz {say["belirsiz"]}, dogrulama/test {say["dogrulama/test"]}, eslesmeyen {say["eslesmeyen"]}')
    kontrol(uyum[0] == uyum[1], f'duzeltme istemlerinde FP/FN blok sayisi = kayittaki gosterilen sayi ({uyum[0]}/{uyum[1]} istem)')
    # 5. ozet.json
    oz = jload(k + '/ozet.json')['gruplar']
    gr = collections.defaultdict(list)
    for r in R:
        gr[(r['tur_grubu'] if r['gorev'] == 'duzeltme' else 'uretim') + '|' + r['kosul']].append(r)
    # ozet.json ayrica '*_kural_bazinda' dokumleri tasir (deney.py ozet()); ilk surum bunlari fazla anahtar sayip yanlis HATA verdi (D-19)
    kontrol({x for x in oz if '|' in x} == set(gr), f'ozet.json grup|kosul anahtarlari bagimsiz gruplamayla ayni ({len(gr)}; ek dokumler: {sorted(x for x in oz if "|" not in x)})')
    for key in sorted(gr):
        ys = gr[key]; gec = [r for r in ys if r['gecerli']]
        f1 = ort3([r['test']['F1'] for r in gec]); o = oz.get(key, {})
        ok = o.get('deneme') == len(ys) and o.get('gecerli') == len(gec) and esit(o.get('F1'), f1) \
            and esit(o.get('precision'), ort3([r['test']['precision'] for r in gec])) and esit(o.get('recall'), ort3([r['test']['recall'] for r in gec]))
        if not key.startswith('uretim'):
            ok = ok and esit(o.get('baslangic_F1'), ort3([r['baslangic']['test']['F1'] for r in ys])) \
                and esit(o.get('onarim_kazanci'), ort3([r.get('onarim_kazanci') for r in gec]))
        kontrol(ok, f'ozet.json {key}: gecerli {len(gec)}/{len(ys)} (ozet {o.get("gecerli")}/{o.get("deneme")}), F1 {f1} (ozet {o.get("F1")})')

# ------------------------------------------------------------ 3. yerel modellerle karsilastirma
print('\n=== YEREL MODELLERLE KARSILASTIRMA (baslangic ve hazir_test) ===')
def kars(R, Y, ad):
    ref = {}
    for r in Y:
        ref.setdefault(r['is_id'], (r.get('baslangic'), r['hazir_test']))
    ortak = [r for r in R if r['is_id'] in ref]
    fark = sum((r.get('baslangic'), r['hazir_test']) != ref[r['is_id']] for r in ortak)
    kontrol(len(ortak) == len(R) and fark == 0, f'{ad}: {len(ortak)}/{len(R)} kaydin isi yerel kayitta var; baslangic (3 bolum) ve hazir_test farkli {fark}')
kars(VERI['g1'], yerel, 'g1 ~ K-44 yerel 1. grup')
kars(VERI['g2'], oku(D16_YOL['g2']), 'g2 ~ D-16 Llama g2')
kars(VERI['g3'], oku(D16_YOL['g3']), 'g3 ~ D-16 Llama g3')
hz = [json.dumps(jload(O + g + '/hazir_kurallar.json'), sort_keys=True) for g in ('g1', 'g2', 'g3')]
kontrol(len(set(hz)) == 1, 'hazir_kurallar.json uc grupta ayni')

# ------------------------------------------------------------ maliyet denemesi ayrimi
print('\n=== MALIYET DENEMESI AYRIMI ===')
M = oku(MALIYET)
mm = {d['yanit']['metin'] for r in M for d in cagrilar(r)}
ref_m = {d['yanit']['metin'] for g in VERI for r in VERI[g] for d in cagrilar(r)}
kontrol(not (mm & ref_m), f'maliyet denemesinin {len(M)} kaydinin hicbir yaniti referans klasorlerinde yok ({len(mm & ref_m)} ortak yanit)')

# ------------------------------------------------------------ 6. betimsel tablo
print('\n=== BETIMSEL TABLO (test yok; kural duzeyi makro-F1, destek 0 kural haric) ===')
destek = {}
for g in VERI:
    for r in VERI[g]:
        for t in (r.get('test'), (r.get('baslangic') or {}).get('test'), r.get('hazir_test')):
            if t:
                destek.setdefault(r['kural_id'], set()).add(t['TP'] + t['FN'])
kontrol(all(len(v) == 1 for v in destek.values()), f'test destegi (TP+FN) her kuralda tek deger ({len(destek)} kural)')
destek = {k: next(iter(v)) for k, v in destek.items()}
def f1(t):
    return 2 * t[0] / (2 * t[0] + t[1] + t[2]) if sum(t) else 0.0
def deger(r, kip):
    if kip == 'S':
        return f1((r['baslangic']['test']['TP'], r['baslangic']['test']['FP'], r['baslangic']['test']['FN']))
    if r['gecerli']:
        return f1((r['test']['TP'], r['test']['FP'], r['test']['FN']))
    if kip == 'G':
        return None
    if kip == 'A' and r['gorev'] == 'duzeltme':
        return deger(r, 'S')
    return 0.0
def makro(ys, kip):
    gorev = collections.defaultdict(list)
    for r in ys:
        if destek[r['kural_id']] == 0:
            continue
        v = deger(r, kip)
        if v is not None:
            gorev[r['kural_id'], r['is_id']].append(v)
    kural = collections.defaultdict(list)
    for (kid, _), v in gorev.items():
        kural[kid].append(sum(v) / len(v))
    return (sum(sum(v) / len(v) for v in kural.values()) / len(kural) if kural else None), len(kural)
HUCRE = [('g1 kontrollu_bozma', 'g1', lambda r: r['tur_grubu'] == 'kontrollu_bozma', ['amac', 'geri_bildirim']),
         ('3a (g1 gercek_hata)', 'g1', lambda r: r['tur_grubu'] == 'gercek_hata', ['amac', 'geri_bildirim']),
         ('uretim', 'g1', lambda r: r['gorev'] == 'uretim', ['aciklama', 'ornekli', 'dongu']),
         ('g2 gorulmeyen bozma', 'g2', lambda r: True, ['amac', 'geri_bildirim']),
         ('3b (g3, testte olculen)', 'g3', lambda r: r['is_id'] in OLC3, ['amac', 'geri_bildirim'])]
tablo = []
r3 = lambda x: None if x is None else round(x, 3)
print(f'  {"grup":26} {"kosul":13} {"deneme":>6} {"n kural":>7} {"gecerli":>8} {"bas.F1":>7} {"A":>6} {"B":>6} {"G":>6} {"nG":>3}')
for ad, g, suz, kosullar in HUCRE:
    for kos in kosullar:
        ys = [r for r in VERI[g] if suz(r) and r['kosul'] == kos]
        a_, n = makro(ys, 'A'); b_, _ = makro(ys, 'B'); g_, ng = makro(ys, 'G')
        s_ = makro(ys, 'S')[0] if ys and ys[0]['gorev'] == 'duzeltme' else None
        h = dict(grup=ad, kosul=kos, deneme=len(ys), n_kural=n, gecerlilik=r3(sum(r['gecerli'] for r in ys) / len(ys)),
                 baslangic_F1=r3(s_), makro_F1_A=r3(a_), makro_F1_B=r3(b_), makro_F1_G=r3(g_), n_kural_G=ng)
        tablo.append(h)
        print(f'  {ad:26} {kos:13} {len(ys):>6} {n:>7} {h["gecerlilik"]:>8.3f} {"-" if s_ is None else f"{s_:.3f}":>7} '
              f'{a_:6.3f} {b_:6.3f} {"-" if g_ is None else f"{g_:.3f}":>6} {ng:>3}')
cg = [d for g in VERI for r in VERI[g] for d in cagrilar(r)]
toplam = dict(cagri=len(cg), liste_fiyati_usd=round(sum(d['yanit']['liste_fiyati_usd'] for d in cg), 4),
              cagri_grup={g: sum(len(cagrilar(r)) for r in VERI[g]) for g in VERI},
              girdi_token=sum(d['yanit'].get('girdi_token') or 0 for d in cg), cikti_token=sum(d['yanit'].get('cikti_token') or 0 for d in cg))
print(f'  Toplam cagri {toplam["cagri"]} {toplam["cagri_grup"]}, liste fiyati {toplam["liste_fiyati_usd"]} USD, '
      f'girdi {toplam["girdi_token"]} / cikti {toplam["cikti_token"]} token')
print('  Not: gecerlilik hucredeki butun denemeler uzerinden; makro-F1 test destegi 0 olan kural haric; G yalniz gecerli denemesi olan kurallar (nG).')
json.dump(dict(tablo=tablo, toplam=toplam, not_='betimsel, test yok; tekrar 1; A: gecersiz duzeltme=baslangic, gecersiz uretim=0; B: gecersiz=0; G: yalniz gecerli'),
          open('sonuclar_loglar/denetim_referans_tablo.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print(f'\nToplam kontrol: {sayac[0]}')
print('SONUC:', 'HATA YOK' if not hata else f'{len(hata)} HATA: ' + ' | '.join(hata))

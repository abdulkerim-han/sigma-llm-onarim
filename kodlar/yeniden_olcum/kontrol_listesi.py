# BENIOKU: Ikinci kisi etiket kontrolu icin KOR ornek cikarir (danisman: etiketlerin %10'u ikinci kisi tarafindan).
# Her kural icin: hedef + sarmalayici satirlarinin %10'u (en az 3) ve ayni sayida "hedefe benzeyen kapsam disi"
# davranis (hedeflerle ayni program adi; yoksa rastgele). Siralama karistirilir; etiket ikinci kisiye gosterilmez.
# Cikti: veriler/yeniden_olcum/ikinci_kisi/kontrol_listesi.csv  (ikinci kisi doldurur)
#        veriler/yeniden_olcum/ikinci_kisi/kontrol_anahtari.csv (verilen etiketler; doldurulduktan sonra karsilastirilir)
# Kullanim: py -3 kodlar\yeniden_olcum\kontrol_listesi.py
import json, gzip, csv, os, random, math, yaml
rnd = random.Random(20261113)
E = json.load(gzip.open('veriler/yeniden_olcum/etiketler.json.gz', 'rt', encoding='utf-8'))['etiketler']
tanim = yaml.safe_load(open('kodlar/yeniden_olcum/hedef_tanimlari.yml', encoding='utf-8'))
dav = {}
for s in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')):
    dav.setdefault((s['bolum'], (s.get('Image') or '').lower(), s.get('CommandLine') or ''), s)
prog = lambda img: img.replace('/', '\\').split('\\')[-1].lower()

satirlar = []
for k, liste in E.items():
    etiketli = {(x['bolum'], x['Image'].lower(), x['CommandLine']) for x in liste}
    n = max(3, math.ceil(len(liste) * 0.10))
    secilen = rnd.sample(liste, min(n, len(liste)))
    progs = {prog(x['Image']) for x in liste if x['etiket'] == 'hedef'}
    benzer = [u for u in dav if u not in etiketli and prog(u[1]) in progs]
    diger = [u for u in dav if u not in etiketli and prog(u[1]) not in progs]
    kd = rnd.sample(benzer, min(n, len(benzer)))
    kd += rnd.sample(diger, n - len(kd))
    for x in secilen:
        satirlar.append((k, x['bolum'], x['Image'], x['CommandLine'], x['etiket']))
    for u in kd:
        satirlar.append((k, u[0], dav[u].get('Image') or '', u[2], 'kapsam_disi'))
rnd.shuffle(satirlar)

cikti = 'veriler/yeniden_olcum/ikinci_kisi'
os.makedirs(cikti, exist_ok=True)
with open(f'{cikti}/kontrol_listesi.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['no', 'kural', 'hedef_tanimi', 'kapsam_disi_tanimi', 'program', 'CommandLine',
                'ikinci_kisi_etiketi (hedef / kapsam_disi / sarmalayici / emin_degilim)', 'not'])
    for i, (k, b, img, cl, _) in enumerate(satirlar, 1):
        w.writerow([i, k, tanim[k]['hedef'], tanim[k]['kapsam_disi'], img.split('\\')[-1], cl[:1500], '', ''])
with open(f'{cikti}/kontrol_anahtari.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['no', 'kural', 'bolum', 'verilen_etiket'])
    for i, (k, b, img, cl, et) in enumerate(satirlar, 1):
        w.writerow([i, k, b, et])
toplam = sum(len(v) for v in E.values())
print(f'{len(satirlar)} satir (etiketli {toplam} hedef/sarmalayici satirin %10+ ornegi ve esit sayida kapsam disi) -> {cikti}')

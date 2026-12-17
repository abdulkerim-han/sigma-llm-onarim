# BENIOKU: Doldurulmus ikinci kisi kontrol listesini verilen etiketlerle (kontrol_anahtari.csv) karsilastirir (K-32, K-42).
# Olculer (K-42'de onceden tanimlandi):
#   - Ana: uc sinif (hedef / kapsam_disi / sarmalayici) uzerinde yuzde uyum ve Cohen kappa.
#   - Ek: iki sinif (hedef / hedef degil; sarmalayici olcume girmedigi icin 'hedef degil' sayilir).
#   - 'emin_degilim' ve bos satirlar uyum hesabina girmez; sayilari ayrica raporlanir.
#   - Kappa icin %95 bootstrap guven araligi (2000 ornek, tohum 20261205).
#   - Uyusmayan satirlar listelenir; etiketler bu betikle DEGISTIRILMEZ (degisiklik ayri karar gerektirir).
# Girdi: kontrol_listesi.xlsx (Excel'de doldurulmus) ya da kontrol_listesi.csv.
# Kullanim (PROJE_NIHAI'den):
#   py -3 kodlar\yeniden_olcum\kontrol_karsilastir.py > sonuclar_loglar\ikinci_kisi_kontrol.txt
import csv, os, re, sys, zipfile, random, collections
import xml.etree.ElementTree as ET

KLASOR = 'veriler/yeniden_olcum/ikinci_kisi'
GECERLI = ('hedef', 'kapsam_disi', 'sarmalayici')
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def xlsx_oku(yol):
    z = zipfile.ZipFile(yol)
    paylasilan = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si'):
            paylasilan.append(''.join(t.text or '' for t in si.iter(NS + 't')))
    # 'Liste' sayfasini bul
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    hedefler = {r.get('Id'): r.get('Target') for r in rels}
    RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    yol_ic = next('xl/' + hedefler[s.get(RID)].lstrip('/').replace('xl/', '')
                  for s in wb.iter(NS + 'sheet') if s.get('name') == 'Liste')
    satirlar = []
    for row in ET.fromstring(z.read(yol_ic)).iter(NS + 'row'):
        d = {}
        for c in row.iter(NS + 'c'):
            sutun = re.match(r'[A-Z]+', c.get('r')).group(0)
            t, v = c.get('t'), c.find(NS + 'v')
            if t == 's':
                deger = paylasilan[int(v.text)]
            elif t == 'inlineStr':
                deger = ''.join(x.text or '' for x in c.iter(NS + 't'))
            else:
                deger = v.text if v is not None else ''
            d[sutun] = deger
        satirlar.append([d.get(s, '') for s in 'ABCDEFGH'])
    return satirlar

xlsx = f'{KLASOR}/kontrol_listesi.xlsx'
if len(sys.argv) > 1:
    kaynak = sys.argv[1]
elif os.path.exists(xlsx):
    kaynak = xlsx
else:
    kaynak = f'{KLASOR}/kontrol_listesi.csv'
satir = xlsx_oku(kaynak) if kaynak.endswith('.xlsx') else list(csv.reader(open(kaynak, encoding='utf-8-sig')))
ikinci = {}
for r in satir[1:]:
    if not r or not str(r[0]).strip():
        continue
    no = str(int(float(r[0])))
    ikinci[no] = (str(r[6]).strip().lower(), str(r[7]).strip(), r[1], str(r[5])[:160])
anahtar = {r['no']: r for r in csv.DictReader(open(f'{KLASOR}/kontrol_anahtari.csv', encoding='utf-8-sig'))}

bos = [n for n in anahtar if not ikinci.get(n, ('',))[0]]
emin = [n for n in anahtar if ikinci.get(n, ('',))[0] == 'emin_degilim']
gecersiz = [n for n in anahtar if ikinci.get(n, ('',))[0] not in GECERLI + ('', 'emin_degilim')]
ciftler = [(anahtar[n]['verilen_etiket'], ikinci[n][0], n) for n in anahtar if ikinci.get(n, ('',))[0] in GECERLI]

def kappa(c):
    n = len(c)
    if n == 0:
        return float('nan'), float('nan')
    po = sum(a == b for a, b in c) / n
    A, B = collections.Counter(a for a, _ in c), collections.Counter(b for _, b in c)
    pe = sum(A[k] * B[k] for k in set(A) | set(B)) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else float('nan')

def ga(c, tekrar=2000):
    rnd = random.Random(20261205)
    ks = sorted(kappa([rnd.choice(c) for _ in c])[1] for _ in range(tekrar))
    ks = [k for k in ks if k == k]
    return ks[int(0.025 * len(ks))], ks[int(0.975 * len(ks)) - 1]

iki = lambda e: 'hedef' if e == 'hedef' else 'hedef_degil'
print('Kaynak:', kaynak)
print(f'Toplam satir: {len(anahtar)} | etiketlenen (uc sinif): {len(ciftler)} | emin_degilim: {len(emin)} | bos: {len(bos)} | gecersiz yazim: {len(gecersiz)}')
if gecersiz:
    print('  Gecersiz yazim satirlari:', ', '.join(gecersiz))
if not ciftler:
    print('Henuz karsilastirilacak etiket yok.')
    sys.exit()

for ad, c in (('Uc sinif (hedef / kapsam_disi / sarmalayici)', [(a, b) for a, b, _ in ciftler]),
              ('Iki sinif (hedef / hedef degil)', [(iki(a), iki(b)) for a, b, _ in ciftler])):
    po, k = kappa(c)
    alt, ust = ga(c)
    print(f'{ad}: uyum %{100 * po:.1f}  kappa={k:.3f}  %95GA [{alt:.3f}; {ust:.3f}]  n={len(c)}')

print('\nKarisiklik tablosu (satir: verilen, sutun: ikinci kisi)')
print(f'{"":14}' + ''.join(f'{b:>14}' for b in GECERLI))
for a in GECERLI:
    print(f'{a:14}' + ''.join(f'{sum(1 for x, y, _ in ciftler if x == a and y == b):>14}' for b in GECERLI))

print('\nKural bazinda uyum (uc sinif)')
kural = collections.defaultdict(list)
for a, b, n in ciftler:
    kural[anahtar[n]['kural']].append(a == b)
for k, v in sorted(kural.items()):
    print(f'  {k:45} {sum(v):>3}/{len(v):<3} %{100 * sum(v) / len(v):.0f}')

print('\nUyusmayan satirlar')
for a, b, n in sorted(ciftler, key=lambda x: int(x[2])):
    if a != b:
        _, notu, k, cl = ikinci[n]
        print(f'  no={n:>3} {k:42} verilen={a:12} ikinci={b:12} not={notu!r}\n        {cl}')
if emin:
    print('\nemin_degilim satirlari')
    for n in sorted(emin, key=int):
        _, notu, k, cl = ikinci[n]
        print(f'  no={n:>3} {k:42} verilen={anahtar[n]["verilen_etiket"]:12} not={notu!r}')

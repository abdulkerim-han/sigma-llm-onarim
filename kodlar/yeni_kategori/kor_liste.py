# BENIOKU: K-51 ek 5. Yeni kategori etiketlerinden iki bagimsiz degerlendirici icin kor liste uretir (verilen etiket dosyada yoktur).
# Ornek: dogrulama ve testteki butun hedefler, gelistirmeden kural basina en cok 8 hedef, kural basina en cok 12 yakin ve 4 rastgele kapsam disi.
# Kullanim: py -3.13 -X utf8 kodlar\yeni_kategori\kor_liste.py   -> veriler/yeni_kategori/bagimsiz/yeni_degerlendirici_{A,B}.xlsx
#   Anahtar (degerlendiriciye GITMEZ): veriler/yeni_kategori/kor_liste_anahtari.csv
import csv, gzip, json, os, random, sys
import yaml
sys.path.insert(0, 'kodlar/yeniden_olcum'); import cift_etiketleme as C
T = yaml.safe_load(open('kodlar/yeni_kategori/hedef_tanimlari.yml', encoding='utf-8')); YK = ' '.join(T.pop('yazilabilir_klasor').split())
O = json.load(gzip.open('veriler/yeni_kategori/olaylar.json.gz', 'rt', encoding='utf-8')); R = random.Random('K-51|kor liste')
EID = dict(R1=('12', '13', '14'), N1=('3',), F1=('11',), F3=('11',), S1=('7045',))
TUR = {'12': 'Kayit defteri: anahtar/deger olusturma ya da silme', '13': 'Kayit defteri: deger yazma', '14': 'Kayit defteri: yeniden adlandirma', '3': 'Ag baglantisi', '11': 'Dosya olusturma', '7045': 'Hizmet kurulumu'}
GOSTER = {'12': ('EventType', 'TargetObject'), '13': ('TargetObject', 'Details'), '14': ('TargetObject', 'NewName'), '3': ('Initiated', 'SourceIp', 'DestinationIp', 'DestinationPort', 'DestinationHostname'), '11': ('TargetFilename',), '7045': ('ServiceName', 'ImagePath')}
sec = []
for k, t in T.items():
    c = t['kod']; A = [o for o in O if o['olay']['EventID'] in EID[c] and k not in o['olcum_disi']]
    al = lambda x, n: R.sample(x, min(n, len(x)))
    h = [o for o in A if k in o['hedef']]; y = [o for o in A if c in o['yakin']]; d = [o for o in A if k not in o['hedef'] and c not in o['yakin']]
    sec += [(k, o) for o in [o for o in h if o['bolum'] != 'duzeltme'] + al([o for o in h if o['bolum'] == 'duzeltme'], 8) + al(y, 12) + al(d, 4)]
R.shuffle(sec); L, anahtar = [], []
for n, (k, o) in enumerate(sec, 1):
    e, t = o['olay'], T[k]; ek = ' Yazilabilir klasor tanimi: ' + YK if t['kod'] in ('N1', 'S1') else ''
    L.append([n, k, ' '.join(t['hedef'].split()) + ek, ' '.join(t['kapsam_disi'].split()), TUR[e['EventID']], e.get('Image') or '-', '\n'.join(f'{a}: {e[a]}' for a in GOSTER[e['EventID']] if e.get(a)), '', ''])
    anahtar.append([n, k, o['bolum'], 'hedef' if k in o['hedef'] else 'kapsam_disi', o['anahtar']])
C.BASLIK = ['no', 'kural', 'hedef_tanimi', 'kapsam_disi_tanimi', 'olay_turu', 'program', 'olay', 'etiket', 'not']
C.TALIMAT = [x.replace('kullanici, program ve CommandLine sutunlarini', 'olay_turu, program ve olay sutunlarini').replace('satir sayisi: 268', '') for x in C.TALIMAT if 'sarmalayici' not in x and 'Satir sayisi' not in x] + [f'Satir sayisi: {len(L)}.']
s0 = C.sayfa; C.sayfa = lambda *a, **b: s0(*a, **b).replace('hedef,kapsam_disi,sarmalayici,emin_degilim', 'hedef,kapsam_disi,emin_degilim')
os.makedirs('veriler/yeni_kategori/bagimsiz', exist_ok=True)
for kisi in 'AB':
    p = f'veriler/yeni_kategori/bagimsiz/yeni_degerlendirici_{kisi}.xlsx'
    if os.path.exists(p): sys.exit(f'{p} var; uzerine yazilmadi')
    x = L[:]; random.Random('sira|' + kisi).shuffle(x); C.xlsx_yaz(p, x)
with open('veriler/yeni_kategori/kor_liste_anahtari.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['no', 'kural', 'bolum', 'etiket', 'olay']); w.writerows(anahtar)
print('satir', len(L)); 
for k in T: print(k, sum(a[1] == k and a[3] == 'hedef' for a in anahtar), 'hedef', sum(a[1] == k and a[3] != 'hedef' for a in anahtar), 'kapsam disi')

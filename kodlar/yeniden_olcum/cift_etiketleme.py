# BENIOKU: Bagimsiz cift etiketleme (K-44 madde 7). Uc alt komut (PROJE_NIHAI'den, py -3.13 ile):
#   hazirla      : kor listeden A ve B degerlendiricisi icin ayri Excel dosyalari uretir (satir sirasi farkli, etiket yok)
#   karsilastir  : doldurulmus A ve B dosyalarini karsilastirir (kappa, Krippendorff alfa, alt gruplar) ve
#                  uyusmazlik/emin_degilim satirlarindan ucuncu kisi icin kor hakem dosyasi uretir
#   --klasor X   : farkli klasor (deneme icin)
# Etiketleri DEGISTIRMEZ. Verilen program etiketleri degerlendirici dosyalarina yazilmaz.
import argparse, collections, csv, json, os, random, re, sys, zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape
sys.stdout.reconfigure(encoding='utf-8')
KAYNAK = 'veriler/yeniden_olcum/ikinci_kisi'
GECERLI = ('hedef', 'kapsam_disi', 'sarmalayici')
BASLIK = ['no', 'kural', 'hedef_tanimi', 'kapsam_disi_tanimi', 'kullanici', 'program', 'CommandLine', 'etiket', 'not']
TALIMAT = [
    'BAGIMSIZ ETIKETLEME - TALIMAT', '',
    '1. "Liste" sayfasindaki her satirda yalniz o satirdaki hedef_tanimi ve kapsam_disi_tanimi metnine gore karar ver.',
    '2. kullanici, program ve CommandLine sutunlarini oku; sari "etiket" sutununda listeden birini sec:',
    '   hedef        : olay, tanimdaki davranisin kendisi.',
    '   kapsam_disi  : o davranis degil (benzer gorunse bile).',
    '   sarmalayici  : ust kabuk satiri (or. cmd.exe /c "net user x /add"): hedef komutu metin olarak iceriyor ama davranisi yapan program bu satir degil.',
    '   emin_degilim : tanim karar vermeye yetmiyor; nedenini "not" sutununa yaz.',
    '3. Kararlarini tek basina ver. Diger degerlendiriciyle ve projeyi yuruten kisiyle satirlar hakkinda konusma.',
    '4. Yapay zeka araci (ChatGPT, Claude vb.) KULLANMA. Bir komutun anlamini arac belgelerinden ya da arama motorundan ogrenebilirsin.',
    '5. Bir Sigma kuralinin olayi yakalayip yakalamayacagini dusunme.',
    '6. Bir satirda 1-2 dakikadan fazla takilirsan emin_degilim sec.',
    '7. "Bilgi" sayfasini doldur. Dosyayi Excel ile, adini degistirmeden .xlsx olarak kaydet.',
    '', 'Satir sayisi: 268. Tahmini sure: 1,5-2,5 saat; birkac oturuma bolunebilir.']
BILGI = [['Alan', 'Cevap'], ['Ad ya da kod', ''], ['Siber guvenlik deneyimi (kisa)', ''], ['Projede gorevin var mi?', ''],
         ['Tarih(ler)', ''], ['Yaklasik sure', ''], ['Yapay zeka araci kullandin mi?', '']]
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
SS, RELNS = NS[1:-1], 'http://schemas.openxmlformats.org/package/2006/relationships'
ODR = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
HX = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

def sayfa(satirlar, gen, etiket_sut=None, bas=True):
    x = [HX, f'<worksheet xmlns="{SS}">']
    if etiket_sut is not None:
        x.append('<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>')
    x.append('<cols>' + ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(gen, 1)) + '</cols><sheetData>')
    for i, r in enumerate(satirlar, 1):
        h = ''
        for j, d in enumerate(r):
            st = 1 if i == 1 and bas else (3 if j == etiket_sut else 2)
            ref = f'{"ABCDEFGHIJ"[j]}{i}'
            if isinstance(d, int):
                h += f'<c r="{ref}" s="{st}"><v>{d}</v></c>'
            else:
                m = escape(''.join(c for c in str(d) if c in '\t\n' or 32 <= ord(c) < 0xD800 or 0xE000 <= ord(c) < 0xFFFE))
                h += f'<c r="{ref}" s="{st}" t="inlineStr"><is><t xml:space="preserve">{m}</t></is></c>'
        x.append(f'<row r="{i}">{h}</row>')
    x.append('</sheetData>')
    if etiket_sut is not None:
        s = 'ABCDEFGHIJ'[etiket_sut]
        x.append(f'<autoFilter ref="A1:{"ABCDEFGHIJ"[len(satirlar[0]) - 1]}{len(satirlar)}"/><dataValidations count="1"><dataValidation type="list" allowBlank="1" '
                 f'showErrorMessage="1" error="Listeden bir etiket secin." sqref="{s}2:{s}{len(satirlar)}"><formula1>"hedef,kapsam_disi,sarmalayici,emin_degilim"</formula1></dataValidation></dataValidations>')
    return ''.join(x) + '</worksheet>'

def xlsx_yaz(yol, liste):
    sayfalar = [('Talimat', sayfa([[t] for t in TALIMAT], [150])), ('Bilgi', sayfa(BILGI, [36, 60])),
                ('Liste', sayfa([BASLIK] + liste, [6, 26, 42, 42, 24, 18, 75, 16, 30], 7))]
    stil = (f'{HX}<styleSheet xmlns="{SS}"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
            '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/></patternFill></fill></fills>'
            '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="4">'
            '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
            '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>'
            '<xf numFmtId="0" fontId="0" fillId="2" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top"/></xf></cellXfs></styleSheet>')
    tip = 'application/vnd.openxmlformats-officedocument.spreadsheetml.'
    with zipfile.ZipFile(yol, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', f'{HX}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{tip}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="{tip}styles+xml"/>'
                   + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{tip}worksheet+xml"/>' for i in (1, 2, 3)) + '</Types>')
        z.writestr('_rels/.rels', f'{HX}<Relationships xmlns="{RELNS}"><Relationship Id="rId1" Type="{ODR}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', f'{HX}<workbook xmlns="{SS}" xmlns:r="{ODR}"><sheets>' + ''.join(f'<sheet name="{ad}" sheetId="{i}" r:id="rId{i}"/>' for i, (ad, _) in enumerate(sayfalar, 1)) + '</sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', f'{HX}<Relationships xmlns="{RELNS}">' + ''.join(f'<Relationship Id="rId{i}" Type="{ODR}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in (1, 2, 3)) + f'<Relationship Id="rId4" Type="{ODR}/styles" Target="styles.xml"/></Relationships>')
        z.writestr('xl/styles.xml', stil)
        for i, (_, s) in enumerate(sayfalar, 1):
            z.writestr(f'xl/worksheets/sheet{i}.xml', s)

def xlsx_oku(yol):
    z = zipfile.ZipFile(yol); pay = []
    if 'xl/sharedStrings.xml' in z.namelist():
        pay = [''.join(t.text or '' for t in si.iter(NS + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si')]
    rel = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    out = {}
    for s in ET.fromstring(z.read('xl/workbook.xml')).iter(NS + 'sheet'):
        p = rel[s.get('{%s}id' % ODR)].lstrip('/'); p = p if p.startswith('xl/') else 'xl/' + p
        out[s.get('name')] = []
        for row in ET.fromstring(z.read(p)).iter(NS + 'row'):
            d = {}
            for c in row.iter(NS + 'c'):
                v = c.find(NS + 'v')
                d[re.match('[A-Z]+', c.get('r')).group()] = (''.join(t.text or '' for t in c.iter(NS + 't')) if c.get('t') == 'inlineStr'
                    else pay[int(v.text)] if c.get('t') == 's' and v is not None else (v.text or '') if v is not None else '')
            out[s.get('name')].append([d.get(k, '') for k in 'ABCDEFGHI'])
    meta = {}
    for f in ('docProps/core.xml', 'docProps/app.xml'):
        if f in z.namelist():
            for e in ET.fromstring(z.read(f)).iter():
                if e.text and e.tag.split('}')[-1] in ('creator', 'lastModifiedBy', 'created', 'modified', 'Application', 'AppVersion'):
                    meta[e.tag.split('}')[-1]] = e.text
    return out, meta

def kaynak_liste():
    """K-32 ornegi; komut satiri kesilmeden (Excel siniri 32.000) ve olayin kullanici hesaplariyla."""
    anahtar = {r['no']: r for r in csv.DictReader(open(f'{KAYNAK}/kontrol_anahtari.csv', encoding='utf-8-sig'))}
    dav = collections.defaultdict(lambda: collections.defaultdict(set))
    for s in json.load(open('veriler/kahin/degerlendirme_olaylari.json', encoding='utf-8')):
        cl = s.get('CommandLine') or ''
        dav[s['bolum'], (s.get('Image') or '').split('\\')[-1], cl[:1500]][cl].add(s.get('User') or '-')
    out = []
    with open(f'{KAYNAK}/kontrol_listesi.csv', encoding='utf-8-sig', newline='') as f:
        for r in list(csv.reader(f))[1:]:
            d = dav.get((anahtar[r[0]]['bolum'], r[4], r[5]))
            if not d:
                sys.exit(f'satir {r[0]} olaylarda bulunamadi')
            cl = sorted(d)[0]
            if len(d) > 1:
                print(f'  [i] satir {r[0]}: ilk 1500 karakteri ayni {len(d)} davranis; ilki kullanildi')
            out.append([int(r[0]), r[1], r[2], r[3], ', '.join(sorted(d[cl])), r[4], cl[:32000], '', ''])
    return out, anahtar

def kappa(c):
    n = len(c)
    if not n: return float('nan'), float('nan')
    po = sum(a == b for a, b in c) / n
    A, B = collections.Counter(a for a, _ in c), collections.Counter(b for _, b in c)
    pe = sum(A[k] * B[k] for k in A) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else float('nan')

def alfa(birimler):
    """Krippendorff alfa, nominal; birim = etiket listesi (en az 2 etiketli birimler sayilir)."""
    b = [u for u in birimler if len(u) >= 2]; n = sum(map(len, b))
    if not n: return float('nan')
    c = collections.Counter(x for u in b for x in u)
    Do = sum(sum(x != y for i, x in enumerate(u) for j, y in enumerate(u) if i != j) / (len(u) - 1) for u in b) / n
    De = sum(c[x] * c[y] for x in c for y in c if x != y) / n / (n - 1)
    return 1 - Do / De if De else float('nan')

def ga(c, f, B=2000):
    rnd = random.Random(20261205); v = sorted(x for x in (f([rnd.choice(c) for _ in c]) for _ in range(B)) if x == x)
    return (v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]) if v else (float('nan'),) * 2

def satir_yaz(ad, c):
    if not c: print(f'  {ad:46} veri yok'); return
    po, k = kappa(c); a1, u1 = ga(c, lambda x: kappa(x)[1]); al = alfa(c); a2, u2 = ga(c, alfa)
    print(f'  {ad:46} n={len(c):>3} uyum %{100*po:5.1f}  kappa={k:.3f} [{a1:.3f}; {u1:.3f}]  alfa={al:.3f} [{a2:.3f}; {u2:.3f}]')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('komut', choices=['hazirla', 'karsilastir'])
    ap.add_argument('--klasor', default='veriler/yeniden_olcum/bagimsiz'); a = ap.parse_args()
    os.makedirs(a.klasor, exist_ok=True)
    liste, anahtar = kaynak_liste()
    if a.komut == 'hazirla':
        for i, kim in enumerate('AB'):
            yol = f'{a.klasor}/degerlendirici_{kim}.xlsx'
            if os.path.exists(yol): sys.exit(f'{yol} zaten var; uzerine yazilmadi')
            l = list(liste); random.Random(20261215 + i).shuffle(l); xlsx_yaz(yol, l); print('->', yol, len(l), 'satir')
        return
    E = {}
    for kim in 'AB':
        s, meta = xlsx_oku(f'{a.klasor}/degerlendirici_{kim}.xlsx')
        E[kim] = {str(int(float(r[0]))): r[7].strip().lower() for r in s['Liste'][1:] if r[0].strip()}
        assert set(E[kim]) == set(anahtar), 'satir kumesi farkli'
        print(f'Degerlendirici {kim}:', dict(collections.Counter(v or 'bos' for v in E[kim].values())))
        print('   bilgi:', {r[0]: r[1] for r in s['Bilgi'][1:]}, '\n   dosya:', meta)
        kotu = [n for n, v in E[kim].items() if v not in GECERLI + ('', 'emin_degilim')]
        if kotu: print('   gecersiz yazim:', kotu)
    P = {n: r['verilen_etiket'] for n, r in anahtar.items()}
    sat = {str(r[0]): r for r in liste}
    hp = collections.defaultdict(set)
    for n, r in sat.items():
        if P[n] == 'hedef': hp[r[1]].add(r[5].lower())
    benzer = {n for n, r in sat.items() if P[n] == 'kapsam_disi' and r[5].lower() in hp[r[1]]}
    iki = lambda e: 'hedef' if e == 'hedef' else 'hedef_degil'
    X = dict(E, P=P)
    def c(x, y, sec=lambda n: True): return [(X[x][n], X[y][n]) for n in sorted(P, key=int) if sec(n) and X[x][n] in GECERLI and X[y][n] in GECERLI]
    print('\nUyum (emin_degilim ve bos satirlar haric; %95 bootstrap GA)')
    for ad, x, y in (('A - B (ANA OLCU)', 'A', 'B'), ('A - program', 'A', 'P'), ('B - program', 'B', 'P')):
        satir_yaz(ad + ', uc sinif', c(x, y)); satir_yaz(ad + ', iki sinif', [(iki(p), iki(q)) for p, q in c(x, y)])
        satir_yaz(ad + ', csc kurali haric', c(x, y, lambda n: sat[n][1] != 'csc_susp_dynamic_compilation'))
        d = c(x, y, lambda n: n in benzer)
        print(f'  {ad + ", hedefe benzeyen kapsam disi":46} n={len(d):>3} uyum %{100*sum(p == q for p, q in d)/max(1, len(d)):.1f}')
    print('\nKural bazinda A - B uyumu')
    for k in sorted({r[1] for r in sat.values()}):
        d = c('A', 'B', lambda n: sat[n][1] == k); print(f'  {k:45} {sum(p == q for p, q in d)}/{len(d)}')
    hakem = [n for n in sorted(P, key=int) if not (E['A'][n] == E['B'][n] and E['A'][n] in GECERLI)]
    ayni_ama = [n for n in P if E['A'][n] == E['B'][n] and E['A'][n] in GECERLI and E['A'][n] != P[n]]
    print(f'\nHakeme giden satir: {len(hakem)}: {hakem}\nA ve B ayni, program farkli: {len(ayni_ama)}: {sorted(ayni_ama, key=int)}')
    yol = f'{a.klasor}/hakem.xlsx'
    if hakem and not os.path.exists(yol):
        xlsx_yaz(yol, [sat[n] for n in hakem]); print('->', yol, '(A, B ve program etiketleri yazilmadi)')

if __name__ == '__main__':
    main()

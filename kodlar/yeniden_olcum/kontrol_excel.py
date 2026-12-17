# BENIOKU: Ikinci kisi kontrol listesini (kontrol_listesi.csv) Excel dosyasina cevirir (K-42).
# Turkce Excel virgullu CSV'yi tek sutunda actigi icin; ek paket gerekmez (xlsx elle yazilir).
# Etiket sutununda acilir liste vardir: hedef / kapsam_disi / sarmalayici / emin_degilim.
# Verilen etiketler (kontrol_anahtari.csv) bu dosyaya YAZILMAZ; liste kor kalir.
# Kullanim (PROJE_NIHAI'den): py -3 kodlar\yeniden_olcum\kontrol_excel.py
import csv, zipfile
from xml.sax.saxutils import escape

KLASOR = 'veriler/yeniden_olcum/ikinci_kisi'
satirlar = list(csv.reader(open(f'{KLASOR}/kontrol_listesi.csv', encoding='utf-8-sig')))
satirlar[0][6] = 'ikinci_kisi_etiketi'

TALIMAT = [
    'IKINCI KISI ETIKET KONTROLU - TALIMAT',
    '',
    '1. "Liste" sayfasindaki her satir icin yalnizca o satirdaki hedef_tanimi ve kapsam_disi_tanimi metnine bak.',
    '2. program ve CommandLine sutunlarini oku; olay bu tanima gore hedef mi, degil mi karar ver.',
    '3. ikinci_kisi_etiketi sutunundaki acilir listeden birini sec:',
    '   hedef        : olay tanimdaki davranisin kendisi.',
    '   kapsam_disi  : tanimdaki davranis degil (benzer gorunse bile).',
    '   sarmalayici  : bir ust kabuk satiri (or. cmd /c "...", powershell -c "...") hedef komutu metin olarak iceriyor,',
    '                  ama davranisi asil yapan program bu satir degil.',
    '   emin_degilim : tanim bu olay icin karar vermeye yetmiyor. Nedenini not sutununa yaz.',
    '4. Sigma kuralinin bu olayi yakalayip yakalamayacagini DUSUNME; yalnizca tanima gore karar ver.',
    '5. kontrol_anahtari.csv dosyasini, proje sonuclarini veya baska satirlari KONTROL ETME; satirlari bagimsiz degerlendir.',
    '6. Bir satirda takildiginda en fazla 1-2 dakika dus, sonra emin_degilim sec ve devam et.',
    '7. Bitince dosyayi ayni adla Excel calisma kitabi (.xlsx) olarak kaydet.',
    '',
    'Satir sayisi: 268 (17 kural). Tahmini sure: 1-1,5 saat; aralarla birkac oturumda yapilabilir.',
]

def hucre(ref, deger, stil=0):
    s = f' s="{stil}"' if stil else ''
    if isinstance(deger, int):
        return f'<c r="{ref}"{s}><v>{deger}</v></c>'
    metin = escape(''.join(ch for ch in str(deger) if ch in '\t\n' or ord(ch) >= 32))
    return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{metin}</t></is></c>'

SUTUN = 'ABCDEFGH'
GEN = [6, 26, 45, 40, 18, 70, 20, 30]

def liste_sayfasi():
    x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
         '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
         '<cols>' + ''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i, w in enumerate(GEN, 1)) + '</cols>',
         '<sheetData>']
    for i, r in enumerate(satirlar, 1):
        hucreler = []
        for j, d in enumerate(r):
            stil = 1 if i == 1 else (3 if j == 6 else 2)
            deger = int(d) if (i > 1 and j == 0) else d
            hucreler.append(hucre(f'{SUTUN[j]}{i}', deger, stil))
        x.append(f'<row r="{i}">' + ''.join(hucreler) + '</row>')
    son = len(satirlar)
    x += ['</sheetData>',
          f'<autoFilter ref="A1:H{son}"/>',
          '<dataValidations count="1"><dataValidation type="list" allowBlank="1" showErrorMessage="1" '
          f'errorTitle="Gecersiz etiket" error="Listeden bir etiket secin." sqref="G2:G{son}">'
          '<formula1>"hedef,kapsam_disi,sarmalayici,emin_degilim"</formula1></dataValidation></dataValidations>',
          '</worksheet>']
    return '\n'.join(x)

def talimat_sayfasi():
    x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
         '<cols><col min="1" max="1" width="130" customWidth="1"/></cols><sheetData>']
    for i, t in enumerate(TALIMAT, 1):
        x.append(f'<row r="{i}">{hucre(f"A{i}", t, 1 if i == 1 else 0)}</row>')
    x.append('</sheetData></worksheet>')
    return '\n'.join(x)

STIL = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>
<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="FFFFF2CC"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="4">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>
<xf numFmtId="0" fontId="0" fillId="2" borderId="0" xfId="0" applyFill="1" applyAlignment="1"><alignment vertical="top"/></xf>
</cellXfs></styleSheet>'''

DOSYALAR = {
    '[Content_Types].xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>''',
    '_rels/.rels': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>''',
    'xl/workbook.xml': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="Talimat" sheetId="1" r:id="rId2"/><sheet name="Liste" sheetId="2" r:id="rId1"/></sheets>
<definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="1" hidden="1">Liste!$A$1:$H$%d</definedName></definedNames>
</workbook>''' % len(satirlar),
    'xl/_rels/workbook.xml.rels': '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>''',
    'xl/styles.xml': STIL,
    'xl/worksheets/sheet1.xml': liste_sayfasi(),
    'xl/worksheets/sheet2.xml': talimat_sayfasi(),
}

hedef = f'{KLASOR}/kontrol_listesi.xlsx'
with zipfile.ZipFile(hedef, 'w', zipfile.ZIP_DEFLATED) as z:
    for ad, icerik in DOSYALAR.items():
        z.writestr(ad, icerik)
print(hedef, len(satirlar) - 1, 'satir')

# Tez bolumlerini (belgeler/tez/01..11_*.md) tek bir Word dosyasinda birlestirir.
# Kullanim (PROJE_NIHAI'den): py -3.13 -X utf8 kodlar\analiz\tez_docx_derle.py [cikti.docx]
# Desteklenen markdown: #/##/### basliklar, ``` kod bloklari, paragraflar, - ve 1. listeler, | tablolar |, ![sekil](yol), > alinti,
# **kalin**, *italik*, `kod`. HTML yorumlari (<!-- -->) atilir. Sayi uretmez; metni oldugu gibi tasir.
import glob, os, re, sys, datetime
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

KOK = 'belgeler/tez'
CIKTI = sys.argv[1] if len(sys.argv) > 1 else f'{KOK}/Tez_Taslak_{datetime.date.today():%Y%m%d}.docx'
DOSYALAR = sorted(p for p in glob.glob(f'{KOK}/[01][0-9]_*.md'))
assert len(DOSYALAR) == 12, DOSYALAR   # 11 bolum + Ekler

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Times New Roman'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.5)
for ad, boy in (('Heading 1', 16), ('Heading 2', 13), ('Heading 3', 11.5)):
    h = doc.styles[ad]; h.font.name = 'Times New Roman'; h.font.size = Pt(boy); h.font.color.rgb = RGBColor(0, 0, 0)
    h.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')

SATIR_ICI = re.compile(r'(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\$[^$]+\$)')

def yaz(par, metin):
    for parca in SATIR_ICI.split(metin):
        if not parca:
            continue
        if parca.startswith('**') and parca.endswith('**') and len(parca) > 4:
            r = par.add_run(parca[2:-2]); r.bold = True
        elif parca.startswith('`') and parca.endswith('`'):
            r = par.add_run(parca[1:-1]); r.font.name = 'Consolas'; r.font.size = Pt(9.5)
        elif parca.startswith('$') and parca.endswith('$'):
            r = par.add_run(parca[1:-1].replace('\\hat r', 'r̂').replace('\\', '')); r.italic = True
        elif parca.startswith('*') and parca.endswith('*') and len(parca) > 2:
            r = par.add_run(parca[1:-1]); r.italic = True
        else:
            par.add_run(parca)

def tablo(satirlar):
    hucre = lambda s: [h.strip() for h in s.strip().strip('|').split('|')]
    bas = hucre(satirlar[0]); hiza = hucre(satirlar[1]); govde = [hucre(s) for s in satirlar[2:]]
    t = doc.add_table(rows=1 + len(govde), cols=len(bas)); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, satir in enumerate([bas] + govde):
        for j in range(len(bas)):
            c = t.cell(i, j); c.text = ''
            p = c.paragraphs[0]; yaz(p, satir[j] if j < len(satir) else '')
            for r in p.runs:
                r.font.size = Pt(8.5)
                if i == 0: r.bold = True
            if j < len(hiza) and hiza[j].endswith(':') and i > 0:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    doc.add_paragraph()

def icindekiler():
    p = doc.add_paragraph(); r = p.add_run()
    for tur, metin in (('begin', None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ('separate', None), ('end', None)):
        if tur:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tur); r._r.append(e)
            if tur == 'separate':
                t = OxmlElement('w:t'); t.text = 'İçindekiler tablosunu güncellemek için sağ tıklayıp "Alanı güncelleştir" seçin.'; r._r.append(t)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = metin; r._r.append(e)

# kapak
for metin, boy, kalin in (('LLM ile Sigma Kuralı Üretimi ve Onarımı', 20, True),
                          ('Can Small Fine-Tuned Language Models Generalize from Synthetic to Real-World Sigma Detection Rule Repair?', 12, False),
                          ('', 12, False), ('Bitirme Projesi', 13, False), ('Hazırlayan: Abdulkerim Han', 12, False),
                          ('Danışman: Ayla Kayabaş', 12, False), ('', 12, False),
                          (f'Taslak — {datetime.date.today():%d.%m.%Y}', 11, False)):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(metin); r.font.size = Pt(boy); r.bold = kalin
doc.add_page_break()
doc.add_heading('İçindekiler', level=1); icindekiler(); doc.add_page_break()

sekil_sayisi = tablo_sayisi = 0
for n, yol in enumerate(DOSYALAR):
    metin = re.sub(r'<!--.*?-->', '', open(yol, encoding='utf-8').read(), flags=re.S)
    satirlar = metin.split('\n'); i = 0; paragraf = []
    def bosalt():
        global paragraf
        if paragraf:
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6); yaz(p, ' '.join(s.strip() for s in paragraf)); paragraf = []
    if n: doc.add_page_break()
    while i < len(satirlar):
        s = satirlar[i]
        if s.strip().startswith('```'):
            bosalt(); j = i + 1
            while j < len(satirlar) and not satirlar[j].strip().startswith('```'):
                j += 1
            p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
            r = p.add_run('\n'.join(satirlar[i + 1:j])); r.font.name = 'Consolas'; r.font.size = Pt(6.5)
            i = j + 1; continue
        if not s.strip():
            bosalt(); i += 1; continue
        m = re.match(r'^(#{1,3})\s+(.*)', s)
        if m:
            bosalt(); doc.add_heading(m.group(2).strip(), level=len(m.group(1))); i += 1; continue
        if s.lstrip().startswith('|') and i + 1 < len(satirlar) and re.match(r'^\s*\|[\s:|-]+\|\s*$', satirlar[i + 1]):
            bosalt(); j = i
            while j < len(satirlar) and satirlar[j].lstrip().startswith('|'):
                j += 1
            tablo(satirlar[i:j]); tablo_sayisi += 1; i = j; continue
        m = re.match(r'^!\[([^\]]*)\]\(([^)]+)\)', s.strip())
        if m:
            bosalt(); resim = os.path.join(KOK, m.group(2))
            if os.path.exists(resim):
                doc.add_picture(resim, width=Cm(15)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER; sekil_sayisi += 1
            else:
                doc.add_paragraph(f'[Şekil bulunamadı: {m.group(2)}]')
            i += 1; continue
        m = re.match(r'^(\s*)(?:[-*]|(\d+)\.)\s+(.*)', s)
        if m:
            bosalt(); girinti = len(m.group(1)); oge = [m.group(3)]; i += 1
            while i < len(satirlar) and satirlar[i].startswith(' ' * (girinti + 2)) and satirlar[i].strip() \
                    and not re.match(r'^\s*(?:[-*]|\d+\.)\s+', satirlar[i]):
                oge.append(satirlar[i].strip()); i += 1
            p = doc.add_paragraph(style='List Number' if m.group(2) else 'List Bullet')
            if girinti: p.paragraph_format.left_indent = Cm(1.2 + 0.6 * girinti / 2)
            yaz(p, ' '.join(oge)); continue
        if s.startswith('>'):
            bosalt(); alinti = []
            while i < len(satirlar) and satirlar[i].startswith('>'):
                alinti.append(satirlar[i].lstrip('> ').strip()); i += 1
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(1); yaz(p, ' '.join(alinti)); continue
        paragraf.append(s); i += 1
    bosalt()

doc.save(CIKTI)
print(f'{CIKTI}: {len(DOSYALAR)} dosya, {tablo_sayisi} tablo, {sekil_sayisi} sekil')

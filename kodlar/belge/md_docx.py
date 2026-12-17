# BENIOKU: Basit Markdown -> .docx donusturucu (baslik, paragraf, madde listesi, tablo, **kalin**, `kod`).
# Kullanim (PROJE_NIHAI klasorunden): py -3 kodlar\belge\md_docx.py belgeler\Sonuc_Raporu_20261114.md
import re, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT

kaynak = sys.argv[1]
cikti = sys.argv[2] if len(sys.argv) > 2 else kaynak[:-3] + '.docx'
d = Document()
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2)
st = d.styles['Normal']
st.font.name, st.font.size = 'Calibri', Pt(10.5)

def satir_ici(p, metin, kalin=False):
    for parca in re.split(r'(\*\*[^*]+\*\*|`[^`]+`)', metin):
        if not parca:
            continue
        if parca.startswith('**') and parca.endswith('**'):
            r = p.add_run(parca[2:-2]); r.bold = True
        elif parca.startswith('`') and parca.endswith('`'):
            r = p.add_run(parca[1:-1]); r.font.name = 'Consolas'; r.font.size = Pt(9.5)
        else:
            r = p.add_run(parca)
        if kalin:
            r.bold = True

def tablo(satirlar):
    hucreler = [[c.strip() for c in s.strip().strip('|').split('|')] for s in satirlar]
    hucreler = [h for h in hucreler if not all(re.fullmatch(r':?-+:?', c) for c in h)]
    n = max(len(h) for h in hucreler)
    t = d.add_table(rows=len(hucreler), cols=n)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(hucreler):
        for j in range(n):
            c = t.cell(i, j)
            c.text = ''
            p = c.paragraphs[0]
            satir_ici(p, h[j] if j < len(h) else '', kalin=(i == 0))
            for r in p.runs:
                r.font.size = Pt(9)
    d.add_paragraph()

satirlar = open(kaynak, encoding='utf-8').read().split('\n')
i = 0
while i < len(satirlar):
    s = satirlar[i]
    if s.startswith('|'):
        blok = []
        while i < len(satirlar) and satirlar[i].startswith('|'):
            blok.append(satirlar[i]); i += 1
        tablo(blok)
        continue
    m = re.match(r'(#{1,4}) (.*)', s)
    if m:
        d.add_heading(m.group(2), level=len(m.group(1)) - 1 if len(m.group(1)) > 1 else 0)
    elif re.match(r'\s*(- |\d+\. )', s):
        girinti = len(s) - len(s.lstrip())
        numara = re.match(r'\s*\d+\. ', s)
        metin = re.sub(r'^\s*(- |\d+\. )', '', s)
        while i + 1 < len(satirlar) and satirlar[i + 1].startswith(' ' * (girinti + 2)) and \
                not re.match(r'\s*(- |\d+\. )', satirlar[i + 1]):
            i += 1; metin += ' ' + satirlar[i].strip()
        stil = 'List Number' if numara else 'List Bullet'
        if girinti >= 2:
            stil += ' 2'
        p = d.add_paragraph(style=stil)
        satir_ici(p, metin)
    elif s.strip():
        metin = s.strip()
        while i + 1 < len(satirlar) and satirlar[i + 1].strip() and not re.match(r'(#|\||\s*- |\s*\d+\. )', satirlar[i + 1]):
            i += 1; metin += ' ' + satirlar[i].strip()
        satir_ici(d.add_paragraph(), metin)
    i += 1
d.save(cikti)
print('->', cikti)

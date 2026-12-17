# BENIOKU: Ayni davranisin makineye/ kosuya ozgu parcalarini sadelestirir (K-51); port ve kayit degeri gibi anlamli sayilar korunur.
import re
def sade(v, alan=''):
    v = str(v).lower()
    if alan in ('DestinationPort', 'Details') and len(v) < 25: return v if alan == 'Details' or (v.isdigit() and int(v) < 10000) else '<yuksek>'
    v = re.sub(r's-1-5-21-[\d-]+(_classes)?', '<sid>', v); v = re.sub(r'\\users\\(?!public\\|default\\)[^\\]+(?=\\)', r'\\users\\<u>', v)
    v = re.sub(r'\{?[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\}?', '<guid>', v); v = re.sub(r'[0-9a-f]{32,}', '<ozet>', v)
    v = re.sub(r'\\temp\\\d\\', r'\\temp\\', v)
    return re.sub(r'\d{4,}', '<n>', v)

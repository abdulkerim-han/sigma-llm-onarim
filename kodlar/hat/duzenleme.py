# BENIOKU: Modelin duzenleme listesini okur ve bozuk kurala uygular; izinli 8 islemi ve modeli bunlarla sinirlayan JSON semasini tanimlar.
"""Duzenleme bicimi (K-21): model kuralin tamamini yeniden yazmaz, yalnizca yapilacak duzenlemeleri listeler;
duzenlemeler bozuk kurala kodla uygulanir. Gerekce: pilotlarda Phi-4-mini 46 satirlik bir kurali yeniden
yazarken 50-65 satir degistiriyordu (AND->OR, silinen filtreler); bu, onarim degil kopyalama hatasini olcuyordu.

Duzenleme turleri, kontrollu bozma operatorlerini (bozma.py) ve AutoSpec'teki kural duzenlemelerini kapsar;
boylece modelin ne degistirdigi dogrudan siniflandirilabilir (AS3). Cikti YAML'dir (JSON'da Windows yollarindaki
ters bolu kacis karakterine donusur; ornegin "\\net.exe" icindeki "\\n")."""
import copy, re, yaml

SISTEM_DUZENLEME = (
    "You are a detection engineer. You repair Sigma rules for Windows process_creation logs.\n"
    "Do NOT rewrite the rule. Reply with a YAML list of edits inside one ```yaml code block, then one line "
    "starting with 'REASON:'. The edits are applied to the current rule in order; everything you do not edit "
    "stays exactly as it is. An empty list (edits: []) means the rule is already correct.\n\n"
    """Edit format:
```yaml
edits:
  - op: add_value          # add one value to a field's value list (creates the field if missing)
    selection: <selection name>
    field: '<Field|modifiers>'
    value: '<value>'
  - op: remove_value       # remove one value from a field's value list
    selection: <selection name>
    field: '<Field|modifiers>'
    value: '<value>'
  - op: set_field          # create a field or replace all of its values
    selection: <selection name>
    field: '<Field|modifiers>'
    values: ['<value>', '<value>']
  - op: remove_field
    selection: <selection name>
    field: '<Field|modifiers>'
  - op: rename_field       # e.g. change modifiers: CommandLine -> CommandLine|contains
    selection: <selection name>
    field: '<old Field|modifiers>'
    new_field: '<new Field|modifiers>'
  - op: add_selection
    selection: <new selection name>
    fields: {'<Field|modifiers>': ['<value>']}
  - op: remove_selection
    selection: <selection name>
  - op: set_condition
    condition: '<new condition>'
```
Rules: use single quotes around values (backslashes stay literal). At most 10 edits.

Sigma reminder:
- A selection is a map of 'Field|modifier: value' (all fields must match = AND) or a list of maps (OR).
- A list of values under one field means OR; '|all' requires all values.
- Valid modifiers: contains, startswith, endswith, all, re, windash, cased. No modifier = exact match.
- condition only uses selection names with and / or / not, parentheses, '1 of name*', 'all of name*'.""")

ISTEM_SONU = ("Return only the edits needed to repair the rule (YAML edit list as specified), then 'REASON:'.")

class DuzenlemeHatasi(Exception):
    pass

def cikar(yanit):
    """Model yanitindan (duzenleme_listesi, gerekce) cikarir; bicim hatasinda DuzenlemeHatasi."""
    m = re.search(r"```(?:yaml|yml)?\s*\n(.*?)```", yanit, re.S | re.I)
    metin = m.group(1) if m else yanit.split('REASON:')[0]
    try:
        veri = yaml.safe_load(metin)
    except yaml.YAMLError as e:
        raise DuzenlemeHatasi(f'YAML parse error in edit list: {str(e)[:300]}')
    if isinstance(veri, list):
        veri = {'edits': veri}
    if not isinstance(veri, dict) or 'edits' not in veri:
        raise DuzenlemeHatasi("Expected a YAML mapping with key 'edits' (a list of edits).")
    edits = veri['edits'] or []
    if not isinstance(edits, list) or not all(isinstance(e, dict) for e in edits):
        raise DuzenlemeHatasi("'edits' must be a list of mappings.")
    if len(edits) > 10:
        raise DuzenlemeHatasi('At most 10 edits are allowed.')
    g = re.search(r'REASON:(.*)', yanit, re.S | re.I)
    return edits, (g.group(1).strip()[:1500] if g else '')

def _bul(blok, alan):
    if isinstance(blok, dict):
        return blok if alan in blok else None
    if isinstance(blok, list):
        for oge in blok:
            if isinstance(oge, dict) and alan in oge:
                return oge
    return None

def _liste(v):
    return list(v) if isinstance(v, list) else [v]

def uygula(kural, edits):
    """Duzenlemeleri kuralin kopyasina sirayla uygular; gecersiz bir duzenlemede DuzenlemeHatasi."""
    k = copy.deepcopy(kural)
    det = k['detection']
    for n, e in enumerate(edits, 1):
        op = e.get('op'); s = e.get('selection'); alan = e.get('field')
        yer = f'edit {n} ({op})'
        def secim_gerekli():
            if s in (None, 'condition') or s not in det:
                raise DuzenlemeHatasi(f"{yer}: selection '{s}' does not exist. Existing: {[x for x in det if x != 'condition']}")
            return det[s]
        def alan_gerekli(blok):
            if not alan:
                raise DuzenlemeHatasi(f"{yer}: 'field' is required.")
            hedef = _bul(blok, alan)
            if hedef is None:
                raise DuzenlemeHatasi(f"{yer}: field '{alan}' does not exist in selection '{s}'.")
            return hedef
        if op == 'add_value':
            blok = secim_gerekli()
            if not alan or 'value' not in e:
                raise DuzenlemeHatasi(f"{yer}: 'field' and 'value' are required.")
            hedef = _bul(blok, alan)
            if hedef is None:
                if isinstance(blok, dict): blok[alan] = [e['value']]
                else: blok.append({alan: [e['value']]})
            else:
                vals = _liste(hedef[alan])
                if e['value'] not in vals: vals.append(e['value'])
                hedef[alan] = vals
        elif op == 'remove_value':
            hedef = alan_gerekli(secim_gerekli())
            vals = _liste(hedef[alan])
            if e.get('value') not in vals:
                raise DuzenlemeHatasi(f"{yer}: value {e.get('value')!r} is not in field '{alan}'. Values: {vals}")
            vals.remove(e['value'])
            if not vals:
                raise DuzenlemeHatasi(f"{yer}: removing the last value would leave field '{alan}' empty; use remove_field.")
            hedef[alan] = vals
        elif op == 'set_field':
            blok = secim_gerekli()
            if not alan or 'values' not in e:
                raise DuzenlemeHatasi(f"{yer}: 'field' and 'values' are required.")
            vals = _liste(e['values'])
            if not vals:
                raise DuzenlemeHatasi(f"{yer}: 'values' must not be empty.")
            hedef = _bul(blok, alan)
            if hedef is not None: hedef[alan] = vals
            elif isinstance(blok, dict): blok[alan] = vals
            else: blok.append({alan: vals})
        elif op == 'remove_field':
            blok = secim_gerekli(); hedef = alan_gerekli(blok)
            del hedef[alan]
            if isinstance(blok, list) and not hedef:
                blok.remove(hedef)
            if not blok:
                raise DuzenlemeHatasi(f"{yer}: selection '{s}' would become empty; use remove_selection.")
        elif op == 'rename_field':
            blok = secim_gerekli(); hedef = alan_gerekli(blok)
            yeni = e.get('new_field')
            if not yeni:
                raise DuzenlemeHatasi(f"{yer}: 'new_field' is required.")
            if yeni in hedef:
                raise DuzenlemeHatasi(f"{yer}: field '{yeni}' already exists in selection '{s}'.")
            yeni_harita = {(yeni if a == alan else a): v for a, v in hedef.items()}
            hedef.clear(); hedef.update(yeni_harita)
        elif op == 'add_selection':
            if not s or s == 'condition' or s in det:
                raise DuzenlemeHatasi(f"{yer}: selection name '{s}' is missing or already exists.")
            alanlar = e.get('fields')
            if not isinstance(alanlar, dict) or not alanlar:
                raise DuzenlemeHatasi(f"{yer}: 'fields' must be a non-empty mapping.")
            yeni = {k_: v for k_, v in det.items() if k_ != 'condition'}
            yeni[s] = alanlar; yeni['condition'] = det['condition']
            det.clear(); det.update(yeni)
        elif op == 'remove_selection':
            secim_gerekli(); del det[s]
        elif op == 'set_condition':
            c = e.get('condition')
            if not isinstance(c, str) or not c.strip():
                raise DuzenlemeHatasi(f"{yer}: 'condition' must be a non-empty string.")
            det['condition'] = c
        else:
            raise DuzenlemeHatasi(f"{yer}: unknown op '{op}'. Allowed: add_value, remove_value, set_field, remove_field, "
                                  "rename_field, add_selection, remove_selection, set_condition.")
    return k


# ---------------------------------------------------------------------------------------------------------------
# K-22: JSON semasiyla sinirli cikti. Pilot 3'te model YAML duzenleme bicimine uymadi (uydurma islemler, kapanmayan
# blok, 1.500 token'a kadar uzayan listeler). Ollama 'format' parametresiyle uretimi bu semaya sinirlar: yalnizca
# izinli islemler ve gecerli yapi uretilebilir. 'reason' once gelir (kisa gerekce, sonra duzenlemeler).
ISLEMLER = ['add_value', 'remove_value', 'set_field', 'remove_field', 'rename_field',
            'add_selection', 'remove_selection', 'set_condition']
SEMA = {
    'type': 'object',
    'properties': {
        'reason': {'type': 'string', 'maxLength': 600},
        'edits': {
            'type': 'array', 'maxItems': 10,
            'items': {
                'type': 'object',
                'properties': {
                    'op': {'type': 'string', 'enum': ISLEMLER},
                    'selection': {'type': 'string'},
                    'field': {'type': 'string'},
                    'value': {'type': 'string'},
                    'values': {'type': 'array', 'items': {'type': 'string'}},
                    'new_field': {'type': 'string'},
                    'fields': {'type': 'object', 'additionalProperties': {'type': 'array', 'items': {'type': 'string'}}},
                    'condition': {'type': 'string'},
                },
                'required': ['op'],
            },
        },
    },
    'required': ['reason', 'edits'],
}

SISTEM_DUZENLEME_JSON = (
    "You are a detection engineer. You repair Sigma rules for Windows process_creation logs.\n"
    "Do NOT rewrite the rule. Answer with a JSON object: first a short 'reason' (what is wrong), then 'edits', "
    "a list of at most 10 edits applied to the current rule in order. Everything you do not edit stays exactly as "
    "it is. An empty list means the rule is already correct.\n\n"
    """Edit operations ("selection" is a selection name from the rule's detection, e.g. selection_img; "field" is a
key inside that selection including modifiers, e.g. "CommandLine|contains"):
  {"op": "add_value", "selection": S, "field": F, "value": V}      add one value to the field (creates the field if missing)
  {"op": "remove_value", "selection": S, "field": F, "value": V}   remove one existing value
  {"op": "set_field", "selection": S, "field": F, "values": [V, ...]}   create the field or replace all its values
  {"op": "remove_field", "selection": S, "field": F}
  {"op": "rename_field", "selection": S, "field": F, "new_field": F2}   e.g. change modifiers
  {"op": "add_selection", "selection": NEW_NAME, "fields": {F: [V, ...]}}
  {"op": "remove_selection", "selection": S}
  {"op": "set_condition", "condition": "..."}
Write Windows paths with doubled backslashes in JSON, e.g. "\\\\Windows\\\\System32\\\\".

Sigma reminder:
- A selection is a map of 'Field|modifier: value' (all fields must match = AND) or a list of maps (OR).
- A list of values under one field means OR; '|all' requires all values.
- Valid modifiers: contains, startswith, endswith, all, re, windash, cased. No modifier = exact match.
- condition only uses selection names with and / or / not, parentheses, '1 of name*', 'all of name*'.""")

ISTEM_SONU_JSON = "Return the JSON object (reason, edits) that repairs the rule."

_KONTROL = {'\n': '\\n', '\t': '\\t', '\b': '\\b', '\f': '\\f', '\r': '\\r'}

def _duz(x):
    """JSON'da tek ters bolu yazilirsa ("\\net.exe" yerine "\net.exe") kacis karakterine donusur; Sigma
    degerlerinde gercek satir sonu/sekme olmadigi icin bunlar ters bolu + harfe geri cevrilir."""
    if isinstance(x, str):
        x = ''.join(_KONTROL.get(c, c) for c in x)
        # Fazla kacis: model JSON'da "\\\\Windows" yazinca deger iki ters bolu icerir ve hicbir yolla eslesmez.
        # Windows yollarinda ardisik ters bolu yalnizca UNC basinda olur; digerleri teke indirilir (K-22).
        bas = '\\\\' if x.startswith('\\\\') and not x.startswith('\\\\\\') else ''
        govde = x[len(bas):]
        while '\\\\' in govde:
            govde = govde.replace('\\\\', '\\')
        return bas + govde
    if isinstance(x, list):
        return [_duz(v) for v in x]
    if isinstance(x, dict):
        return {_duz(k): _duz(v) for k, v in x.items()}
    return x

def cikar_json(yanit):
    import json
    try:
        veri = json.loads(yanit)
    except json.JSONDecodeError as e:
        raise DuzenlemeHatasi(f'JSON parse error: {e}')
    if not isinstance(veri, dict) or not isinstance(veri.get('edits'), list):
        raise DuzenlemeHatasi("Expected a JSON object with 'reason' and 'edits'.")
    edits = []
    for e in veri['edits']:
        if not isinstance(e, dict):
            raise DuzenlemeHatasi('Each edit must be a JSON object.')
        e = {k: v for k, v in e.items()}
        for k in ('value', 'values', 'fields', 'field', 'new_field'):
            if k in e: e[k] = _duz(e[k])
        edits.append(e)
    if len(edits) > 10:
        raise DuzenlemeHatasi('At most 10 edits are allowed.')
    return edits, str(veri.get('reason', ''))[:1500]

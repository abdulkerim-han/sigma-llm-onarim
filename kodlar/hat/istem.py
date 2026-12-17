# BENIOKU: Modele gidecek mesaji (sistem talimati, amac, bozuk kural, gerekirse FP/FN ornekleri) hazirlar ve cevaptan kurali ayiklar.
"""Deney kosullarinin prompt sablonlari. Prompt'lar Ingilizce (kucuk modeller Ingilizce yonergede daha
tutarli; karar kaydi K-05). Iki kosul arasindaki TEK fark, FP/FN log orneklerinin verilmesidir."""
import re, yaml

SISTEM = ("You are a detection engineer. You repair Sigma rules for Windows process_creation logs. "
          "Reply with exactly one corrected Sigma rule inside a ```yaml code block, followed by a section "
          "'CHANGES:' listing each change you made in one short line.\n\n" + """Sigma syntax reminder:
- detection: holds named selections and one 'condition' string.
- A selection is a map of 'Field|modifier: value' (all fields must match = AND) or a list of such maps (OR).
- A list of values under one field means OR; add '|all' to require all values (e.g. CommandLine|contains|all).
- Valid modifiers: contains, startswith, endswith, all, re, windash, cased. Without a modifier the value must match exactly.
- Values are plain strings (case-insensitive). Use '|re' only for real regular expressions.
- condition only uses selection names with and / or / not, parentheses, '1 of name*', 'all of name*'.
  Field names or operators like 'contains' never appear inside the condition.""")

# Referans kural deneyi (K-20): pilotta model kurali bastan yaziyor, secim haritalarini listeye ceviriyor
# (AND -> OR) ve filtreleri siliyordu. Iki kosula da ayni "en kucuk degisiklik" yonergesi eklenir.
SISTEM_KAHIN = SISTEM + """
- A selection written as a map requires ALL its fields; rewriting it as a list of single-field maps turns AND into OR
  and makes the rule match far more events. Never restructure a selection that is not the cause of the problem.

Repair rules with the smallest possible change: keep every selection, value, modifier and filter that is not
causing an error exactly as it is. Do not reformat, reorder or 'simplify' the rest of the rule."""

ALANLAR = ['Image', 'CommandLine', 'OriginalFileName', 'ParentImage', 'User']
# Referans kural deneyi (K-16): tum gorevlerde ayni, sabit alan seti; kurala gore secilmez (sizinti olmasin).
KAHIN_ALANLARI = ['Image', 'OriginalFileName', 'CommandLine', 'ParentImage', 'ParentCommandLine',
                  'User', 'IntegrityLevel', 'CurrentDirectory']
DEGER_SINIRI = 400   # cok uzun komut satirlari prompt'u sisirmesin

def _olay_metni(ev, alanlar=ALANLAR):
    def kisalt(v):
        v = str(v if v is not None else '')
        return v if len(v) <= DEGER_SINIRI else v[:DEGER_SINIRI] + ' ...[truncated]'
    return '\n'.join(f'    {k}: {kisalt(ev.get(k, ""))}' for k in alanlar)

# Prototipte FP olaylari etiketle "benign" idi. Referans kural deneyinde FP = orijinal kuralin yakalamadigi
# olay; bunlar baska bir saldiri da olabilir, bu yuzden notr ifade kullanilir.
FP_METNI = {'prototip': "The rule MATCHES these benign events (false positives). It must NOT match them:",
            'kahin': "The rule MATCHES these events, which are outside its detection goal (false positives). It must NOT match them:"}

def istem_kur(kosul, kural_yaml, hedef_tanimi, fp_olaylari=(), fn_olaylari=(), sozdizimi_hatasi=None,
              kip='prototip'):
    alanlar = KAHIN_ALANLARI if kip == 'kahin' else ALANLAR
    parcalar = [
        f"Detection goal of the rule:\n{hedef_tanimi}",
        f"Current rule:\n```yaml\n{kural_yaml.strip()}\n```",
    ]
    if kosul == 'geri_bildirim':
        if fp_olaylari:
            parcalar.append(FP_METNI[kip] + "\n" +
                            '\n'.join(f"  - event {i+1}:\n{_olay_metni(e, alanlar)}" for i, e in enumerate(fp_olaylari)))
        if fn_olaylari:
            parcalar.append("The rule MISSES these target events (false negatives). It MUST match them:\n" +
                            '\n'.join(f"  - event {i+1}:\n{_olay_metni(e, alanlar)}" for i, e in enumerate(fn_olaylari)))
        parcalar.append("Fix the rule so that it serves the detection goal. Do not just list these exact "
                        "strings; the rule should generalize to unseen variants of the same behavior.")
    else:
        parcalar.append("Review the rule against the detection goal and fix any problems so that it detects "
                        "the target behavior without alerting on benign activity.")
    if sozdizimi_hatasi:
        parcalar.append(f"Your previous answer was not a valid Sigma rule. Error:\n{sozdizimi_hatasi}\n"
                        "Return a corrected, valid rule.")
    return '\n\n'.join(parcalar)

def yaml_cikar(yanit):
    m = re.search(r"```(?:yaml|yml)?\s*\n(.*?)```", yanit, re.S | re.I)
    metin = m.group(1) if m else yanit
    degisiklikler = ''
    d = re.search(r'CHANGES:(.*)', yanit, re.S | re.I)
    if d: degisiklikler = d.group(1).strip()[:2000]
    return metin, degisiklikler

def yapisal_denetim(metin):
    """sigma check'ten once ucuz denetim. Hata varsa metin, yoksa (None, kural_dict)."""
    try:
        parca = metin.split('\n---\n')[0]
        k = yaml.safe_load(parca)
    except yaml.YAMLError as e:
        return f'YAML parse error: {e}', None
    if not isinstance(k, dict): return 'Top level is not a mapping.', None
    for alan in ('title', 'logsource', 'detection'):
        if alan not in k: return f'Missing required field: {alan}', None
    det = k['detection']
    if not isinstance(det, dict) or 'condition' not in det:
        return 'detection must be a mapping with a condition.', None
    return None, k

# BENIOKU: Az sayida Sigma ozelligini taniyan basit Python eslestiricisi; yalnizca hizli on kontrol icin, resmi olcumde kullanilmadi.
import sys, io, re, yaml

class SigmaEngine:
    """
    SigmaHQ kurallarını ayrıştıran ve EventID 1 (Süreç oluşturma) olaylarında
    resmi Sigma standardına uygun olarak eşleştiren değerlendirme motoru.
    """
    def __init__(self, rule_content):
        if isinstance(rule_content, str):
            # YAML parçalarını ayır
            parts = rule_content.split('\n---\n')
            self.rule_data = yaml.safe_load(parts[0])
        else:
            self.rule_data = rule_content

        self.title = self.rule_data.get('title', 'Bilinmeyen Kural')
        self.detection = self.rule_data.get('detection', {})
        self.condition = str(self.detection.get('condition', 'selection')).strip()
        self.selections = {k: v for k, v in self.detection.items() if k not in ('condition', 'timeframe')}

    def _eval_single_field(self, ev_val, modifier, values):
        ev_val_l = str(ev_val).lower()
        if not isinstance(values, list):
            values = [values]

        # modifier parse: contains|all, contains, endswith, startswith, vb.
        mods = modifier.lower().split('|') if modifier else []

        if 'all' in mods:
            # ALL: Listedeki TÜM değerler karşılanmalı
            for v in values:
                v_l = str(v).lower()
                if 'endswith' in mods and not ev_val_l.endswith(v_l):
                    return False
                elif 'startswith' in mods and not ev_val_l.startswith(v_l):
                    return False
                elif ('contains' in mods or not mods) and (v_l not in ev_val_l):
                    return False
            return True
        else:
            # ANY (varsayılan): Listedeki HERHANGİ BİRİ karşılanmalı
            for v in values:
                v_l = str(v).lower()
                if 'endswith' in mods and ev_val_l.endswith(v_l):
                    return True
                elif 'startswith' in mods and ev_val_l.startswith(v_l):
                    return True
                elif 'contains' in mods and (v_l in ev_val_l):
                    return True
                elif not mods and (ev_val_l == v_l):
                    return True
            return False

    def _eval_selection_item(self, item, event):
        """Bir selection dict'ini değerlendirir (içindeki alanlar AND mantığıyla)."""
        if isinstance(item, list):
            # Liste olarak verilmiş alt-seçimler: OR
            return any(self._eval_selection_item(sub, event) for sub in item)

        if not isinstance(item, dict):
            return False

        for key, value in item.items():
            if '|' in key:
                field, mod = key.split('|', 1)
            else:
                field, mod = key, None

            ev_val = event.get(field, '')
            if not self._eval_single_field(ev_val, mod, value):
                return False
        return True

    def eval_selection(self, sel_name, event):
        if sel_name not in self.selections:
            return False
        sel_block = self.selections[sel_name]
        if isinstance(sel_block, list):
            return any(self._eval_selection_item(item, event) for item in sel_block)
        elif isinstance(sel_block, dict):
            # Dict içindeki her eleman sağlanmalı
            for k, v in sel_block.items():
                if not self._eval_selection_item({k: v}, event):
                    return False
            return True
        return False

    def matches(self, event):
        """Kuralın condition mantığını olay üzerinde çalıştırır."""
        # 1. Her selection bloğunun değerini hesapla
        sel_bools = {k: self.eval_selection(k, event) for k in self.selections}

        # 2. Condition stringini düzenle
        cond = self.condition

        # 'all of selection*' kalıbı
        if 'all of selection*' in cond or 'all of selection_*' in cond:
            matched_all = all(sel_bools[k] for k in self.selections if k.startswith('selection'))
            cond = re.sub(r'all of selection_\*|all of selection\*', str(matched_all), cond)

        # '1 of selection*' kalıbı
        if '1 of selection*' in cond or '1 of selection_*' in cond:
            matched_any = any(sel_bools[k] for k in self.selections if k.startswith('selection'))
            cond = re.sub(r'1 of selection_\*|1 of selection\*', str(matched_any), cond)

        # 'all of selection1*' gibi kalıplar
        for m in re.findall(r'all of (\w+)\*', cond):
            res = all(sel_bools[k] for k in self.selections if k.startswith(m))
            cond = re.sub(rf'all of {re.escape(m)}\*', str(res), cond)

        for m in re.findall(r'1 of (\w+)\*', cond):
            res = any(sel_bools[k] for k in self.selections if k.startswith(m))
            cond = re.sub(rf'1 of {re.escape(m)}\*', str(res), cond)

        # '1 of them'
        if '1 of them' in cond:
            cond = cond.replace('1 of them', str(any(sel_bools.values())))

        # Tanımlı selection isimlerini bool değere çevir
        for k in sorted(sel_bools.keys(), key=len, reverse=True):
            cond = re.sub(rf'\b{re.escape(k)}\b', str(sel_bools[k]), cond)

        # Güvenli boolean eval
        if re.match(r'^[TrueFalseandornot\(\)\s]+$', cond):
            try:
                return bool(eval(cond))
            except Exception:
                return False

        return False

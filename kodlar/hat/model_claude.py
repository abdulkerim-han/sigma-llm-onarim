# BENIOKU: Kapali kaynakli referans model (K-52). Her istek, bos bir klasorde yeni ve belleksiz bir Claude Code cagrisidir:
# arac, proje dosyasi, CLAUDE.md, MCP, eklenti yok; model yalnizca yerel modellere giden ayni sistem metnini ve istemi gorur.
# Sicaklik ve tohum ayarlanamaz; tohum yalniz kayit icin tutulur. Hata ve kota durumunda kosu durur (gecersiz sayilmaz), --devam ile surer.
import json, os, shutil, subprocess, tempfile, time

class Claude:
    def __init__(self, ad):
        self.ad, self.exe = ad, shutil.which('claude')
        if not self.exe:
            raise RuntimeError('claude komutu bulunamadi')
        self.bos = tempfile.mkdtemp(prefix='referans_')
        # ust oturumun degiskenleri cagriya tasinmaz
        self.ortam = {k: v for k, v in os.environ.items() if not k.upper().startswith(('CLAUDE', 'ANTHROPIC'))}

    def sor(self, sistem, istem, tohum, bicim=None):
        komut = [self.exe, '-p', '--model', self.ad, '--safe-mode', '--tools', '', '--strict-mcp-config', '--setting-sources', '',
                 '--disable-slash-commands', '--no-session-persistence', '--system-prompt', sistem, '--output-format', 'json']
        for bekle in (30, 120, None):
            t0 = time.time()
            neden = ''
            try:
                p = subprocess.run(komut, input=istem, capture_output=True, text=True, encoding='utf-8', cwd=self.bos, env=self.ortam, timeout=600)
                y = json.loads(p.stdout)
                kullanim = y.get('modelUsage') or {}
                if not y.get('is_error') and any(m.startswith(self.ad) for m in kullanim):
                    u = y.get('usage') or {}
                    girdi = sum(u.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'))
                    return dict(metin=y.get('result') or '', sure_sn=round(time.time() - t0, 2), girdi_token=girdi,
                                cikti_token=u.get('output_tokens'), bitis=y.get('stop_reason'), modeller=sorted(kullanim),
                                liste_fiyati_usd=y.get('total_cost_usd'))
                neden = f"{y.get('result')} | modeller={sorted(kullanim)}"
            except (subprocess.TimeoutExpired, json.JSONDecodeError) as x:
                neden = f'{type(x).__name__}: {str(x)[:200]}'
            print(f'    [!] Claude istegi basarisiz: {neden[:300]}', flush=True)
            if bekle is None or 'authenticate' in neden or 'limit' in neden.lower():
                raise RuntimeError('Claude istegi tamamlanamadi; kosu durdu, --devam ile surdurulur. ' + neden[:300])
            time.sleep(bekle)

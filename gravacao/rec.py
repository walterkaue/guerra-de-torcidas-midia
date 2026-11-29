"""Gravação dos vídeos das redes (GRAVACAO-REDES): tempo virtual do Chrome, toques sintéticos, um JPEG por quadro."""
import base64, json, subprocess, sys, time
from playwright.sync_api import sync_playwright

FPS = 30
DT = 1000 / FPS

SEMENTE_JS = """
(() => {
  let s = %d >>> 0;
  const r = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  Math.random = r;
  const orig = crypto.getRandomValues.bind(crypto);
  crypto.getRandomValues = (a) => { if (a instanceof Uint8Array || a instanceof Uint16Array || a instanceof Uint32Array || a instanceof Int32Array) { const m = 2 ** (a.BYTES_PER_ELEMENT * 8); for (let i = 0; i < a.length; i++) a[i] = Math.floor(r() * m); return a; } return orig(a); };
  globalThis.__somLog = [];
  try { Object.defineProperty(navigator, 'vibrate', { value: () => true }); } catch {}
})();
"""


class Gravador:
    def __init__(self, pw, saida_frames, semente=7, prefs=None, viewport=(360, 640)):
        self.b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required', '--hide-scrollbars'])
        self.pg = self.b.new_page(viewport={'width': viewport[0], 'height': viewport[1]}, device_scale_factor=3, is_mobile=True, has_touch=True)
        p = {"time": "sao-paulo", "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta", "mudo": False}
        p.update(prefs or {})
        self.pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(p))});")
        self.pg.add_init_script(SEMENTE_JS % semente)
        self.cdp = self.pg.context.new_cdp_session(self.pg)
        # O captureScreenshot do CDP desfaz a escala do Playwright: a escala 3 vem daqui.
        self.cdp.send('Emulation.setDeviceMetricsOverride', {'width': viewport[0], 'height': viewport[1], 'deviceScaleFactor': 3, 'mobile': True})
        self.expirou = False
        self.cdp.on('Emulation.virtualTimeBudgetExpired', lambda _: setattr(self, 'expirou', True))
        self.frame = 0
        self.ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida_frames], stdin=subprocess.PIPE)
        self.log = []  # (frame, fase)
        self.t0 = None
        self.debug = False

    def js(self, code, arg=None):
        return self.pg.evaluate(code, arg)

    def pausar(self):
        self.cdp.send('Emulation.setVirtualTimePolicy', {'policy': 'pause'})
        self.t0 = self.js('() => performance.now()')

    def quadro(self, gravar=True):
        self.expirou = False
        self.cdp.send('Emulation.setVirtualTimePolicy', {'policy': 'advance', 'budget': DT})
        n = 0
        while not self.expirou:
            self.pg.wait_for_timeout(1); n += 1
            if n > 3000: raise RuntimeError('tempo virtual travou')
        if self.debug: print('  orcamento ok', self.frame, flush=True)
        if gravar:
            img = self.cdp.send('Page.captureScreenshot', {'format': 'jpeg', 'quality': 92})['data']
            self.ff.stdin.write(base64.b64decode(img))
            self.frame += 1
            if self.frame % 60 == 0: print('quadro', self.frame, flush=True)

    def ptr(self, tipo, x, y):
        self.js("""([t, x, y]) => { const el = document.elementFromPoint(x, y) || document.body;
          el.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, pressure: t === 'pointerup' ? 0 : 0.5 }));
          window.__toque = t === 'pointerup' ? null : { x, y }; }""", [tipo, x, y])

    def fim(self):
        self.ff.stdin.close(); self.ff.wait()
        sons = self.js('() => globalThis.__somLog')
        self.b.close()
        return [[n, a, (t - self.t0) / 1000] for n, a, t in sons]

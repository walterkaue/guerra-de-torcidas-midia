"""Screencast da Casa do Santos (b5): estádio, sala de troféus (fechada, com o total) e cores e manto."""
import base64, json, os, shutil, subprocess, sys, time
sys.path.insert(0, '/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from rec import SEMENTE_JS
saida = sys.argv[1]
pasta = '/tmp/scc'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
quadros = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
    p = {"time": "santos", "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"}
    pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(p))});")
    pg.add_init_script(SEMENTE_JS % 7)
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
    pg.goto("http://localhost:5173/?homeFalsa#casa/santos"); pg.wait_for_timeout(3500)
    pg.evaluate(TOQUE_CSS)
    class Sh:
        def js(self, c, a=None): return pg.evaluate(c, a)
    sh = Sh()
    def novo(ev):
        quadros.append((ev['metadata']['timestamp'], ev['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
    cdp.on('Page.screencastFrame', novo)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
    t0 = time.time(); marcas = {}
    def rolar_ate(y, passos=30):
        y0 = pg.evaluate("() => scrollY")
        for k in range(1, passos + 1):
            f = k / passos; e = f * f * (3 - 2 * f)
            pg.evaluate("(y) => window.scrollTo(0, y)", y0 + (y - y0) * e); pg.wait_for_timeout(30)
    def topo_de(txt):
        return pg.evaluate("(t) => { const el = [...document.querySelectorAll('body *')].filter(e => e.textContent.trim().toUpperCase().startsWith(t)).sort((a, b) => a.textContent.length - b.textContent.length)[0]; return el.getBoundingClientRect().top + scrollY; }", txt)
    pg.wait_for_timeout(2600)
    marcas['rola1'] = time.time() - t0
    rolar_ate(topo_de('SALA DE TROFÉUS') - 330)
    marcas['trofeus'] = time.time() - t0
    pg.wait_for_timeout(2600)
    loc = pg.get_by_text('Cores e manto', exact=False).first
    r = loc.bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + r['height'] / 2
    mostrar_dedo(sh, x, y, True); pg.wait_for_timeout(140); marcas['abre_manto'] = time.time() - t0
    loc.click(); pg.wait_for_timeout(160); mostrar_dedo(sh, 0, 0, False); pg.wait_for_timeout(600)
    rolar_ate(topo_de('CORES E MANTO') - 20, 40)
    marcas['manto'] = time.time() - t0
    pg.wait_for_timeout(1800)
    rolar_ate(topo_de('MANTOS DA HISTÓRIA') - 300, 40)
    marcas['mantos'] = time.time() - t0
    pg.wait_for_timeout(4500)
    marcas['fim'] = time.time() - t0
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
    b.close()
ts0 = quadros[0][0]; lista = []
for i, (t, d) in enumerate(quadros):
    nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
    fim = quadros[i + 1][0] if i + 1 < len(quadros) else ts0 + marcas['fim']
    lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
print('quadros', len(quadros), {k: round(v, 2) for k, v in marcas.items()})
json.dump({'marcas': marcas, 'sons': []}, open(saida + '.json', 'w'))

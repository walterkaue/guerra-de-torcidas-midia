"""Screencast do Vestiário (b8, Remo): uniforme 2, número 27 e Salvar."""
import base64, json, os, shutil, subprocess, sys, time
sys.path.insert(0, '/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from rec import SEMENTE_JS
saida = sys.argv[1]
pasta = '/tmp/scv'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
quadros = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
    p = {"time": "remo", "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"}
    pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(p))});")
    pg.add_init_script(SEMENTE_JS % 7)
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
    pg.goto("http://localhost:5173/?vestiarioFalso&nivel=estreante&time=remo&aba=camisa&semMovimento"); pg.wait_for_timeout(3000)
    pg.evaluate(TOQUE_CSS)
    class Sh:
        def js(self, c, a=None): return pg.evaluate(c, a)
    sh = Sh()
    def novo(ev):
        quadros.append((ev['metadata']['timestamp'], ev['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
    cdp.on('Page.screencastFrame', novo)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
    t0 = time.time(); marcas = {}
    def tocar(loc, nome, espera=700):
        loc.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
        r = loc.bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + r['height'] / 2
        mostrar_dedo(sh, x, y, True); pg.wait_for_timeout(140)
        marcas[nome] = time.time() - t0
        loc.click(); pg.wait_for_timeout(160); mostrar_dedo(sh, 0, 0, False); pg.wait_for_timeout(espera)
    pg.wait_for_timeout(1200)
    tocar(pg.get_by_text('Uniforme 2', exact=True).first, 'uniforme2', 1200)
    # desce até o número
    pg.evaluate("() => { const el = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && /^número$/i.test(e.textContent.trim())); el.scrollIntoView({behavior: 'smooth', block: 'start'}); }")
    pg.wait_for_timeout(1000); marcas['numero'] = time.time() - t0
    apagar = pg.locator('button', has_text='⌫').first
    tocar(apagar, 'apaga1', 350); tocar(apagar, 'apaga2', 450)
    teclas = pg.locator('button')
    def tecla(d): return pg.locator('button').filter(has_text=__import__('re').compile(f'^{d}$')).last
    tocar(tecla('2'), 'dig2', 450); tocar(tecla('7'), 'dig7', 1400)
    tocar(pg.get_by_text('Salvar', exact=True).first, 'salvar', 2500)
    marcas['fim'] = time.time() - t0
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/vest_fim.png')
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

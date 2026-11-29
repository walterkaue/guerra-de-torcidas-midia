"""V7 'como jogar': 1º acesso de verdade (sem nada no aparelho) até o 1º gol do aquecimento, em tempo real."""
import base64, json, os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from rec import SEMENTE_JS

class Shim:
    def __init__(s, pg): s.pg = pg
    def js(s, c, a=None): return s.pg.evaluate(c, a)

def gravar(saida, time_nome='Internacional', alvo=(95, 250)):
    pasta = '/tmp/scc'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
    quadros = []; marcas = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg.add_init_script(SEMENTE_JS % 4)
        cdp = pg.context.new_cdp_session(pg)
        cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
        pg.goto('http://localhost:5173/?homeFalsa&penaltiFalso&lancesFalsos'); pg.wait_for_timeout(3500)
        pg.evaluate(TOQUE_CSS); sh = Shim(pg)
        def novo(ev):
            quadros.append((ev['metadata']['timestamp'], ev['data']))
            cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
        cdp.on('Page.screencastFrame', novo)
        cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
        t0 = time.time(); p0 = pg.evaluate('() => performance.now()'); pg.wait_for_timeout(1200)
        def tocar(texto, nome):
            r = pg.evaluate("(t) => { const b = [...document.querySelectorAll('button')].find(b => b.offsetParent && b.textContent.trim().toLowerCase() === t.toLowerCase()); const q = b.getBoundingClientRect(); return { x: q.left + q.width / 2, y: q.top + q.height / 2 }; }", texto)
            mostrar_dedo(sh, r['x'], r['y'], True); pg.wait_for_timeout(200)
            marcas[nome] = round(time.time() - t0, 3)
            pg.evaluate("(t) => [...document.querySelectorAll('button')].find(b => b.offsetParent && b.textContent.trim().toLowerCase() === t.toLowerCase()).click()", texto)
            pg.wait_for_timeout(180); mostrar_dedo(sh, 0, 0, False)
        tocar(time_nome, 'time'); pg.wait_for_timeout(900)
        tocar('Bora pro jogo', 'bora'); pg.wait_for_timeout(1600)
        tocar('18 ou mais', 'idade')
        pg.wait_for_function("() => window.__aquecimento", timeout=15000)
        pg.evaluate(TOQUE_CSS)
        marcas['aquecimento'] = round(time.time() - t0, 3)
        pg.wait_for_timeout(2200)
        # arraste da bola até o canto, em tempo real
        bx, by = 180, 538
        tx, ty = alvo
        marcas['chute'] = round(time.time() - t0, 3)
        for k in range(12):
            x = bx + (tx - bx) * k / 11; y = by + (ty - by) * k / 11
            tipo = 'pointerdown' if k == 0 else ('pointerup' if k == 11 else 'pointermove')
            pg.evaluate("""([t, x, y]) => { const el = document.elementFromPoint(x, y); el.dispatchEvent(new PointerEvent(t, {clientX: x, clientY: y, pointerId: 5, pointerType: 'touch', isPrimary: true, bubbles: true})); }""", [tipo, x, y])
            mostrar_dedo(sh, x, y, tipo != 'pointerup'); pg.wait_for_timeout(16)
        pg.wait_for_timeout(250); mostrar_dedo(sh, 0, 0, False)
        pg.wait_for_timeout(3000)
        marcas['fim'] = round(time.time() - t0, 3)
        sons = pg.evaluate('() => globalThis.__somLog')
        cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
        b.close()
    tq0 = quadros[0][0]; desloc = t0 - tq0
    lista = []
    for i, (t, d) in enumerate(quadros):
        nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
        fim = quadros[i + 1][0] if i + 1 < len(quadros) else t0 + marcas['fim']
        lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
    open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
    rel = {k: round(v + desloc, 3) for k, v in marcas.items()}
    rel['sons'] = [[n, a, round((t - p0) / 1000 + desloc, 3)] for n, a, t in sons]
    print('quadros', len(quadros), 'marcas', rel)
    return rel

if __name__ == '__main__':
    m = gravar(sys.argv[1])
    json.dump(m, open(sys.argv[1] + '.json', 'w'))

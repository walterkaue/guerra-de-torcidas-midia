"""V2 em tempo real pelo screencast do Chrome (a Prova não precisa de tempo virtual)."""
import base64, json, os, shutil, subprocess, sys, time
from urllib.parse import quote
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from prova import REAL, REAL2
from rec import SEMENTE_JS

def gravar(saida, semente=12, pensar=3.6, depois=1.9):
    pasta = '/tmp/sc'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
    url = 'http://localhost:5173/?provaFalsa&real=' + quote(REAL) + '&real2=' + quote(REAL2)
    quadros = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
        prefs = {"time": "sao-paulo", "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"}
        pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(prefs))});")
        pg.add_init_script(SEMENTE_JS % semente)
        cdp = pg.context.new_cdp_session(pg)
        cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
        pg.goto(url); pg.wait_for_timeout(2500)
        pg.get_by_text('Prova de Boleiro').first.click(); pg.wait_for_timeout(1500)
        pg.evaluate(TOQUE_CSS)
        def novo(ev):
            quadros.append((ev['metadata']['timestamp'], ev['data']))
            cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
        cdp.on('Page.screencastFrame', novo)
        pg.evaluate("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Começar a prova').click()")
        pg.wait_for_function("() => document.body.innerText.includes('marca do pênalti') && [...document.querySelectorAll('button')].some(b => /^[ABCD]/.test(b.textContent.trim()))")
        cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
        marcas = {'inicio': time.time()}
        def responder(regex, nome):
            pg.wait_for_timeout(int(pensar * 1000))
            r = pg.evaluate("(re) => { const b = [...document.querySelectorAll('button')].find(b => new RegExp(re).test(b.textContent.trim())); const q = b.getBoundingClientRect(); return { x: q.left + q.width * 0.35, y: q.top + q.height / 2 }; }", regex)
            mostrar_dedo(pg_shim, r['x'], r['y'], True); pg.wait_for_timeout(120)
            marcas[nome] = time.time()
            pg.evaluate("([x, y]) => { const b = document.elementFromPoint(x, y).closest('button'); b.click(); }", [r['x'], r['y']])
            pg.wait_for_timeout(200); mostrar_dedo(pg_shim, 0, 0, False)
        class Shim:  # mostrar_dedo espera algo com .js
            def js(self, c, a=None): return pg.evaluate(c, a)
        pg_shim = Shim()
        responder(r'^[ABCD]\s*11 m$', 'toque1')
        pg.wait_for_function("() => document.body.innerText.includes('Olimpíada do Rio') && [...document.querySelectorAll('button')].some(b => /Maracanã/.test(b.textContent))")
        marcas['q2'] = time.time()
        responder(r'^[ABCD]\s*Maracanã$', 'toque2')
        pg.wait_for_function("() => /PARA OU SEGUE/i.test(document.body.innerText)")
        marcas['q3'] = time.time()
        pg.wait_for_timeout(int(depois * 1000))
        marcas['fim'] = time.time()
        cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
        b.close()
    # quadros com hora → vídeo a 30 fps (cada quadro dura até o próximo)
    t0 = quadros[0][0]
    lista = []
    for i, (t, d) in enumerate(quadros):
        nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
        fim = quadros[i + 1][0] if i + 1 < len(quadros) else marcas['fim']
        lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
    open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
    # horas das marcas no relógio do screencast (o timestamp é em segundos de época)
    rel = {k: round(v - t0, 3) for k, v in marcas.items()}
    print('quadros', len(quadros), 'marcas', rel)
    return rel

if __name__ == '__main__':
    m = gravar(sys.argv[1])
    json.dump(m, open(sys.argv[1] + '.json', 'w'))

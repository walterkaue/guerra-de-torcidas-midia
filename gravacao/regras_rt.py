"""Screencast da folha de regras dos pênaltis (b2): abre o '?' e desce até a tabela de PONTOS."""
import base64, json, os, shutil, subprocess, sys, time
sys.path.insert(0, '/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from rec import SEMENTE_JS
saida = sys.argv[1]
pasta = '/tmp/scr'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
quadros = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
    p = {"time": "vasco", "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"}
    pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(p))});")
    pg.add_init_script(SEMENTE_JS % 7)
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
    pg.goto("http://localhost:5173/?penaltiFalso&motor=2&semBoneco&qualidade=alta#disputa/vasco-2024-athletico-pr"); pg.wait_for_timeout(3000)
    pg.evaluate("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Jogar').click()")
    pg.wait_for_timeout(2500)
    def novo(ev):
        quadros.append((ev['metadata']['timestamp'], ev['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
    cdp.on('Page.screencastFrame', novo)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
    t0 = time.time(); pg.wait_for_timeout(400)
    marcas = {}
    pg.locator('button[aria-label="Regras e pontos"]').click(); marcas['abre'] = time.time() - t0
    pg.wait_for_timeout(900)
    # a caixa que rola e a posição do título PONTOS dentro dela
    alvo = pg.evaluate("""() => { const h = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && /^pontos$/i.test(e.textContent.trim()));
        let c = h.parentElement; while (c && !(c.scrollHeight > c.clientHeight + 4 && getComputedStyle(c).overflowY !== 'visible')) c = c.parentElement;
        window.__caixa = c; return h.getBoundingClientRect().top - c.getBoundingClientRect().top + c.scrollTop - 70; }""")
    marcas['desce'] = time.time() - t0
    n = 40
    for k in range(1, n + 1):
        f = k / n; e = f * f * (3 - 2 * f)
        pg.evaluate("(y) => { window.__caixa.scrollTop = y; }", alvo * e); pg.wait_for_timeout(28)
    marcas['parou'] = time.time() - t0
    pg.wait_for_timeout(9000)
    marcas['fim'] = time.time() - t0
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/regras_fim.png')
    b.close()
ts0 = quadros[0][0]; lista = []
for i, (t, d) in enumerate(quadros):
    nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
    fim = quadros[i + 1][0] if i + 1 < len(quadros) else ts0 + marcas['fim']
    lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
print('quadros', len(quadros), marcas, 'ts0-t0', 0)
json.dump({'marcas': marcas, 'sons': []}, open(saida + '.json', 'w'))

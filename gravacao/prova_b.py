"""Prova em tempo real (screencast), generalizada para o lote B.
Uso: python3 prova_b.py '{"saida": "...", "time": "bahia", "perguntas": [["texto|certa|e1|e2|e3|clube", "certa"], ...], "seguir": true, "depois": 2.5}'
Com "seguir": responde a decisão do Para ou segue com "Seguir" e responde a 3ª pergunta (precisa de 3 perguntas)."""
import base64, json, os, re, shutil, subprocess, sys, time
from urllib.parse import quote
sys.path.insert(0, '/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from rec import SEMENTE_JS

c = json.loads(sys.argv[1]); saida = c['saida']
pasta = '/tmp/scp_' + os.path.basename(saida); shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
pensar = c.get('pensar', 3.4)
qs = c['perguntas']
url = 'http://localhost:5173/?provaFalsa' + ''.join(f"&real{'' if i == 0 else i + 1}=" + quote(q[0]) for i, q in enumerate(qs))
quadros = []
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
    prefs = {"time": c['time'], "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"}
    pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(prefs))});")
    pg.add_init_script(SEMENTE_JS % c.get('semente', 12))
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
    pg.goto(url); pg.wait_for_timeout(2500)
    pg.get_by_text('Prova de Boleiro').first.click(); pg.wait_for_timeout(1500)
    pg.evaluate(TOQUE_CSS)
    class Shim:
        def js(self, code, a=None): return pg.evaluate(code, a)
    sh = Shim()
    def novo(ev):
        quadros.append((ev['metadata']['timestamp'], ev['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
    cdp.on('Page.screencastFrame', novo)
    pg.evaluate("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Começar a prova').click()")
    def espera_pergunta(q):
        trecho = q[0].split('|')[0][:25]
        certa = q[1]
        pg.wait_for_function("([t, c]) => document.body.innerText.includes(t) && [...document.querySelectorAll('button')].some(b => b.textContent.trim().endsWith(c))", arg=[trecho, certa], timeout=30000)
    espera_pergunta(qs[0])
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
    t0 = time.time(); marcas = {'q1': 0.0}
    def tocar(r, nome):
        mostrar_dedo(sh, r['x'], r['y'], True); pg.wait_for_timeout(120)
        marcas[nome] = time.time() - t0
        pg.evaluate("([x, y]) => { const b = document.elementFromPoint(x, y).closest('button'); b.click(); }", [r['x'], r['y']])
        pg.wait_for_timeout(200); mostrar_dedo(sh, 0, 0, False)
    def responder(q, nome):
        pg.wait_for_timeout(int(pensar * 1000))
        r = pg.evaluate("(c) => { const b = [...document.querySelectorAll('button')].find(b => /^[ABCD]/.test(b.textContent.trim()) && b.textContent.trim().endsWith(c)); const q = b.getBoundingClientRect(); return { x: q.left + q.width * 0.35, y: q.top + q.height / 2 }; }", q[1])
        tocar(r, nome)
    responder(qs[0], 'toque1')
    espera_pergunta(qs[1]); marcas['q2'] = time.time() - t0
    responder(qs[1], 'toque2')
    pg.wait_for_function("() => /PARA OU SEGUE/i.test(document.body.innerText)"); marcas['decisao'] = time.time() - t0
    if c.get('seguir'):
        pg.wait_for_timeout(int(c.get('pensar_decisao', 2.6) * 1000))
        r = pg.evaluate("() => { const b = document.querySelector('[data-seguir]'); const q = b.getBoundingClientRect(); return { x: q.left + q.width * 0.4, y: q.top + q.height / 2 }; }")
        tocar(r, 'seguiu')
        espera_pergunta(qs[2]); marcas['q3'] = time.time() - t0
        responder(qs[2], 'toque3')
    pg.wait_for_timeout(int(c.get('depois', 2.5) * 1000))
    marcas['fim'] = time.time() - t0
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
    b.close()
ts0 = quadros[0][0]; lista = []
# o relógio do screencast começa no 1º quadro; as marcas são do relógio local (diferença pequena, conferir na folha)
for i, (t, d) in enumerate(quadros):
    nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
    fim = quadros[i + 1][0] if i + 1 < len(quadros) else ts0 + marcas['fim']
    lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
print('quadros', len(quadros), {k: round(v, 2) for k, v in marcas.items()})
json.dump({'marcas': marcas, 'sons': []}, open(saida + '.json', 'w'))

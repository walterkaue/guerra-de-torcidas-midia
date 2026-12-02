"""Screencasts em tempo real para os vídeos sem voz da 2ª conversa do item 5 (02/12/2026): Casa do time e Vestiário.

Uso (da pasta gravacao, com o jogo em localhost:5173):
  python3 sv_rt.py casa <time> <saida.mp4>            estádio, sala de troféus (fechada, com o total) e cores e manto
  python3 sv_rt.py vest <time> <numero> <saida.mp4>   vestiário: Uniforme 2, número novo e Salvar (com o pulinho)
Grava <saida>.json com as marcas (segundos desde o 1º quadro). Na Casa, o valor de "Recorde do clube aqui" sai
borrado (texto transparente com sombra): ele cita o nome da competição, que não aparece nos vídeos (regra 5).
"""
import base64, json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from rec import SEMENTE_JS

BORRA = """() => { const r = [...document.querySelectorAll('body *')].find(e => e.children.length === 0 && /^Recorde do clube aqui/.test(e.textContent.trim()));
  if (!r) return false; const v = r.nextElementSibling || r.parentElement.nextElementSibling;
  v.style.color = 'transparent'; v.style.textShadow = '0 0 14px rgba(240,240,230,.95)'; v.querySelectorAll('*').forEach(e => { e.style.color = 'transparent'; e.style.textShadow = '0 0 14px rgba(240,240,230,.95)'; }); return true; }"""


def iniciar(pw, prefs, url, semente=7):
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
    pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(prefs))});")
    pg.add_init_script(SEMENTE_JS % semente)
    cdp = pg.context.new_cdp_session(pg)
    cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
    pg.goto(url); pg.wait_for_timeout(3500)
    pg.evaluate(TOQUE_CSS)
    return b, pg, cdp


class Sh:
    def __init__(s, pg): s.pg = pg
    def js(s, c, a=None): return s.pg.evaluate(c, a)


def gravar(pg, cdp, roteiro, saida, pasta):
    shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
    quadros = []
    def novo(ev):
        quadros.append((ev['metadata']['timestamp'], ev['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
    cdp.on('Page.screencastFrame', novo)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
    t0 = time.time(); marcas = {}
    roteiro(marcas, t0)
    marcas['fim'] = time.time() - t0
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
    ts0 = quadros[0][0]; desloc = t0 - ts0; lista = []
    for i, (t, d) in enumerate(quadros):
        nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
        fim = quadros[i + 1][0] if i + 1 < len(quadros) else t0 + marcas['fim']
        lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
    open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
    rel = {k: round(v + desloc, 3) for k, v in marcas.items()}
    json.dump({'marcas': rel, 'sons': []}, open(saida + '.json', 'w'))
    print('quadros', len(quadros), rel)
    return rel


def casa(time_id, saida):
    with sync_playwright() as pw:
        b, pg, cdp = iniciar(pw, {"time": time_id, "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"},
                             f"http://localhost:5173/?homeFalsa#casa/{time_id}")
        assert pg.evaluate(BORRA), 'não achei o recorde'
        sh = Sh(pg)
        def rolar_ate(y, passos=30):
            y0 = pg.evaluate("() => scrollY")
            for k in range(1, passos + 1):
                f = k / passos; e = f * f * (3 - 2 * f)
                pg.evaluate("(y) => window.scrollTo(0, y)", y0 + (y - y0) * e); pg.wait_for_timeout(30)
        def topo_de(txt):
            return pg.evaluate("(t) => { const el = [...document.querySelectorAll('body *')].filter(e => e.textContent.trim().toUpperCase().startsWith(t)).sort((a, b) => a.textContent.length - b.textContent.length)[0]; return el.getBoundingClientRect().top + scrollY; }", txt)
        def roteiro(m, t0):
            pg.wait_for_timeout(2800)
            m['rola1'] = time.time() - t0
            rolar_ate(topo_de('SALA DE TROFÉUS') - 330)
            m['trofeus'] = time.time() - t0
            pg.wait_for_timeout(2600)
            loc = pg.get_by_text('Cores e manto', exact=False).first
            r = loc.bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + r['height'] / 2
            mostrar_dedo(sh, x, y, True); pg.wait_for_timeout(140); m['abre_manto'] = time.time() - t0
            loc.click(); pg.wait_for_timeout(160); mostrar_dedo(sh, 0, 0, False); pg.wait_for_timeout(600)
            rolar_ate(topo_de('CORES E MANTO') - 20, 40)
            m['manto'] = time.time() - t0
            pg.wait_for_timeout(5200)
        r = gravar(pg, cdp, roteiro, saida, '/tmp/sv_casa')
        b.close()
    return r


def vest(time_id, numero, saida):
    with sync_playwright() as pw:
        b, pg, cdp = iniciar(pw, {"time": time_id, "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta"},
                             f"http://localhost:5173/?vestiarioFalso&nivel=estreante&time={time_id}&aba=camisa", semente=7)
        sh = Sh(pg)
        def tocar(loc, nome, m, t0, espera=700):
            loc.scroll_into_view_if_needed(); pg.wait_for_timeout(150)
            r = loc.bounding_box(); x, y = r['x'] + r['width'] / 2, r['y'] + r['height'] / 2
            mostrar_dedo(sh, x, y, True); pg.wait_for_timeout(140)
            m[nome] = time.time() - t0
            loc.click(); pg.wait_for_timeout(160); mostrar_dedo(sh, 0, 0, False); pg.wait_for_timeout(espera)
        def tecla(d): return pg.locator('button').filter(has_text=re.compile(f'^{d}$')).last
        def roteiro(m, t0):
            pg.wait_for_timeout(900)
            tocar(pg.get_by_text('Uniforme 2', exact=True).first, 'uniforme2', m, t0, 1400)
            pg.evaluate("() => { const el = [...document.querySelectorAll('*')].find(e => e.children.length === 0 && /^número$/i.test(e.textContent.trim())); el.scrollIntoView({behavior: 'smooth', block: 'start'}); }")
            pg.wait_for_timeout(1000); m['numero'] = time.time() - t0
            apagar = pg.locator('button', has_text='⌫').first
            tocar(apagar, 'apaga1', m, t0, 350); tocar(apagar, 'apaga2', m, t0, 450)
            for k, d in enumerate(str(numero)):
                tocar(tecla(d), f'dig{k}', m, t0, 450 if k < len(str(numero)) - 1 else 1400)
            tocar(pg.get_by_text('Salvar', exact=True).first, 'salvar', m, t0, 2800)
        r = gravar(pg, cdp, roteiro, saida, '/tmp/sv_vest')
        pg.screenshot(path='/tmp/vest_fim.png')
        b.close()
    return r


if __name__ == '__main__':
    if sys.argv[1] == 'casa':
        casa(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == 'vest':
        vest(sys.argv[2], sys.argv[3], sys.argv[4])

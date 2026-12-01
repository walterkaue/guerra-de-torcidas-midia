"""Time do Dia em tempo real pelo screencast (GRAVACAO-REDES)."""
import base64, json, os, shutil, subprocess, sys, time
sys.path.insert(0,'/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from penaltis import TOQUE_CSS, mostrar_dedo
from rec import SEMENTE_JS

class Shim:
    def __init__(s, pg): s.pg = pg
    def js(s, c, a=None): return s.pg.evaluate(c, a)

POS = []
def gravar(saida, chutes, url, prefs):
    pasta = '/tmp/scd'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
    quadros = []; marcas = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=3, is_mobile=True, has_touch=True)
        pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(prefs))});")
        pg.add_init_script(SEMENTE_JS % 3)
        pg.add_init_script("Object.defineProperty(navigator,'share',{value: async (d)=>{window.__share=d}, configurable:true}); Object.defineProperty(navigator,'canShare',{value: ()=>true, configurable:true});")
        cdp = pg.context.new_cdp_session(pg)
        cdp.send('Emulation.setDeviceMetricsOverride', {'width': 360, 'height': 640, 'deviceScaleFactor': 3, 'mobile': True})
        pg.goto(url); pg.wait_for_timeout(2500)
        pg.get_by_text('Time do Dia').first.click(); pg.wait_for_timeout(2500)
        pg.evaluate(TOQUE_CSS)
        sh = Shim(pg)
        inp = pg.locator('input').first
        inp.focus(); pg.wait_for_timeout(800)
        def novo(ev):
            quadros.append((ev['metadata']['timestamp'], ev['data']))
            cdp.send('Page.screencastFrameAck', {'sessionId': ev['sessionId']})
        cdp.on('Page.screencastFrame', novo)
        cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': 1080, 'maxHeight': 1920, 'everyNthFrame': 1})
        t0 = time.time(); pg.wait_for_timeout(700)
        for i, (busca, nome) in enumerate(chutes):
            inp.type(busca, delay=110); pg.wait_for_timeout(350)
            r = pg.evaluate("(n) => { const b = [...document.querySelectorAll('li button')].find(b => b.textContent.trim().startsWith(n)); const q = b.getBoundingClientRect(); return { x: q.left + 60, y: q.top + q.height / 2 }; }", nome)
            mostrar_dedo(sh, r['x'], r['y'], True); pg.wait_for_timeout(150)
            pg.evaluate("(n) => [...document.querySelectorAll('li button')].find(b => b.textContent.trim().startsWith(n)).click()", nome)
            pg.wait_for_timeout(250); mostrar_dedo(sh, 0, 0, False); pg.wait_for_timeout(250)
            btn = pg.evaluate("() => { const b = [...document.querySelectorAll('button')].pop(); const q = b.getBoundingClientRect(); return { t: b.textContent.trim(), x: q.left + q.width / 2, y: q.top + q.height / 2 }; }")
            print('botao', btn['t'])
            mostrar_dedo(sh, btn['x'], btn['y'], True); pg.wait_for_timeout(150)
            marcas[f'chute{i+1}'] = round(time.time() - t0, 3)
            pg.evaluate("() => [...document.querySelectorAll('button')].pop().click()")
            pg.wait_for_timeout(200); mostrar_dedo(sh, 0, 0, False)
            pg.wait_for_timeout(1500 if i < len(chutes) - 1 else 3000)
            if i < len(chutes) - 1:
                try: inp.focus()
                except Exception: pass
        print("BOTOES", pg.evaluate("()=>[...document.querySelectorAll('button')].map(b=>b.textContent.trim()).filter(Boolean).join(' | ')"))
        open(saida+".txt","w").write(pg.evaluate("()=>document.body.innerText"))
        for nome_b, espera in POS:
            r = pg.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t); if(!b) return null; b.scrollIntoView({block:'center'}); const q=b.getBoundingClientRect(); return {x:q.left+q.width/2,y:q.top+q.height/2};}", nome_b)
            print("toque", nome_b, r)
            if r:
                pg.wait_for_timeout(600); r = pg.evaluate("(t)=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t); const q=b.getBoundingClientRect(); return {x:q.left+q.width/2,y:q.top+q.height/2};}", nome_b)
                mostrar_dedo(sh, r["x"], r["y"], True); pg.wait_for_timeout(140); marcas["toque_"+nome_b]=round(time.time()-t0,3)
                pg.evaluate("(t)=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t).click()", nome_b)
                pg.wait_for_timeout(200); mostrar_dedo(sh,0,0,False); pg.wait_for_timeout(espera)
        open(saida+".2.txt","w").write(pg.evaluate("()=>document.body.innerText"))
        marcas["fim"] = round(time.time() - t0, 3)
        cdp.send("Page.stopScreencast"); pg.wait_for_timeout(300)
        pg.evaluate("()=>document.querySelector('[data-acao=emoji]').click()"); pg.wait_for_timeout(800)
        print("SHARE", json.dumps(pg.evaluate("()=>window.__share && window.__share.text"), ensure_ascii=False))
        cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300)
        b.close()
    tq0 = quadros[0][0]
    # alinhar marcas (relógio da máquina) com o relógio do screencast: os dois em segundos de época
    lista = []
    for i, (t, d) in enumerate(quadros):
        nome = f'{pasta}/{i:05d}.jpg'; open(nome, 'wb').write(base64.b64decode(d))
        fim = quadros[i + 1][0] if i + 1 < len(quadros) else t0 + marcas['fim'] + (t0 - tq0)
        lista.append(f"file '{nome}'\nduration {max(0.001, fim - t):.4f}")
    open(f'{pasta}/lista.txt', 'w').write('\n'.join(lista) + f"\nfile '{nome}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{pasta}/lista.txt', '-vf', 'fps=30,scale=1080:1920,setsar=1',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', saida], check=True)
    desloc = t0 - tq0
    rel = {k: round(v + desloc, 3) for k, v in marcas.items()}
    print('quadros', len(quadros), 'marcas', rel)
    return rel

if __name__ == '__main__':
    c = json.loads(sys.argv[1])
    POS[:] = c.get("pos", [])
    m = gravar(c['saida'], c['chutes'], c['url'], c['prefs'])
    json.dump(m, open(c['saida'] + '.json', 'w'))

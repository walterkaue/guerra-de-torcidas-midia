"""b11: depois da partida dos Lances (mesmos gestos do lances_rec), grava em tempo real o resultado e a tela SEU CARD."""
import base64, json, os, shutil, subprocess, sys, time
sys.path.insert(0,'/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from rec import SEMENTE_JS
from penaltis import TOQUE_CSS, mostrar_dedo
c=json.loads(sys.argv[1]); saida=c['saida']
pasta='/tmp/scp_b11'; shutil.rmtree(pasta, ignore_errors=True); os.makedirs(pasta)
quadros=[]; marcas={}
class Shim:
    def __init__(s,pg): s.pg=pg
    def js(s,code,a=None): return s.pg.evaluate(code,a)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=b.new_page(viewport={'width':360,'height':640},device_scale_factor=3,is_mobile=True,has_touch=True)
    p={"time":c['time'],"faixa":"18_mais","aquecimento":{"visto":True},"qualidade":"alta","mudo":False,"card":c.get('card',{})}
    pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(p))});")
    pg.add_init_script(SEMENTE_JS % c['semente'])
    cdp=pg.context.new_cdp_session(pg)
    cdp.send('Emulation.setDeviceMetricsOverride', {'width':360,'height':640,'deviceScaleFactor':3,'mobile':True})
    pg.goto('http://localhost:5173/?lancesFalsos&semBoneco&qualidade=alta'); pg.wait_for_timeout(2500)
    pg.get_by_text('Lances do Jogo').first.click(); pg.wait_for_timeout(1500)
    pg.get_by_text(c['titulo']).first.click(); pg.wait_for_timeout(1200)
    pg.evaluate(TOQUE_CSS); sh=Shim(pg)
    pg.evaluate("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Jogar').click()")
    alvos=list(c['alvos']); n=0
    def ev(t,x,y): pg.evaluate("""([t, x, y]) => { const el = document.elementFromPoint(x, y) || document.body; el.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, pressure: t === 'pointerup' ? 0 : 0.5 })); }""",[t,x,y])
    while alvos:
        pg.wait_for_timeout(100)
        if not pg.evaluate("() => window.__lances && window.__lances.valendo()"): continue
        pg.wait_for_timeout(400)
        bx,by=pg.evaluate("() => { const c = document.querySelector('canvas').getBoundingClientRect(); const b = window.__lances.bola(); return [c.left + b.x, c.top + b.y]; }")
        tx,ty,cv=alvos.pop(0); n+=1
        pts=[(bx+(tx-bx)*k/10+cv*(k/10)**3, by+(ty-by)*k/10) for k in range(11)]
        ev('pointerdown',*pts[0])
        for q in pts[1:-1]: pg.wait_for_timeout(16); ev('pointermove',*q)
        pg.wait_for_timeout(16); ev('pointerup',*pts[-1])
        pg.wait_for_function(f"() => (window.__lances.resultados || []).length >= {n}", timeout=20000)
    print('res', pg.evaluate("() => JSON.stringify((window.__lances.resultados || []).map(r => [r.desfecho, r.pontos]))"))
    def novo(ev_):
        quadros.append((ev_['metadata']['timestamp'], ev_['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': ev_['sessionId']})
    cdp.on('Page.screencastFrame', novo)
    pg.wait_for_function("() => /FIM DE JOGO/i.test(document.body.innerText)", timeout=20000)
    cdp.send('Page.startScreencast', {'format':'jpeg','quality':92,'maxWidth':1080,'maxHeight':1920,'everyNthFrame':1})
    t0=time.time()
    pg.wait_for_timeout(int(c.get('antes',3.2)*1000))
    r=pg.evaluate("() => { const b=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Card'); const q=b.getBoundingClientRect(); return {x:q.left+q.width/2, y:q.top+q.height/2}; }")
    mostrar_dedo(sh,r['x'],r['y'],True); pg.wait_for_timeout(140); marcas['toque_card']=time.time()-t0
    pg.evaluate("() => [...document.querySelectorAll('button')].find(b=>b.textContent.trim()==='Card').click()")
    pg.wait_for_timeout(200); mostrar_dedo(sh,0,0,False)
    pg.wait_for_timeout(int(c.get('depois',5)*1000)); marcas['fim']=time.time()-t0
    texto=pg.evaluate("() => document.body.innerText")
    open(saida+'.txt','w').write(texto)
    cdp.send('Page.stopScreencast'); pg.wait_for_timeout(300); b.close()
ts0=quadros[0][0]; lista=[]
for i,(t,d) in enumerate(quadros):
    nome=f'{pasta}/{i:05d}.jpg'; open(nome,'wb').write(base64.b64decode(d))
    fim=quadros[i+1][0] if i+1<len(quadros) else ts0+marcas['fim']
    lista.append(f"file '{nome}'\nduration {max(0.001, fim-t):.4f}")
open(f'{pasta}/lista.txt','w').write('\n'.join(lista)+f"\nfile '{nome}'\n")
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',f'{pasta}/lista.txt','-vf','fps=30,scale=1080:1920,setsar=1','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',saida],check=True)
print('quadros',len(quadros),{k:round(v,2) for k,v in marcas.items()})
json.dump({'marcas':marcas,'sons':[]},open(saida+'.json','w'))

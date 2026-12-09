"""Capas 1080x1920 das redes. Uso, da raiz do repositório de mídia: python3 gravacao/capas/capa.py gravacao/capas/capas.json [id ...]
(com o clone do jogo em /home/claude/jogo ou JOGO=..., para as fontes e a marca).

**Padrão desde 09/12/2026: rota "2" (Torcida)**, escolhida pelo Kauê em 05/12 (claude/padrao-capas.md, na base do Chat;
molde e campos no cabeçalho do rota2.py). O capas.json tem {"cores": {id do time: [c1, c2]}, "pedidos": [...]}: as 2 cores
dos 24 times (as mesmas de src/dados/times.ts do jogo); post sem time usa o verde do jogo. Um pedido da rota 2:
  {"id": "c6", "rota": "2", "familia": "lance", "time": "vitoria", "t1": "CAVADINHA!", "fundo": {"video": "gravacao/brutos/c6raw.mp4", "t": 9.4},
   "zoom": 1.8, "fx": 540, "fy": 760, "num": "+36", "saida": "gravacao/capas/c6-cavadinha-leao.png"}
Os ids na linha de comando filtram os pedidos (pelo id ou pelo nome do arquivo de saída).
As rotas "a", "b" (a de 30/11 a 08/12) e "c" ficam para remontar capas antigas.
Zona segura: tudo que importa entre y 240 e 1680 (recorte 3:4 da grade do Instagram e do TikTok) e x 80 a 1000.
"""
import json, os, sys, base64
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rota2

J = os.environ.get('JOGO', '/home/claude/jogo') + '/public'
def _f(n): return 'data:font/woff2;base64,' + base64.b64encode(open(f'{J}/fontes/{n}.woff2', 'rb').read()).decode()
FONTES = f"""
@font-face {{ font-family: Anton; src: url({_f('anton')}); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({_f('barlow-700')}); }}
@font-face {{ font-family: BarlowC; font-weight: 700; src: url({_f('barlow-condensed-700')}); }}
html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0a130e; }}
* {{ box-sizing: border-box; }}
.amar {{ color: #e9c75a; }}
"""
MARCA = open(f'{J}/marca.svg').read()


def fundo_css(p, w=1080, h=1920, top=0):
    # escala para o bruto (894 de largura) caber em w com zoom; foco (fx, fy) vai para o centro da área
    s = w / 894 * p.get('zoom', 1.0)
    bw, bh = 894 * s, 1590 * s
    x = w / 2 - p['fx'] * s
    y = h * p.get('fy_alvo', 0.5) - p['fy'] * s
    x = min(0, max(w - bw, x))
    b64 = base64.b64encode(open(p['fundo'], 'rb').read()).decode()
    return f"position:absolute;left:0;top:{top}px;width:{w}px;height:{h}px;background:url(data:image/png;base64,{b64}) {x:.0f}px {y:.0f}px / {bw:.0f}px {bh:.0f}px no-repeat;"


def selo_html(txt, x, y, rot=-6, tam=120):
    return f"""<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);background:#e9c75a;color:#0a130e;font-family:Anton;
      font-size:{tam}px;line-height:1;padding:18px 30px 14px;border:8px solid #0a130e;box-shadow:0 12px 0 rgba(0,0,0,.45);">{txt}</div>"""


def marca_rodape(y=1540):
    return f"""<div style="position:absolute;left:0;right:0;top:{y}px;display:flex;justify-content:center;align-items:center;gap:22px;">
      <div style="width:84px;height:84px;border-radius:18px;overflow:hidden;box-shadow:0 4px 14px rgba(0,0,0,.5)">{MARCA.replace('<svg', '<svg width=84 height=84')}</div>
      <div style="font-family:BarlowC;font-weight:700;font-size:40px;letter-spacing:4px;color:#f5f5f0;text-shadow:0 2px 8px #000">GUERRA DE TORCIDAS · JOGO GRÁTIS</div></div>"""


TXT = "white-space:nowrap;font-family:Anton;line-height:.98;text-transform:uppercase;-webkit-text-stroke:0;paint-order:stroke fill;"


def rota_a(p):
    # Lance em close: quadro do jogo de ponta a ponta, chamada grande em cima, selo do ponto no lance
    t2 = f'<div class="amar" style="{TXT}font-size:{p.get("tam2", 170)}px;text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.8)">{p["t2"]}</div>' if p.get('t2') else ''
    return f"""<div style="{fundo_css(p)}"></div>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,12,8,1) 0,rgba(6,12,8,.97) 28%,rgba(6,12,8,0) 46%,rgba(6,12,8,0) 72%,rgba(6,12,8,.85) 88%)"></div>
    <div style="position:absolute;left:70px;right:70px;top:320px;text-align:center">
      <div style="{TXT}font-size:{p.get('tam1', 170)}px;color:#f5f5f0;text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.8)">{p['t1']}</div>{t2}</div>
    {selo_html(p['selo'], p.get('sx', 640), p.get('sy', 1080)) if p.get('selo') else ''}
    {marca_rodape()}"""


def rota_b(p):
    # Faixa de série: metade de cima escura com o pilar e a chamada, metade de baixo o lance; mesma moldura em todos
    return f"""<div style="{fundo_css(p, h=1100, top=820)}"></div>
    <div style="position:absolute;left:0;right:0;top:0;height:880px;background:#0a130e;clip-path:polygon(0 0,100% 0,100% 820px,0 880px)"></div>
    <div style="position:absolute;left:0;right:0;top:812px;height:16px;background:#e9c75a;transform:skewY(-3.2deg);transform-origin:left"></div>
    <div style="position:absolute;left:90px;top:340px;background:#e9c75a;color:#0a130e;font-family:BarlowC;font-weight:700;font-size:44px;letter-spacing:4px;padding:8px 22px 6px">{p['pilar']}</div>
    <div style="position:absolute;left:90px;right:70px;top:420px">
      <div style="{TXT}font-size:{p.get('tam1', 150)}px;color:#f5f5f0">{p['t1']}</div>
      <div class="amar" style="{TXT}font-size:{p.get('tam2', 150)}px">{p.get('t2', '')}</div></div>
    {selo_html(p['selo'], p.get('sx', 640), p.get('sy', 1180), tam=110) if p.get('selo') else ''}
    <div style="position:absolute;left:90px;top:250px;display:flex;align-items:center;gap:14px"><div style="width:56px;height:56px;border-radius:12px;overflow:hidden">{MARCA.replace('<svg', '<svg width=56 height=56')}</div>
      <div style="font-family:BarlowC;font-weight:700;font-size:30px;letter-spacing:3px;color:rgba(245,245,240,.8)">GUERRA DE TORCIDAS</div></div>"""


def rota_c(p):
    # Número herói: o lance escurecido e um número ou desafio gigante no meio
    return f"""<div style="{fundo_css(p)}"></div>
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,12,8,.97) 0,rgba(6,12,8,.93) 45%,rgba(6,12,8,.35) 62%,rgba(6,12,8,.35) 82%,rgba(6,12,8,.9) 92%)"></div>
    <div style="position:absolute;left:60px;right:60px;top:380px;text-align:center">
      <div style="font-family:Barlow;font-weight:700;font-size:62px;color:#f5f5f0;text-shadow:0 3px 10px #000">{p['k']}</div>
      <div class="amar" style="{TXT}font-size:{p.get('tamn', 380)}px;line-height:.92;text-shadow:0 12px 0 #000">{p['n']}</div>
      <div style="{TXT}font-size:{p.get('tam1', 120)}px;color:#f5f5f0;text-shadow:0 8px 0 #000">{p['t1']}</div></div>
    {marca_rodape()}"""


ROTAS = {'a': rota_a, 'b': rota_b, 'c': rota_c}


def carregar(caminho):
    d = json.load(open(caminho))
    return (d, []) if isinstance(d, list) else (d['pedidos'], d.get('cores', {}))


def gerar(pedidos, cores):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for p in pedidos:
            if p['rota'] == '2':
                pg.set_content(f"<html><head><style>{FONTES}{rota2.CSS}</style></head><body>{rota2.html_rota2(p, cores)}</body></html>")
                pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
                pg.evaluate(rota2.AJUSTA)
            else:
                pg.set_content(f"<html><head><style>{FONTES}</style></head><body>{ROTAS[p['rota']](p)}</body></html>")
                pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
                pg.evaluate('''() => { for (const e of document.querySelectorAll('div')) { if (getComputedStyle(e).whiteSpace !== 'nowrap') continue;
                    const max = e.parentElement.clientWidth; let s = parseFloat(getComputedStyle(e).fontSize);
                    while (e.scrollWidth > max && s > 40) { s -= 2; e.style.fontSize = s + 'px'; } } }''')
            pg.screenshot(path=p['saida'])
            print(p['saida'])
        b.close()


if __name__ == '__main__':
    pedidos, cores = carregar(sys.argv[1])
    ids = set(sys.argv[2:])
    if ids:
        pedidos = [p for p in pedidos if p.get('id') in ids or os.path.basename(p['saida']).rsplit('.', 1)[0] in ids]
    gerar(pedidos, cores)

"""Protótipo das 3 rotas de capa (Chat, 04/12/2026). Fora do repositório até o ok do Kauê.
Uso: python3 rotas.py  -> gera saida/<rota>-<exemplo>.png (1080x1920)
Zona que importa: y 240 a 1680 (recorte 3:4 do Instagram e do TikTok), x 80 a 1000.
"""
import base64, os
from playwright.sync_api import sync_playwright

J = os.environ.get('JOGO', '/home/claude/jogo') + '/public'
D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, 'fundos')
OUT = os.path.join(D, 'saida')
os.makedirs(OUT, exist_ok=True)


def _b64(p, mime='image/png'):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def _f(n):
    return _b64(f'{J}/fontes/{n}.woff2', 'font/woff2')


CSS = f"""
@font-face {{ font-family: Anton; src: url({_f('anton')}); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({_f('barlow-700')}); }}
@font-face {{ font-family: BarlowC; font-weight: 700; src: url({_f('barlow-condensed-700')}); }}
html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0a130e; }}
* {{ box-sizing: border-box; }}
.t {{ font-family: Anton; text-transform: uppercase; line-height: .9; white-space: nowrap; }}
.am {{ color: #e9c75a; }}
"""
MARCA = open(f'{J}/marca.svg').read()
AM = '#e9c75a'
ESC = '#0a130e'


def quadro(img, w, h, zoom, fx, fy, ax=.5, ay=.5, src_w=None):
    """camada com o quadro do jogo: o ponto (fx, fy) do quadro vai para (ax*w, ay*h) da caixa."""
    from PIL import Image
    iw, ih = Image.open(img).size
    s = w / iw * zoom
    bw, bh = iw * s, ih * s
    x = ax * w - fx * s
    y = ay * h - fy * s
    return f"background:url({_b64(img)}) {x:.0f}px {y:.0f}px / {bw:.0f}px {bh:.0f}px no-repeat;"


def selo_marca(x=80, y=262, tam=76):
    return f"""<div style="position:absolute;left:{x}px;top:{y}px;width:{tam}px;height:{tam}px;border-radius:50%;overflow:hidden;
      box-shadow:0 0 0 5px rgba(10,19,14,.9),0 6px 18px rgba(0,0,0,.5)">{MARCA.replace('<svg', f'<svg width={tam} height={tam}')}</div>"""


def selo_num(txt, x, y, tam=210, rot=-7, fundo=AM, cor=ESC):
    return f"""<div class="t" style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);background:{fundo};color:{cor};
      font-size:{tam}px;line-height:1;padding:22px 34px 10px;border:10px solid {ESC};box-shadow:0 16px 0 rgba(0,0,0,.45)">{txt}</div>"""


def etiqueta(txt, x, y, tam=50, fundo=AM, cor=ESC, rot=0):
    return f"""<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);background:{fundo};color:{cor};font-family:BarlowC;font-weight:700;
      font-size:{tam}px;letter-spacing:4px;padding:10px 26px 6px;border:6px solid {ESC}">{txt}</div>"""


SOMBRA = "text-shadow:0 10px 0 #000,0 0 50px rgba(0,0,0,.85);-webkit-text-stroke:10px #000;paint-order:stroke fill;"


# ---------------------------------------------------------------- ROTA 1 · CLOSE
# O lance em close, de ponta a ponta. Até 3 palavras gigantes embaixo, número num selo grande.
def r1(e):
    if e['tipo'] == 'pergunta':
        corpo = f"""<div style="position:absolute;inset:0;{quadro(e['blur'], 1080, 1920, 1.3, e['fx'], e['fy'])}"></div>
        <div style="position:absolute;inset:0;background:rgba(6,12,8,.62)"></div>
        <div class="t am" style="position:absolute;left:0;right:0;top:330px;text-align:center;font-size:720px;line-height:.86;{SOMBRA}">?</div>
        <div style="position:absolute;left:90px;right:90px;top:1010px;display:flex;gap:24px">
          {''.join(f'<div class="t" style="flex:1;text-align:center;background:#f5f5f0;color:{ESC};font-size:96px;padding:26px 0 18px;border:8px solid {ESC};transform:rotate({r}deg)">{o}</div>' for o, r in zip(e['opcoes'], (-3, 3)))}</div>"""
    else:
        masc = "-webkit-mask-image:radial-gradient(ellipse 46% 30% at 50% 40%,#000 70%,transparent 100%);" if e['tipo'] == 'casa' else ''
        corpo = f"""<div style="position:absolute;inset:0;{quadro(e['img'], 1080, 1920, e['zoom'], e['fx'], e['fy'], .5, e.get('ay', .42))}{masc}"></div>
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,12,8,.55) 0,rgba(6,12,8,0) 16%,rgba(6,12,8,0) 52%,rgba(6,12,8,.92) 70%,rgba(6,12,8,.96) 100%)"></div>"""
        if e.get('num'):
            corpo += selo_num(e['num'], *e['num_xy'], tam=e.get('num_tam', 210))
    l2 = f'<div class="t am" style="font-size:{e.get("tam", 270)}px;{SOMBRA}">{e["t2"]}</div>' if e.get('t2') else ''
    texto = f"""<div style="position:absolute;left:80px;right:60px;bottom:{1920 - 1660}px">
        <div class="t" style="font-size:{e.get('tam', 270)}px;color:#f5f5f0;{SOMBRA}">{e['t1']}</div>{l2}</div>"""
    serie = etiqueta(e['serie'], 178, 268, tam=60) if e.get('serie') else ''
    return corpo + texto + selo_marca() + serie


# ---------------------------------------------------------------- ROTA 2 · TORCIDA
# A cor da torcida chapada; o lance numa janela grande inclinada; 1 ou 2 palavras gigantes em cima.
def r2(e):
    c1, c2 = e['cores']
    fundo = f"""<div style="position:absolute;inset:0;background:{c1}"></div>
      <div style="position:absolute;left:-200px;right:-200px;top:1180px;height:240px;background:{c2};transform:rotate(-9deg)"></div>
      <div style="position:absolute;left:-200px;right:-200px;top:1500px;height:120px;background:{c2};transform:rotate(-9deg);opacity:.9"></div>"""
    texto = f"""<div style="position:absolute;left:80px;right:60px;top:330px">
        <div class="t" style="font-size:{e.get('tam', 250)}px;color:#f5f5f0;text-shadow:0 10px 0 rgba(0,0,0,.55)">{e['t1']}</div></div>"""
    if e['tipo'] == 'pergunta':
        meio = f"""<div class="t am" style="position:absolute;left:0;right:0;text-align:center;top:470px;font-size:640px;line-height:.86;text-shadow:0 14px 0 rgba(0,0,0,.5)">?</div>
        <div style="position:absolute;left:150px;right:150px;top:1060px;display:flex;flex-direction:column;gap:30px">
          {''.join(f'<div class="t" style="background:#f5f5f0;color:{ESC};font-size:110px;padding:30px 36px 20px;border:10px solid {ESC};box-shadow:0 14px 0 rgba(0,0,0,.4);transform:rotate({r}deg)">{l} {o}</div>' for l, o, r in zip('AB', e['opcoes'], (-2, 2)))}</div>"""
    else:
        meio = f"""<div style="position:absolute;left:70px;top:{e.get('jy', 640)}px;width:940px;height:{e.get('jh', 860)}px;transform:rotate(-4deg);border:14px solid #f5f5f0;
          border-radius:36px;overflow:hidden;box-shadow:0 26px 0 rgba(0,0,0,.35);{quadro(e['img'], 912, e.get('jh', 860) - 28, e['zoom'], e['fx'], e['fy'])}"></div>"""
        if e.get('num'):
            meio += selo_num(e['num'], *e['num_xy'], tam=e.get('num_tam', 200), rot=6)
    serie = etiqueta(e['serie'], 80, 250, tam=46, fundo='#f5f5f0') if e.get('serie') else ''
    return fundo + meio + texto + selo_marca(924, 1560) + serie


# ---------------------------------------------------------------- ROTA 3 · NÚMERO
# Um número (ou "?") gigante sozinho; o lance desfocado e escurecido por trás; 2 ou 3 palavras pequenas.
def r3(e):
    c1 = e['cores'][0]
    corpo = f"""<div style="position:absolute;inset:0;{quadro(e['blur'], 1080, 1920, 1.25, e['fx'], e['fy'])}"></div>
      <div style="position:absolute;inset:0;background:{c1};opacity:.80"></div>
      <div style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 45% at 50% 50%,rgba(0,0,0,0),rgba(0,0,0,.45))"></div>
      <div style="position:absolute;left:40px;right:40px;top:0;height:1920px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
        <div class="t" style="font-size:120px;color:#f5f5f0;text-shadow:0 6px 0 rgba(0,0,0,.5)">{e['k']}</div>
        <div class="t am" style="font-size:{e.get('tamn', 760)}px;line-height:1.02;margin:0;text-shadow:0 18px 0 rgba(0,0,0,.6);-webkit-text-stroke:10px #0a130e;paint-order:stroke fill">{e['n']}</div>
        <div class="t" style="font-size:120px;color:#f5f5f0;text-shadow:0 6px 0 rgba(0,0,0,.5)">{e['t1']}</div>
        {('<div style="display:flex;gap:24px;margin-top:50px">' + ''.join(f'<div class="t" style="width:390px;text-align:center;border:7px solid #f5f5f0;color:#f5f5f0;font-size:84px;padding:22px 0 14px">{o}</div>' for o in e['opcoes']) + '</div>') if e['tipo'] == 'pergunta' else ''}
      </div>"""
    serie = f'<div style="position:absolute;left:0;right:0;top:262px;display:flex;justify-content:center"><div style="background:{AM};color:{ESC};font-family:BarlowC;font-weight:700;font-size:56px;letter-spacing:4px;padding:10px 26px 6px;border:6px solid {ESC}">{e["serie"]}</div></div>' if e.get('serie') else ''
    return corpo + selo_marca(80, 1560, 70) + serie


EX = {
    'lance': dict(tipo='lance', img=f'{F}/b10.png', blur=f'{F}/b10-blur.png', fx=560, fy=660, zoom=2.3, ay=.36,
                  t1='PEGOU!', t2='', num='+7', num_xy=(640, 960), tam=330,
                  cores=('#1b3c9c', '#f5f5f0'), k='DEFESA VALE', n='+7', **{}),
    'prova': dict(tipo='pergunta', blur=f'{F}/sv4-blur.png', fx=447, fy=700, t1='APELIDO', t2='DO REMO?', tam=250,
                  opcoes=('LEÃO AZUL', 'TUBARÃO'), cores=('#0c1f4d', '#f5f5f0'), k='APELIDO DO REMO', n='?', tamn=820),
    'casa': dict(tipo='casa', img=f'{F}/sv7.png', blur=f'{F}/sv7-blur.png', fx=540, fy=480, zoom=1.9, ay=.4,
                 t1='CASA', t2='DO GALO', num='61 TAÇAS', num_xy=(560, 800), tam=300, num_tam=130,
                 cores=('#111111', '#f5f5f0'), k='TAÇAS NA CASA', n='61'),
    'ld': dict(tipo='lance', img=f'{F}/ld1.png', blur=f'{F}/ld1-blur.png', fx=560, fy=470, zoom=2.0, ay=.36,
               t1='GOL 100', t2='DO GOLEIRO', num='2011', num_xy=(520, 880), tam=250, serie='LEMBRA DESSE?',
               cores=('#c8102e', '#111111'), k='GOL', n='100', tamn=700),
}
# ajustes por rota (a mesma cena, o recorte que cada rota pede)
R2 = {
    'lance': dict(t1='PEGOU!', tam=300, zoom=1.9, fx=560, fy=680, num_xy=(650, 1340)),
    'prova': dict(t1='APELIDO DO REMO?', tam=140),
    'casa': dict(t1='CASA DO GALO', tam=200, zoom=1.7, fx=540, fy=480, num='61 TAÇAS', num_xy=(430, 1350)),
    'ld': dict(t1='GOL 100', tam=300, zoom=1.7, fx=560, fy=470, num_xy=(600, 1330)),
}
R3 = {
    'prova': dict(k='QUAL O APELIDO', t1='DO REMO'),
    'casa': dict(k='O GALO TEM', t1='TAÇAS NA CASA'),
    'ld': dict(k='O GOL', t1='DO GOLEIRO', tamn=660),
    'lance': dict(k='DEFESA VALE', t1='PRO CRUZEIRO'),
}

if __name__ == '__main__':
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for nome, fn, aj in (('r1', r1, {}), ('r2', r2, R2), ('r3', r3, R3)):
            for ex, e in EX.items():
                e = {**e, **aj.get(ex, {})}
                pg.set_content(f"<html><head><style>{CSS}</style></head><body>{fn(e)}</body></html>")
                pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
                pg.evaluate('''() => { for (const e of document.querySelectorAll('.t')) {
                    const max = (e.parentElement.clientWidth || 1080); let s = parseFloat(getComputedStyle(e).fontSize);
                    if (e.parentElement.style.display === 'flex') continue;
                    while (e.scrollWidth > max + 2 && s > 40) { s -= 4; e.style.fontSize = s + 'px'; } } }''')
                pg.screenshot(path=f'{OUT}/{nome}-{ex}.png')
                print(nome, ex)
        b.close()

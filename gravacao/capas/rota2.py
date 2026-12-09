"""Rota 2 (Torcida) das capas: o molde escolhido pelo Kauê em 05/12/2026 (claude/padrao-capas.md, seção 4.1, na base do Chat).
Usado pelo capa.py (capa 9:16 dos vídeos, rota "2") e pelo cartao.py (1º cartão 3:4 do carrossel, tipo "capa2").

O desenho:
  fundo   a cor principal da torcida chapada em cima; a 2ª cor em faixas diagonais (−9°) embaixo. Só as cores, sem escudo.
          Post sem time (como jogar, Time do Dia, Quiz da Seleção): o verde do jogo com faixas amarelas ("time": null).
          Time de cor clara (branco, amarelo) vai com a cor escura em cima, porque o texto fica sobre ela (regra 6).
  texto   1 a 3 palavras gigantes no topo do recorte (t1, branco; t2 opcional, amarelo), uma linha sempre que der.
  janela  o lance em close numa janela grande inclinada (−4°), borda branca de 14 px, cantos arredondados.
  número  selo amarelo inclinado (+6°) no canto de baixo da janela (num); só se o número não aparece no quadro.
  marca   selo redondo pequeno no canto de baixo, à direita, dentro do recorte 3:4.
  série   etiqueta clara no canto de cima, à esquerda (serie: "LEMBRA DESSE?").
Famílias (campo "familia"): lance · casa · serie (janela + número) · pergunta ("?" gigante + 2 opções A e B, sem marcar
a certa) · numero (rota 3, uso raro: número gigante sozinho, o quadro desfocado na cor da torcida).

Campos de um pedido: familia, time (id do jogo ou null), cores (opcional, [c1, c2] no lugar da tabela), t1, t2, tam,
fundo ("caminho.png" ou {"video": "gravacao/brutos/<id>raw.mp4", "t": s}: quadro exato), zoom, fx, fy (foco em px
do quadro, de qualquer tamanho), num, num_tam, num_lado ("esq" põe o selo à esquerda), serie, opcoes [2], n e k (família número).
"""
import base64, html, os, subprocess

from PIL import Image, ImageFilter

J = os.environ.get('JOGO', '/home/claude/jogo') + '/public'
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
CACHE = '/tmp/capas-quadros'
MARCA = open(f'{J}/marca.svg').read()
AM, ESC, BR = '#e9c75a', '#0a130e', '#f5f5f0'
VERDE_JOGO = ('#0e4625', AM)
E = html.escape


def _b64(p, mime='image/png'):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def _lum(c):
    n = int(c[1:], 16)
    return 0.299 * (n >> 16 & 255) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255)


def cores_do(p, tabela):
    """[em cima, faixas]: a mais escura em cima quando a principal é clara."""
    if p.get('cores'):
        c1, c2 = p['cores']
    elif p.get('time'):
        c1, c2 = tabela[p['time']]
    else:
        c1, c2 = VERDE_JOGO
    if _lum(c1) > 150 and _lum(c2) <= 150:
        c1, c2 = c2, c1
    return c1, c2


def quadro(fundo, blur=0):
    """Caminho de um PNG com o quadro (de um PNG pronto ou do vídeo, busca exata com -ss depois do -i)."""
    os.makedirs(CACHE, exist_ok=True)
    if isinstance(fundo, dict):
        v = fundo['video'] if os.path.isabs(fundo['video']) else os.path.join(RAIZ, fundo['video'])
        nome = f"{CACHE}/{os.path.basename(v)}-{fundo['t']:.3f}.png"
        if not os.path.exists(nome):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-ss', str(fundo['t']), '-frames:v', '1', nome], check=True)
    else:
        nome = fundo if os.path.isabs(fundo) else os.path.join(RAIZ, fundo)
    if blur:
        b = f"{CACHE}/{os.path.basename(nome)}-blur{blur}.png"
        if not os.path.exists(b):
            Image.open(nome).convert('RGB').filter(ImageFilter.GaussianBlur(blur)).save(b)
        nome = b
    return nome


def bg(img, w, h, zoom, fx, fy, ax=.5, ay=.5):
    """background CSS: o ponto (fx, fy) do quadro vai para (ax*w, ay*h); escala = largura da caixa × zoom."""
    iw, ih = Image.open(img).size
    s = w / iw * zoom
    bw, bh = iw * s, ih * s
    x = min(0, max(w - bw, ax * w - fx * s))
    y = min(0, max(h - bh, ay * h - fy * s))
    return f"background:url({_b64(img)}) {x:.0f}px {y:.0f}px / {bw:.0f}px {bh:.0f}px no-repeat;"


def selo_marca(x, y, tam=76):
    return f"""<div style="position:absolute;left:{x}px;top:{y}px;width:{tam}px;height:{tam}px;border-radius:50%;overflow:hidden;
      box-shadow:0 0 0 5px rgba(10,19,14,.9),0 6px 18px rgba(0,0,0,.5)">{MARCA.replace('<svg', f'<svg width={tam} height={tam}')}</div>"""


def selo_num(txt, x, y, tam=200, rot=6, direita=None):
    lado = f'right:{direita}px' if direita is not None else f'left:{x}px'
    return f"""<div class="t" style="position:absolute;{lado};top:{y}px;transform:rotate({rot}deg);background:{AM};color:{ESC};
      font-size:{tam}px;line-height:1;padding:22px 34px 10px;border:10px solid {ESC};box-shadow:0 16px 0 rgba(0,0,0,.45)">{E(txt)}</div>"""


def etiqueta(txt, x, y, tam=46):
    return f"""<div style="position:absolute;left:{x}px;top:{y}px;background:{BR};color:{ESC};font-family:BarlowC;font-weight:700;
      font-size:{tam}px;letter-spacing:4px;padding:10px 26px 6px;border:6px solid {ESC}">{E(txt)}</div>"""


CSS = """.t { font-family: Anton; text-transform: uppercase; line-height: .9; white-space: nowrap; }
.am { color: #e9c75a; }"""

# ajusta as linhas de texto à largura da caixa (a fonte desce até caber)
AJUSTA = '''() => { for (const e of document.querySelectorAll('.t.fit')) { const max = e.parentElement.clientWidth;
  let s = parseFloat(getComputedStyle(e).fontSize); while (e.scrollWidth > max + 2 && s > 40) { s -= 4; e.style.fontSize = s + 'px'; } } }'''


def html_rota2(p, tabela, H=1920):
    """Corpo HTML de uma capa da rota 2. H = 1920 (capa de vídeo, 9:16) ou 1440 (1º cartão do carrossel, 3:4)."""
    c1, c2 = cores_do(p, tabela)
    k = H / 1920 if H != 1920 else 1
    # geometria: 9:16 (o que importa entre y 240 e 1680) e 3:4 (entre y 60 e 1320)
    if H == 1920:
        topo, base, faixa_y, marca_y, serie_y = 330, 1500, 1180, 1560, 250
    else:
        topo, base, faixa_y, marca_y, serie_y = 150, 1150, 880, 1190, 66
    fam = p.get('familia', 'lance')
    tam = p.get('tam', 250 if H == 1920 else 200)
    fundo = f"""<div style="position:absolute;inset:0;background:{c1}"></div>
      <div style="position:absolute;left:-200px;right:-200px;top:{faixa_y}px;height:{240 * (1 if H == 1920 else .8):.0f}px;background:{c2};transform:rotate(-9deg)"></div>
      <div style="position:absolute;left:-200px;right:-200px;top:{faixa_y + (320 if H == 1920 else 250)}px;height:{120 if H == 1920 else 90}px;background:{c2};transform:rotate(-9deg);opacity:.9"></div>"""
    if fam == 'numero':
        img = quadro(p['fundo'], blur=28)
        return f"""<div style="position:absolute;inset:0;{bg(img, 1080, H, p.get('zoom', 1.25), p.get('fx', 447), p.get('fy', 795))}"></div>
      <div style="position:absolute;inset:0;background:{c1};opacity:.80"></div>
      <div style="position:absolute;inset:0;background:radial-gradient(ellipse 70% 45% at 50% 50%,rgba(0,0,0,0),rgba(0,0,0,.45))"></div>
      <div style="position:absolute;left:60px;right:60px;top:0;height:{H}px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
        <div class="t fit" style="font-size:{120 * k:.0f}px;color:{BR};text-shadow:0 6px 0 rgba(0,0,0,.5)">{E(p.get('k', ''))}</div>
        <div class="t am" style="font-size:{p.get('tamn', 700) * k:.0f}px;line-height:1.02;text-shadow:0 18px 0 rgba(0,0,0,.6);-webkit-text-stroke:10px {ESC};paint-order:stroke fill">{E(p['n'])}</div>
        <div class="t fit" style="font-size:{120 * k:.0f}px;color:{BR};text-shadow:0 6px 0 rgba(0,0,0,.5)">{E(p.get('t1', ''))}</div></div>
      {selo_marca(924, marca_y)}"""
    linhas = [p['t1']] + ([p['t2']] if p.get('t2') else [])
    texto = f"""<div style="position:absolute;left:80px;right:60px;top:{topo}px">""" + ''.join(
        f'<div class="t fit{" am" if i else ""}" style="font-size:{tam}px;color:{"" if i else BR};text-shadow:0 10px 0 rgba(0,0,0,.55)">{E(l)}</div>'
        for i, l in enumerate(linhas)) + '</div>'
    alto_txt = int(tam * .9 * len(linhas))
    if fam == 'pergunta':
        y0 = topo + alto_txt + (20 if H == 1920 else 10)
        q = p.get('tamq', 520 if H == 1920 else 400)
        op_y = y0 + int(q * .86) + (30 if H == 1920 else 10)
        top_ops = f"""<div style="position:absolute;left:150px;right:150px;top:{op_y}px;display:flex;flex-direction:column;gap:{30 if H == 1920 else 22}px">""" + ''.join(
            f'<div class="t" style="background:{BR};color:{ESC};font-size:{p.get("tamo", 110 if H == 1920 else 90)}px;padding:30px 36px 20px;border:10px solid {ESC};box-shadow:0 14px 0 rgba(0,0,0,.4);transform:rotate({r}deg)">{l} {E(o)}</div>'
            for l, o, r in zip('AB', p['opcoes'], (-2, 2))) + '</div>'
        meio = f"""<div class="t am" style="position:absolute;left:0;right:0;text-align:center;top:{y0}px;font-size:{q}px;line-height:.86;text-shadow:0 14px 0 rgba(0,0,0,.5);-webkit-text-stroke:12px {ESC};paint-order:stroke fill">?</div>{top_ops}"""
    else:
        jy = p.get('jy', max(640 if H == 1920 else 400, topo + alto_txt + (70 if H == 1920 else 50)))
        jh = p.get('jh', base - jy)
        img = quadro(p['fundo'])
        meio = f"""<div style="position:absolute;left:70px;top:{jy}px;width:940px;height:{jh}px;transform:rotate(-4deg);border:14px solid {BR};
          border-radius:36px;overflow:hidden;box-shadow:0 26px 0 rgba(0,0,0,.35);background-color:{ESC};{bg(img, 912, jh - 28, p.get('zoom', 1.6), p.get('fx', 447), p.get('fy', 700))}"></div>"""
        if p.get('num'):
            nt = p.get('num_tam', 200 if H == 1920 else 160)
            if p.get('num_xy'):
                meio += selo_num(p['num'], *p['num_xy'], tam=nt)
            else:  # canto de baixo, à direita, sem encostar na marca
                meio += selo_num(p['num'], 0, jy + jh - int(nt * 1.05) - (40 if H == 1920 else 30), tam=nt, direita=p.get('num_dir', 110)) if p.get('num_lado') != 'esq' else \
                    selo_num(p['num'], 120, jy + jh - int(nt * 1.05) - (40 if H == 1920 else 30), tam=nt, rot=-6)
    serie = etiqueta(p['serie'], 80, serie_y, tam=46 if H == 1920 else 40) if p.get('serie') else ''
    arr = ''
    if p.get('arrasta'):
        arr = f"""<div style="position:absolute;left:80px;top:{marca_y + 14}px;background:{ESC};color:{BR};font-family:BarlowC;font-weight:700;font-size:38px;letter-spacing:3px;padding:10px 22px 8px;border:3px solid {AM}">ARRASTA ›</div>"""
    return fundo + meio + texto + selo_marca(924, marca_y) + serie + arr

"""Cartões das redes (carrossel e Photo Mode em 3:4; Story em 9:16). Uso, da raiz do repositório de mídia:
    python3 gravacao/cartoes/cartao.py gravacao/cartoes/cartoes.json [id ...]
Uma entrada do JSON = um cartão (uma imagem). Campos comuns:
  id      nome do cartão (ex.: "ct1-1"); a imagem sai em c/<id>.jpg (JPEG: o Instagram não publica PNG pela API)
  formato "3x4" (1080x1440: carrossel do Instagram e Photo Mode do TikTok) ou "story" (1080x1920)
  tipo    capa · passo · pergunta · resposta · tdd · final
  fundo   quadro do próprio jogo: {"video": "gravacao/brutos/v7raw.mp4", "t": 1.0} (quadro exato, busca precisa)
          ou {"png": "gravacao/capas/fundos/s1-05-falta.png"}; os dois em 894x1590.
  zoom, fx, fy, fy_alvo  enquadramento (como no capa.py: foco fx, fy em px do quadro; fy_alvo é a altura do foco na área)
Por tipo:
  capa2    **o 1º cartão desde 09/12/2026: rota 2 (Torcida)**, o mesmo molde da capa dos vídeos (gravacao/capas/rota2.py e
           claude/padrao-capas.md, na base do Chat): time (id do jogo ou null = verde do jogo), familia (lance, casa, serie,
           pergunta, numero), t1 e t2 (até 3 palavras), num, serie, opcoes [2], fundo/zoom/fx/fy, arrasta
  capa     (rota B, até 08/12) etiqueta, t1 (branco), t2 (amarelo), selo (opcional), arrasta (true: "ARRASTA ›" no canto)
  passo    n (número do passo ou texto curto), etiqueta, titulo (1 ou 2 linhas, "\\n" quebra), texto, selo
  pergunta etiqueta, pergunta, alternativas [4], rodape (ex.: "Resposta no último cartão ›")
  resposta etiqueta, pergunta (curta), letra, certa, nota, fonte
  tdd      etiqueta, titulo, linhas [{clube, celulas: [[texto, cor], ...6]}], vazias (linhas vazias), rodape
           cor: v (verde, igual), a (amarelo, perto), c (cinza, longe)
  final    t1, t2, linha (texto pequeno), endereco (true: mostra o endereço do jogo)
  link_meio (story, opcional; pergunta, resposta e final) deixa livre a faixa do meio (y ~870 a 1050), onde a
           Meta Business Suite prende o adesivo de link (ele não se arrasta no computador). Ver o LEIA, item 29.
Áreas livres (regra 4 do prompts-prontos, seção 0.1):
  story: nada importante nos 150 px de cima, nos 350 de baixo nem nos 120 da direita (conteúdo em x 80 a 960, y 150 a 1570);
  3x4: o TikTok mostra o 3:4 no meio da tela 9:16 (240 px de folga em cima e embaixo), então a mesma regra vira
  y 60 a 1320 e x 80 a 960 na imagem (a legenda do TikTok cobre os últimos ~110 px; os botões, a faixa da direita).
  O Instagram mostra o carrossel inteiro; a grade do perfil corta o 3:4 igual ao cartão (nada se perde).
Identidade: a das capas (gravacao/capas/capa.py, rota B): etiqueta amarela, chamada de 2 linhas (branco + amarelo),
faixa amarela inclinada, quadro do jogo embaixo, marca do jogo, fontes Anton, Barlow e Barlow Condensed.
"""
import base64, html, json, os, subprocess, sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'capas'))
import rota2

CORES_TIMES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'capas', 'capas.json')))['cores']

J = os.environ.get('JOGO', '/home/claude/jogo') + '/public'
CACHE = '/tmp/cartoes-quadros'
H = {'3x4': 1440, 'story': 1920}


def _f(n): return 'data:font/woff2;base64,' + base64.b64encode(open(f'{J}/fontes/{n}.woff2', 'rb').read()).decode()


FONTES = f"""
@font-face {{ font-family: Anton; src: url({_f('anton')}); }}
@font-face {{ font-family: Barlow; font-weight: 400; src: url({_f('barlow-400')}); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({_f('barlow-700')}); }}
@font-face {{ font-family: BarlowC; font-weight: 700; src: url({_f('barlow-condensed-700')}); }}
html, body {{ margin: 0; width: 1080px; overflow: hidden; background: #0a130e; }}
* {{ box-sizing: border-box; }}
.amar {{ color: #e9c75a; }}
.anton {{ font-family: Anton; text-transform: uppercase; line-height: .98; white-space: nowrap; }}
.etq {{ display: inline-block; background: #e9c75a; color: #0a130e; font-family: BarlowC; font-weight: 700; font-size: 40px; letter-spacing: 4px; padding: 8px 22px 6px; }}
.txt {{ font-family: Barlow; font-weight: 700; color: #f5f5f0; }}
"""
MARCA = open(f'{J}/marca.svg').read()
E = html.escape


def quadro(fundo):
    """Devolve o caminho de um PNG 894x1590 do jogo."""
    if 'png' in fundo:
        return fundo['png']
    os.makedirs(CACHE, exist_ok=True)
    nome = f"{CACHE}/{os.path.basename(fundo['video'])}-{fundo['t']:.3f}.png"
    if not os.path.exists(nome):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fundo['video'], '-ss', str(fundo['t']), '-frames:v', '1', nome], check=True)
    return nome


def fundo_css(p, top, h, w=1080):
    s = w / 894 * p.get('zoom', 1.0)
    bw, bh = 894 * s, 1590 * s
    x = w / 2 - p.get('fx', 447) * s
    y = h * p.get('fy_alvo', 0.5) - p.get('fy', 795) * s
    x = min(0, max(w - bw, x))
    y = min(0, max(h - bh, y))
    b64 = base64.b64encode(open(quadro(p['fundo']), 'rb').read()).decode()
    return (f"position:absolute;left:0;top:{top}px;width:{w}px;height:{h}px;"
            f"background:url(data:image/png;base64,{b64}) {x:.0f}px {y:.0f}px / {bw:.0f}px {bh:.0f}px no-repeat;")


def faixa(y):
    # placa escura que termina inclinada sobre o quadro, com a faixa amarela (igual à capa da rota B)
    return f"""<div style="position:absolute;left:0;right:0;top:0;height:{y + 60}px;background:#0a130e;clip-path:polygon(0 0,100% 0,100% {y}px,0 {y + 60}px)"></div>
    <div style="position:absolute;left:0;right:0;top:{y - 8}px;height:16px;background:#e9c75a;transform:skewY(-3.2deg);transform-origin:left"></div>"""


def marca(top, x=90):
    return f"""<div style="position:absolute;left:{x}px;top:{top}px;display:flex;align-items:center;gap:14px"><div style="width:52px;height:52px;border-radius:12px;overflow:hidden">{MARCA.replace('<svg', '<svg width=52 height=52')}</div>
      <div style="font-family:BarlowC;font-weight:700;font-size:28px;letter-spacing:3px;color:rgba(245,245,240,.8)">GUERRA DE TORCIDAS</div></div>"""


def selo(txt, x, y, tam=100, rot=-6):
    return f"""<div style="position:absolute;left:{x}px;top:{y}px;transform:rotate({rot}deg);background:#e9c75a;color:#0a130e;font-family:Anton;
      font-size:{tam}px;line-height:1;padding:16px 28px 12px;border:8px solid #0a130e;box-shadow:0 12px 0 rgba(0,0,0,.45);white-space:nowrap">{E(txt)}</div>"""


def arrasta(p, H):
    if not p.get('arrasta'):
        return ''
    y = 1210 if H == 1440 else 1470
    return f"""<div style="position:absolute;right:130px;top:{y}px;background:#0a130e;color:#f5f5f0;font-family:BarlowC;font-weight:700;font-size:38px;letter-spacing:3px;padding:10px 22px 8px;border:3px solid #e9c75a">{E(p.get('arrasta_txt', 'ARRASTA ›'))}</div>"""


def topo(p, H):
    return 150 if H == 1920 else 70


def capa(p, H):
    t = topo(p, H)
    corte = t + 650 if H == 1440 else t + 820
    tam = p.get('tam', 140 if H == 1440 else 150)
    return f"""<div style="{fundo_css(p, corte - 40, H - corte + 40)}"></div>{faixa(corte)}
    {marca(t + 10)}
    <div style="position:absolute;left:90px;top:{t + 100}px" class="etq">{E(p['etiqueta'])}</div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 180}px">
      <div class="anton" style="font-size:{tam}px;color:#f5f5f0">{E(p['t1'])}</div>
      <div class="anton amar" style="font-size:{tam}px">{E(p.get('t2', ''))}</div></div>
    {selo(p['selo'], p.get('sx', 560), p.get('sy', corte + 280)) if p.get('selo') else ''}{arrasta(p, H)}"""


def passo(p, H):
    t = topo(p, H)
    linhas = p['titulo'].split('\n')
    tam = p.get('tam', 104)
    nl = -(-len(p.get('texto', '')) // 36)  # linhas do texto (44 px, ~36 caracteres por linha)
    alto = t + 90 + len(linhas) * tam + (40 + nl * 54 if nl else 20) + 50
    titulo = ''.join(f'<div class="anton {"amar" if i else ""}" style="font-size:{tam}px;color:{"" if i else "#f5f5f0"}">{E(l)}</div>' for i, l in enumerate(linhas))
    n = f"""<div style="font-family:Anton;font-size:64px;color:#0a130e;background:#e9c75a;min-width:96px;height:96px;display:flex;align-items:center;justify-content:center;padding:0 18px;margin-right:24px">{E(str(p['n']))}</div>""" if p.get('n') is not None else ''
    texto = f'<div class="txt" style="font-size:44px;line-height:1.22;margin-top:20px;max-width:840px;color:rgba(245,245,240,.92)">{E(p["texto"])}</div>' if p.get('texto') else ''
    return f"""<div style="{fundo_css(p, alto - 40, H - alto + 40)}"></div>{faixa(alto)}
    <div style="position:absolute;left:90px;top:{t}px" class="etq">{E(p.get('etiqueta', ''))}</div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 90}px;display:flex;align-items:flex-start">{n}<div style="flex:1;min-width:0">{titulo}</div></div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 90 + len(linhas) * tam + 10}px">{texto}</div>
    {selo(p['selo'], p.get('sx', 560), p.get('sy', alto + 260)) if p.get('selo') else ''}"""


def _alt(letra, txt, estado='', g=False):
    borda = {'certa': '#3aa15a', 'apagada': 'rgba(245,245,240,.15)'}.get(estado, 'rgba(245,245,240,.35)')
    fundo = {'certa': '#1f5a33'}.get(estado, '#14201a')
    cor = 'rgba(245,245,240,.45)' if estado == 'apagada' else '#f5f5f0'
    return f"""<div style="display:flex;align-items:center;gap:28px;border:3px solid {borda};background:{fundo};border-radius:22px;padding:{34 if g else 26}px 30px;margin-top:{28 if g else 22}px">
      <div style="font-family:BarlowC;font-weight:700;font-size:40px;color:{cor};background:#0a130e;border-radius:10px;width:62px;height:62px;display:flex;align-items:center;justify-content:center">{letra}</div>
      <div class="txt" style="font-size:{58 if g else 50}px;color:{cor}">{E(txt)}</div></div>"""


def pergunta(p, H):
    t = topo(p, H)
    g = H == 1920
    alts = ''.join(_alt('ABCD'[i], a, g=g) for i, a in enumerate(p['alternativas']))
    rod = f'<div class="txt" style="font-size:{44 if H == 1920 else 38}px;color:#e9c75a;margin-top:40px;text-align:right">{E(p["rodape"])}</div>' if p.get('rodape') else ''
    if p.get('link_meio') and g:
        a1 = ''.join(_alt('ABCD'[i], a) for i, a in enumerate(p['alternativas'][:2]))
        a2 = ''.join(_alt('ABCD'[i + 2], a) for i, a in enumerate(p['alternativas'][2:]))
        return f"""<div style="position:absolute;inset:0;background:linear-gradient(180deg,#0a130e 0,#0f2418 100%)"></div>
    {marca(t + 10)}
    <div style="position:absolute;left:90px;top:{t + 100}px" class="etq">{E(p['etiqueta'])}</div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 190}px">
      <div class="txt" style="font-size:{p.get('tam', 70)}px;line-height:1.16">{E(p['pergunta'])}</div>
      <div style="margin-top:20px">{a1}</div></div>
    <div style="position:absolute;left:90px;right:120px;top:1040px">{a2}{rod}</div>"""
    return f"""<div style="position:absolute;inset:0;background:linear-gradient(180deg,#0a130e 0,#0f2418 100%)"></div>
    {marca(t + 10)}
    <div style="position:absolute;left:90px;top:{t + 100}px" class="etq">{E(p['etiqueta'])}</div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 190}px">
      <div class="txt" style="font-size:{p.get('tam', 78 if g else 64)}px;line-height:1.16">{E(p['pergunta'])}</div>
      <div style="margin-top:26px">{alts}</div>{rod}</div>"""


def resposta(p, H):
    t = topo(p, H)
    g = H == 1920
    nota = f'<div class="txt" style="font-size:{56 if g else 48}px;line-height:1.25;margin-top:40px;color:rgba(245,245,240,.92)">{E(p["nota"])}</div>' if p.get('nota') else ''
    fonte = f'<div style="font-family:Barlow;font-weight:400;font-size:28px;color:rgba(245,245,240,.6);margin-top:26px">{E(p["fonte"])}</div>' if p.get('fonte') else ''
    return f"""<div style="position:absolute;inset:0;background:linear-gradient(180deg,#0a130e 0,#0f2418 100%)"></div>
    {marca(t + 10)}
    <div style="position:absolute;left:90px;top:{t + 100}px" class="etq">{E(p['etiqueta'])}</div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 190}px">
      <div class="txt" style="font-size:{60 if g else 50}px;line-height:1.2;color:rgba(245,245,240,.75)">{E(p['pergunta'])}</div>
      {_alt(p['letra'], p['certa'], 'certa', g)}
      <div class="anton amar" style="font-size:{170 if g else 140}px;margin-top:50px">{E(p.get('grito', 'É ESSA!'))}</div>
      {'' if p.get('link_meio') and g else nota + fonte}</div>""" + (f"""
    <div style="position:absolute;left:90px;right:120px;top:1030px">{nota}{fonte}</div>""" if p.get('link_meio') and g else '')


CORES = {'v': ('#3aa15a', '#f5f5f0'), 'a': ('#e9c75a', '#0a130e'), 'c': ('#d9d9d2', '#0a130e')}


def tdd(p, H):
    t = topo(p, H)
    linhas = ''
    for l in p['linhas']:
        cel = ''.join(f"""<div style="flex:1;height:104px;border-radius:14px;background:{CORES[c][0]};color:{CORES[c][1]};display:flex;align-items:center;justify-content:center;
            font-family:BarlowC;font-weight:700;font-size:{40 if len(x) < 6 else 34}px">{x}</div>""" for x, c in l['celulas'])
        linhas += f"""<div class="txt" style="font-size:40px;margin:22px 0 10px">{E(l['clube'])}</div><div style="display:flex;gap:12px">{cel}</div>"""
    for i in range(p.get('vazias', 0)):
        linhas += f"""<div class="txt" style="font-size:34px;margin:22px 0 10px;color:rgba(245,245,240,.5)">{E(p.get('rotulos_vazias', [''] * 9)[i])}</div><div style="display:flex;gap:12px">{''.join('<div style="flex:1;height:104px;border-radius:14px;border:3px solid rgba(245,245,240,.18)"></div>' for _ in range(6))}</div>"""
    leg = '<div style="font-family:Barlow;font-weight:400;font-size:30px;color:rgba(245,245,240,.75);margin-top:8px">Verde = igual · Amarelo = perto · ↑ ↓ = o secreto é maior ou menor</div>'
    cab = '<div style="display:flex;gap:12px;margin-top:22px">' + ''.join(f'<div style="flex:1;text-align:center;font-family:BarlowC;font-weight:700;font-size:26px;letter-spacing:1px;color:rgba(245,245,240,.6)">{c}</div>' for c in ['ESTADO', 'FUNDAÇÃO', 'TÍTULOS', 'SÉRIE', 'CORES', 'CAPITAL']) + '</div>'
    rod = f'<div class="txt" style="font-size:38px;color:#e9c75a;margin-top:30px">{E(p["rodape"])}</div>' if p.get('rodape') else ''
    return f"""<div style="position:absolute;inset:0;background:linear-gradient(180deg,#0a130e 0,#0f2418 100%)"></div>
    {marca(t + 10)}
    <div style="position:absolute;left:90px;top:{t + 100}px" class="etq">{E(p['etiqueta'])}</div>
    <div style="position:absolute;left:90px;right:120px;top:{t + 180}px">
      <div class="anton" style="font-size:{p.get('tam', 88)}px;color:#f5f5f0">{E(p['titulo'])}</div>{leg}{cab}{linhas}{rod}</div>"""


def final(p, H):
    t = topo(p, H)
    meio = (H - 350 if H == 1920 else H - 120) // 2
    end = '<div style="font-family:BarlowC;font-weight:700;font-size:52px;letter-spacing:2px;color:#f5f5f0;margin-top:26px">torcida.kauewalter.com.br</div>' if p.get('endereco', True) else ''
    linha = f'<div class="txt" style="font-size:44px;margin-top:30px;color:rgba(245,245,240,.9)">{E(p["linha"])}</div>' if p.get('linha') else ''
    fundo = (f'<div style="{fundo_css(p, 0, H)}"></div><div style="position:absolute;inset:0;background:rgba(10,19,14,.78)"></div>') if p.get('fundo') else ''
    return f"""<div style="position:absolute;inset:0;background:#0a130e"></div>{fundo}
    <div style="position:absolute;left:90px;right:120px;top:{meio - 330 - (200 if p.get('link_meio') else 0)}px;text-align:center">
      <div style="width:170px;height:170px;border-radius:34px;overflow:hidden;margin:0 auto 46px">{MARCA.replace('<svg', '<svg width=170 height=170')}</div>
      <div class="anton" style="font-size:{p.get('tam', 150)}px;color:#f5f5f0">{E(p.get('t1', 'BORA'))}</div>
      <div class="anton amar" style="font-size:{p.get('tam', 150)}px">{E(p.get('t2', 'PRO JOGO!'))}</div>{linha}{end}</div>
    <div style="position:absolute;left:0;right:0;top:{(H - 350 if H == 1920 else H - 130) - 30}px;height:16px;background:#e9c75a;transform:skewY(-3.2deg)"></div>"""


def capa2(p, H):
    q = dict(p)
    if isinstance(q.get('fundo'), dict) and 'png' in q['fundo']:
        q['fundo'] = q['fundo']['png']
    return f'<style>{rota2.CSS}</style>' + rota2.html_rota2(q, CORES_TIMES, H)


TIPOS = {'capa2': capa2, 'capa': capa, 'passo': passo, 'pergunta': pergunta, 'resposta': resposta, 'tdd': tdd, 'final': final}

AJUSTA = '''() => { for (const e of document.querySelectorAll('.anton')) { const max = e.parentElement.clientWidth;
  let s = parseFloat(getComputedStyle(e).fontSize); while (e.scrollWidth > max && s > 40) { s -= 2; e.style.fontSize = s + 'px'; } } }'''


def gerar(cartoes, saida='c'):
    os.makedirs(saida, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        for p in cartoes:
            Hh = H[p.get('formato', '3x4')]
            pg.set_viewport_size({'width': 1080, 'height': Hh})
            pg.set_content(f"<html><head><style>{FONTES} html,body{{height:{Hh}px}}</style></head><body>{TIPOS[p['tipo']](p, Hh)}</body></html>")
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
            pg.evaluate(AJUSTA)
            pg.evaluate(rota2.AJUSTA)
            # JPG: o Instagram só publica imagem em JPEG pela API (o Buffer repassa o arquivo)
            caminho = f"{saida}/{p['id']}.jpg"
            pg.screenshot(path=caminho, type='jpeg', quality=92)
            print(caminho)
        b.close()


if __name__ == '__main__':
    todos = json.load(open(sys.argv[1]))
    ids = set(sys.argv[2:])
    gerar([c for c in todos if not ids or c['id'] in ids or c['id'].split('-')[0] in ids])

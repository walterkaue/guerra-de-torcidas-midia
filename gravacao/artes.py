"""Faixa de título e cartão final na marca Meio-Campo, com as fontes do jogo (GRAVACAO-REDES)."""
import sys, json
from playwright.sync_api import sync_playwright

BASE = 'http://localhost:5173'
FONTES = f"""
@font-face {{ font-family: Anton; src: url({BASE}/fontes/anton.woff2); }}
@font-face {{ font-family: Barlow; font-weight: 400; src: url({BASE}/fontes/barlow-400.woff2); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({BASE}/fontes/barlow-700.woff2); }}
@font-face {{ font-family: BarlowC; font-weight: 700; src: url({BASE}/fontes/barlow-condensed-700.woff2); }}
html, body {{ margin: 0; width: 1080px; height: 1920px; background: transparent; overflow: hidden; }}
"""


def faixa_html(l1, l2, topo=270, esq=96, larg=828):
    return f"""<html><head><style>{FONTES}
.f {{ position: absolute; left: {esq}px; top: {topo}px; width: {larg}px; height: 150px; background: rgba(10,19,14,.93); box-sizing: border-box;
     border-left: 14px solid #e9c75a; padding: 10px 26px 0 24px; box-shadow: 0 6px 18px rgba(0,0,0,.35); }}
.a {{ font-family: Anton; color: #e9c75a; font-size: 66px; line-height: 78px; white-space: nowrap; letter-spacing: .5px; }}
.b {{ font-family: Barlow; font-weight: 700; color: #f5f5f0; font-size: 38px; line-height: 46px; white-space: nowrap; }}
</style></head><body><div class="f"><div class="a"><span id="a">{l1}</span></div><div class="b"><span id="b">{l2}</span></div></div>
<script>for (const [id, max] of [['a', 66], ['b', 38]]) {{ const e = document.getElementById(id); let s = max; while (e.getBoundingClientRect().width > {larg - 68} && s > 20) {{ s -= 1; e.style.fontSize = s + 'px'; }} }}</script></body></html>"""


def cartao_html(marca_svg):
    return f"""<html><head><style>{FONTES}
body {{ background: repeating-linear-gradient(90deg, #0b3d1f 0 180px, #0e4625 180px 360px); }}
.c {{ position: absolute; left: 120px; width: 780px; text-align: center; }}
.m {{ top: 330px; left: 390px; width: 300px; height: 300px; border-radius: 40px; overflow: hidden; position: absolute; box-shadow: 0 10px 30px rgba(0,0,0,.4); }}
.m svg {{ width: 300px; height: 300px; display: block; }}
.t {{ top: 690px; font-family: Anton; font-size: 132px; color: #f5f5f0; line-height: 150px; letter-spacing: 1px; }}
.u {{ top: 880px; font-family: Barlow; font-weight: 700; font-size: 52px; color: #e9c75a; }}
.s {{ top: 970px; font-family: Barlow; font-weight: 400; font-size: 42px; color: #f5f5f0; }}
.n {{ top: 1080px; font-family: BarlowC; font-weight: 700; font-size: 40px; color: rgba(245,245,240,.75); letter-spacing: 3px; }}
</style></head><body>
<div class="m">{marca_svg}</div>
<div class="c t">BORA PRO JOGO</div>
<div class="c u">torcida.kauewalter.com.br</div>
<div class="c s">Grátis, sem cadastro e sem aposta</div>
<div class="c n">GUERRA DE TORCIDAS</div>
</body></html>"""


def render(pg, html, saida, transparente):
    pg.set_content(html); pg.wait_for_timeout(600)
    pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
    pg.screenshot(path=saida, omit_background=transparente)


if __name__ == '__main__':
    pedidos = json.loads(sys.argv[1])  # [{"tipo": "faixa", "l1":..., "l2":..., "saida":...}, {"tipo": "cartao", "saida":...}]
    marca = open('/home/claude/guerra-de-torcidas/public/marca.svg').read()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto(BASE + '/sobre/')
        for p in pedidos:
            if p['tipo'] == 'faixa': render(pg, faixa_html(p['l1'], p['l2'], p.get('topo', 270), p.get('esq', 96), p.get('larg', 828)), p['saida'], True)
            else: render(pg, cartao_html(marca), p['saida'], False)
        b.close()

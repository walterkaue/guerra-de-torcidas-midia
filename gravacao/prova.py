"""V2: pergunta da Prova de Boleiro (GRAVACAO-REDES)."""
import json, sys
from playwright.sync_api import sync_playwright
from rec import Gravador
from penaltis import TOQUE_CSS, mostrar_dedo

REAL2 = "Na Olimpíada do Rio, em 2016, em que estádio a Seleção masculina ganhou o ouro?|Maracanã|Mineirão|Mané Garrincha|Arena Fonte Nova|geral"
REAL = "Pelas Regras do Jogo da IFAB em vigor em 2026, a marca do pênalti fica a quantos metros do gol?|11 m|9 m|12 m|10 m|geral"


def gravar(saida, semente, vp=(360, 640), seco=False, pensar=3.6, depois=3.2):
    from urllib.parse import quote
    url = 'http://localhost:5173/?provaFalsa&real=' + quote(REAL) + '&real2=' + quote(REAL2)
    with sync_playwright() as pw:
        g = Gravador(pw, saida, semente=semente, viewport=vp)
        g.pg.goto(url); g.pg.wait_for_timeout(2500)
        g.pg.get_by_text('Prova de Boleiro').first.click(); g.pg.wait_for_timeout(1500)
        g.js(TOQUE_CSS)
        g.js("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Começar a prova').click()")
        g.pg.wait_for_timeout(1200)
        ops = g.js("() => [...document.querySelectorAll('button')].map(b => b.textContent.trim()).filter(t => /^[ABCD]/.test(t))")
        print('opcoes', ops)
        if seco:
            g.ff.stdin.close(); g.b.close(); return ops
        g.pausar()
        for _ in range(int(pensar * 30)): g.quadro()
        r = g.js("""() => { const b = [...document.querySelectorAll('button')].find(b => /^[ABCD]\\s*11 m$/.test(b.textContent.trim())); const q = b.getBoundingClientRect(); return { x: q.left + q.width * 0.35, y: q.top + q.height / 2 }; }""")
        print('toque', flush=True); g.debug = True
        mostrar_dedo(g, r['x'], r['y'], True)
        g.quadro(); g.quadro(); g.quadro()
        print('clicando', flush=True)
        g.js("([x, y]) => { const b = document.elementFromPoint(x, y).closest('button'); b.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); b.click(); }", [r['x'], r['y']])
        marcas = {'toque1': g.frame}
        for i in range(int(depois * 30)):
            if i == 5: mostrar_dedo(g, 0, 0, False)
            g.quadro()
            if 'q2' not in marcas and g.js("() => document.body.innerText.includes('Olimpíada do Rio')"): marcas['q2'] = g.frame
        if 'q2' in marcas:
            for _ in range(int(pensar * 30) - (g.frame - marcas['q2'])): g.quadro()
            r = g.js("""() => { const b = [...document.querySelectorAll('button')].find(b => /^[ABCD]\\s*Maracanã$/.test(b.textContent.trim())); const q = b.getBoundingClientRect(); return { x: q.left + q.width * 0.35, y: q.top + q.height / 2 }; }""")
            mostrar_dedo(g, r['x'], r['y'], True)
            g.quadro(); g.quadro(); g.quadro()
            g.js("([x, y]) => { const b = document.elementFromPoint(x, y).closest('button'); b.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); b.click(); }", [r['x'], r['y']])
            marcas['toque2'] = g.frame
            for i in range(int(depois * 30)):
                if i == 5: mostrar_dedo(g, 0, 0, False)
                g.quadro()
                if 'q3' not in marcas and g.js("() => /Pergunta 3|Seguir|Parar e levar/.test(document.body.innerText)"): marcas['q3'] = g.frame
        print('marcas', marcas)
        sons = g.fim()
        return sons


if __name__ == '__main__':
    modo = sys.argv[1]
    if modo == 'seco':
        for s in range(1, 13):
            print(s, gravar('/tmp/x.mp4', s, seco=True))
    else:
        print(gravar(sys.argv[2], int(sys.argv[3])))

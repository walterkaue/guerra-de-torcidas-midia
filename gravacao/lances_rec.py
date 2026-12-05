"""Gravação de uma partida dos Lances (falta) com tempo virtual (GRAVACAO-REDES)."""
import json, sys
from playwright.sync_api import sync_playwright
from rec import Gravador
from penaltis import TOQUE_CSS, mostrar_dedo

def rodar(lance_titulo, alvos, saida, semente, prefs, extra=90, espera_mira=14, max_frames=2400):
    with sync_playwright() as pw:
        g = Gravador(pw, saida, semente=semente, prefs=prefs)
        g.pg.goto('http://localhost:5173/?lancesFalsos&semBoneco&qualidade=alta'); g.pg.wait_for_timeout(2500)
        g.pg.get_by_text('Lances do Jogo').first.click(); g.pg.wait_for_timeout(1500)
        g.pg.get_by_text(lance_titulo).first.click(); g.pg.wait_for_timeout(1200)
        g.js(TOQUE_CSS)
        g.js("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Jogar').click()")
        g.pausar()
        fila = list(alvos); arraste = []; espera = 0; fases = []; fim_em = None; dedo_ate = -1; marcas = []
        while g.frame < max_frames:
            g.quadro()
            f = g.js("() => window.__lances ? window.__lances.fase() : null")
            fases.append(f)
            if g.frame == dedo_ate: mostrar_dedo(g, 0, 0, False)
            if arraste:
                t, x, y = arraste.pop(0); g.ptr(t, x, y); mostrar_dedo(g, x, y, t != 'pointerup')
                if t == 'pointerup': dedo_ate = g.frame + 4; marcas.append(g.frame)
                continue
            if fim_em is not None:
                if g.frame >= fim_em: break
                continue
            if not fila: fim_em = g.frame + extra; continue
            if f == 'mirar' and g.js("() => window.__lances.valendo()"):
                espera += 1
                if espera < espera_mira: continue
                bx, by = g.js("() => { const c = document.querySelector('canvas').getBoundingClientRect(); const b = window.__lances.bola(); return [c.left + b.x, c.top + b.y]; }")
                a = fila.pop(0); tx, ty, cv = a[:3]; espera = 0
                if len(a) > 3: tx, ty = bx + tx, by + ty  # alvo relativo à bola (cavadinha: toque curto)
                pts = [(bx + (tx - bx) * k / 10 + cv * (k / 10) ** 3, by + (ty - by) * k / 10) for k in range(11)]
                arraste = [('pointerdown',) + pts[0]] + [('pointermove',) + p for p in pts[1:-1]] + [('pointerup',) + pts[-1]]
            else:
                espera = 0
        res = g.js("() => JSON.stringify((window.__lances.resultados || []).map(r => [r.desfecho, r.pontos, r.angulo, !!r.recriou]))")
        sons = g.fim()
        return fases, sons, marcas, res

if __name__ == '__main__':
    c = json.loads(sys.argv[1])
    fases, sons, marcas, res = rodar(c['titulo'], c['alvos'], c['saida'], c['semente'], c['prefs'], c.get('extra', 90))
    json.dump({'fases': fases, 'sons': sons, 'marcas': marcas}, open(c['saida'] + '.json', 'w'))
    ant = None
    for i, f in enumerate(fases):
        if f != ant: print(i, f, end=' | '); ant = f
    print(); print('marcas', marcas, 'res', res); print([(round(t*30), n) for n, a, t in sons])

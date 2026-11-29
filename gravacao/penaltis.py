"""Roteiro de uma partida de pênaltis gravada (GRAVACAO-REDES)."""
import json, sys
from playwright.sync_api import sync_playwright
from rec import Gravador

TOQUE_CSS = """() => { if (document.getElementById('__dedo')) return; const d = document.createElement('div'); d.id = '__dedo';
  d.style.cssText = 'position:fixed;left:0;top:0;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(255,255,255,.95);box-shadow:0 0 10px rgba(0,0,0,.35);pointer-events:none;z-index:99999;display:none';
  document.body.appendChild(d); const st = document.createElement('style'); st.textContent = '.instrucao{visibility:hidden!important}'; document.head.appendChild(st); }"""


def mostrar_dedo(g, x, y, ligado=True):
    g.js("([x, y, l]) => { const d = document.getElementById('__dedo'); d.style.display = l ? 'block' : 'none'; d.style.transform = `translate(${x}px, ${y}px)`; }", [x, y, ligado])


def estado(g):
    return g.js("""() => { const p = window.__partida; if (!p) return null; const c = document.querySelector('canvas').getBoundingClientRect();
      const b = p.bola(); const z = [0,1,2,3,4,5].map(i => p.zonaNaTela(i));
      return { fase: p.fase(), valendo: p.valendo(), ox: c.left, oy: c.top, bola: b, zonas: z, falso: window.__falso ? 1 : 0 }; }""")


def rodar(url, lances, saida, semente=7, extra_final=60, espera_mira=12, max_frames=4000, prefs=None):
    """lances: lista de ('cavadinha'|('canto', z)|('defesa'|'gol')). Devolve (log de fases, sons)."""
    with sync_playwright() as pw:
        g = Gravador(pw, saida, semente=semente, prefs=prefs)
        g.pg.goto(url)
        g.pg.wait_for_selector('text=Jogar', timeout=15000)
        g.pg.wait_for_timeout(1500)
        g.js(TOQUE_CSS)
        g.js("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Jogar').click()")
        g.pausar()
        fila = list(lances)
        acao = None
        espera = 0
        arraste = []
        fases = []
        dedo_ate = -1
        fim_em = None
        while g.frame < max_frames:
            g.quadro()
            e = estado(g)
            f = e['fase'] if e else None
            fases.append(f)
            if g.frame == dedo_ate: mostrar_dedo(g, 0, 0, False)
            if arraste:
                tipo, x, y = arraste.pop(0)
                g.ptr(tipo, x, y); mostrar_dedo(g, x, y, tipo != 'pointerup')
                if tipo == 'pointerup': dedo_ate = g.frame + 4
                continue
            if fim_em is not None:
                if g.frame >= fim_em: break
                continue
            if not fila:
                fim_em = g.frame + extra_final
                continue
            acao = fila[0]
            if acao in ('defesa', 'gol'):
                if f == 'corrida':
                    espera += 1
                    if espera >= 6:
                        z = g.js("(d) => window.__falso.zonaPara(d)", acao)
                        if z is None: z = 1
                        zt = e['zonas'][z]; x, y = e['ox'] + zt['x'], e['oy'] + zt['y']
                        arraste = [('pointerdown', x, y), ('pointerup', x, y)]
                        fila.pop(0); espera = 0
                continue
            if f == 'mirar' and e['valendo']:
                espera += 1
                if espera < espera_mira: continue
                bx, by = e['ox'] + e['bola']['x'], e['oy'] + e['bola']['y']
                if acao == 'cavadinha':
                    meio = e['zonas'][1]; gy = e['oy'] + meio['y']
                    dy = (by - gy) * 0.22
                    pts = [(bx, by - dy * k / 5) for k in range(6)]
                else:
                    zt = e['zonas'][acao[1]]; tx, ty = e['ox'] + zt['x'] + acao[2], e['oy'] + zt['y'] + acao[3]
                    pts = [(bx + (tx - bx) * k / 9, by + (ty - by) * k / 9) for k in range(10)]
                arraste = [('pointerdown',) + pts[0]] + [('pointermove',) + p for p in pts[1:-1]] + [('pointerup',) + pts[-1]]
                fila.pop(0); espera = 0
            else:
                espera = 0
        sons = g.fim()
        return fases, sons


if __name__ == '__main__':
    cfg = json.loads(sys.argv[1])
    fases, sons = rodar(cfg['url'], [tuple(x) if isinstance(x, list) else x for x in cfg['lances']], cfg['saida'], cfg.get('semente', 7), cfg.get('extra', 60), prefs=cfg.get('prefs'))
    json.dump({'fases': fases, 'sons': sons}, open(cfg['saida'] + '.json', 'w'))
    # resumo das fases
    ant = None
    for i, f in enumerate(fases):
        if f != ant: print(i, f); ant = f
    print('sons', len(sons))

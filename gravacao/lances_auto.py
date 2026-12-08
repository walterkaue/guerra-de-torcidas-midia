"""Gravação dos Lances com o gesto achado na hora, pelo próprio motor (lote D, 08/12).

Em vez de alvos de arraste fixos, cada tentativa pede um desfecho: "carimbo" (gol na zona do gol de verdade),
"gol" (gol fora da zona), "defesa", "trave", "fora" ou "barreira"; com o prefixo "cav:" só vale cavadinha
(ex.: "cav:gol"). Na hora de mirar, o script lê a semente e o lance da partida (o clone expõe `semente`, `indice`,
`lances`, `tabela` e `ler` no `window.__lances`, e o servidor falso, `window.__estadoFalso` com a semente de cada
lance: os pontos vêm do `lancesFalsos`, não da semente da tela; está no `clone-do-jogo.patch`; nunca no repositório do jogo), testa uma
grade de arrastes retos pelo `lerArraste` da tela e o `resolverLance` do motor e faz o arraste que dá o desfecho
pedido. Sem candidato, para e diz qual tentativa falhou.

Uso: python3 lances_auto.py '{"titulo": "...", "desfechos": ["defesa", "gol", "carimbo"], "saida": "/home/claude/grav/xraw.mp4",
      "semente": 9, "extra": 60, "prefs": {"time": "bahia", "dicas": {"vistas": {"lan_recriar_oito": 2}}}}'
"""
import json, sys
from playwright.sync_api import sync_playwright
from rec import Gravador
from penaltis import TOQUE_CSS, mostrar_dedo

BUSCA = """async ([quer, alvoPref]) => {
  const L = window.__L; const z = window.__lances;
  const ef = window.__estadoFalso; const i = z.indice(); const s = ef.gestos.sementes[i], l = ef.cenas[i], tab = z.tabela(); const N = window.__P.normalizarCobranca;
  const c = document.querySelector('canvas').getBoundingClientRect();
  const b = z.bola();
  const cav = quer.startsWith('cav:'); const q = cav ? quer.slice(4) : quer;
  const achados = [];
  for (let tx = 10; tx <= 350; tx += 4) for (let ty = 40; ty <= b.y - 10; ty += 4) {
    for (const cv of [0, -40, 40, -80, 80]) {
      const pts = []; for (let n = 0; n <= 10; n++) pts.push({ x: b.x + (tx - b.x) * n / 10 + cv * (n / 10) ** 3, y: b.y + (ty - b.y) * n / 10 });
      const g = z.ler(pts); if (!g) continue;
      const r = L.resolverLance(s, i, l, N(g), tab);
      if (cav !== !!r.cavadinha) continue;
      let ok = false;
      if (q === 'carimbo') ok = r.desfecho === 'gol' && r.recriou;
      else if (q === 'gol') ok = r.desfecho === 'gol' && !r.recriou;
      else ok = r.desfecho === q;
      if (ok) achados.push({ g, tx, ty, cv, d: Math.hypot(tx - alvoPref[0], ty - alvoPref[1]), r: [r.desfecho, r.pontos, r.angulo, r.recriou, r.cavadinha, +r.x.toFixed(2), +r.y.toFixed(2)] });
    }
  }
  // margem: prefere o ponto com vizinhos que dão o mesmo desfecho (longe da borda da região)
  const chave = (a) => a.tx + ',' + a.ty + ',' + a.cv; const set = new Set(achados.map(chave));
  for (const a of achados) { let v = 0; for (const dx of [-8, -4, 0, 4, 8]) for (const dy of [-8, -4, 0, 4, 8]) if (set.has((a.tx + dx) + ',' + (a.ty + dy) + ',' + a.cv)) v++; a.viz = v; }
  achados.sort((p, q2) => (Math.abs(p.cv) - Math.abs(q2.cv)) || (q2.viz - p.viz) || (p.d - q2.d));
  const tudo = {}; for (let tx = 10; tx <= 350; tx += 8) for (let ty = 40; ty <= b.y - 10; ty += 8) { const pts = []; for (let n = 0; n <= 10; n++) pts.push({ x: b.x + (tx - b.x) * n / 10, y: b.y + (ty - b.y) * n / 10 }); const g = z.ler(pts); if (!g) continue; const r = L.resolverLance(s, i, l, N(g), tab); const k = r.desfecho + (r.recriou ? '+carimbo' : '') + (r.cavadinha ? '+cav' : ''); tudo[k] = (tudo[k] || 0) + 1; }
  return { tudo, zonaHist: l.zonaHistorica, semente: s, indice: i, lance: l.id || l.titulo, bola: [b.x, b.y], canvas: [c.left, c.top], n: achados.length, melhor: achados[0] || null };
}"""


def ptr_canvas(g, tipo, x, y):
    """Como o g.ptr, mas sempre no canvas (o elementFromPoint às vezes cai num aviso por cima e o ponto se perde)."""
    g.js("""([t, x, y]) => { const el = document.querySelector('canvas');
      el.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, pressure: t === 'pointerup' ? 0 : 0.5 }));
      window.__toque = t === 'pointerup' ? null : { x, y }; }""", [tipo, x, y])


def rodar(c):
    with sync_playwright() as pw:
        g = Gravador(pw, c['saida'], semente=c['semente'], prefs=c['prefs'])
        g.pg.goto('http://localhost:5173/?lancesFalsos&semBoneco&qualidade=alta'); g.pg.wait_for_timeout(2500)
        g.pg.evaluate("async () => { window.__L = await import('/src/jogo/lances.ts'); window.__P = await import('/src/jogo/penaltis.ts'); }")
        g.pg.get_by_text('Lances do Jogo').first.click(); g.pg.wait_for_timeout(1500)
        g.pg.get_by_text(c['titulo']).first.click(); g.pg.wait_for_timeout(1200)
        g.js(TOQUE_CSS)
        g.js("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Jogar').click()")
        g.pausar()
        fila = list(c['desfechos']); prefs_alvo = list(c.get('prefs_alvo', [])); arraste = []; espera = 0; fases = []
        fim_em = None; dedo_ate = -1; marcas = []; planos = []
        while g.frame < c.get('max_frames', 2400):
            g.quadro()
            f = g.js("() => window.__lances ? window.__lances.fase() : null")
            fases.append(f)
            if g.frame == dedo_ate: mostrar_dedo(g, 0, 0, False)
            if arraste:
                t, x, y = arraste.pop(0); ptr_canvas(g, t, x, y); mostrar_dedo(g, x, y, t != 'pointerup')
                if t == 'pointerup': dedo_ate = g.frame + 4; marcas.append(g.frame)
                continue
            if fim_em is not None:
                if g.frame >= fim_em: break
                continue
            if not fila: fim_em = g.frame + c.get('extra', 60); continue
            if f == 'mirar' and g.js("() => window.__lances.valendo()"):
                espera += 1
                if espera < 14: continue
                quer = fila.pop(0); pref = prefs_alvo.pop(0) if prefs_alvo else [180, 160]; espera = 0
                p = g.pg.evaluate(BUSCA, [quer, pref])
                planos.append({'quer': quer, **p}); print('plano', quer, p, flush=True)
                if not p['melhor']:
                    print('SEM GESTO para', quer); break
                bx, by = p['bola']; tx, ty, cv = p['melhor']['tx'], p['melhor']['ty'], p['melhor']['cv']; ox, oy = p['canvas']
                pts = [(ox + bx + (tx - bx) * k / 10 + cv * (k / 10) ** 3, oy + by + (ty - by) * k / 10) for k in range(11)]
                arraste = [('pointerdown',) + pts[0]] + [('pointermove',) + q for q in pts[1:-1]] + [('pointerup',) + pts[-1]]
            else:
                espera = 0
        res = g.js("() => JSON.stringify((window.__lances.resultados || []).map(r => [r.desfecho, r.pontos, r.angulo, !!r.recriou, !!r.cavadinha, +r.x.toFixed(2), +r.y.toFixed(2), +r.goleiroX.toFixed(2)]))")
        sons = g.fim()
        return fases, sons, marcas, res, planos


if __name__ == '__main__':
    c = json.loads(sys.argv[1])
    fases, sons, marcas, res, planos = rodar(c)
    json.dump({'fases': fases, 'sons': sons, 'marcas': marcas, 'planos': planos}, open(c['saida'] + '.json', 'w'))
    ant = None
    for i, f in enumerate(fases):
        if f != ant: print(i, f, end=' | '); ant = f
    print(); print('marcas', marcas, 'res', res); print([(round(t, 2), n) for n, a, t in sons if n in ('somRede', 'somDefesa', 'somTrave', 'somChute', 'somBarreira')])

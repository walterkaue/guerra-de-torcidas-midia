"""Ensaio em tempo real de uma partida dos Lances: acha o gesto que dá o desfecho desejado.
Uso: python3 tlances.py '{"titulo": "...", "semente": 9, "alvos": [[x, y, curva], ...], "time": "botafogo", "shot": "/tmp/x.png"}'
Devolve os resultados [desfecho, pontos, angulo] de cada tentativa."""
import json, sys, time
sys.path.insert(0, '/home/claude/midia/gravacao')
from playwright.sync_api import sync_playwright
from rec import SEMENTE_JS


def rodar(c):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
        pg = b.new_page(viewport={'width': 360, 'height': 640}, device_scale_factor=1, is_mobile=True, has_touch=True)
        p = {"time": c.get('time', 'sao-paulo'), "faixa": "18_mais", "aquecimento": {"visto": True}, "qualidade": "alta", "mudo": False}
        pg.add_init_script(f"localStorage.setItem('gdt:prefs', {json.dumps(json.dumps(p))});")
        pg.add_init_script(SEMENTE_JS % c['semente'])
        pg.goto('http://localhost:5173/?lancesFalsos&semBoneco&qualidade=alta'); pg.wait_for_timeout(2500)
        pg.get_by_text('Lances do Jogo').first.click(); pg.wait_for_timeout(1500)
        pg.get_by_text(c['titulo']).first.click(); pg.wait_for_timeout(1200)
        if c.get('shot_ficha'): pg.screenshot(path=c['shot_ficha'])
        pg.evaluate("() => [...document.querySelectorAll('button')].find(b => b.textContent.trim() === 'Jogar').click()")
        alvos = list(c['alvos'])
        t0 = time.time()
        while alvos and time.time() - t0 < 60:
            pg.wait_for_timeout(100)
            ok = pg.evaluate("() => window.__lances && window.__lances.valendo()")
            if not ok: continue
            pg.wait_for_timeout(400)
            bx, by = pg.evaluate("() => { const c = document.querySelector('canvas').getBoundingClientRect(); const b = window.__lances.bola(); return [c.left + b.x, c.top + b.y]; }")
            a = alvos.pop(0); tx, ty, cv = a[:3]
            if len(a) > 3: tx, ty = bx + tx, by + ty
            print("bola", bx, by, file=sys.stderr)
            pts = [(bx + (tx - bx) * k / 10 + cv * (k / 10) ** 3, by + (ty - by) * k / 10) for k in range(11)]
            def ev(t, x, y):
                pg.evaluate("""([t, x, y]) => { const el = document.elementFromPoint(x, y) || document.body;
                  el.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: 7, pointerType: 'touch', isPrimary: true, bubbles: true, cancelable: true, pressure: t === 'pointerup' ? 0 : 0.5 })); }""", [t, x, y])
            ev('pointerdown', *pts[0])
            for q in pts[1:-1]:
                pg.wait_for_timeout(16); ev('pointermove', *q)
            pg.wait_for_timeout(16); ev('pointerup', *pts[-1])
            n = len(c['alvos']) - len(alvos)
            if c.get('shot'):
                pg.wait_for_timeout(2600); pg.screenshot(path=c['shot'].replace('.png', f'_{n}.png'))
            pg.wait_for_function(f"() => (window.__lances.resultados || []).length >= {n}", timeout=20000)
        pg.wait_for_timeout(500)
        res = pg.evaluate("() => (window.__lances.resultados || []).map(r => [r.desfecho, r.pontos, r.angulo, !!r.recriou])")
        b.close()
        return res


if __name__ == '__main__':
    c = json.loads(sys.argv[1])
    print(json.dumps(rodar(c)))

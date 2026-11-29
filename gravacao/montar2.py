"""Montagem narrada (lote A, 29/11): moldura com faixa de título e legenda da fala em cima, o jogo inteiro embaixo
(nada cobre o gol, a bola nem o balão), pausas congeladas depois dos lances, som do jogo refeito por baixo da narração
e cartão final. Uso: python3 montar2.py specs.json <id>"""
import json, os, subprocess, sys
from playwright.sync_api import sync_playwright
import montar

FPS = 30
W, H = 1080, 1920
TOPO = 330                       # altura da faixa de cima
ESC = (H - TOPO) / H             # escala do jogo
GW, GH = int(round(W * ESC / 2) * 2), H - TOPO
GX = (W - GW) // 2
BASE = 'http://localhost:5173'
FONTES = f"""
@font-face {{ font-family: Anton; src: url({BASE}/fontes/anton.woff2); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({BASE}/fontes/barlow-700.woff2); }}
html, body {{ margin: 0; width: {W}px; height: {H}px; background: transparent; overflow: hidden; }}
"""


def html_fundo(titulo):
    # fundo: listras do gramado nas laterais e faixa quase preta em cima com o título em amarelo
    return f"""<html><head><style>{FONTES}
body {{ background: repeating-linear-gradient(90deg, #0b3d1f 0 90px, #0e4625 90px 180px); }}
.t {{ position: absolute; left: 0; top: 0; width: {W}px; height: {TOPO}px; background: #0a130e; border-bottom: 8px solid #e9c75a; box-sizing: border-box; }}
.a {{ position: absolute; left: 60px; right: 60px; top: 128px; text-align: center; font-family: Anton; color: #e9c75a; font-size: 64px; line-height: 70px; white-space: nowrap; }}
</style></head><body><div class="t"><div class="a" id="a">{titulo}</div></div>
<script>const e=document.getElementById('a');let s=64;while(e.scrollWidth>e.clientWidth&&s>30){{s--;e.style.fontSize=s+'px';}}</script></body></html>"""


def html_legenda(txt):
    return f"""<html><head><style>{FONTES}
.l {{ position: absolute; left: 50px; right: 50px; top: 200px; height: 120px; display: flex; align-items: center; justify-content: center; text-align: center;
     font-family: Barlow; font-weight: 700; color: #f5f5f0; font-size: 50px; line-height: 58px; }}
</style></head><body><div class="l"><span id="s">{txt}</span></div>
<script>const e=document.getElementById('s');let s=50;while(e.getBoundingClientRect().height>116&&s>28){{s--;e.style.fontSize=s+'px';e.style.lineHeight=(s+8)+'px';}}</script></body></html>"""


def render_pngs(pedidos):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': W, 'height': H})
        pg.goto(BASE + '/sobre/')
        for html, saida, transp in pedidos:
            pg.set_content(html); pg.wait_for_timeout(400)
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            pg.screenshot(path=saida, omit_background=transp)
        b.close()


def dur(arq):
    return montar.duracao(arq)


def linha_tempo(cortes):
    """Para cada corte: início na saída. Duração = (fim - ini) + segura."""
    t = 0.0; out = []
    for c in cortes:
        out.append(t); t += (c['fim'] - c['ini']) + c.get('segura', 0)
    return out, t


def t_saida(f, cortes, inicios):
    i = f['corte']; c = cortes[i]
    if 'apos' in f:
        return inicios[i] + (c['fim'] - c['ini']) + f['apos']
    return inicios[i] + (f['em'] - c['ini'])


def montar_video(spec, pasta, saida, tmp):
    os.makedirs(tmp, exist_ok=True)
    cortes = spec['cortes']
    falas = spec['falas']
    tempo = spec.get('tempo', 1.08)
    for f in falas:
        orig = os.path.join(pasta, f['audio']); rap = f"{tmp}/{f['id']}_t.wav"
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', orig, '-af', f'atempo={tempo}', rap], check=True)
        f['arq'] = rap; f['dur'] = dur(rap)
    # ajusta as pausas: uma fala não pode encostar na seguinte
    for _ in range(20):
        inicios, total = linha_tempo(cortes)
        mexeu = False
        ts = [t_saida(f, cortes, inicios) for f in falas]
        for k in range(len(falas)):
            fim_k = ts[k] + falas[k]['dur'] + 0.12
            limite = ts[k + 1] if k + 1 < len(falas) else total + 0.3
            if fim_k > limite:
                # estica a pausa do corte em que a fala k está (ou o do fim, se for a última)
                ck = falas[k]['corte']
                if k + 1 < len(falas) and falas[k + 1]['corte'] == ck and 'apos' not in falas[k + 1]:
                    print(f"AVISO: fala {falas[k]['id']} encosta na {falas[k+1]['id']} dentro do mesmo corte ({fim_k - limite:.2f}s)")
                    continue
                cortes[ck]['segura'] = cortes[ck].get('segura', 0) + (fim_k - limite) + 0.05
                mexeu = True; break
        if not mexeu: break
    inicios, total = linha_tempo(cortes)
    ts = [t_saida(f, cortes, inicios) for f in falas]

    # som do jogo na linha de tempo da saída
    eventos = []
    for i, c in enumerate(cortes):
        d = json.load(open(os.path.join(pasta, c['raw'] + 'raw.mp4.json')))
        sons = list(d.get('sons') or []) + [list(x) for x in spec.get('sons_extra', {}).get(c['raw'], [])]
        for s in sons:
            if c['ini'] - 0.05 <= s[2] < c['fim']:
                eventos.append([s[0], s[1], inicios[i] + s[2] - c['ini']])
    eventos.sort(key=lambda e: e[2])
    pico = montar.trilha(eventos, total + 0.6, f'{tmp}/jogo.wav') if eventos else 0
    g_jogo = (0.84 / max(pico, 1e-3)) * spec.get('vol_jogo', 0.42) if eventos else 0

    # pngs
    pedidos = [(html_fundo(spec['titulo']), f'{tmp}/fundo.png', False)]
    for f in falas:
        pedidos.append((html_legenda(f['legenda']), f"{tmp}/leg_{f['id']}.png", True))
    render_pngs(pedidos)

    # vídeo: cada corte com a pausa congelada, escalado para dentro da moldura
    ins = ['-loop', '1', '-framerate', str(FPS), '-i', f'{tmp}/fundo.png']
    fc = []; idx = 1; partes = []
    raws = {}
    ins_extra = []
    for c in cortes:
        if c['raw'] not in raws:
            raws[c['raw']] = idx; ins += ['-i', os.path.join(pasta, c['raw'] + 'raw.mp4')]; idx += 1
    for i, c in enumerate(cortes):
        r = raws[c['raw']]
        fc.append(f"[{r}:v]trim=start={c['ini']:.3f}:end={c['fim']:.3f},setpts=PTS-STARTPTS,fps={FPS},scale={GW}:{GH},setsar=1[c{i}]")
        partes.append(f'[c{i}]')
        sg = c.get('segura', 0)
        if sg > 0.04:
            png = f'{tmp}/ult_{i}.png'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f"{max(0, c['fim'] - 1 / FPS):.3f}", '-i',
                            os.path.join(pasta, c['raw'] + 'raw.mp4'), '-frames:v', '1', '-vf', f'scale={GW * 2}:{GH * 2}', png], check=True)
            nq = max(1, int(round(sg * FPS)))
            ins_extra.append(png)
            fc.append(f"[{{X{len(ins_extra) - 1}}}:v]zoompan=z='1+0.045*on/{nq}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nq}:s={GW}x{GH}:fps={FPS},setsar=1[h{i}]")
            partes.append(f'[h{i}]')
    for k, png in enumerate(ins_extra):
        ins += ['-i', png]
        fc = [x.replace('{X%d}' % k, str(idx)) for x in fc]; idx += 1
    fc.append(''.join(partes) + f"concat=n={len(partes)}:v=1:a=0[jogo]")
    fc.append(f"[0:v]trim=duration={total:.3f},setpts=PTS-STARTPTS[fd]")
    fc.append(f"[fd][jogo]overlay={GX}:{TOPO}:shortest=1[v0]")
    ult = '[v0]'
    for j, f in enumerate(falas):
        ins += ['-loop', '1', '-i', f"{tmp}/leg_{f['id']}.png"]
        a = ts[j]; b = min(ts[j] + f['dur'] + 0.35, ts[j + 1] if j + 1 < len(falas) else total)
        fc.append(f"[{idx}:v]format=rgba[l{j}]")
        fc.append(f"{ult}[l{j}]overlay=0:0:shortest=1:enable='between(t,{a:.3f},{b:.3f})'[w{j}]")
        ult = f'[w{j}]'; idx += 1
    fc.append(f"{ult}format=yuv420p[V1]")
    # áudio: narração + jogo com ducking
    na = []
    for j, f in enumerate(falas):
        ins += ['-i', f['arq']]
        ms = int(ts[j] * 1000)
        fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[n{j}]")
        na.append(f'[n{j}]'); idx += 1
    fc.append(''.join(na) + f"amix=inputs={len(na)}:normalize=0,apad,atrim=duration={total:.3f}[narr]")
    if eventos:
        ins += ['-i', f'{tmp}/jogo.wav']
        fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={g_jogo:.3f},apad,atrim=duration={total:.3f}[jg]")
        fc.append("[narr]asplit=2[narrA][narrB]")
        fc.append("[jg][narrB]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[jgd]")
        fc.append("[narrA][jgd]amix=inputs=2:normalize=0[A1]")
        idx += 1
    else:
        fc.append("[narr]anull[A1]")
    corpo = f'{tmp}/corpo.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[V1]', '-map', '[A1]',
                    '-t', f'{total:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-c:a', 'pcm_s16le', corpo], check=True)
    # cartão final com o "Bora pro jogo!"
    bora = spec.get('bora')
    dc = max(1.5, (dur(os.path.join(pasta, bora)) + 0.4) if bora else 1.5)
    ins2 = ['-i', corpo, '-loop', '1', '-framerate', str(FPS), '-i', spec.get('cartao', '/home/claude/grav/cartao.png')]
    fc2 = [f"[1:v]scale={W}:{H},setsar=1,format=yuv420p,trim=duration={dc:.3f},setpts=PTS-STARTPTS[vk]"]
    if bora:
        ins2 += ['-i', os.path.join(pasta, bora)]
        fc2.append(f"[2:a]aresample=44100,aformat=channel_layouts=stereo,adelay=150|150,apad,atrim=duration={dc:.3f}[ak]")
    else:
        fc2.append(f"anullsrc=r=44100:cl=stereo,atrim=duration={dc:.3f}[ak]")
    fc2.append("[0:v][0:a][vk][ak]concat=n=2:v=1:a=1[V][Ab]")
    fc2.append("[Ab]loudnorm=I=-14:TP=-1.5:LRA=11[A]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins2 + ['-filter_complex', ';'.join(fc2), '-map', '[V]', '-map', '[A]',
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', saida], check=True)
    return {'duracao': round(dur(saida), 2), 'falas': {f['id']: round(t, 2) for f, t in zip(falas, ts)},
            'pausas': [round(c.get('segura', 0), 2) for c in cortes]}


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    for vid in sys.argv[2:]:
        r = montar_video(specs[vid], '/home/claude/grav', f'/home/claude/grav/out2/{vid}.mp4', f'/tmp/m2_{vid}')
        print(vid, r)

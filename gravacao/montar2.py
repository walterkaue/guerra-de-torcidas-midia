"""Montagem narrada (lote A, 29/11; ajustada em 29/11 à noite pelo parecer do lote A).

Moldura com o título em amarelo e a legenda da fala em cima (nada cobre o jogo), o jogo inteiro embaixo, pausas
congeladas depois dos lances, som do jogo refeito por baixo da narração e cartão final.
Uso: python3 montar2.py specs_a.json <id> [<id> ...]

O que mudou no ajuste (tudo opcional no specs, com padrão):
- Moldura: faixa de 360 px (era 330), título em top 158 e legenda em top 230, para o título sair dos 150 px de cima;
  legenda entre x 120 e 960 e com as linhas equilibradas (sem palavra órfã).
- Pausa no balão: basta dividir o corte no quadro em que o balão está cheio (`fim` = esse instante, `segura` ~1.5) e
  seguir com outro corte que começa no mesmo instante. Quando o corte seguinte continua o mesmo bruto, o zoom da pausa
  vai e volta, para a imagem não dar salto na retomada.
- Quando uma fala precisa de mais tempo, a pausa que estica é a do último corte antes da fala seguinte (e a do último
  corte do vídeo, na última fala). Antes esticava a do corte em que a fala começava.
- `"recorte_topo": N` (px do bruto em 1080x1920): tira N px do alto da tela do jogo (ex.: o cabeçalho da Prova), para
  o que importa subir e sair dos 350 px de baixo.
- `"cama": "real"`: fundo de torcida gravado (torcida/torcida-t3.wav, Pixabay; escolhido pelo Kauê em 02/12, no lugar do ruído).
- `"cama": true`: (antigo, soa como chiado; não usar em vídeo novo) fundo baixo de torcida no vídeo inteiro (o mesmo ruído da "festa" do jogo, sustentado), para os
  modos sem som não ficarem em silêncio digital entre as falas.
- Cartão final de 2,5 s (era 1,5) e "Bora pro jogo!" 0,4 s depois de o cartão entrar; a última fala não é mais cortada.
"""
import json, math, os, subprocess, sys
from playwright.sync_api import sync_playwright
import montar

FPS = 30
W, H = 1080, 1920
TOPO = 360                       # altura da faixa de cima
ESC = (H - TOPO) / H             # escala do jogo
GW, GH = int(round(W * ESC / 2) * 2), H - TOPO
GX = (W - GW) // 2
BASE = 'http://localhost:5173'
PASTA = os.environ.get('GRAV', '/home/claude/grav')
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
.a {{ position: absolute; left: 120px; right: 120px; top: 158px; text-align: center; font-family: Anton; color: #e9c75a; font-size: 64px; line-height: 70px; white-space: nowrap; }}
</style></head><body><div class="t"><div class="a" id="a">{titulo}</div></div>
<script>const e=document.getElementById('a');let s=64;while(e.scrollWidth>e.clientWidth&&s>30){{s--;e.style.fontSize=s+'px';}}</script></body></html>"""


def html_legenda(txt):
    return f"""<html><head><style>{FONTES}
.l {{ position: absolute; left: 120px; right: 120px; top: 230px; height: 120px; display: flex; align-items: center; justify-content: center; text-align: center;
     font-family: Barlow; font-weight: 700; color: #f5f5f0; font-size: 50px; line-height: 58px; text-wrap: balance; }}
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


def lufs(arq):
    import re
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', arq, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])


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


def continua(cortes, i):
    """O corte seguinte retoma o mesmo bruto no instante em que este parou?"""
    return i + 1 < len(cortes) and cortes[i + 1]['raw'] == cortes[i]['raw'] and abs(cortes[i + 1]['ini'] - cortes[i]['fim']) < 1e-6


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
    for _ in range(60):
        inicios, total = linha_tempo(cortes)
        mexeu = False
        ts = [t_saida(f, cortes, inicios) for f in falas]
        for k in range(len(falas)):
            fim_k = ts[k] + falas[k]['dur'] + 0.12
            ultima = k + 1 == len(falas)
            limite = total if ultima else ts[k + 1]
            if fim_k > limite + 1e-6:
                ck = falas[k]['corte']
                if ultima:
                    alvo = len(cortes) - 1
                else:
                    prox = falas[k + 1]
                    if prox['corte'] == ck and 'apos' not in prox:
                        print(f"AVISO: fala {falas[k]['id']} encosta na {prox['id']} dentro do mesmo corte ({fim_k - limite:.2f}s)")
                        continue
                    # estica a pausa do último corte antes da fala seguinte
                    alvo = max(ck, prox['corte'] - 1) if 'apos' not in prox else prox['corte']
                cortes[alvo]['segura'] = cortes[alvo].get('segura', 0) + (fim_k - limite) + 0.05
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
    cama = None
    if spec.get('cama') == 'real':
        import torcida
        cama = f'{tmp}/cama.wav'
        torcida._laco(total + 0.6, cama)  # gravação real (02/12); o nivel_cama vale igual
    elif spec.get('cama'):
        cama = f'{tmp}/cama.wav'
        montar.trilha([['somCama', [total + 0.4], 0.02]], total + 0.6, cama)

    # recorte do alto do jogo (px do bruto em 1080x1920)
    rt = spec.get('recorte_topo', 0)
    gh = int(round(GH * (1920 - rt) / 1920 / 2) * 2)
    rec = f"crop=iw:ih*{(1920 - rt) / 1920:.6f}:0:ih*{rt / 1920:.6f}," if rt else ''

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
        fc.append(f"[{r}:v]trim=start={c['ini']:.3f}:end={c['fim']:.3f},setpts=PTS-STARTPTS,fps={FPS},{rec}scale={GW}:{gh}:flags=lanczos,format=yuv420p,setsar=1[c{i}]")
        partes.append(f'[c{i}]')
        sg = c.get('segura', 0)
        if sg > 0.04:
            png = f'{tmp}/ult_{i}.png'
            # o último quadro do trecho, pelo número (o mesmo que o trim acima entrega por último)
            nq_fim = max(0, math.ceil(c['fim'] * FPS - 1e-6) - 1)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(pasta, c['raw'] + 'raw.mp4'), '-frames:v', '1',
                            '-vf', f"select=eq(n\\,{nq_fim}),{rec}scale={GW * 2}:{gh * 2}:flags=lanczos", png], check=True)
            nq = max(1, int(round(sg * FPS)))
            ins_extra.append(png)
            # zoom lento; se o corte seguinte retoma a mesma cena, o zoom vai e volta (sem salto na retomada)
            z = f"1+0.03*sin(PI*on/{nq})" if continua(cortes, i) else f"1+0.045*on/{nq}"
            fc.append(f"[{{X{len(ins_extra) - 1}}}:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nq}:s={GW}x{gh}:fps={FPS},format=yuv420p,setsar=1[h{i}]")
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
    # áudio: narração + jogo (e a cama) com ducking
    na = []
    for j, f in enumerate(falas):
        ins += ['-i', f['arq']]
        ms = int(ts[j] * 1000)
        fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[n{j}]")
        na.append(f'[n{j}]'); idx += 1
    fc.append(''.join(na) + f"amix=inputs={len(na)}:normalize=0,apad,atrim=duration={total:.3f}[narr]")
    fundo_a = []
    if eventos:
        ins += ['-i', f'{tmp}/jogo.wav']
        fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={g_jogo:.3f},apad,atrim=duration={total:.3f}[jg0]")
        fundo_a.append('[jg0]'); idx += 1
    if cama:
        ins += ['-i', cama]
        g_cama = 10 ** ((spec.get('nivel_cama', -42.5) - lufs(cama)) / 20)   # a cama fica ~24 dB abaixo da voz antes do ajuste final de volume
        fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,volume={g_cama:.4f},afade=t=in:d=0.3,apad,atrim=duration={total:.3f}[cm0]")
        fundo_a.append('[cm0]'); idx += 1
    if fundo_a:
        if len(fundo_a) > 1: fc.append(''.join(fundo_a) + f"amix=inputs={len(fundo_a)}:normalize=0[jg]")
        else: fc.append(f"{fundo_a[0]}anull[jg]")
        fc.append("[narr]asplit=2[narrA][narrB]")
        fc.append("[jg][narrB]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[jgd]")
        fc.append("[narrA][jgd]amix=inputs=2:normalize=0[A1]")
    else:
        fc.append("[narr]anull[A1]")
    corpo = f'{tmp}/corpo.mkv'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[V1]', '-map', '[A1]',
                    '-t', f'{total:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p',
                    '-c:a', 'pcm_s16le', corpo], check=True)
    # cartão final com o "Bora pro jogo!"
    bora = spec.get('bora')
    respiro = spec.get('respiro', 0.4)
    dc = max(spec.get('cartao_dur', 2.5), (dur(os.path.join(pasta, bora)) + respiro + 0.4) if bora else 0)
    ins2 = ['-i', corpo, '-loop', '1', '-framerate', str(FPS), '-i', spec.get('cartao', os.path.join(pasta, 'cartao.png'))]
    fc2 = [f"[1:v]scale={W}:{H},setsar=1,format=yuv420p,trim=duration={dc:.3f},setpts=PTS-STARTPTS[vk]"]
    if bora:
        ins2 += ['-i', os.path.join(pasta, bora)]
        ms = int(respiro * 1000)
        fc2.append(f"[2:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms},apad,atrim=duration={dc:.3f}[ak]")
    else:
        fc2.append(f"anullsrc=r=44100:cl=stereo,atrim=duration={dc:.3f}[ak]")
    fc2.append("[0:v][0:a][vk][ak]concat=n=2:v=1:a=1[V][Ab]")
    fc2.append("[Ab]loudnorm=I=-14:TP=-1.5:LRA=11[A]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins2 + ['-filter_complex', ';'.join(fc2), '-map', '[V]', '-map', '[A]',
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', saida], check=True)
    return {'duracao': round(dur(saida), 2), 'corpo': round(total, 2), 'falas': {f['id']: [round(t, 2), round(t + f['dur'], 2)] for f, t in zip(falas, ts)},
            'cortes': [[round(a, 2), round(a + c['fim'] - c['ini'], 2), round(c.get('segura', 0), 2)] for a, c in zip(inicios, cortes)]}


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    os.makedirs(f'{PASTA}/out2', exist_ok=True)
    for vid in sys.argv[2:]:
        r = montar_video(specs[vid], PASTA, f'{PASTA}/out2/{vid}.mp4', f'/tmp/m2_{vid}')
        print(vid, json.dumps(r, ensure_ascii=False))

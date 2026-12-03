"""Montagem do vídeo longo horizontal do YouTube (L1, 03/12/2026): 1920x1080, o jogo em pé no centro e a rota A (telão)
nos lados, escolhida pelo Kauê em 01/12, 08h45 (claude/plano-redes-2026-12-01.md, seção 2-C).

- Fundo "Meio-Campo" (gramado em faixas verticais #0e4625/#0b3d1f, o círculo central em papel #f4f1e8) e duas placas de
  estádio: à esquerda os capítulos (os modos), com o atual aceso; à direita os pontos do lance que está na tela, como o
  jogo os mostra (`painel`: {"n": "+12", "t": "NO ÂNGULO"}). Sem `painel`, a placa da direita mostra "GRÁTIS / SEM BAIXAR / SEM CADASTRO" e "link na descrição".
  Poucas palavras e letra grande: quase todo mundo vê pelo celular. Só número que o jogo mostra de verdade.
- O jogo (brutos 1080x1920 ou 894x1590) entra em 608x1080 no centro (x 656). Pausas congeladas (`segura`) com zoom leve,
  como no montar_sv.py.
- Narração só na abertura e no começo de cada capítulo (`nar` do bloco: `legenda` e, se houver, `audio`). Sem `audio`,
  o tempo da fala é estimado (~15 caracteres por segundo) e a fala entra na tela, numa faixa embaixo (`"falas_na_tela": false` tira).
  Quando a fala não cabe no bloco, a última pausa do bloco estica. O som do jogo abaixa debaixo da voz (sidechain).
- Fundo de torcida: `"cama": "real"` (torcida/torcida-t3.wav, regra 3) a `nivel_cama` LUFS antes do volume final
  (padrão -40, ~26 dB abaixo da voz); `"cama": false`, sem fundo.
- Volume final -14 LUFS, pico -1,5 dBTP, 48 kHz; cor convertida para a matriz 709 e etiquetada (regra 12).
- Cartão final 16:9 com a marca, "BORA PRO JOGO!" e "link na descrição" (sem a palavra "aposta" e sem o endereço na tela:
  revisão crítica de 03/12, regra 3 e 11 do prompts-prontos); `cartao_dur` no specs (no L1, 1,5 s).
- Também grava `<saida>.srt` (legendas das falas, para subir no YouTube Studio) e `<saida>.capitulos.txt`
  (os tempos dos capítulos para a descrição: o 1º precisa ser 0:00).

Formato do specs (ver specs_longo.json):
{"titulo": "...", "capitulos": ["PÊNALTIS", ...], "cama": "real", "sons_extra": {"raw": [[som, args, t]]},
 "blocos": [{"cap": null | i, "nome": "Abertura", "nar": {"id": "l1a", "legenda": "...", "audio": "nar/l1a.wav"},
             "cortes": [{"raw": "b7", "ini": 1.9, "fim": 3.25, "segura": 1.0, "painel": {"n": "+12", "t": "NO ÂNGULO"}}]}]}
Uso: GRAV=~/grav python3 montar_longo.py specs_longo.json l1   (sai em $GRAV/out_longo/l1.mp4)
"""
import json, math, os, subprocess, sys
from playwright.sync_api import sync_playwright
import montar

FPS = 30
W, H = 1920, 1080
GW, GH = 608, 1080
GX = (W - GW) // 2
BASE = 'http://localhost:5173'
PASTA = os.environ.get('GRAV', '/home/claude/grav')
COR709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
VF709 = 'scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p'
FONTES = f"""
@font-face {{ font-family: Anton; src: url({BASE}/fontes/anton.woff2); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({BASE}/fontes/barlow-700.woff2); }}
@font-face {{ font-family: BarlowC; font-weight: 700; src: url({BASE}/fontes/barlow-condensed-700.woff2); }}
html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; }}
* {{ box-sizing: border-box; }}
"""
CAMPO = f"""body {{ background: repeating-linear-gradient(90deg, #0e4625 0 120px, #0b3d1f 120px 240px); }}
.circ {{ position: absolute; left: {W // 2 - 430}px; top: {H // 2 - 430}px; width: 860px; height: 860px; border-radius: 50%; border: 10px solid #f4f1e8; opacity: .85; }}
.linha {{ position: absolute; left: {W // 2 - 5}px; top: 0; width: 10px; height: {H}px; background: #f4f1e8; opacity: .85; }}
.placa {{ position: absolute; top: 96px; height: 888px; width: 560px; background: rgba(10,19,14,.94); border: 6px solid #e9c75a; border-radius: 22px;
         box-shadow: 0 16px 40px rgba(0,0,0,.45); padding: 34px 36px; }}
.marca {{ display: flex; align-items: center; gap: 14px; font-family: BarlowC; color: #f4f1e8; font-size: 34px; letter-spacing: 2px; }}
.marca svg {{ width: 56px; height: 56px; border-radius: 12px; }}
"""


def _marca():
    return open('/home/claude/jogo/public/marca.svg').read()


def html_fundo(capitulos, atual, painel, titulo):
    itens = []
    for i, c in enumerate(capitulos):
        cl = 'cap on' if i == atual else ('cap feito' if atual is not None and i < atual else 'cap')
        itens.append(f'<div class="{cl}">{c}</div>')
    if painel == 'valendo':
        dir_ = '<div class="rot">NO LANCE</div><div class="val">VALENDO</div>'
    elif painel:
        dir_ = (f'<div class="rot">NO LANCE</div><div class="num" id="n">{painel["n"]}</div>'
                f'<div class="txt">{painel.get("t", "")}</div>')
    else:
        dir_ = ('<div class="rot">JOGA NO NAVEGADOR</div><div class="cta">GRÁTIS<br>SEM BAIXAR<br>SEM CADASTRO</div>'
                '<div class="end">link na descrição</div>')
    return f"""<html><head><style>{FONTES}{CAMPO}
.esq {{ left: 48px; transform: rotate(-1.5deg); }}
.dir {{ right: 48px; transform: rotate(1.5deg); display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }}
.tit {{ font-family: Anton; color: #e9c75a; font-size: 60px; line-height: 66px; margin: 22px 0 18px; }}
.cap {{ font-family: Anton; color: #6f8f7c; font-size: 50px; line-height: 64px; padding: 4px 18px; margin: 4px 0; border-radius: 10px; white-space: nowrap; }}
.cap.feito {{ color: #b9c9be; }}
.cap.on {{ background: #e9c75a; color: #0a130e; transform: skewX(-6deg); }}
.rot {{ font-family: BarlowC; color: #b9c9be; font-size: 44px; letter-spacing: 3px; }}
.num {{ font-family: Anton; color: #e9c75a; font-size: 300px; line-height: 320px; margin: 10px 0; white-space: nowrap; }}
.txt {{ font-family: Anton; color: #f4f1e8; font-size: 76px; line-height: 84px; }}
.val {{ font-family: Anton; color: #f4f1e8; font-size: 110px; line-height: 130px; margin-top: 30px; transform: rotate(-4deg); }}
.cta {{ font-family: Anton; color: #e9c75a; font-size: 104px; line-height: 118px; margin: 28px 0; }}
.end {{ font-family: Barlow; font-weight: 700; color: #f4f1e8; font-size: 34px; }}
</style></head><body><div class="circ"></div><div class="linha"></div>
<div class="placa esq"><div class="marca">{_marca()}GUERRA DE TORCIDAS</div><div class="tit">{titulo}</div>{''.join(itens)}</div>
<div class="placa dir">{dir_}</div>
<script>const n=document.getElementById('n');if(n){{let s=300;while(n.scrollWidth>480&&s>120){{s-=6;n.style.fontSize=s+'px';n.style.lineHeight=(s+20)+'px';}}}}</script>
</body></html>"""


def html_cartao():
    return f"""<html><head><style>{FONTES}{CAMPO}
.c {{ position: absolute; left: {W // 2 - 520}px; top: 170px; width: 1040px; height: 740px; background: rgba(10,19,14,.95); border: 8px solid #e9c75a;
     border-radius: 26px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }}
.c svg {{ width: 150px; height: 150px; border-radius: 26px; }}
.b {{ font-family: Anton; color: #e9c75a; font-size: 150px; line-height: 170px; margin-top: 24px; }}
.e {{ font-family: Barlow; font-weight: 700; color: #f4f1e8; font-size: 52px; margin-top: 8px; }}
.s {{ font-family: BarlowC; color: #b9c9be; font-size: 40px; letter-spacing: 2px; margin-top: 18px; }}
</style></head><body><div class="circ"></div><div class="linha"></div>
<div class="c">{_marca()}<div class="b">BORA PRO JOGO!</div><div class="e">link na descrição</div>
<div class="s">GRÁTIS · NO NAVEGADOR · SEM CADASTRO</div></div></body></html>"""


def html_faixa(txt):
    return f"""<html><head><style>{FONTES}
html, body {{ background: transparent; }}
.f {{ position: absolute; left: 220px; right: 220px; bottom: 34px; background: rgba(10,19,14,.92); border-top: 6px solid #e9c75a; border-radius: 14px;
     padding: 18px 34px; text-align: center; font-family: Barlow; font-weight: 700; color: #f4f1e8; font-size: 50px; line-height: 60px; text-wrap: balance; }}
</style></head><body><div class="f">{txt}</div></body></html>"""


def render(pedidos, transp=False):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': W, 'height': H})
        pg.goto(BASE + '/sobre/')
        for html, saida in pedidos:
            pg.set_content(html); pg.wait_for_timeout(350)
            pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(150)
            pg.screenshot(path=saida, omit_background=transp)
        b.close()


def dur(arq):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', arq]).decode())


def lufs(arq):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', arq, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    linhas = [l for l in r.splitlines() if l.strip().startswith('I:')]
    return float(linhas[-1].split()[1])


def tc(t):
    m, s = divmod(int(t), 60)
    return f'{m}:{s:02d}'


def srt_t(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'


def montar_video(spec, pasta, saida, tmp):
    os.makedirs(tmp, exist_ok=True)
    blocos = [dict(b, cortes=[dict(c) for c in b['cortes']]) for b in spec['blocos']]
    # duração das falas e estica a última pausa do bloco quando a fala não cabe
    for b in blocos:
        n = b.get('nar')
        if not n: continue
        n['arq'] = os.path.join(pasta, n['audio']) if n.get('audio') and os.path.exists(os.path.join(pasta, n['audio'])) else None
        n['dur'] = dur(n['arq']) if n['arq'] else max(1.5, len(n['legenda']) / 15)
        tot = sum(c['fim'] - c['ini'] + c.get('segura', 0) for c in b['cortes'])
        precisa = n.get('em', 0.25) + n['dur'] + 0.5
        if tot < precisa:
            b['cortes'][-1]['segura'] = b['cortes'][-1].get('segura', 0) + precisa - tot
    cortes = []; inicio_bloco = []; t = 0.0
    for bi, b in enumerate(blocos):
        inicio_bloco.append(t)
        for c in b['cortes']:
            c['bloco'] = bi; c['t0'] = t
            # tudo em quadros inteiros, para os tempos da fala e do som baterem com os trechos juntados
            c['fim'] = c['ini'] + round((c['fim'] - c['ini']) * FPS) / FPS
            c['segura'] = round(c.get('segura', 0) * FPS) / FPS
            c['dur'] = c['fim'] - c['ini'] + c['segura']
            cortes.append(c); t += c['dur']
    total = t
    dc = spec.get('cartao_dur', 2.5)
    total_av = total + dc

    # imagens: um fundo por estado (capítulo, painel), e o cartão final
    pedidos = []; fundos = {}
    for c in cortes:
        b = blocos[c['bloco']]
        chave = json.dumps([b.get('cap'), c.get('painel')], ensure_ascii=False, sort_keys=True)
        if chave not in fundos:
            fundos[chave] = f'{tmp}/fundo_{len(fundos)}.png'
            pedidos.append((html_fundo(spec['capitulos'], b.get('cap'), c.get('painel'), spec.get('titulo', 'TODOS OS MODOS')), fundos[chave]))
        c['fundo'] = fundos[chave]
        if c.get('painel'):
            # o número só entra na hora do lance (som de rede, defesa ou barreira); antes, "VALENDO"
            chave_v = json.dumps([b.get('cap'), 'valendo'])
            if chave_v not in fundos:
                fundos[chave_v] = f'{tmp}/fundo_{len(fundos)}.png'
                pedidos.append((html_fundo(spec['capitulos'], b.get('cap'), 'valendo', spec.get('titulo', 'TODOS OS MODOS')), fundos[chave_v]))
            c['fundo_antes'] = fundos[chave_v]
            em = c['painel'].get('em')
            if em is None:
                d = json.load(open(os.path.join(pasta, c['raw'] + 'raw.mp4.json')))
                ev = [x[2] for x in (d.get('sons') or []) if x[0] in ('somRede', 'somDefesa', 'somBarreira') and c['ini'] <= x[2] <= c['fim'] + 0.05]
                em = ev[-1] if ev else c['ini']
            c['painel_t'] = max(0.0, em - c['ini'])
    pedidos.append((html_cartao(), f'{tmp}/cartao.png'))
    render(pedidos)

    # vídeo: um trecho por corte (fundo da rota A + o jogo no centro), depois juntados sem recodificar
    # (um filtro só com todos os cortes estourou a memória do contêiner em 03/12)
    lista = []
    for i, c in enumerate(cortes):
        raw = os.path.join(pasta, c['raw'] + 'raw.mp4')
        ins = ['-loop', '1', '-framerate', str(FPS), '-t', f"{c['dur']:.3f}", '-i', c['fundo'],
               '-ss', f"{c['ini']:.3f}", '-t', f"{c['fim'] - c['ini']:.3f}", '-i', raw]
        fc = [f"[1:v]fps={FPS},scale={GW}:{GH}:flags=lanczos,format=yuv420p,setsar=1[g0]"]
        partes = '[g0]'
        sg = c.get('segura', 0)
        if sg > 0.04:
            png = f'{tmp}/ult_{i}.png'
            nq_fim = max(0, math.ceil(c['fim'] * FPS - 1e-6) - 1)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-frames:v', '1',
                            '-vf', f"select=eq(n\\,{nq_fim}),scale={GW * 2}:{GH * 2}:flags=lanczos", png], check=True)
            nq = max(1, int(round(sg * FPS)))
            ins += ['-i', png]
            seg = i + 1 < len(cortes) and cortes[i + 1]['raw'] == c['raw'] and abs(cortes[i + 1]['ini'] - c['fim']) < 0.05
            z = f"1+0.03*sin(PI*on/{nq})" if seg else f"1+0.045*on/{nq}"
            fc.append(f"[2:v]zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nq}:s={GW}x{GH}:fps={FPS},format=yuv420p,setsar=1[g1]")
            fc.append("[g0][g1]concat=n=2:v=1:a=0[g]"); partes = '[g]'
        if c.get('fundo_antes') and c['painel_t'] > 0.02:
            k = len([x for x in ins if x == '-i'])
            ins += ['-loop', '1', '-framerate', str(FPS), '-t', f"{c['dur']:.3f}", '-i', c['fundo_antes']]
            fc.append(f"[0:v]format=yuv420p,setsar=1[fp];[{k}:v]format=yuv420p,setsar=1[fa];"
                      f"[fp][fa]overlay=0:0:enable='lt(t,{c['painel_t']:.3f})'[fd0]")
        else:
            fc.append("[0:v]format=yuv420p,setsar=1[fd0]")
        fc.append(f"[fd0]{partes}overlay={GX}:0:eof_action=repeat,format=yuv420p[v]")
        parte = f'{tmp}/parte_{i:03d}.mkv'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-t', f"{c['dur']:.3f}",
                        '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', parte], check=True)
        lista.append(f"file '{parte}'")
    open(f'{tmp}/partes.txt', 'w').write('\n'.join(lista) + '\n')
    corpo = f'{tmp}/corpo.mkv'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/partes.txt', '-c', 'copy', corpo], check=True)
    total = dur(corpo); total_av = total + dc

    # som do jogo
    eventos = []
    for c in cortes:
        d = json.load(open(os.path.join(pasta, c['raw'] + 'raw.mp4.json')))
        sons = list(d.get('sons') or []) + [list(x) for x in spec.get('sons_extra', {}).get(c['raw'], [])]
        for s in sons:
            if s[0] in spec.get('sem_sons', []): continue
            if c['ini'] - 0.05 <= s[2] < c['fim']:
                eventos.append([s[0], s[1], c['t0'] + s[2] - c['ini']])
    eventos.sort(key=lambda e: e[2])
    pico = montar.trilha(eventos, total_av + 0.6, f'{tmp}/jogo.wav') if eventos else 0
    g_jogo = (0.84 / max(pico, 1e-3)) * spec.get('vol_jogo', 0.42) if eventos else 0

    falas = []
    for bi, b in enumerate(blocos):
        n = b.get('nar')
        if n: falas.append(dict(n, t=inicio_bloco[bi] + n.get('em', 0.25)))
    ins2 = ['-i', corpo, '-loop', '1', '-framerate', str(FPS), '-i', f'{tmp}/cartao.png']
    fc2 = [f"[1:v]setsar=1,format=yuv420p,trim=duration={dc:.3f},setpts=PTS-STARTPTS[vk]", "[0:v][vk]concat=n=2:v=1:a=0[Vc0]"]
    k = 2
    # sem o áudio da fala (vídeo sem voz), a fala vai para a tela: uma faixa embaixo, só enquanto ela "duraria"
    sem_audio = [f for f in falas if not f['arq']]
    if sem_audio and spec.get('falas_na_tela', True):
        render([(html_faixa(f['legenda']), f"{tmp}/faixa_{f['id']}.png") for f in sem_audio], transp=True)
        ult = '[Vc0]'
        for j, f in enumerate(sem_audio):
            ins2 += ['-loop', '1', '-framerate', str(FPS), '-i', f"{tmp}/faixa_{f['id']}.png"]
            fc2.append(f"[{k}:v]format=rgba[fx{j}]")
            fc2.append(f"{ult}[fx{j}]overlay=0:0:shortest=1:enable='between(t,{f['t']:.3f},{f['t'] + f['dur'] + 0.4:.3f})'[vf{j}]")
            ult = f'[vf{j}]'; k += 1
        fc2.append(f"{ult}{VF709}[V]")
    else:
        fc2.append(f"[Vc0]{VF709}[V]")
    na = []
    for j, f in enumerate(falas):
        if not f['arq']: continue
        ins2 += ['-i', f['arq']]; ms = int(f['t'] * 1000)
        fc2.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[n{j}]"); na.append(f'[n{j}]'); k += 1
    fundo_a = []
    if eventos:
        ins2 += ['-i', f'{tmp}/jogo.wav']
        fc2.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g_jogo:.3f},apad,atrim=duration={total_av:.3f}[jg0]")
        fundo_a.append('[jg0]'); k += 1
    if spec.get('cama') == 'real':
        import torcida
        torcida._confere()
        cama = f'{tmp}/cama.wav'; torcida._laco(total_av + 0.6, cama)
        g_cama = 10 ** ((spec.get('nivel_cama', -40.0) - lufs(cama)) / 20)
        ins2 += ['-i', cama]
        fc2.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g_cama:.4f},afade=t=in:d=0.5,"
                   f"afade=t=out:st={total_av - 1.2:.3f}:d=1.2,apad,atrim=duration={total_av:.3f}[cm0]")
        fundo_a.append('[cm0]'); k += 1
    if not fundo_a:
        fc2.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={total_av:.3f}[jg]"); fundo_a = ['[jg]']
    elif len(fundo_a) > 1:
        fc2.append(''.join(fundo_a) + "amix=inputs=%d:normalize=0[jg]" % len(fundo_a))
    else:
        fc2.append(f"{fundo_a[0]}anull[jg]")
    if na:
        fc2.append(''.join(na) + f"amix=inputs={len(na)}:normalize=0,apad,atrim=duration={total_av:.3f}[narr]")
        fc2.append("[narr]asplit=2[narrA][narrB]")
        fc2.append("[jg][narrB]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[jgd]")
        fc2.append("[narrA][jgd]amix=inputs=2:normalize=0[Ab]")
    else:
        fc2.append("[jg]anull[Ab]")
    fc2.append("[Ab]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.79:level=false:attack=2:release=60[A]")  # o loudnorm de uma passada deixou passar pico de +1,1 dB no L1 (03/12)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins2 + ['-filter_complex', ';'.join(fc2), '-map', '[V]', '-map', '[A]',
                    '-t', f'{total_av:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-profile:v', 'high'] + COR709 + ['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', saida], check=True)

    # legendas (.srt) e capítulos da descrição
    linhas = []
    for j, f in enumerate(falas, 1):
        linhas.append(f"{j}\n{srt_t(f['t'])} --> {srt_t(f['t'] + f['dur'] + 0.2)}\n{f['legenda']}\n")
    open(saida.rsplit('.', 1)[0] + '.srt', 'w').write('\n'.join(linhas))
    caps = [f"{tc(inicio_bloco[bi])} {b.get('nome', '')}" for bi, b in enumerate(blocos) if b.get('nome')]
    open(saida.rsplit('.', 1)[0] + '.capitulos.txt', 'w').write('\n'.join(caps) + '\n')
    return {'duracao': round(dur(saida), 2), 'corpo': round(total, 2), 'sem_voz': [f['id'] for f in falas if not f['arq']],
            'capitulos': caps, 'falas': {f['id']: [round(f['t'], 2), round(f['t'] + f['dur'], 2)] for f in falas}}


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    os.makedirs(f'{PASTA}/out_longo', exist_ok=True)
    for vid in sys.argv[2:]:
        r = montar_video(specs[vid], PASTA, f'{PASTA}/out_longo/{vid}.mp4', f'/tmp/ml_{vid}')
        print(vid, json.dumps(r, ensure_ascii=False))

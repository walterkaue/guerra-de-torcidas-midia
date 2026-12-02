"""Montagem dos vídeos SEM VOZ (REDES-SEM-VOZ, 01/12/2026): só o som do jogo, o fundo de torcida e a legenda da fala na tela.

Mesma moldura do montar2.py (título em amarelo e legenda em cima, o jogo inteiro embaixo, pausa congelada no balão,
cartão final de 2,5 s), com estas diferenças:
- `falas` sem `audio`: cada uma tem `legenda` e, opcional, `dur` (segundos na tela; padrão pelo tamanho do texto,
  ~14 caracteres por segundo, entre 1,4 e 3,2 s). As pausas esticam sozinhas para a leitura caber, como no montar2.
- `placa`: {"l1": "23/11/2019", "l2": "LIMA · ACRÉSCIMOS DO 2º TEMPO", "a": 0, "b": 2.0, "top": 1080} desenha a placa de época
  (série "Lembra desse?") sobre o jogo, entre `a` e `b` segundos da saída.
- Sem "Bora pro jogo!" falado (é voz do ElevenLabs): o cartão final fica com o fundo de torcida, que segue do vídeo.
- Áudio: som do jogo (`vol_jogo`, padrão 0.8 do pico) + cama `cama_rel` dB abaixo do som do jogo (padrão -21),
  volume final em -14 LUFS (ganho + limitador, medido), pico abaixo de -1.5 dBFS, 48 kHz (regra 12).
  Com 1 só som de jogo no vídeo, use `fundo_alvo` (ex.: -33): o ganho acerta o fundo de torcida, não o integrado (02/12).
  `"cama": "real"` usa a gravação de torcida (torcida/torcida-t3.wav, escolhida pelo Kauê em 02/12) a ~-28 LUFS M
  por baixo (`torcida_alvo`); `"cama": false` tira o fundo de torcida (02/12: o ruído filtrado soa como chiado); sem nenhum som de jogo o vídeo sai
  mudo, e com som de jogo o ganho põe o pico momentâneo em `pico_alvo` (padrão -9,5 LUFS M).
- `cor709` (padrão true): converte da matriz 601 (a que o ffmpeg usa sem instrução) para a 709 e etiqueta
  (bt709/tv), pela regra 12 do prompts-prontos (teste em 01/12; ver LEIA.md, item 21).
Uso: GRAV=~/grav python3 montar_sv.py specs_sv.json r1-ig [r1-tt ...]  (sai em $GRAV/out_sv/<id>.mp4)
"""
import json, math, os, re, subprocess, sys
import montar
from montar2 import (FPS, W, H, TOPO, GW, GH, GX, FONTES, BASE, html_fundo, html_legenda, render_pngs, dur, lufs,
                     linha_tempo, t_saida, continua)

PASTA = os.environ.get('GRAV', '/home/claude/grav')
COR709 = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
VF709 = 'scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p'


def html_placa(l1, l2, top=1080):
    return f"""<html><head><style>{FONTES}
.p {{ position: absolute; left: 50%; top: {top}px; transform: translateX(-50%) rotate(-2deg); background: #0a130e; border: 6px solid #e9c75a;
     border-radius: 14px; padding: 22px 44px 26px; text-align: center; box-shadow: 0 10px 30px rgba(0,0,0,.45); white-space: nowrap; }}
.a {{ font-family: Anton; color: #e9c75a; font-size: 92px; line-height: 100px; letter-spacing: 2px; }}
.b {{ font-family: Barlow; font-weight: 700; color: #f5f5f0; font-size: 44px; line-height: 54px; margin-top: 6px; }}
</style></head><body><div class="p" id="p"><div class="a">{l1}</div><div class="b" id="b">{l2}</div></div>
<script>const p=document.getElementById('p'),b=document.getElementById('b');let s=44;while(p.getBoundingClientRect().width>820&&s>26){{s--;b.style.fontSize=s+'px';b.style.lineHeight=(s+10)+'px';}}</script></body></html>"""


def dur_leitura(txt):
    return max(1.4, min(3.2, 0.5 + len(txt) / 14))


def loudnorm2(entrada, saida, alvo=-14.0):
    """Volume em -14 LUFS e pico abaixo de -1.5 dBFS, 48 kHz; vídeo copiado. Sem voz, os picos do som do jogo (rede, festa)
    seguravam o loudnorm linear em ~-16,5: aqui é ganho + limitador rápido, medido e corrigido em até 5 rodadas."""
    atual = entrada; ganho = 0.0
    for k in range(5):
        i = lufs(atual)
        if abs(i - alvo) < 0.25 and k: break
        ganho += alvo - i + (0.2 if k == 0 else 0)
        atual = entrada.rsplit('.', 1)[0] + f'_g{k}.mov'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', entrada, '-af',
                        f'volume={ganho:.2f}dB,alimiter=limit=0.79:attack=3:release=50:level=false', '-c:v', 'copy', '-c:a', 'pcm_s24le', atual], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', atual, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-movflags', '+faststart', saida], check=True)
    return ganho


def fundo_mediana(arq):
    """Mediana do volume momentâneo (LUFS M) do vídeo, sem os trechos mudos: é o nível do fundo de torcida."""
    o = subprocess.run(['ffmpeg', '-nostats', '-i', arq, '-af', 'ebur128=metadata=1,ametadata=print:key=lavfi.r128.M', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    v = sorted(float(x) for x in re.findall(r'r128\.M=(-?[\d.]+)', o) if float(x) > -70)
    return v[len(v) // 2]


def pico_m(arq):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', arq, '-af', 'ebur128=metadata=1,ametadata=print:key=lavfi.r128.M', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return max(float(x) for x in re.findall(r'r128\.M=(-?[\d.]+)', o))


def por_fundo(entrada, saida, alvo=-33.0, medida='fundo'):
    """Para vídeo com 1 só som de jogo (Casa e vestiário com 1 festa, como jogar): o -14 integrado mediria quase só o fundo
    e o subiria inteiro (02/12: fundo a -16 contra -33 dos aprovados). Aqui o ganho põe a mediana do fundo em `alvo`,
    com o mesmo limitador; o integrado fica abaixo de -14, de propósito."""
    atual = entrada; ganho = 0.0
    for k in range(4):
        f = fundo_mediana(atual) if medida == 'fundo' else pico_m(atual)
        if abs(f - alvo) < 0.5 and k: break
        ganho += alvo - f
        atual = entrada.rsplit('.', 1)[0] + f'_f{k}.mov'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', entrada, '-af',
                        f'volume={ganho:.2f}dB,alimiter=limit=0.79:attack=3:release=50:level=false', '-c:v', 'copy', '-c:a', 'pcm_s24le', atual], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', atual, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-movflags', '+faststart', saida], check=True)
    return ganho


def montar_video(spec, pasta, saida, tmp):
    os.makedirs(tmp, exist_ok=True)
    cortes = [dict(c) for c in spec['cortes']]
    falas = [dict(f) for f in spec['falas']]
    for f in falas:
        f['dur'] = f.get('dur', dur_leitura(f['legenda']))
    # estica as pausas para a leitura caber (mesma regra do montar2)
    for _ in range(80):
        inicios, total = linha_tempo(cortes)
        mexeu = False
        ts = [t_saida(f, cortes, inicios) for f in falas]
        for k in range(len(falas)):
            fim_k = ts[k] + falas[k]['dur'] + 0.15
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
                    alvo = max(ck, prox['corte'] - 1) if 'apos' not in prox else prox['corte']
                cortes[alvo]['segura'] = cortes[alvo].get('segura', 0) + (fim_k - limite) + 0.05
                mexeu = True; break
        if not mexeu: break
    inicios, total = linha_tempo(cortes)
    ts = [t_saida(f, cortes, inicios) for f in falas]
    dc = spec.get('cartao_dur', 2.5)
    total_av = total + dc

    # som do jogo
    eventos = []
    for i, c in enumerate(cortes):
        d = json.load(open(os.path.join(pasta, c['raw'] + 'raw.mp4.json')))
        sons = list(d.get('sons') or []) + [list(x) for x in spec.get('sons_extra', {}).get(c['raw'], [])]
        for s in sons:
            if s[0] in spec.get('sem_sons', []): continue
            if c['ini'] - 0.05 <= s[2] < c['fim']:
                eventos.append([s[0], s[1], inicios[i] + s[2] - c['ini']])
    eventos += [list(x) for x in spec.get('sons_saida', [])]
    eventos.sort(key=lambda e: e[2])
    pico = montar.trilha(eventos, total_av + 0.6, f'{tmp}/jogo.wav') if eventos else 0
    g_jogo = (0.84 / max(pico, 1e-3)) * spec.get('vol_jogo', 0.8) if eventos else 0
    cama = f'{tmp}/cama.wav'
    montar.trilha([['somCama', [total_av + 0.4], 0.02]], total_av + 0.6, cama)

    rt = spec.get('recorte_topo', 0)
    gh = int(round(GH * (1920 - rt) / 1920 / 2) * 2)
    rec = f"crop=iw:ih*{(1920 - rt) / 1920:.6f}:0:ih*{rt / 1920:.6f}," if rt else ''

    pedidos = [(html_fundo(spec['titulo']), f'{tmp}/fundo.png', False)]
    for f in falas:
        pedidos.append((html_legenda(f['legenda']), f"{tmp}/leg_{f['id']}.png", True))
    placa = spec.get('placa')
    if placa:
        pedidos.append((html_placa(placa['l1'], placa['l2'], placa.get('top', 1080)), f'{tmp}/placa.png', True))
    render_pngs(pedidos)

    ins = ['-loop', '1', '-framerate', str(FPS), '-i', f'{tmp}/fundo.png']
    fc = []; idx = 1; partes = []; raws = {}; ins_extra = []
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
            nq_fim = max(0, math.ceil(c['fim'] * FPS - 1e-6) - 1)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(pasta, c['raw'] + 'raw.mp4'), '-frames:v', '1',
                            '-vf', f"select=eq(n\\,{nq_fim}),{rec}scale={GW * 2}:{gh * 2}:flags=lanczos", png], check=True)
            nq = max(1, int(round(sg * FPS)))
            ins_extra.append(png)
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
        a = ts[j]; b = min(ts[j] + f['dur'] + 0.25, ts[j + 1] if j + 1 < len(falas) else total)
        fc.append(f"[{idx}:v]format=rgba[l{j}]")
        fc.append(f"{ult}[l{j}]overlay=0:0:shortest=1:enable='between(t,{a:.3f},{b:.3f})'[w{j}]")
        ult = f'[w{j}]'; idx += 1
    if placa:
        ins += ['-loop', '1', '-i', f'{tmp}/placa.png']
        fc.append(f"[{idx}:v]format=rgba[pl]")
        fc.append(f"{ult}[pl]overlay=0:0:shortest=1:enable='between(t,{placa.get('a', 0):.3f},{placa.get('b', 2.0):.3f})'[wp]")
        ult = '[wp]'; idx += 1
    fc.append(f"{ult}format=yuv420p[V1]")
    corpo = f'{tmp}/corpo.mkv'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[V1]', '-t', f'{total:.3f}',
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', corpo], check=True)
    # vídeo inteiro (corpo + cartão) e o áudio (jogo + cama) por cima
    # a cama fica `cama_rel` dB abaixo do som do jogo (padrão -21), medido no próprio vídeo
    l_jogo = (lufs(f'{tmp}/jogo.wav') + 20 * math.log10(max(g_jogo, 1e-6))) if eventos else -30.0
    g_cama = 10 ** ((l_jogo + spec.get('cama_rel', -21.0) - lufs(cama)) / 20)
    if spec.get('cama') in (False, 'real'):
        g_cama = 0.0  # sem fundo de torcida (02/12: o ruído filtrado soa como chiado; o Kauê prefere sem som)
    ins2 = ['-i', corpo, '-loop', '1', '-framerate', str(FPS), '-i', spec.get('cartao', os.path.join(pasta, 'cartao.png')), '-i', cama]
    fc2 = [f"[1:v]scale={W}:{H},setsar=1,format=yuv420p,trim=duration={dc:.3f},setpts=PTS-STARTPTS[vk]",
           "[0:v][vk]concat=n=2:v=1:a=0[Vc]"]
    fc2.append(f"[Vc]{VF709 if spec.get('cor709', True) else 'format=yuv420p'}[V]")
    fc2.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={g_cama:.4f},afade=t=in:d=0.3,afade=t=out:st={total_av - 0.6:.3f}:d=0.6,apad,atrim=duration={total_av:.3f}[cm]")
    a_ult = '[cm]'
    if eventos:
        ins2 += ['-i', f'{tmp}/jogo.wav']
        fc2.append(f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume={g_jogo:.3f},apad,atrim=duration={total_av:.3f}[jg]")
        fc2.append("[cm][jg]amix=inputs=2:normalize=0[A]"); a_ult = '[A]'
    bruto = f'{tmp}/bruto.mp4'
    cor = COR709 if spec.get('cor709', True) else []
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins2 + ['-filter_complex', ';'.join(fc2), '-map', '[V]', '-map', a_ult,
                    '-t', f'{total_av:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-profile:v', 'high'] + cor + ['-c:a', 'pcm_s16le', '-ar', '48000', bruto.replace('.mp4', '.mov')], check=True)
    if spec.get('cama') in (False, 'real') and not eventos:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', bruto.replace('.mp4', '.mov'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
                        '-ar', '48000', '-movflags', '+faststart', saida], check=True)  # mudo de propósito
    elif spec.get('cama') in (False, 'real'):
        por_fundo(bruto.replace('.mp4', '.mov'), saida, spec.get('pico_alvo', -9.5), medida='pico')
    elif spec.get('fundo_alvo') is not None:
        por_fundo(bruto.replace('.mp4', '.mov'), saida, spec['fundo_alvo'])
    else:
        loudnorm2(bruto.replace('.mp4', '.mov'), saida)
    if spec.get('cama') == 'real':
        import torcida, shutil
        tmp_t = saida.replace('.mp4', '_t.mp4')
        torcida.misturar(saida, tmp_t, spec.get('torcida_alvo', -28.0))
        shutil.move(tmp_t, saida)
    return {'duracao': round(dur(saida), 2), 'corpo': round(total, 2),
            'falas': {f['id']: [round(t, 2), round(t + f['dur'], 2)] for f, t in zip(falas, ts)},
            'cortes': [[round(a, 2), round(a + c['fim'] - c['ini'], 2), round(c.get('segura', 0), 2)] for a, c in zip(inicios, cortes)]}


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    os.makedirs(f'{PASTA}/out_sv', exist_ok=True)
    for vid in sys.argv[2:]:
        r = montar_video(specs[vid], PASTA, f'{PASTA}/out_sv/{vid}.mp4', f'/tmp/msv_{vid}')
        print(vid, json.dumps(r, ensure_ascii=False))

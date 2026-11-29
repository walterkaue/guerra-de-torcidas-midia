"""Corta, põe a faixa, refaz o som do jogo e junta o cartão final (GRAVACAO-REDES)."""
import base64, json, subprocess
from playwright.sync_api import sync_playwright

FPS = 30


def duracao(arq):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', arq]).decode())


def trilha(sons, dur, saida):
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page()
        pg.goto('http://localhost:5173/dev/trilha.html'); pg.wait_for_function('window.trilhaPronta === true', timeout=30000)
        r = pg.evaluate('([e, d]) => window.renderizar(e, d)', [sons, dur])
        b.close()
    open(saida, 'wb').write(base64.b64decode(r['wav']))
    return r['pico']


def montar(raw, sons, segmentos, faixas, saida, cartao='/home/claude/grav/cartao.png', dur_cartao=1.5, tmp='/tmp/mont'):
    """segmentos: [(quadro_ini, quadro_fim)] do bruto. faixas: [(png, seg_ini, seg_fim)] em segundos do vídeo montado (fim None = até o cartão)."""
    import os
    os.makedirs(tmp, exist_ok=True)
    dur = duracao(raw)
    pico = trilha(sons, dur + 0.5, f'{tmp}/full.wav') if sons is not None else 0.84
    ganho = min(4.0, 0.84 / max(pico, 1e-3))  # pico final perto de -1,5 dB
    partes_v, partes_a = [], []
    fc = []
    for i, (a, b) in enumerate(segmentos):
        ta, tb = a / FPS, b / FPS
        fc.append(f"[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[1:a]atrim=start={ta:.4f}:end={tb:.4f},asetpts=PTS-STARTPTS,volume={ganho:.3f},afade=t=in:d=0.02,afade=t=out:st={tb-ta-0.05:.4f}:d=0.05[a{i}]")
        partes_v.append(f"[v{i}]"); partes_a.append(f"[a{i}]")
    n = len(segmentos)
    fc.append(''.join(p for pair in zip(partes_v, partes_a) for p in pair) + f"concat=n={n}:v=1:a=1[vc][ac]")
    total = sum(b - a for a, b in segmentos) / FPS
    # faixas
    ult = '[vc]'
    for j, (png, ini, fim) in enumerate(faixas):
        fim = total if fim is None else fim
        fc.append(f"[{2 + j}:v]format=rgba[f{j}]")
        fc.append(f"{ult}[f{j}]overlay=0:0:shortest=1:enable='between(t,{ini:.3f},{fim:.3f})'[vo{j}]")
        ult = f'[vo{j}]'
    k = 2 + len(faixas)
    fc.append(f"{ult}format=yuv420p,setsar=1[vf]")
    if cartao:
        fc.append(f"[{k}:v]scale=1080:1920,setsar=1,format=yuv420p,trim=duration={dur_cartao},setpts=PTS-STARTPTS[vk]")
        fc.append(f"anullsrc=r=44100:cl=stereo,atrim=duration={dur_cartao}[ak]")
        fc.append(f"[vf][ac][vk][ak]concat=n=2:v=1:a=1[V][A]")
    else:
        dur_cartao = 0
        fc.append("[vf]null[V]"); fc.append("[ac]anull[A]")
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-i', f'{tmp}/full.wav']
    for png, _, _ in faixas: cmd += ['-loop', '1', '-i', png]
    if cartao: cmd += ['-loop', '1', '-framerate', str(FPS), '-i', cartao]
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[V]', '-map', '[A]', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', '-t', f'{total + dur_cartao:.3f}', saida]
    subprocess.run(cmd, check=True)
    vol = subprocess.run(['ffmpeg', '-i', saida, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mx = [l for l in vol.splitlines() if 'max_volume' in l]
    return {'duracao': duracao(saida), 'pico_trilha': pico, 'ganho': ganho, 'max': mx[0].split(':')[-1].strip() if mx else None}


def juntar(clipes, saida, cartao='/home/claude/grav/cartao.png', dur_cartao=1.5):
    """Junta clipes já montados (com som) e põe o cartão final."""
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']
    for c in clipes: cmd += ['-i', c]
    cmd += ['-loop', '1', '-framerate', str(FPS), '-i', cartao]
    n = len(clipes)
    fc = [f"[{i}:v]setsar=1,format=yuv420p,fps={FPS}[v{i}];[{i}:a]aresample=44100,aformat=channel_layouts=stereo[a{i}]" for i in range(n)]
    fc.append(f"[{n}:v]scale=1080:1920,setsar=1,format=yuv420p,trim=duration={dur_cartao},setpts=PTS-STARTPTS[vk]")
    fc.append(f"anullsrc=r=44100:cl=stereo,atrim=duration={dur_cartao}[ak]")
    fc.append(''.join(f"[v{i}][a{i}]" for i in range(n)) + f"[vk][ak]concat=n={n+1}:v=1:a=1[V][A]")
    total = sum(duracao(c) for c in clipes) + dur_cartao
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[V]', '-map', '[A]', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', '-t', f'{total:.3f}', saida]
    subprocess.run(cmd, check=True)
    return duracao(saida)

"""Reconstitui os brutos (v1..v7) a partir do trecho de jogo dos videos narrados publicados.
Cada quadro vai para a hora do bruto que o specs original apontava; onde nao ha imagem publicada, repete o proximo quadro disponivel.
Saida: /home/claude/grav/<id>raw.mp4 em 894x1590 (o tamanho que o jogo tinha na moldura), sem perda."""
import json, subprocess, sys
import numpy as np
M = '/home/claude/repos/midia'
ARQ = {'v0':'s1-00-apresentacao-n','v1':'s1-01-cavadinha-n','v2':'s1-02-pergunta-n','v3':'s1-03-goleiro-aprende-n','v4':'s1-04-ultimo-penalti-n','v5':'s1-05-falta-n','v6':'s1-06-time-do-dia-n','v7':'s1-07-como-jogar-n'}
L = json.load(open('/home/claude/grav/pseudo/limites.json'))
W, H = 894, 1590; TAM = W * H * 3
def segmentos(raw):
    """[(q_ini_bruto, n, video, q_pub)] sem sobreposicao; o video proprio tem prioridade sobre a apresentacao."""
    segs = []
    for vid in ([raw] + [v for v in L if v != raw]):
        for c in L[vid]:
            if c['raw'] != raw: continue
            a, n, p = c['ini_q'], c['mov'], c['pub_q']
            # corta o que ja esta coberto
            livres = [(a, a + n)]
            for (sa, sn, _, _) in segs:
                novo = []
                for (x, y) in livres:
                    if sa + sn <= x or sa >= y: novo.append((x, y)); continue
                    if x < sa: novo.append((x, sa))
                    if sa + sn < y: novo.append((sa + sn, y))
                livres = novo
            for (x, y) in livres: segs.append((x, y - x, vid, p + (x - a)))
    return sorted(segs)
def ler(vid, q, n):
    cmd = ['ffmpeg', '-loglevel', 'error', '-i', f'{M}/v/{ARQ[vid]}.mp4', '-vf', f'trim=start_frame={q}:end_frame={q+n},setpts=PTS-STARTPTS,format=yuv444p,crop={W}:{H}:92:330:exact=1', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-']
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)
for raw in sys.argv[1:]:
    segs = segmentos(raw); fim = max(a + n for a, n, _, _ in segs)
    out = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv444p', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-qp', '0', '-pix_fmt', 'yuv444p', f'/home/claude/grav/{raw}raw.mp4'], stdin=subprocess.PIPE)
    q = 0; cobertura = []; ult = None
    for (a, n, vid, p) in segs:
        pr = ler(vid, p, n); buf = pr.stdout.read(TAM)
        assert len(buf) == TAM, (raw, a, n, vid, p, len(buf))
        for g in range(a - q): out.stdin.write(ult if (g < 2 and ult is not None) else buf)   # buraco: 2 quadros repetem o ultimo do trecho anterior; o resto, o 1o do trecho seguinte
        k = 0
        while len(buf) == TAM:
            out.stdin.write(buf); k += 1; ult = buf; buf = pr.stdout.read(TAM)
        pr.wait(); assert k == n, (raw, a, n, k)
        q = a + n; cobertura.append((round(a / 30, 2), round((a + n) / 30, 2), vid))
    for _ in range(30): out.stdin.write(ult)             # 1 s de sobra no fim, para o quadro da ultima pausa existir
    out.stdin.close(); out.wait()
    print(raw, 'quadros', fim, 'trechos com imagem publicada (s do bruto):', cobertura)

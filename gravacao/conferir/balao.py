"""Mede por quanto tempo o balao do narrador do jogo fica na tela: compara a faixa do balao com a mediana do video (fundo de gramado)."""
import subprocess, sys, numpy as np
V = sys.argv[1]; x, y, w, h = 150, 1075, 780, 150   # miolo do balao no quadro 1080x1920
p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', V, '-vf', f'crop={w}:{h}:{x}:{y},scale=78:15,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(p, np.uint8).reshape(-1, 15, 78).astype(float)
# gramado: escuro e liso. balao: bloco claro/escuro/colorido com texto -> desvio-padrao alto e/ou media bem diferente
med = np.median(fr.mean(axis=(1, 2)))
score = np.abs(fr.mean(axis=(1, 2)) - med) + fr.std(axis=(1, 2))
on = score > float(sys.argv[2]) if len(sys.argv) > 2 else score > 30
t = np.arange(len(fr)) / 30
seg = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        if (j - i) >= 3: seg.append((t[i], t[j - 1] + 1 / 30, score[i:j].max()))
        i = j
    else: i += 1
print(V.split('/')[-1], f'mediana={med:.0f}')
for a, b, m in seg: print(f'   bloco na faixa do balao: {a:5.2f} a {b:5.2f}  ({b-a:.2f}s)  pico={m:.0f}')

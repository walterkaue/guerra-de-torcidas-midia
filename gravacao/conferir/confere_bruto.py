"""Compara o bruto regravado com o video publicado (mesma hora do bruto), quadro a quadro, para saber se a gravacao e identica."""
import subprocess, sys, json, numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/work/scripts')
vid, raw, pub = sys.argv[1], sys.argv[2], sys.argv[3]
L = json.load(open('/home/claude/work/out/linha.json'))[vid]
def frame(arq, t, vf):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.4f}', '-i', arq, '-frames:v', '1', '-vf', vf + ',format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).astype(float)
res = []
for i, c in enumerate(L['cortes']):
    if c['raw'] != (sys.argv[4] if len(sys.argv) > 4 else vid): continue
    mov = c['fim'] - c['ini']
    for fr in (0.05, 0.3, 0.6, 0.9):
        dt = mov * fr
        a = frame(pub, L['inicios'][i] + dt + 1/60, 'crop=894:1590:93:330,scale=298:530')
        best = None
        for d in (-3, -2, -1, 0, 1, 2, 3):
            b = frame(raw, c['ini'] + dt + d / 30 + 1/60, 'scale=298:530')
            if len(a) != len(b): continue
            mse = ((a - b) ** 2).mean(); ps = 10 * np.log10(255 ** 2 / max(mse, 1e-9))
            if best is None or ps > best[1]: best = (d, ps)
        res.append((i, round(c['ini'] + dt, 2), best))
        print(f"corte {i} bruto {c['ini']+dt:6.2f}s  melhor desvio {best[0]:+d} quadros  PSNR {best[1]:.1f} dB")

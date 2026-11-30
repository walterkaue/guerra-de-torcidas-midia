"""Folha de quadros numa janela de tempo, com recorte opcional. Uso: janela.py video nome ini fim passo [x:y:w:h] [cols] [largura_tile]"""
import subprocess, sys, os, glob
from PIL import Image, ImageDraw, ImageFont
V, nome, ini, fim, passo = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
rec = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != '-' else None
cols = int(sys.argv[7]) if len(sys.argv) > 7 else 8
tw = int(sys.argv[8]) if len(sys.argv) > 8 else 200
fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
ims = []; t = ini
while t <= fim + 1e-6:
    out = f'/tmp/j_{nome}_{int(round(t*1000)):06d}.png'
    vf = (f'crop={rec},' if rec else '') + f'scale={tw}:-2'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', V, '-frames:v', '1', '-vf', vf, out], check=True)
    ims.append((t, Image.open(out).convert('RGB'))); t += passo
th = ims[0][1].size[1]
linhas = (len(ims) + cols - 1) // cols
folha = Image.new('RGB', (cols * tw, linhas * th), (20, 20, 20)); d = ImageDraw.Draw(folha)
for k, (t, im) in enumerate(ims):
    x, y = (k % cols) * tw, (k // cols) * th
    folha.paste(im, (x, y)); d.rectangle([x, y, x + 62, y + 22], fill=(0, 0, 0)); d.text((x + 3, y + 1), f'{t:05.2f}', fill=(255, 255, 0), font=fonte)
out = f'/home/claude/work/sheets/j_{nome}.jpg'; folha.save(out, quality=85); print(out, folha.size)

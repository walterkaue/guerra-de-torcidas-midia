"""Extrai quadros a cada 0,5 s e monta folhas de contato com o tempo em cada quadro e as zonas da interface das redes."""
import subprocess, sys, os, glob
from PIL import Image, ImageDraw, ImageFont
V = sys.argv[1]; nome = sys.argv[2]; passo = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6; linhas = int(sys.argv[5]) if len(sys.argv) > 5 else 3
pasta = f'/home/claude/work/frames/{nome}'; os.makedirs(pasta, exist_ok=True)
for f in glob.glob(pasta + '/*.jpg'): os.remove(f)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', V, '-vf', f'fps={1/passo},scale=540:960', '-q:v', '3', f'{pasta}/%04d.jpg'], check=True)
arqs = sorted(glob.glob(pasta + '/*.jpg'))
try: fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
except Exception: fonte = ImageFont.load_default()
TW, TH = 270, 480
por = cols * linhas
for s in range(0, len(arqs), por):
    lote = arqs[s:s + por]
    folha = Image.new('RGB', (cols * TW, ((len(lote) + cols - 1) // cols) * TH), (20, 20, 20))
    d = ImageDraw.Draw(folha)
    for k, a in enumerate(lote):
        im = Image.open(a).resize((TW, TH))
        x, y = (k % cols) * TW, (k // cols) * TH
        folha.paste(im, (x, y))
        # ffmpeg fps filter: quadro n mostra o instante ~ (n)*passo (primeiro = 0)
        t = (s + k) * passo
        # zonas da interface (1080x1920 -> 270x480, fator 0.25): topo 150, base 350, direita 120
        d.line([(x, y + 37), (x + TW, y + 37)], fill=(255, 0, 255), width=1)
        d.line([(x, y + TH - 87), (x + TW, y + TH - 87)], fill=(255, 0, 255), width=1)
        d.line([(x + TW - 30, y), (x + TW - 30, y + TH)], fill=(255, 0, 255), width=1)
        d.rectangle([x, y, x + 78, y + 28], fill=(0, 0, 0))
        d.text((x + 4, y + 2), f'{t:05.2f}', fill=(255, 255, 0), font=fonte)
        d.rectangle([x, y, x + TW - 1, y + TH - 1], outline=(60, 60, 60))
    out = f'/home/claude/work/sheets/{nome}_{s // por + 1}.jpg'
    folha.save(out, quality=82); print(out, folha.size, len(lote))

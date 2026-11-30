"""Folha com o quadro em que cada pausa congela (pelo specs novo), para conferir se o balao esta cheio."""
import json, math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
S = json.load(open('/home/claude/grav/tools/specs_a.json'))
fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
itens = []
for vid in sys.argv[1:]:
    for i, c in enumerate(S[vid]['cortes']):
        if c['segura'] < float(1.0): continue
        n = max(0, math.ceil(c['fim'] * 30 - 1e-6) - 1); out = f'/tmp/p_{vid}_{i}.png'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f"/home/claude/grav/{c['raw']}raw.mp4", '-frames:v', '1', '-vf', f"select=eq(n\\,{n}),scale=260:-2", out], check=True)
        itens.append((f"{vid} c{i} {c['raw']} fim {c['fim']}", Image.open(out).convert('RGB')))
tw, th = itens[0][1].size; cols = min(8, len(itens)); lin = (len(itens) + cols - 1) // cols
folha = Image.new('RGB', (cols * tw, lin * th), (20, 20, 20)); d = ImageDraw.Draw(folha)
for k, (r, im) in enumerate(itens):
    x, y = (k % cols) * tw, (k // cols) * th; folha.paste(im, (x, y)); d.rectangle([x, y, x + tw, y + 20], fill=(0, 0, 0)); d.text((x + 3, y + 2), r, fill=(255, 255, 0), font=fonte)
folha.save('/home/claude/work/sheets/pausas.jpg', quality=88); print(folha.size, len(itens))

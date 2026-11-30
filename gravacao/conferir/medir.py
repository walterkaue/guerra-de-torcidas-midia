"""Mede a caixa do titulo (amarelo) e da legenda (branco) na faixa de cima e monta um painel em tamanho maior com as zonas da interface."""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
V = '/home/claude/repos/midia/v/'
def quadro(arq, t):
    out = f'/tmp/q_{arq}_{int(t*1000)}.png'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', V + arq + '.mp4', '-frames:v', '1', out], check=True)
    return Image.open(out).convert('RGB')
def caixas(im):
    a = np.asarray(im).astype(int)[:330]
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    am = (r > 180) & (g > 150) & (b < 140) & (r - b > 80)          # amarelo do titulo
    br = (r > 200) & (g > 200) & (b > 195)                          # branco da legenda
    res = {}
    for nome, m in (('titulo', am[:205]), ('legenda', br[195:322])):
        ys, xs = np.where(m)
        off = 0 if nome == 'titulo' else 195
        res[nome] = (xs.min(), ys.min() + off, xs.max(), ys.max() + off) if len(xs) > 50 else None
    return res
casos = [('s1-00-apresentacao-n', 0.4), ('s1-00-apresentacao-n', 25.5), ('s1-01-cavadinha-n', 12.0), ('s1-04-ultimo-penalti-n', 18.5), ('s1-06-time-do-dia-n', 1.0), ('s1-06-time-do-dia-n', 5.5), ('s1-07-como-jogar-n', 1.0), ('s1-02-pergunta-n', 1.0), ('s1-03-goleiro-aprende-n', 16.0), ('s1-05-falta-n', 1.0)]
for arq, t in casos:
    im = quadro(arq, t); c = caixas(im)
    tt, lg = c['titulo'], c['legenda']
    s = f"{arq[3:]:24s} t={t:5.1f}  titulo x {tt[0]}-{tt[2]} y {tt[1]}-{tt[3]} (alt {tt[3]-tt[1]})" if tt else f"{arq} t={t} sem titulo"
    if lg: s += f" | legenda x {lg[0]}-{lg[2]} y {lg[1]}-{lg[3]} (alt total {lg[3]-lg[1]})"
    print(s)
# painel
fonte = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
painel = [('s1-00-apresentacao-n', 25.5, 'v0 25,5s'), ('s1-02-pergunta-n', 16.3, 'v2 16,3s'), ('s1-06-time-do-dia-n', 5.5, 'v6 5,5s'), ('s1-01-cavadinha-n', 2.5, 'v1 2,5s')]
W, H = 432, 768
folha = Image.new('RGB', (W * len(painel), H)); d = ImageDraw.Draw(folha)
for k, (arq, t, rot) in enumerate(painel):
    im = quadro(arq, t).resize((W, H)); folha.paste(im, (k * W, 0)); f = W / 1080
    x = k * W
    d.line([(x, 150 * f), (x + W, 150 * f)], fill=(255, 0, 255), width=2)
    d.line([(x, 1570 * f), (x + W, 1570 * f)], fill=(255, 0, 255), width=2)
    d.line([(x + 960 * f, 0), (x + 960 * f, H)], fill=(255, 0, 255), width=2)
    d.rectangle([x, H - 26, x + 110, H], fill=(0, 0, 0)); d.text((x + 4, H - 24), rot, fill=(255, 255, 0), font=fonte)
folha.save('/home/claude/work/sheets/painel_zonas.jpg', quality=88); print(folha.size)

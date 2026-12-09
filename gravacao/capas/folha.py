"""Folha de aprovação das capas (padrão de capas, regra de ouro: julgar no tamanho da miniatura).
Uso: python3 gravacao/capas/folha.py saida.jpg "Título" linha1 [linha2 ...]
Cada linha: "Rótulo da linha=capa1.png,capa2.png,..."  (capas 1080x1920 ou quadros de vídeo do mesmo tamanho)
Cada capa aparece 3 vezes: grande (270x480), na prateleira de Shorts do YouTube (recorte 2:3 do meio, 170x255,
o tamanho real no celular) e na grade 3:4 do Instagram e do TikTok (y 240 a 1680, 128x171).
Com GRADE=1 sai só a grade 3:4 de cada linha, em fila (para ver o ritmo dos próximos posts).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

FONTE = None
for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'):
    if os.path.exists(f):
        FONTE = f


def fnt(t):
    return ImageFont.truetype(FONTE, t) if FONTE else ImageFont.load_default()


def abrir(c):
    im = Image.open(c).convert('RGB')
    return im if im.size == (1080, 1920) else im.resize((1080, 1920))


def bloco(c, so_grade=False):
    im = abrir(c)
    yt = im.crop((0, 150, 1080, 1770)).resize((170, 255), Image.LANCZOS)
    ig = im.crop((0, 240, 1080, 1680)).resize((128, 171), Image.LANCZOS)
    if so_grade:
        return ig
    g = im.resize((270, 480), Image.LANCZOS)
    b = Image.new('RGB', (270 + 12 + 170, 480), '#f0f0ea')
    b.paste(g, (0, 0))
    b.paste(yt, (282, 0))
    b.paste(ig, (282 + 21, 300))
    d = ImageDraw.Draw(b)
    d.text((282, 258), 'YouTube 170x255', fill='#555', font=fnt(13))
    d.text((282, 474 - 0), 'grade 128x171', fill='#555', font=fnt(13))
    return b


def folha(saida, titulo, linhas, so_grade=False):
    blocos = [(rot, [bloco(c, so_grade) for c in cs], [os.path.basename(c).rsplit('.', 1)[0] for c in cs]) for rot, cs in linhas]
    gap = 10 if so_grade else 24
    bw, bh = blocos[0][1][0].size
    larg = max(len(b) for _, b, _ in blocos) * (bw + gap) + 40
    alt = 70 + len(blocos) * (bh + 70)
    F = Image.new('RGB', (larg, alt), '#f0f0ea')
    d = ImageDraw.Draw(F)
    d.text((20, 18), titulo, fill='#111', font=fnt(28))
    y = 70
    for rot, bs, nomes in blocos:
        d.text((20, y), rot, fill='#111', font=fnt(20))
        for i, (b, n) in enumerate(zip(bs, nomes)):
            x = 20 + i * (bw + gap)
            F.paste(b, (x, y + 30))
            if not so_grade:
                d.text((x, y + 30 + bh + 4), n[:40], fill='#444', font=fnt(14))
        y += bh + 70
    F.save(saida, quality=90)
    print(saida)


if __name__ == '__main__':
    linhas = []
    for a in sys.argv[3:]:
        rot, cs = a.split('=', 1)
        linhas.append((rot, cs.split(',')))
    folha(sys.argv[1], sys.argv[2], linhas, os.environ.get('GRADE') == '1')

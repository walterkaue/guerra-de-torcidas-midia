"""Placa 'É isso que vai junto' (formato Manda pro grupo): texto exato que o jogo manda, com a cara do jogo.
Uso: python3 placa.py saida.png 'linha1\nlinha2' [rodape]"""
import base64, sys, html
from playwright.sync_api import sync_playwright
J='/home/claude/jogo/public'
def f(n): return 'data:font/woff2;base64,'+base64.b64encode(open(f'{J}/fontes/{n}.woff2','rb').read()).decode()
saida, texto = sys.argv[1], sys.argv[2].replace('\\n','\n')
rod = sys.argv[3] if len(sys.argv)>3 else ''
linhas=''.join(f'<div class="ln{" lk" if "torcida." in l else ""}">{html.escape(l) or "&nbsp;"}</div>' for l in texto.split('\n'))
H=f"""<html><head><style>
@font-face {{ font-family: Anton; src: url({f('anton')}); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({f('barlow-700')}); }}
@font-face {{ font-family: Barlow; font-weight: 400; src: url({f('barlow-400')}); }}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden}}
body{{background:repeating-linear-gradient(180deg,#0b3d1f 0 160px,#0e4625 160px 320px);font-family:Barlow, 'Noto Color Emoji';}}
.et{{position:absolute;left:0;right:0;top:330px;text-align:center}}
.et span{{display:inline-block;background:#e9c75a;color:#0a130e;font-family:Anton;font-size:58px;padding:14px 34px 8px;transform:rotate(-2deg)}}
.pl{{position:absolute;left:110px;right:110px;top:520px;background:#0a130e;border:6px solid #e9c75a;border-radius:28px;padding:56px 60px;box-shadow:0 18px 0 rgba(0,0,0,.35)}}
.ln{{color:#f5f5f0;font-weight:700;font-size:58px;line-height:76px;font-family:Barlow,'Noto Color Emoji'}}
.lk{{color:#e9c75a}}
.q{{position:absolute;left:0;right:0;top:{1330}px;text-align:center;font-family:Anton;color:#fff;font-size:150px;line-height:1;text-shadow:0 10px 0 rgba(0,0,0,.35)}}
.q b{{color:#e9c75a;font-weight:400}}
.r{{position:absolute;left:0;right:0;top:1500px;text-align:center;color:#f5f5f0;font-size:44px;font-weight:700;opacity:.85}}
</style></head><body><div class="et"><span>É ISSO QUE VAI JUNTO</span></div>
<div class="pl">{linhas}</div><div class="q">QUEM <b>PASSA?</b></div><div class="r">{html.escape(rod)}</div></body></html>"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.set_content(H); pg.wait_for_timeout(600); pg.screenshot(path=saida); b.close()

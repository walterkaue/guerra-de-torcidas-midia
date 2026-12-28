"""Reels do Quiz da Seleção (08/12/2026; decisões 2 e 3 de claude/prompts-redes-2026-12-07.md na base do Chat).

1 pergunta por Reel, 15 a 20 s: pergunta e 4 alternativas na tela desde o 1º quadro (regra 1), a fala da pergunta,
2 s de relógio, a certa fica verde com a fala da resposta, cartão de 1 s "Bora pro jogo · link no perfil", fundo T3.
Sem nome de pessoa nem de competição (nem nas alternativas).

Uso: GRAV=~/grav python3 quiz_selecao.py specs_quiz.json q3 [q7 ...]   (sai em $GRAV/out_quiz/<id>.mp4, com a T3)
Spec: {"titulo", "pergunta", "alts": [4], "certa": i, "resposta" (linha curta na tela), "narr": [wav_pergunta, wav_resposta] ou null}
Final do teste TG (28/12): "cartao": "cartao_canal.png", "cartao_dur": 3.0 e "narr_fim": wav (a fala do cartão, opcional).
Sem narração, cada parte dura `d1`/`d2` (padrão 3,6 e 3,4 s), só para ver o desenho.
Precisa: clone do jogo em /home/claude/jogo (fontes em public/fontes) e `npm run dev -- --port 5173` (sons do jogo pelo trilha.html).
"""
import base64, json, os, subprocess, sys
from playwright.sync_api import sync_playwright
import montar

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.environ.get('GRAV', '/home/claude/grav')
J = '/home/claude/jogo/public'
FPS = 30


def _f(n): return 'data:font/woff2;base64,' + base64.b64encode(open(f'{J}/fontes/{n}.woff2', 'rb').read()).decode()


def html(s, estado, resto=1.0):
    """estado: 'pergunta' | 'relogio' (resto de 1 a 0) | 'resposta'."""
    alts = ''
    for i, a in enumerate(s['alts']):
        letra = 'ABCD'[i]
        if estado == 'resposta' and i == s['certa']:
            cor, borda, txt, op = '#1f9d55', '#7be0a4', '#fff', 1
        elif estado == 'resposta':
            cor, borda, txt, op = '#13261c', '#2c4a39', '#9fb3a7', .55
        else:
            cor, borda, txt, op = '#13261c', '#e9c75a', '#f5f5f0', 1
        alts += f"""<div style="display:flex;align-items:center;gap:26px;background:{cor};border:6px solid {borda};border-radius:26px;
          padding:22px 30px;margin-bottom:26px;opacity:{op};">
          <div style="font-family:Anton;font-size:62px;color:{'#fff' if estado == 'resposta' and i == s['certa'] else '#e9c75a'};width:52px;text-align:center">{letra}</div>
          <div style="font-family:Barlow;font-weight:700;font-size:56px;line-height:1.1;color:{txt}">{a}</div></div>"""
    if estado == 'relogio':
        rodape = f"""<div style="margin-top:14px;height:30px;border-radius:15px;background:#0a130e;border:4px solid #e9c75a;overflow:hidden">
          <div style="height:100%;width:{resto * 100:.1f}%;background:#e9c75a"></div></div>
          <div style="margin-top:18px;font-family:BarlowC;font-weight:700;font-size:52px;color:#e9c75a;letter-spacing:3px">VALENDO… {max(1, int(resto * 2 + 0.999))}</div>"""
    elif estado == 'resposta':
        rodape = f"""<div style="margin-top:14px;font-family:Anton;font-size:72px;line-height:1.05;color:#7be0a4;text-transform:uppercase">{s['resposta']}</div>"""
    else:
        rodape = """<div style="margin-top:18px;font-family:BarlowC;font-weight:700;font-size:52px;color:#f5f5f0;letter-spacing:3px">QUAL É A CERTA?</div>"""
    return f"""<html><head><style>
@font-face {{ font-family: Anton; src: url({_f('anton')}); }}
@font-face {{ font-family: Barlow; font-weight: 700; src: url({_f('barlow-700')}); }}
@font-face {{ font-family: BarlowC; font-weight: 700; src: url({_f('barlow-condensed-700')}); }}
body {{ margin:0; width:1080px; height:1920px; overflow:hidden; background:#0d1f15;
  background-image:repeating-linear-gradient(90deg, rgba(255,255,255,.035) 0 135px, rgba(0,0,0,0) 135px 270px); }}
</style></head><body>
<div style="position:absolute;left:80px;right:140px;top:190px">
  <div style="display:inline-block;background:#e9c75a;color:#0a130e;font-family:Anton;font-size:54px;padding:10px 26px 6px;letter-spacing:2px">QUIZ DA SELEÇÃO</div>
  <div style="margin-top:34px;font-family:Anton;font-size:{s.get('tam', 92)}px;line-height:1.06;color:#f5f5f0;text-transform:uppercase">{s['pergunta']}</div>
  <div style="margin-top:44px">{alts}</div>{rodape}
</div></body></html>"""


def quadros(s, sequencia, saida_mp4, tmp):
    """sequencia: [(estado, n_quadros)]; o relógio anda quadro a quadro, os outros repetem a mesma imagem."""
    os.makedirs(tmp, exist_ok=True)
    lista = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        cache = {}
        for estado, n in sequencia:
            for k in range(n):
                chave = (estado, round(1 - k / n, 3) if estado == 'relogio' else 0)
                if chave not in cache:
                    arq = f'{tmp}/{len(cache):04d}.png'
                    pg.set_content(html(s, estado, 1 - k / n)); pg.wait_for_timeout(60)
                    pg.screenshot(path=arq); cache[chave] = arq
                lista.append(cache[chave])
        b.close()
    with open(f'{tmp}/lista.txt', 'w') as f:
        for a in lista: f.write(f"file '{a}'\nduration {1 / FPS:.6f}\n")
        f.write(f"file '{lista[-1]}'\n")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/lista.txt', '-r', str(FPS),
                    '-vf', 'scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '16', saida_mp4], check=True)


def dur(a): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a],
                                        capture_output=True, text=True).stdout)


def montar_quiz(s, saida, tmp):
    narr = s.get('narr')
    d1 = dur(narr[0]) if narr else s.get('d1', 3.6)
    d2 = dur(narr[1]) if narr else s.get('d2', 3.4)
    a0 = 0.25                        # a fala da pergunta entra logo depois do 1º quadro
    t_rel = a0 + d1 + 0.25           # relógio de 2 s
    t_resp = t_rel + 2.0
    fim = t_resp + 0.15 + d2 + 0.9   # segura a resposta depois da fala
    alvo_total = s.get('alvo', 15.2)  # 15 a 20 s com o cartão de 1 s
    if fim + 1.0 < alvo_total: fim = alvo_total - 1.0
    seq = [('pergunta', round(t_rel * FPS)), ('relogio', round(2.0 * FPS)), ('resposta', round((fim - t_resp) * FPS))]
    corpo = f'{tmp}/corpo.mp4'; quadros(s, seq, corpo, tmp + '/q')
    # som do jogo: apito no fim do relógio, rede e torcida na resposta
    eventos = [['somApito', [t_resp - 0.05], 0.5], ['somRede', [t_resp + 0.05], 0.8], ['somTorcida', [t_resp + 0.05], 0.7]]
    montar.trilha(eventos, fim + 0.2, f'{tmp}/jogo.wav')
    ins = ['-i', corpo, '-i', f'{tmp}/jogo.wav']
    fc = '[1:a]volume=0.5[j];'
    mix = '[j]'
    if narr:
        ins += ['-i', narr[0], '-i', narr[1]]
        fc += f'[2:a]adelay={int(a0 * 1000)}|{int(a0 * 1000)}[n1];[3:a]adelay={int((t_resp + 0.15) * 1000)}|{int((t_resp + 0.15) * 1000)}[n2];'
        mix = '[j][n1][n2]'
    n = 3 if narr else 1
    fc += f'{mix}amix=inputs={n}:normalize=0,aresample=48000,apad[a]'
    # corpo + cartão de 1 s
    sem_cartao = f'{tmp}/sc.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-t', f'{fim:.3f}',
                    '-c:v', 'copy', '-c:a', 'pcm_s16le', sem_cartao.replace('.mp4', '.mov')], check=True)
    cartao = os.path.join(AQUI, s.get('cartao', 'cartao_link.png'))
    junto = f'{tmp}/junto.mov'
    dc = s.get('cartao_dur', 1.0)
    som_c = ['-i', s['narr_fim']] if s.get('narr_fim') else ['-f', 'lavfi', '-t', f'{dc}', '-i', 'anullsrc=r=48000:cl=stereo']
    fc_c = f"[2:a]aresample=48000,aformat=channel_layouts=stereo,adelay=120|120,apad,atrim=duration={dc}[ca];"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', sem_cartao.replace('.mp4', '.mov'), '-loop', '1', '-framerate', str(FPS), '-t', f'{dc}',
                    '-i', cartao] + som_c + ['-filter_complex',
                    fc_c + '[1:v]scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,fps=30[c];[0:v]setsar=1,fps=30[v];'
                    '[v][0:a][c][ca]concat=n=2:v=1:a=1[vo][ao]', '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', junto], check=True)
    # volume: voz e som do jogo a -15,2 LUFS, que com o fundo T3 dá ~-14 LUFS no final (como os narrados), limitador; depois o fundo T3 a -28 LUFS M
    norm = f'{tmp}/norm.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', junto, '-af', 'loudnorm=I=-15.2:TP=-1.5:LRA=11,alimiter=limit=0.84,aresample=48000',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', norm], check=True)
    subprocess.run([sys.executable, os.path.join(AQUI, 'torcida.py'), norm, f'{tmp}/t3.mp4'], check=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{tmp}/t3.mp4', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    '-movflags', '+faststart', saida], check=True)
    return {'duracao': round(dur(saida), 2), 'pergunta': [a0, round(a0 + d1, 2)], 'relogio': [round(t_rel, 2), round(t_resp, 2)],
            'resposta': [round(t_resp + 0.15, 2), round(t_resp + 0.15 + d2, 2)]}


if __name__ == '__main__':
    specs = json.load(open(sys.argv[1]))
    os.makedirs(f'{PASTA}/out_quiz', exist_ok=True)
    for i in sys.argv[2:]:
        r = montar_quiz(specs[i], f'{PASTA}/out_quiz/{i}.mp4', f'/tmp/quiz/{i}')
        print(i, json.dumps(r))

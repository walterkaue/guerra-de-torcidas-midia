"""Mistura o fundo de torcida real (T3, Pixabay; torcida/LICENCA.md) por baixo do áudio de um vídeo pronto.

A gravação NÃO fica no repositório (público): a licença da Pixabay não deixa distribuir o arquivo sozinho.
Cada conversa precisa do original: o Kauê anexa `torcida-t3-crowd-cheering-in-stadium-435357.mp3` (pasta Downloads
do computador dele) e você prepara uma vez:  python3 torcida.py --preparar <original.mp3>
(grava ~/torcida/torcida-t3.wav, fora do repositório; ou aponte TORCIDA_T3 para outro caminho).

Uso: python3 torcida.py entrada.mp4 saida.mp4 [alvo_LUFS_M=-28] [atraso_s=0]
O fundo repete em laço se o vídeo for mais longo que 30 s (com cruzamento de 1,5 s), entra em 0,5 s e sai nos últimos 1,5 s.
O ganho põe a mediana do volume momentâneo do fundo sozinho em `alvo`; o som do jogo e a voz ficam como estão, com limitador.
"""
import os, re, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
T3 = os.environ.get('TORCIDA_T3', os.path.expanduser('~/torcida/torcida-t3.wav'))


def preparar(original):
    os.makedirs(os.path.dirname(T3), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', original, '-af', 'highpass=f=120,afade=t=in:d=0.4,afade=t=out:st=29.4:d=0.6',
                    '-ac', '2', '-ar', '48000', T3], check=True)
    print('pronto:', T3)


def _confere():
    if not os.path.exists(T3):
        sys.exit('Falta a gravação da torcida (' + T3 + '). Peça ao Kauê o arquivo torcida-t3-crowd-cheering-in-stadium-435357.mp3 '
                 '(Downloads dele; ou baixar em pixabay.com/sound-effects/people-crowd-cheering-in-stadium-435357/) e rode: '
                 'python3 torcida.py --preparar <arquivo.mp3>')


def _mediana_m(arq):
    o = subprocess.run(['ffmpeg', '-nostats', '-i', arq, '-af', 'ebur128=metadata=1,ametadata=print:key=lavfi.r128.M', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    v = sorted(float(x) for x in re.findall(r'r128\.M=(-?[\d.]+)', o) if float(x) > -70)
    return v[len(v) // 2]


def _laco(dur, saida):
    _confere()
    """O fundo com a duração pedida: a gravação inteira e, se faltar, ela de novo com cruzamento de 1,5 s."""
    if dur <= 29.5:
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', T3, '-t', f'{dur:.3f}', saida], check=True)
        return
    n = int(dur // 28) + 2
    ins = sum([['-i', T3] for _ in range(n)], [])
    fc = ''.join(f'[{i}:a]' for i in range(n))
    cad = '[0:a]'; partes = []
    for i in range(1, n):
        partes.append(f'{cad}[{i}:a]acrossfade=d=1.5[x{i}]'); cad = f'[x{i}]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(partes), '-map', cad, '-t', f'{dur:.3f}', saida], check=True)


def misturar(entrada, saida, alvo=-28.0, atraso=0.0):
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', entrada],
                               capture_output=True, text=True).stdout)
    base = saida.rsplit('.', 1)[0]
    bruto = base + '_fundo.wav'
    _laco(dur - atraso, bruto)
    g = alvo - _mediana_m(bruto)
    fc = (f"[1:a]volume={g:.2f}dB,afade=t=in:d=0.5,afade=t=out:st={max(0.0, dur - atraso - 1.5):.3f}:d=1.5,"
          f"adelay={int(atraso * 1000)}|{int(atraso * 1000)},apad,atrim=duration={dur:.3f}[c];"
          f"[0:a]aresample=48000,aformat=channel_layouts=stereo[j];[j][c]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=false[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', entrada, '-i', bruto, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', saida], check=True)
    os.remove(bruto)
    return g


if __name__ == '__main__':
    a = sys.argv
    if a[1] == '--preparar':
        preparar(a[2]); sys.exit()
    misturar(a[1], a[2], float(a[3]) if len(a) > 3 else -28.0, float(a[4]) if len(a) > 4 else 0.0)

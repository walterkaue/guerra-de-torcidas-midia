"""Divide uma narração gerada de uma vez (falas separadas por [long pause]) em uma fala por arquivo.
Uso: python3 dividir.py entrada.mp3 id1,id2,id3 pasta_saida"""
import re, subprocess, sys

ent, ids, pasta = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
n = len(ids)
err = subprocess.run(['ffmpeg', '-hide_banner', '-i', ent, '-af', 'silencedetect=noise=-38dB:d=' + (sys.argv[4] if len(sys.argv) > 4 else '0.4') + '', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ini = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
fim = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
sil = [(a, b) for a, b in zip(ini, fim) if a > 0.05]
if len(sil) < n - 1:
    sys.exit(f'só achei {len(sil)} pausas para {n} falas: {sil}')
sil = sorted(sorted(sil, key=lambda s: s[1] - s[0], reverse=True)[:n - 1])
cortes = [0.0] + [(a + b) / 2 for a, b in sil] + [None]
for k, fid in enumerate(ids):
    a, b = cortes[k], cortes[k + 1]
    args = ['ffmpeg', '-y', '-loglevel', 'error', '-i', ent, '-ss', f'{a:.3f}'] + (['-to', f'{b:.3f}'] if b else [])
    filt = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,'
            'areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,'
            'afade=t=in:d=0.01')
    subprocess.run(args + ['-af', filt, '-ar', '44100', '-ac', '2', f'{pasta}/{fid}.wav'], check=True)
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{pasta}/{fid}.wav']))
    print(fid, round(d, 2))

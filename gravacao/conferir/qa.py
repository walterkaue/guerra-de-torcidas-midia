import subprocess, re, json, sys, numpy as np
from PIL import Image
O = '/home/claude/grav/out2/'
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
for v in ['v0', 'v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7']:
    a = O + v + '.mp4'
    d = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a]).stdout)
    st = run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,sample_rate', '-of', 'csv=p=0', a]).stdout.replace('\n', ' ')
    e = run(['ffmpeg', '-hide_banner', '-nostats', '-i', a, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]; pk = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]
    m = np.array([(float(x), float(y)) for x, y in re.findall(r't:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)', e)])
    quieto = m[(m[:, 0] > 0.5) & (m[:, 0] < d - 2.6), 1]
    s = run(['ffmpeg', '-hide_banner', '-nostats', '-i', a, '-af', 'silencedetect=noise=-50dB:d=0.3', '-f', 'null', '-']).stderr
    sil = [(float(x) - float(y), float(x)) for x, y in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', s)]
    s2 = run(['ffmpeg', '-hide_banner', '-nostats', '-i', a, '-af', 'silencedetect=noise=-38dB:d=0.35', '-f', 'null', '-']).stderr
    sil2 = [(round(float(x) - float(y), 2), round(float(y), 2)) for x, y in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', s2)]
    # titulo e legenda (quadro em 40% do video)
    cx = []
    for t in np.linspace(0.3, d - 3.0, 12):
        p = run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', a, '-frames:v', '1', '/tmp/qa.png'])
        im = np.asarray(Image.open('/tmp/qa.png').convert('RGB')).astype(int)[:360]
        r, g, b = im[..., 0], im[..., 1], im[..., 2]
        am = (r > 180) & (g > 150) & (b < 140) & (r - b > 80); br = (r > 200) & (g > 200) & (b > 195)
        ys, xs = np.where(am[:226]); ys2, xs2 = np.where(br[226:350])
        cx.append((ys.min() if len(ys) > 50 else None, ys.max() if len(ys) > 50 else None, xs2.min() if len(xs2) > 50 else None, xs2.max() if len(xs2) > 50 else None,
                   ys2.min() + 226 if len(ys2) > 50 else None, ys2.max() + 226 if len(ys2) > 50 else None))
    ty = [c[0] for c in cx if c[0] is not None]; lx0 = [c[2] for c in cx if c[2] is not None]; lx1 = [c[3] for c in cx if c[3] is not None]; ly0 = [c[4] for c in cx if c[4] is not None]; ly1 = [c[5] for c in cx if c[5] is not None]
    print(f"{v}: {d:.2f}s | {st.strip()} | {I} LUFS, pico {pk} dBFS | momento mais quieto do corpo {quieto.min():.1f} LUFS | silencio abaixo de -50 dB: {[(round(a,2), round(b,2)) for a, b in sil][:4]} | trechos sem voz (>0,35 s abaixo de -38 dB): {sil2}")
    print(f"     titulo: topo y {min(ty)} | legenda: x {min(lx0)} a {max(lx1)}, y {min(ly0)} a {max(ly1)}")

"""Por fala: duracao, ritmo, volume e altura da voz (F0 por autocorrelacao). Sem transcricao."""
import json, subprocess, sys, os, numpy as np
M = sys.argv[1]
specs = json.load(open(os.path.join(M, 'gravacao/specs_a.json')))
def pcm(a, sr=16000):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(p, np.int16).astype(float) / 32768
def f0(y, sr=16000):
    out = []; n = int(0.04 * sr); h = int(0.01 * sr)
    for i in range(0, len(y) - n, h):
        q = y[i:i + n]
        if np.sqrt((q ** 2).mean()) < 0.03: continue
        q = q - q.mean(); ac = np.correlate(q, q, 'full')[n - 1:]
        if ac[0] <= 0: continue
        lo, hi = int(sr / 400), int(sr / 60)
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] / ac[0] > 0.45: out.append(sr / k)
    return np.array(out)
def lufs(a):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', a, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    import re
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)
    return float(m[-1]) if m else float('nan')
tot = 0; todas = []
for vid in ['v0', 'v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7']:
    print(f'--- {vid}')
    for f in specs[vid]['falas']:
        a = os.path.join(M, 'gravacao/narracao', f['id'] + '.wav'); y = pcm(a); d = len(y) / 16000
        p = f0(y); n = len(f['legenda']); tot += n
        pk = 20 * np.log10(max(np.abs(y).max(), 1e-6))
        med = np.median(p) if len(p) else float('nan'); p10, p90 = (np.percentile(p, 10), np.percentile(p, 90)) if len(p) else (float('nan'),) * 2
        todas.extend(p.tolist())
        print(f"  {f['id']}: {d:.2f}s ({d/1.08:.2f} no video) {n:3d} car {n/(d/1.08):5.1f} car/s | F0 mediana {med:5.0f} Hz (p10 {p10:.0f}, p90 {p90:.0f}) | pico {pk:5.1f} dBFS | {lufs(a):6.1f} LUFS | {f['legenda']}")
y = pcm(os.path.join(M, 'gravacao/narracao/bora.wav')); p = f0(y)
print(f"  bora: {len(y)/16000:.2f}s F0 {np.median(p):.0f} Hz")
t = np.array(todas)
print(f'\nTodas as falas: F0 mediana {np.median(t):.0f} Hz, p10 {np.percentile(t,10):.0f}, p25 {np.percentile(t,25):.0f}, p75 {np.percentile(t,75):.0f}, p90 {np.percentile(t,90):.0f}; legendas somam {tot} caracteres')

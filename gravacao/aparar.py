"""Apara cada fala: tira silêncio do começo e do fim e encurta pausas internas para no máximo 0,28 s."""
import sys, numpy as np, soundfile as sf
def aparar(arq, corta_ate=None, pausa_max=0.28):
    y, sr = sf.read(arq)
    if corta_ate: y = y[:int(corta_ate * sr)]
    m = np.abs(y).max(axis=1) if y.ndim > 1 else np.abs(y)
    win = int(0.02 * sr); env = np.convolve(m, np.ones(win) / win, mode='same')
    voz = env > 10 ** (-40 / 20)
    idx = np.where(voz)[0]
    a, b = max(0, idx[0] - int(0.04 * sr)), min(len(y), idx[-1] + int(0.12 * sr))
    y, voz = y[a:b], voz[a:b]
    out = []; i = 0; n = len(y); lim = int(pausa_max * sr)
    while i < n:
        j = i
        while j < n and voz[j] == voz[i]: j += 1
        seg = y[i:j]
        if not voz[i] and len(seg) > lim:
            h = lim // 2; seg = np.concatenate([seg[:h], seg[-h:]])
        out.append(seg); i = j
    y = np.concatenate(out)
    sf.write(arq, y, sr)
    return len(y) / sr
if __name__ == '__main__':
    for a in sys.argv[1:]:
        corta = None
        if ':' in a: a, corta = a.split(':'); corta = float(corta)
        print(a, round(aparar(a, corta), 2))

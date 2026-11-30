import subprocess, re, json, sys, numpy as np
L = json.load(open('/home/claude/work/out/linha.json'))
ARQ = {'v0':'s1-00-apresentacao-n','v1':'s1-01-cavadinha-n','v2':'s1-02-pergunta-n','v3':'s1-03-goleiro-aprende-n','v4':'s1-04-ultimo-penalti-n','v5':'s1-05-falta-n','v6':'s1-06-time-do-dia-n','v7':'s1-07-como-jogar-n'}
for vid, nome in ARQ.items():
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{sys.argv[1]}/v/{nome}.mp4', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = np.array([(float(a), float(b)) for a, b in re.findall(r't:\s*([\d.]+)\s+TARGET.*?M:\s*(-?[\d.]+)', e)])
    t, M = m[:, 0], m[:, 1]
    voz = np.zeros(len(t), bool)
    for f in L[vid]['falas']: voz |= (t >= f['t'] + 0.3) & (t <= f['t'] + f['dur'])
    corpo = t < L[vid]['total']
    sem = corpo & ~voz
    for f in L[vid]['falas']: sem &= ~((t >= f['t'] - 0.1) & (t <= f['t'] + f['dur'] + 0.5))
    cart = t >= L[vid]['total'] + 0.4
    fim = L[vid]['falas'][-1]
    # intervalo entre o fim da ultima fala e o "Bora pro jogo!"
    def med(x): return f'{np.median(x):6.1f}' if len(x) else '   -- '
    alto = M[sem]; alto = alto[alto > -45]
    print(f"{vid}: voz (M mediana) {med(M[voz])} LUFS | sem voz {med(M[sem])} (so trechos com som do jogo: {med(alto)}, max {alto.max() if len(alto) else float('nan'):.1f}) | cartao 'Bora' {med(M[cart])} | fim da ultima fala {fim['t']+fim['dur']:.2f}s, corpo acaba {L[vid]['total']:.2f}s, 'Bora' entra {L[vid]['total']+0.15:.2f}s")

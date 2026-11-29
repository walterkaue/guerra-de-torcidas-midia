"""Acha, quadro a quadro, onde comeca cada corte nos videos narrados publicados (lote A original),
para reconstituir os brutos. Preve pelo specs original (mesma conta do montar2.py) e confere pelo salto de imagem
que o fim de cada pausa com zoom deixa."""
import json, subprocess, os, math, sys, numpy as np
M = '/home/claude/repos/midia'
specs = json.load(open(M + '/gravacao/specs_a.json'))
ARQ = {'v0':'s1-00-apresentacao-n','v1':'s1-01-cavadinha-n','v2':'s1-02-pergunta-n','v3':'s1-03-goleiro-aprende-n','v4':'s1-04-ultimo-penalti-n','v5':'s1-05-falta-n','v6':'s1-06-time-do-dia-n','v7':'s1-07-como-jogar-n'}
def c30(x): return math.ceil(x * 30 - 1e-6)
def dur(a): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',a]))
os.makedirs('/tmp/at', exist_ok=True)
saida = {}
for vid, nome in ARQ.items():
    sp = json.loads(json.dumps(specs[vid])); cortes, falas = sp['cortes'], sp['falas']
    for f in falas:
        rap = f"/tmp/at/{f['id']}.wav"
        if not os.path.exists(rap): subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f"{M}/gravacao/narracao/{f['id']}.wav",'-af','atempo=1.08',rap], check=True)
        f['dur'] = dur(rap)
    def lt():
        t = 0; o = []
        for c in cortes: o.append(t); t += c['fim'] - c['ini'] + c.get('segura', 0)
        return o, t
    for _ in range(20):
        ini, tot = lt(); ts = [ini[f['corte']] + f['em'] - cortes[f['corte']]['ini'] for f in falas]; mex = False
        for k in range(len(falas)):
            fim_k = ts[k] + falas[k]['dur'] + 0.12; lim = ts[k+1] if k+1 < len(falas) else tot + 0.3
            if fim_k > lim:
                ck = falas[k]['corte']
                if k+1 < len(falas) and falas[k+1]['corte'] == ck: continue
                cortes[ck]['segura'] = cortes[ck].get('segura', 0) + (fim_k - lim) + 0.05; mex = True; break
        if not mex: break
    # previsao em quadros
    S = []; n = 0
    for c in cortes:
        mov = c30(c['fim']) - c30(c['ini']); hold = max(1, int(round(c['segura'] * 30))) if c['segura'] > 0.04 else 0
        S.append([n, mov, hold]); n += mov + hold
    # diferenca entre quadros seguidos na area do jogo
    p = subprocess.run(['ffmpeg','-loglevel','error','-i',f'{M}/v/{nome}.mp4','-vf','crop=894:1590:93:330,scale=149:265,format=gray','-f','rawvideo','-'], capture_output=True).stdout
    fr = np.frombuffer(p, np.uint8).reshape(-1, 265, 149).astype(np.int16)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))      # d[k] = entre quadro k e k+1
    ajust = []
    for i in range(1, len(S)):
        prev = S[i][0]                                         # primeiro quadro do corte i
        jan = range(max(1, prev - 4), min(len(d), prev + 5))
        k = prev if d[prev - 1] >= 15 else max(jan, key=lambda q: d[q - 1])   # o salto do fim do zoom fica entre q-1 e q; se o previsto ja tem salto, vale o previsto
        ajust.append((i, prev, k, round(float(d[k - 1]), 2)))
        desloc = k - prev
        if desloc:
            for j in range(i, len(S)): S[j][0] += desloc
            S[i-1][2] += desloc
    print(f"{vid}: quadros no video {len(fr)}, corpo previsto {n} | ajustes (corte, previsto, achado, salto): {[a for a in ajust if a[1] != a[2]]} | saltos: {[a[3] for a in ajust]}")
    saida[vid] = [{'raw': c['raw'], 'ini_q': c30(c['ini']), 'fim_q': c30(c['fim']), 'pub_q': s[0], 'mov': s[1], 'hold': s[2]} for c, s in zip(cortes, S)]
json.dump(saida, open('/home/claude/grav/pseudo/limites.json', 'w'), indent=1)

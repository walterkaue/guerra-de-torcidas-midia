"""Reconstroi a linha de tempo de cada video narrado a partir do specs_a.json (mesma conta do montar2.py)."""
import json, subprocess, sys, os
M = sys.argv[1]
specs = json.load(open(os.path.join(M, 'gravacao/specs_a.json')))
NAR = os.path.join(M, 'gravacao/narracao')
ARQ = {'v0':'s1-00-apresentacao-n','v1':'s1-01-cavadinha-n','v2':'s1-02-pergunta-n','v3':'s1-03-goleiro-aprende-n',
       'v4':'s1-04-ultimo-penalti-n','v5':'s1-05-falta-n','v6':'s1-06-time-do-dia-n','v7':'s1-07-como-jogar-n'}
def dur(a):
    return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',a]))
def linha_tempo(cortes):
    t=0.0; out=[]
    for c in cortes:
        out.append(t); t += (c['fim']-c['ini'])+c.get('segura',0)
    return out,t
def t_saida(f,cortes,inicios):
    i=f['corte']; c=cortes[i]
    return inicios[i]+(f['em']-c['ini'])
res = {}
bora = dur(os.path.join(NAR,'bora.wav'))
for vid in ['v0','v1','v2','v3','v4','v5','v6','v7']:
    sp = json.loads(json.dumps(specs[vid]))
    cortes = sp['cortes']; falas = sp['falas']
    orig_seg = [c.get('segura',0) for c in cortes]
    for f in falas:
        f['dur'] = dur(os.path.join(NAR, f['id']+'.wav'))/1.08
    avisos=[]
    for _ in range(20):
        inicios,total = linha_tempo(cortes); mexeu=False
        ts=[t_saida(f,cortes,inicios) for f in falas]
        for k in range(len(falas)):
            fim_k = ts[k]+falas[k]['dur']+0.12
            limite = ts[k+1] if k+1<len(falas) else total+0.3
            if fim_k>limite:
                ck=falas[k]['corte']
                if k+1<len(falas) and falas[k+1]['corte']==ck:
                    avisos.append((falas[k]['id'],falas[k+1]['id'],round(fim_k-limite,2))); continue
                cortes[ck]['segura']=cortes[ck].get('segura',0)+(fim_k-limite)+0.05
                mexeu=True; break
        if not mexeu: break
    inicios,total = linha_tempo(cortes)
    ts=[t_saida(f,cortes,inicios) for f in falas]
    dc = max(1.5, bora+0.4)
    real = dur(os.path.join(M,'v',ARQ[vid]+'.mp4'))
    print(f"\n===== {vid} {ARQ[vid]}  titulo='{sp['titulo']}'  corpo={total:.2f}s + cartao={dc:.2f}s = {total+dc:.2f}s (arquivo {real:.2f}s)")
    for i,c in enumerate(cortes):
        mov=c['fim']-c['ini']
        print(f"  corte {i}: saida {inicios[i]:6.2f}-{inicios[i]+mov:6.2f} movimento ({c['raw']} {c['ini']}-{c['fim']}) | pausa congelada {inicios[i]+mov:6.2f}-{inicios[i]+mov+c['segura']:6.2f} = {c['segura']:.2f}s (spec {orig_seg[i]})")
    nch=0
    for j,f in enumerate(falas):
        a=ts[j]; b=min(ts[j]+f['dur']+0.35, ts[j+1] if j+1<len(falas) else total)
        n=len(f['legenda']); nch+=n
        gap = (ts[j+1]-(ts[j]+f['dur'])) if j+1<len(falas) else (total-(ts[j]+f['dur']))
        print(f"  fala {f['id']}: voz {a:6.2f}-{a+f['dur']:6.2f} ({f['dur']:.2f}s) | legenda na tela {a:6.2f}-{b:6.2f} ({b-a:.2f}s, {n} car, {n/(b-a):.1f} car/s, {len(f['legenda'].split())/(b-a):.1f} pal/s) | silencio depois {gap:.2f}s | \"{f['legenda']}\"")
    print(f"  total legendas: {nch} car; avisos de encosto: {avisos}")
    res[vid]={'total':total,'cartao':dc,'inicios':inicios,'cortes':cortes,'falas':[{'id':f['id'],'t':ts[j],'dur':f['dur'],'legenda':f['legenda']} for j,f in enumerate(falas)]}
json.dump(res, open('/home/claude/work/out/linha.json','w'), indent=1, ensure_ascii=False)

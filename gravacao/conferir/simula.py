"""Simula (so em memoria, nada e gravado no repositorio) as mudancas propostas no specs e mostra a nova linha de tempo."""
import json, subprocess, sys, os, copy
M = '/home/claude/repos/midia'
specs = json.load(open(M + '/gravacao/specs_a.json'))
def dur(a): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',a]))
D = {f['id']: dur(f"{M}/gravacao/narracao/{f['id']}.wav") for v in specs.values() for f in v['falas']}
# pedacos cortados de falas existentes (sem voz nova): duracao no wav original
D.update({'v4e1': 1.85, 'v4e2': 1.50, 'v4f1': 0.72})
def roda(nome, sp):
    cortes, falas = sp['cortes'], sp['falas']
    for f in falas: f['dur'] = D[f['id']] / 1.08
    def lt():
        t = 0; o = []
        for c in cortes: o.append(t); t += c['fim'] - c['ini'] + c.get('segura', 0)
        return o, t
    def ts_(f, ini):
        c = cortes[f['corte']]
        return ini[f['corte']] + ((c['fim'] - c['ini'] + f['apos']) if 'apos' in f else (f['em'] - c['ini']))
    av = []
    for _ in range(40):
        ini, tot = lt(); ts = [ts_(f, ini) for f in falas]; mex = False
        for k in range(len(falas)):
            fim_k = ts[k] + falas[k]['dur'] + 0.12; lim = ts[k+1] if k+1 < len(falas) else tot + 0.3
            if fim_k > lim:
                ck = falas[k]['corte']
                if k+1 < len(falas) and falas[k+1]['corte'] == ck and 'apos' not in falas[k+1]: av.append((falas[k]['id'], round(fim_k-lim, 2))); continue
                cortes[ck]['segura'] = cortes[ck].get('segura', 0) + (fim_k - lim) + 0.05; mex = True; break
        if not mex: break
    ini, tot = lt(); ts = [ts_(f, ini) for f in falas]
    print(f"\n== {nome}: corpo {tot:.2f}s + cartao 1.53 = {tot+1.53:.2f}s | pausas: {[round(c.get('segura',0),2) for c in cortes]} | soma das pausas {sum(c.get('segura',0) for c in cortes):.2f}s | avisos {sorted(set(av))}")
    for f, t in zip(falas, ts): print(f"     {f['id']:5s} {t:6.2f}-{t+f['dur']:6.2f}  {f['legenda']}")
def F(sp, i): return next(f for f in sp['falas'] if f['id'] == i)

s = copy.deepcopy(specs['v1']); roda('v1 atual', s)
s = copy.deepcopy(specs['v1']); s['cortes'][0]['fim'] = 4.0; s['cortes'][1]['segura'] = 1.3; s['cortes'][2]['fim'] = 17.2; s['cortes'][3]['fim'] = 26.35; F(s, 'v1d')['em'] = 15.8; roda('v1 proposto', s)

s = copy.deepcopy(specs['v3']); s['cortes'][0]['fim'] = 3.95; s['cortes'][1]['fim'] = 17.0; s['cortes'][3]['fim'] = 30.25; F(s, 'v3f')['em'] = 28.8; roda('v3 proposto', s)

s = copy.deepcopy(specs['v4'])
s['cortes'][1].update(fim=30.9, segura=1.5); s['cortes'][2]['fim'] = 35.65; s['cortes'][4]['fim'] = 40.05; s['cortes'][5].update(fim=45.4, segura=0.8)
s['falas'] = [F(s, 'v4a'), {'id': 'v4e2', 'corte': 2, 'em': 33.5, 'legenda': 'Agora é você no gol.'}, F(s, 'v4c'), F(s, 'v4d'),
              {'id': 'v4e1', 'corte': 4, 'em': 39.85, 'legenda': 'Gol! 4 a 3!'}, {'id': 'v4f1', 'corte': 5, 'em': 44.45, 'legenda': 'PEGOU!'}]
roda('v4 proposto (sem voz nova)', s)

s = copy.deepcopy(specs['v5']); s['cortes'][1]['fim'] = 3.3; s['cortes'][3]['fim'] = 8.25; roda('v5 proposto', s)
s = copy.deepcopy(specs['v6']); s['cortes'][1]['fim'] = 3.4; s['cortes'][3]['fim'] = 9.8; roda('v6 proposto', s)
s = copy.deepcopy(specs['v0']); s['cortes'][1]['fim'] = 4.0; s['cortes'][3]['ini'] = 1.6; F(s, 'v0e')['em'] = 1.7; s['cortes'][5]['fim'] = 2.3; roda('v0 proposto (sem voz nova)', s)
s = copy.deepcopy(specs['v7']); s['cortes'][1]['fim'] = 4.7; roda('v7 proposto', s)

print('\n\n######## 2a rodada')
s = copy.deepcopy(specs['v4'])
s['cortes'][0]['segura'] = 0.9; s['cortes'][1].update(fim=30.9, segura=1.5); s['cortes'][2]['fim'] = 35.65; s['cortes'][4]['fim'] = 40.05; s['cortes'][5].update(fim=45.4, segura=0.8)
s['falas'] = [F(s, 'v4a'), {'id': 'v4e2', 'corte': 2, 'em': 33.5, 'legenda': 'Agora é você no gol.'}, F(s, 'v4c'), F(s, 'v4d'),
              {'id': 'v4e1', 'corte': 4, 'em': 39.85, 'legenda': 'Gol! 4 a 3!'}, {'id': 'v4f1', 'corte': 5, 'em': 44.45, 'legenda': 'PEGOU!'}]
roda('v4 proposto, corte 0 com segura 0.9', s)

s = copy.deepcopy(specs['v5'])
s['cortes'] = [{'raw':'v5','ini':0.2,'fim':2.1,'segura':0.3}, {'raw':'v5','ini':2.1,'fim':3.3,'segura':1.5}, {'raw':'v5','ini':3.3,'fim':4.0,'segura':0.2},
               {'raw':'v5','ini':4.6,'fim':6.6,'segura':0.3}, {'raw':'v5','ini':6.6,'fim':8.25,'segura':1.5}, {'raw':'v5','ini':8.25,'fim':9.2,'segura':0.3}]
F(s,'v5c')['corte'] = 3; F(s,'v5d')['corte'] = 4
roda('v5 com os cortes divididos no balao', s)

s = copy.deepcopy(specs['v1'])
s['cortes'] = [{'raw':'v1','ini':0.2,'fim':3.95,'segura':1.6}, {'raw':'v1','ini':3.95,'fim':4.4,'segura':0.2}, {'raw':'v1','ini':13.2,'fim':14.6,'segura':1.3},
               {'raw':'v1','ini':14.6,'fim':17.2,'segura':1.6}, {'raw':'v1','ini':17.2,'fim':18.0,'segura':0.2}, {'raw':'v1','ini':23.1,'fim':26.35,'segura':1.6}, {'raw':'v1','ini':26.35,'fim':26.9,'segura':0.3}]
for i, c in (('v1c', 2), ('v1d', 3), ('v1e', 5), ('v1f', 5)): F(s, i)['corte'] = c
F(s, 'v1d')['em'] = 15.8
roda('v1 com os cortes divididos no balao', s)

# v0 nova: abre no gol, entra o goleiro que aprende (fala v1d reaproveitada), duas falas novas curtas
novaA = "E cada gol vale ponto pro seu time."; novaB = "É o Guerra de Torcidas. Escolhe o seu time!"
print(len(novaA), len(novaB), 'creditos com 1 tag cada e 1 separador:', len('[excited] ')*2 + len(novaA) + len(novaB) + len(' [long pause] '))
D['nA'] = len(novaA) / 12.0 * 1.08; D['nB'] = len(novaB) / 12.0 * 1.08
s = {'cortes': [{'raw':'v1','ini':1.9,'fim':3.95,'segura':1.2}, {'raw':'v1','ini':14.9,'fim':17.2,'segura':1.2}, {'raw':'v5','ini':4.6,'fim':8.8,'segura':0.4},
                {'raw':'v2','ini':1.6,'fim':5.0,'segura':0.4}, {'raw':'v6','ini':9.4,'fim':14.2,'segura':0.4}, {'raw':'v7','ini':0,'fim':2.3,'segura':0.5}],
     'falas': [{'id':'v0b','corte':0,'em':3.6,'legenda':'Gol de cavadinha!'}, {'id':'v1d','corte':1,'em':15.8,'legenda':'Ih! Ficou esperando no meio. Esse goleiro aprende.'},
               {'id':'nA','corte':2,'em':4.65,'legenda':novaA}, {'id':'v0d','corte':2,'em':7.98,'legenda':'No ângulo!'},
               {'id':'v0e','corte':3,'em':1.7,'legenda':'Pergunta de boleiro…'}, {'id':'v0f','corte':3,'em':4.05,'legenda':'Acertou!'},
               {'id':'v0g','corte':4,'em':9.45,'legenda':'O Time do Dia: um clube secreto…'}, {'id':'v0h','corte':4,'em':12.55,'legenda':'Achou!'},
               {'id':'nB','corte':5,'em':0.1,'legenda':novaB}]}
roda('v0 nova (2 falas novas, estimadas a 12 car/s)', s)

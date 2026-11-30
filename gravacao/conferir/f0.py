import parselmouth, numpy as np, sys, os, json
M = sys.argv[1]
specs = json.load(open(os.path.join(M, 'gravacao/specs_a.json')))
tudo = []; linhas = []
for vid in ['v0', 'v1', 'v2', 'v3', 'v4', 'v5', 'v6', 'v7']:
    for f in specs[vid]['falas']:
        s = parselmouth.Sound(os.path.join(M, 'gravacao/narracao', f['id'] + '.wav'))
        p = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; p = p[p > 0]
        tudo.extend(p.tolist()); linhas.append((f['id'], np.median(p), np.percentile(p, 10), np.percentile(p, 90), f['legenda']))
for l in linhas: print(f"{l[0]}: mediana {l[1]:4.0f} Hz  p10 {l[2]:4.0f}  p90 {l[3]:4.0f}  {l[4]}")
t = np.array(tudo)
print(f"\nGERAL: mediana {np.median(t):.0f} Hz | p10 {np.percentile(t,10):.0f} | p25 {np.percentile(t,25):.0f} | p75 {np.percentile(t,75):.0f} | p90 {np.percentile(t,90):.0f}")
print(f"tempo de voz abaixo de 150 Hz: {100*(t<150).mean():.0f}% | 150-220: {100*((t>=150)&(t<220)).mean():.0f}% | 220-300: {100*((t>=220)&(t<300)).mean():.0f}% | acima de 300: {100*(t>=300).mean():.0f}%")

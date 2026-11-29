# Gravação dos vídeos das redes (Chat)

Ferramentas do Chat para gravar os vídeos do próprio jogo. Não fazem parte do jogo e nunca vão para o repositório do jogo.

1. Clone de `walterkaue/guerra-de-torcidas`, `npm ci`, aplicar `git apply clone-do-jogo.patch` (só desenvolvimento: `&jeitos=` por cobrança e `window.__falso.zonaPara()` no `penaltiFalso`, `&real=`/`&real2=` no `provaFalsa`, log dos sons em `som.ts`), copiar `trilha.html` para `dev/` e `trilha.ts` para `src/dev/`, `npm run dev -- --port 5173`.
2. Pênaltis: `python3 penaltis.py '{"url": "...?penaltiFalso&motor=2&jeitos=limpo,encaixou,limpo&semBoneco&qualidade=alta#disputa/<id>", "lances": ["cavadinha", "defesa", ["canto", 0, 0, 0]], "saida": "v1raw.mp4", "extra": 75, "semente": 7, "prefs": {"time": "sao-paulo"}}'` → vídeo bruto e `.json` com as fases por quadro e os sons.
3. Prova: `python3 prova_rt.py v2raw.mp4` (tempo real pelo screencast; o tempo virtual trava o print depois do toque na resposta).
4. Faixa e cartão: `python3 artes.py '[{"tipo":"faixa","l1":"...","l2":"...","saida":"faixa.png"},{"tipo":"cartao","saida":"cartao.png"}]'`.
5. Montagem: `montar.montar(bruto, sons, [(quadro_ini, quadro_fim), ...], [(faixa.png, seg_ini, seg_fim)], saida)` — corta, refaz o som do jogo pelo `trilha.html`, põe a faixa e o cartão final de 1,5 s.

Cuidados: o `Page.captureScreenshot` do CDP desfaz a escala do Playwright (por isso o `Emulation.setDeviceMetricsOverride` com escala 3); a gravação dos pênaltis trava ~1,5 s depois do último lance da partida (terminar o roteiro antes do fim da disputa ou parar o processo e usar o vídeo que já saiu); o overlay do ffmpeg precisa de `shortest=1`.

## Vídeos narrados (lote A, 29/11)

6. Narração: voz "Narrador Guerra de Torcidas" no ElevenLabs (voice_id `cklOltc7J2j14qKEEJ7s`, modelo `eleven_v4`, plano Free: crédito "Voz: ElevenLabs (elevenlabs.io)" na legenda). Um pedido por vídeo, com as falas separadas por `[long pause]`; `dividir.py` corta nas pausas e `aparar.py` tira o silêncio das pontas e encurta as pausas internas. O contêiner precisa do domínio `elevenlabsusercontent.com` liberado nas Capacidades do claude.ai.
7. Montagem: `python3 montar2.py specs_a.json v1` — moldura com o título em amarelo e a legenda da fala em cima (nada cobre o jogo), o jogo inteiro embaixo, pausa com zoom lento depois dos lances (estica sozinha para a fala caber), narração 8% mais rápida, som do jogo baixo por baixo da voz e cartão final com o "Bora pro jogo!". As falas são presas a um momento do bruto (`corte` + `em`). Áudio final em -14 LUFS.

## Lote A ajustado (29/11, noite, pelo parecer de direção)

8. O que mudou na montagem (as chaves novas do specs estão no cabeçalho do `montar2.py`):
   - **Pausa no balão:** o corte é dividido no quadro em que o balão do narrador do jogo está cheio (`fim` = esse instante, `segura` ~1.5) e outro corte retoma do mesmo instante. O balão dura só 0,3 a 0,5 s no bruto: sem isso, a pausa congela a tela já sem ele.
   - **Fala no evento do jogo:** a fala do lance entra na hora do som de rede, defesa ou barreira do log (`sons/`), não quando a bola parece chegar. Na cavadinha a bola fica 0,5 s na frente do goleiro antes de a defesa acontecer.
   - **Moldura:** faixa de 360 px, título em `top: 158` (sai dos 150 px de cima), legenda entre x 120 e 960, com as linhas equilibradas.
   - **Cartão final** de 2,5 s, com o "Bora pro jogo!" 0,4 s depois; a última fala não é mais cortada.
   - **`recorte_topo`** (Prova: 447) tira o cabeçalho da tela do jogo para as 4 alternativas ficarem acima dos 350 px de baixo.
   - **`cama`**: fundo baixo de torcida nos vídeos que ficavam em silêncio digital entre as falas (apresentação, Prova, último pênalti, Time do Dia e como jogar). Pede o `trilha.ts` desta pasta (`somCama`).
9. **Brutos reconstituídos.** Os brutos do lote A se perderam com o contêiner. Para o ajuste, `reconstituir/limites.py` achou o quadro em que cada corte começa nos vídeos narrados do commit `12682b9` e `reconstituir/pseudo.py` devolveu cada quadro à hora do bruto (894×1590, sem perda). Os vídeos ajustados são, por isso, uma 2ª geração de imagem. No Time do Dia, o trecho 3,07 a 4,30 s do bruto (que não estava em nenhum vídeo) foi montado com a grade do quadro de 4,30 s e a caixa de busca do quadro de 2,97 s. Logs de som em `sons/`: v1, v3 e v5 de uma regravação com os mesmos gestos (os tempos batem com o original); v4 do `v4sons.json`; v7 de uma regravação alinhada pelo início do arraste.
10. **Brutos guardados.** `brutos/v1raw.mp4` a `v7raw.mp4` são os brutos reconstituídos, em cópia compacta (894×1590, H.264 4:4:4, crf 12; 48 MB no total; 47 dB ou mais contra a cópia sem perda). O `.vercelignore` da raiz tira essa pasta da publicação. Os logs de som estão em `sons/` e o cartão final em `cartao.png`. Para remontar numa conversa nova, depois do passo 1: `mkdir -p ~/grav/nar && cp brutos/*.mp4 sons/*.json cartao.png ~/grav/ && cp narracao/*.wav ~/grav/nar/ && GRAV=~/grav python3 montar2.py specs_a.json v1` (o vídeo sai em `~/grav/out2/`).
    **Daqui em diante:** guardar aqui o bruto e o `.json` de cada gravação antes de fechar a conversa (cópia compacta: `ffmpeg -i bruto.mp4 -c:v libx264 -crf 12 -pix_fmt yuv444p -an brutos/<id>raw.mp4`). Sem eles, qualquer ajuste pede regravar ou reconstituir.
11. Voz: 2 falas novas na apresentação (`v0j`, `v0k`; 112 créditos, um pedido, uma tomada). `v4e1`, `v4e2` e `v4f1` são recortes de falas que já existiam. A fala `v1d` é reaproveitada na apresentação.


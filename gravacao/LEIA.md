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

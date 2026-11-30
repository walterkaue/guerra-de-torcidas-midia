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

## Conferência e aprendizados do lote A (29 e 30/11)

12. **Scripts de conferência** em `conferir/` (escritos no chat do ajuste; os caminhos estão fixos em `/home/claude/grav` e `/home/claude/work`: ajustar ao usar):
    - `qa.py`: duração, formato, volume (LUFS), pico, silêncios, trechos sem voz e a posição do título e da legenda de cada vídeo.
    - `balao.py`: em que tempo o balão do narrador do jogo aparece e some (para marcar o `fim` do corte da pausa).
    - `pausas.py`: folha com o quadro em que cada pausa congela, para ver se o balão está cheio.
    - `janela.py`: tira de quadros numa janela de tempo, com busca exata. `folhas.py`: folha de contato a cada 0,5 s, com as áreas que a rede cobre.
    - `medir.py`: caixa do título e da legenda. `niveis.py`, `falas.py` e `f0.py`: volume por trecho e, por fala, duração, ritmo, volume e altura da voz.
    - `linha.py` e `simula.py`: linha do tempo do vídeo a partir do specs, e a previsão de uma mudança antes de montar.
    - `confere_bruto.py`: compara um bruto com o vídeo publicado, quadro a quadro.
13. **O que a conferência ensinou:**
    - **A hora do lance é a do som, não a da imagem.** Na cavadinha, o evento do jogo (som, torcida e balão) vem ~1,55 s depois do chute, e a bola fica meio segundo na frente do goleiro antes disso. Ler a defesa pelo quadro adianta a fala: usar sempre o log de sons. O 1º parecer do lote A errou nisso em dois vídeos.
    - **Balão:** aparece de 0,02 a 0,1 s depois do evento e dura de 0,3 a 0,5 s. A pausa só pega o balão se o corte terminar dentro dessa janela.
    - **Folha de contato com o filtro `fps=2` do ffmpeg marca o tempo 0,25 s adiantado.** Para tempo exato, `janela.py`.
    - **Metas medidas:** volume de −14 LUFS (saiu entre −13,6 e −14,2), pico até −1,4 dBFS, fundo de torcida a −42,5 LUFS (o trecho mais quieto do vídeo fica perto de −38), título com o topo em y 150 ou mais, legenda entre x 120 e 960.
    - **O Chat não ouve.** Fala nova, recorte de fala e fundo de torcida precisam do ouvido do Kauê: dizer isso na entrega.
    - **ElevenLabs pelo conector:** o padrão gera 2 tomadas e gasta o dobro. Pedir a estimativa antes e gerar com 1 tomada; um pedido por vídeo, com as falas separadas por `[long pause]`, depois `dividir.py` e `aparar.py`. 1 crédito por caractere, tags incluídas.
    - **O bruto precisa sobrar 1 s depois do último corte:** o `montar2.py` busca o quadro final da pausa pelo número do quadro.
    - **Buffer:** o conector troca o vídeo de um post já agendado sem mudar a hora (`edit_post` com `assets`) e liga o selo de IA. A duração que o Buffer devolve serve para conferir se ele pegou a versão certa. YouTube: 2 posts por dia. Plano grátis: 10 agendados por canal.
    - **Tamanho do lote:** 8 vídeos narrados, com conferência, ocupam uma conversa inteira. Lote maior, dividir.
    - **Encaixe antes de gravar:** conferir o que já está agendado em cada canal (limite por dia, vagas e modo repetido) antes de fechar o calendário de um lote.


## Lote B, 1ª parte (30/11): b1 a b8

14. **Ferramentas novas** (nesta pasta):
    - `tlances.py`: ensaio em tempo real de uma partida dos Lances; devolve o desfecho de cada tentativa. Cada tentativa tem a própria semente: dá para combinar o gesto que deu gol na 1ª com o que deu defesa na 2ª. O gesto do ensaio deu o mesmo desfecho no `lances_rec.py` (b1 e b4).
    - `prova_b.py`: a Prova em tempo real com até 3 perguntas de verdade (`&real`, `&real2`, `&real3`) e, com `"seguir": true`, o toque em "Seguir" e a 3ª resposta.
    - `regras_rt.py` (a folha "?" dos pênaltis descendo até PONTOS), `casa_rt.py` (Casa do Santos) e `vest_rt.py` (Vestiário: uniforme 2, número 27, Salvar): screencasts em tempo real.
    - `specs_b.json`: o specs dos 8 vídeos (formato do `specs_a.json`). Brutos em `brutos/` (b1, b2, b2r, b3 a b7, b8p e b8v) e logs em `sons/`; as falas em `narracao/b?[a-f].wav`. Para remontar: `mkdir -p ~/grav/nar && cp brutos/*.mp4 sons/*.json cartao.png ~/grav/ && cp narracao/*.wav ~/grav/nar/ && GRAV=~/grav python3 montar2.py specs_b.json b1` (cópia compacta a 894×1590: o `montar2.py` escala igual).
    - `conferir/qa_ids.py`: o `qa.py` com os ids na linha de comando (`python3 conferir/qa_ids.py b1 b2`).
15. **O que aprendi:**
    - **Gravação em segundo plano trava:** o `penaltis.py` com `nohup … &` ficou parado 25 min sem gravar nenhum quadro. Em primeiro plano, a mesma partida gravou em ~4 min. Gravar em primeiro plano, uma de cada vez (o `lances_rec.py` em segundo plano funcionou).
    - **Depois de um gol nos Lances vem a cortina do replay** (faixa preta e amarela na diagonal, ~0,6 s depois do som da rede). Corte que termina depois dela congela a cortina: terminar o corte do gol até 0,5 s depois do som.
    - **Balão nos Lances e nos pênaltis:** aparece junto com o som e fica cheio por ~0,3 s. A pausa vai no som + 0,15 a 0,18 s.
    - **No screencast, o círculo do dedo aparece 0,14 s antes do toque:** o corte que congela antes de um toque precisa acabar antes disso (b5).
    - **Prova e "abre no acerto":** começar o corte ~2 s antes do toque na resposta; a pergunta é lida pela narração e o verde aparece perto de 2,2 s.
    - **Modo sem número real** (Tabela com só contas de teste): o vídeo mostra a regra do jogo, que já existe na tela (a folha "?" com a tabela de PONTOS), em vez de ranking.
    - **Fundo de torcida (`cama`) em todos:** mesmo com som do jogo, os trechos de "A jogada" e de mira ficavam 1 a 1,5 s em silêncio digital.
16. **Créditos de voz:** 1.964 nos 8 vídeos (um pedido por vídeo, uma tomada). A conta do ElevenLabs também é usada pela A Banca (segunda de manhã): conferir o saldo antes de cada lote.


## Capas (30/11)

17. **Capa em todo vídeo (rota B, aprovada pelo Kauê em 30/11).** A capa que o Buffer mandava era o 1º quadro (tela do jogo parada, sem chamada) e a grade do Instagram corta em 3:4, o que tirava o título.
    - `capas/capa.py capas/capas.json`: desenha a capa 1080×1920 (etiqueta do jogo, chamada de 2 linhas, faixa amarela, o lance embaixo, selo opcional), com as fontes e a marca do jogo (`public/fontes`, `public/marca.svg` do repositório do jogo, por clone esparso). O fundo é um quadro do vídeo narrado recortado na área do jogo (`crop=878:1560:101:360,scale=894:1590`) ou do bruto; `zoom`, `fx`, `fy` e `fy_alvo` enquadram o lance.
    - `capas/prepor.sh capa.png video-n.mp4 video-c.mp4`: põe a capa nos primeiros 0,3 s (silêncio por baixo) e reencoda (H.264 veryfast CRF 18, AAC 192k). A duração cresce 0,3 s.
    - **Regras:** tudo que importa entre y 240 e 1680 (recorte 3:4 da grade do Instagram e do TikTok); chamada curta que promete e não repete a legenda; selo só quando o número não aparece no próprio quadro; capa de pergunta não mostra a resposta.
    - **Buffer:** vídeo `-c` com `metadata.thumbnailOffset: 100` no Instagram e no TikTok; no YouTube não há escolha de capa pelo Buffer (o 1º quadro já ajuda). Reel já publicado: só o Kauê troca a capa, no app (⋯ → Editar → Editar capa → da galeria).
    - Conferir sempre a folha das capas no recorte 3:4 antes de subir (`capas/grade.png`).

## Série "Lembra desse?" (30/11)

18. **Lembra desse? (decisão do Kauê em 30/11, 14h32; regras completas em `claude/serie-lembra-desse.md`, na base do Chat).** O lance histórico do catálogo (`dados/lances/lote-*.csv` do repositório do jogo) recriado no jogo, para o torcedor daquele time reviver o momento e tentar carimbar.
    - **Cadência:** terça, quinta e domingo às 18h, a partir de 06/12; time sempre diferente (os 19 da série antes de repetir; Chapecoense fora, porque os lances dela são da campanha de 2016).
    - **Vídeo:** `lances_rec.py` abrindo o lance pelo título; **o título do lance fica visível na moldura** (antes ficava escondido) se não citar competição; se citar ("A falta da Recopa", "da Copa do Brasil", "da Sul-Americana", "da primeira Libertadores"), a moldura usa a chamada própria do `serie-lembra-desse.md`. A ficha (com nomes) nunca aparece. Nos primeiros 2 s, **placa de época** sobre o lance armado: data · estádio · minuto (só o que a ficha diz; placar só o final). Fecho: a tentativa que **carimba** (gol no mesmo lugar do gol de verdade, +8); pode haver uma tentativa errada antes. Cartão final de sempre.
    - **Som:** **sem voz por padrão** (som do jogo e fundo de torcida), para caber nos créditos (rotina diária, D4); 1 fala curta só quando sobrar crédito no mês (o LD1 tem). Sem voz, a legenda não leva "Voz: ElevenLabs" e o post não leva selo de IA.
    - **Capa:** rota B com a etiqueta "LEMBRA DESSE?" e a chamada do lance (item 17).
    - **Legenda:** modelo de 4 blocos do `serie-lembra-desse.md` (memória, sentimento, desafio de carimbar, pergunta para comentário), só com fatos da ficha, sem nome de pessoa nem de competição. Arquivo `legendas/ld<n>.md`.

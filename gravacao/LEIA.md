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
    - **Som:** **sem voz por padrão** (som do jogo e fundo de torcida), para caber nos créditos (rotina diária, D4); 1 fala curta só quando sobrar crédito no mês (o LD1 tem). Sem voz, a legenda não leva "Voz: ElevenLabs"; o selo de IA fica ligado (decisão do Kauê em 01/12, item 22).
    - **Capa:** rota B com a etiqueta "LEMBRA DESSE?" e a chamada do lance (item 17).
    - **Legenda:** modelo de 4 blocos do `serie-lembra-desse.md` (memória, sentimento, desafio de carimbar, pergunta para comentário), só com fatos da ficha, sem nome de pessoa nem de competição. Arquivo `legendas/ld<n>.md`.

## Cartões: carrossel, Photo Mode e Story (01/12)

20. **Gerador de cartões (Ofensiva, decisão do Kauê em 01/12, 10h24).** `python3 gravacao/cartoes/cartao.py gravacao/cartoes/cartoes.json [ids]` (da raiz; com o clone do jogo em `/home/claude/jogo` ou `JOGO=...`, para as fontes e a marca). Uma entrada do `cartoes.json` = um cartão (uma imagem), no estilo do `capas/capa.py`; a imagem sai em `c/<id>.jpg` (ids `ct<n>-<slide>` nos carrosséis, `st<n>-<k>` nos Stories, `ex-` nos exemplos de modelo). O cabeçalho do `cartao.py` descreve os campos.
    - **Formatos:** `3x4` (1080×1440: carrossel do Instagram e Photo Mode do TikTok) e `story` (1080×1920). **JPEG**, porque o Instagram não publica PNG pela API.
    - **Tipos:** `capa` (etiqueta, chamada de 2 linhas, faixa amarela, quadro do jogo, "ARRASTA ›"), `passo` (número ou ponto, título, uma frase, quadro), `pergunta` (4 alternativas no visual da Prova), `resposta` (a certa em verde, a nota e a fonte), `tdd` (as linhas de pistas do Time do Dia, no visual do jogo) e `final` (marca, "BORA PRO JOGO!" ou a chamada do cartão, uma linha e o endereço).
    - **Quadros do próprio jogo:** `fundo` com `{"video": "gravacao/brutos/<id>raw.mp4", "t": s}` (quadro exato) ou um PNG de `capas/fundos/`. **Os tempos das folhas de contato (`fps=1`) ficam ~0,5 s adiantados:** confira o quadro com uma tira (`janela.py` ou `ffmpeg -ss t -i … -frames:v 1`) antes de escolher. Não use os quadros de abertura dos pênaltis que mostram a placa da disputa histórica ("SEMIFINAL DE 2022…", "QUARTAS DE FINAL DE 2019…"): citam competição.
    - **Áreas livres:** story, as da regra 4 (150 em cima, 350 embaixo, 120 à direita); 3:4, y 60 a 1320 e x 80 a 960, porque o TikTok mostra o 3:4 no meio da tela 9:16 e a legenda cobre os últimos ~110 px.
    - **Time do Dia:** `python3 gravacao/cartoes/tdd.py <secreto> <chute1> … <secreto>` monta as linhas com a mesma regra do jogo (`src/jogo/timeDoDia.ts`) a partir de `dados/clubes-do-dia.csv`; o secreto vem de `dia_sorteio` (só leitura) e só se usa depois da 0h do dia seguinte. Os chutes são um caminho de exemplo (não é a partida de ninguém): o texto não diz que alguém jogou assim.
    - **Modelos (aprovados pelo Kauê em 01/12, 12h06; daqui em diante ele só revisa a folha):** (a) Prova (capa com a pergunta resumida, a pergunta com as 4 alternativas, a resposta no último antes do final; só pergunta sem nome de pessoa nem de competição); (b) Time do Dia de ontem (capa, chutes 1 e 2, chute 3, a resposta, final); (c) como jogar em passos; (d) um lance com a pergunta "canto ou cavadinha?" (na falta, "barreira ou ângulo?"). Stories: pergunta, resposta e "Bora pro jogo" com o adesivo de link.
    - **Buffer:** imagens em `https://guerra-de-torcidas-midia.vercel.app/c/<id>.jpg` (o site publica a pasta `c/` sozinho a cada push na `main`; confira com o conector da Vercel, `web_fetch_vercel_url`, porque o `vercel.app` não abre do contêiner). Carrossel: Instagram `type: post`, `shouldShareToFeed: true`, uma imagem por `assets`, com `altText`. Photo Mode: TikTok com as imagens em `assets` e `metadata.tiktok.title` (o selo de IA do Buffer é só de vídeo). Story: Instagram `type: story`, um post por cartão, `link` (adesivo) e `stickerFields.text`. **Rascunho não ocupa vaga dos 10 agendados**; Story ocupa uma vaga por cartão.
    - **Legendas** em `legendas/<id>.md`: Instagram com a palavra de busca nos ~60 primeiros caracteres e "Link no perfil" no fim; TikTok com o termo na 1ª linha e a linha `Palavras-chave (TikTok): X; Y`; a hipótese do carrossel (uma variável) e a linha do selo de IA (ligado, decisão de 01/12). Sem a linha "Voz: ElevenLabs" (cartão não tem voz).
    - **Decisões do Kauê na folha de 01/12, 12h06:** os 4 modelos aprovados; **selo de IA ligado** onde o canal aceita (Instagram, carrossel e Story; no Photo Mode do TikTok o Buffer não tem o campo); **Stories sim**, 3 cartões por dia (pergunta, resposta, "Bora pro jogo" com o adesivo `?de=ig`), cada um ocupando uma vaga da fila do Instagram.
    - **Aprendizados de 01/12 (valem também para capa e vídeo):** quadro exato só com `-ss` depois do `-i`; a Anton desenha "1º" como expoente (escreva "chute 1", "até o pênalti"); texto do cartão com altura calculada pelo número de linhas, para não encostar na faixa; escurecer fundo com uma camada `rgba` por cima (o `filter` de CSS não pega no screenshot); selo de número só quando o número não aparece no quadro; cavadinha não existe na falta, e no cara a cara só passa pelo goleiro que sai 3 m ou mais; o que o conector do Buffer não confirma (carrossel aparecer como carrossel, Photo Mode como fotos, adesivo de link) só o 1º post publicado confirma.
    - **Folha de aprovação:** `montage c/<id>-*.jpg -tile Nx1 -geometry 270x360+6+6` por carrossel, juntando as linhas numa folha 3:4 (`c/folha-AAAA-MM-DD.jpg`).

## Lote B, 2ª parte antecipada (01/12): b10 a b14

21. **O que entrou e o que ensinou** (`specs_b2.json`; brutos `b10`, `b11`, `b11r`, `b11p`, `b12`, `b13`, `b14` e `b14p` em `brutos/`, logs em `sons/`, falas `narracao/b1[0-4]?.wav`):
    - **"Manda pro grupo" sem mentira:** `b11_rt.py` refaz a partida dos Lances com os mesmos gestos do `lances_rec.py` (mesmo desfecho) e grava em tempo real só o resultado e o toque em "Card" (com `card.desligados: ["link"]` nas prefs, o card sai sem o link). `b14_rt.py` é o `dia_rt.py` com toques depois do fim (`pos`) e com o `navigator.share` trocado por um que guarda o texto: imprime o texto exato do botão Emoji (`SHARE ...`). `placa.py` desenha a placa "É ISSO QUE VAI JUNTO" com o texto exato (o link do clone é de mentira, `?l=ABCD2345`: a placa mostra só o endereço do jogo).
    - **Código de desafio de mentira na tela:** a prévia "VAI JUNTO NO WHATSAPP" do resultado dos Lances mostra `?l=ABCD2345`. O bruto guardado (`b11rraw`) já tem a linha do link borrada só enquanto a prévia aparece (`boxblur` em x 150, y 1020, 820×62, de 1,1 s até o toque no Card). Nunca borrar o vídeo inteiro: a mesma faixa cai no "TELÃO · SÓ O PLACAR" da tela SEU CARD.
    - **`lances_rec.py` trava no resultado:** com `extra` 150 o processo parou na troca para a tela de fim de jogo e não gravou mais nada; com `extra` 60 terminou (o gol fica 1,2 s antes do fim). Resultado e telas depois do jogo: tempo real (screencast).
    - **Time do Dia de um dia que passou:** `?diaFalso=<clube>&diaData=AAAA-MM-DD&diaNumero=N&semDesempenho` (o `semDesempenho` tira posição e recorde inventados). O clube e o número vêm da `dia_sorteio` (conector do Supabase, só leitura; nº = dias desde 20/10/2026 + 1). A tela ainda diz "ERA O TIME DE HOJE".
    - **Pênaltis:** as zonas do `penaltis.py` são 0 a 2 embaixo e 3 a 5 em cima (esquerda, meio, direita). Mirar no centro da zona dá "COLOCADO +6"; canto rasteiro `["canto", 0, -34, 12]` deu +8 e ângulo `["canto", 5, 34, -16]` deu +12. Na defesa, o `extra` conta do toque, não do desfecho: deixe 170 para a última defesa aparecer.
    - **Pausa no balão:** sem o corte curto de retomada (o de 0,2 s depois da pausa), o `montar2.py` estica a pausa no quadro do balão cheio, e não num quadro em que ele já sumiu.
    - **Sem servidor:** o contêiner não alcança o Supabase do jogo, então o clone não grava partida no banco de verdade (o card avisa "Sem conexão pro boneco agora").
    - **Exportação (regra 12, teste de 01/12):** `capas/prepor709.sh` é o `prepor.sh` com a conversão para a matriz BT.709 (capa e vídeo), as etiquetas de cor `bt709`/`tv` e o áudio em 48 kHz. Teste no b10: o amarelo do título (origem 233,199,90) saía 235,195,84 no `-c` antigo lido como 709 (como um celular lê vídeo HD sem etiqueta) e sai 231,196,89 no novo; erro médio da capa 2,68 → 2,19, e de um quadro do jogo 2,99 → 2,39 (a diferença que sobra é da compressão de cor). Os 5 `-c` do b10 a b14 saíram assim; os 16 de antes não foram mexidos.
    - **ElevenLabs:** o `account_get_usage` atrasa alguns minutos; some o `credit_costs` de cada geração para saber o saldo. Gasto: 245 (b11) + 229 (b14) + 221 (b10) + 249 (b12) + 189 (b13) = 1.133.

## Vídeos sem voz (01/12): r1, LD2 a LD4 e sv1 a sv4

22. **Sem voz (item 5 da Ofensiva; ids `r` e `sv`, e a série "Lembra desse?" sem voz).** Só o som do jogo, o fundo de torcida e a legenda da fala na tela; sem "Bora pro jogo!" falado (é voz do ElevenLabs) e sem a linha "Voz: ElevenLabs" na legenda; selo de IA ligado (decisão do Kauê no prompt de 01/12).
    - **Montagem:** `GRAV=~/grav python3 montar_sv.py specs_sv.json r1-ig r1-tt ld2 ...` (sai em `$GRAV/out_sv/`). Mesma moldura do `montar2.py`; as falas não têm áudio (`dur` opcional, padrão ~14 caracteres por segundo, entre 1,4 e 3,2 s) e as pausas esticam para a leitura caber. `placa` desenha a placa de época do "Lembra desse?" (`l1` data, `l2` lugar e minuto, `a`/`b` em segundos, `top`). `sons_extra` põe o apito e a festa nos modos sem som (Prova: `[["somApito",[false],t],["somTorcida",["festa"],t]]`). Depois, a capa: `capas/prepor709_sv.sh capa.png out_sv/<id>.mp4 v/<nome>-c.mp4` (a capa vira 709; o vídeo, que já sai 709 do `montar_sv.py`, não é reconvertido). O `capas/prepor709.sh` (item 21) é para vídeo do `montar2.py` (601): ele converte os dois.
    - **Áudio sem voz:** o loudnorm linear parava em ~-16,5 LUFS por causa dos picos da rede e da festa; o `montar_sv.py` faz ganho + limitador rápido (pico 0,79) e mede de novo até -14 ±0,3 (saiu -13,7 a -14,5, pico -1,4 a -1,9 dBFS, 48 kHz). A cama fica `cama_rel` dB abaixo do som do jogo (padrão -21): nos trechos parados e no cartão final ela fica perto de -32 LUFS momentâneo.
    - **Cor (regra 12):** os `-c` novos saem com a matriz 709 e etiquetados (`bt709`/`tv`). Teste no r1 (cartão final contra o `cartao.png`, lido como 709): o verde do fundo (14, 70, 37) sai 12, 67, 34 no 709 e 10, 62, 37 no 601 sem etiqueta (o verde puxa para azul); sobra no 709 um escurecimento de 2 a 4 pontos, da conversão e da compressão. Junto com o teste do b10 (item 21), confirma a regra.
    - **Reativo sem time:** no pênalti, `recorte_topo` 190 tira o placar da disputa (com os nomes dos times) do quadro; o batedor fica com as cores do clube da disputa.
    - **Lances, achados:** o `tlances.py` e o `lances_rec.py` devolvem agora também `recriou` (carimbou). A lista dos Lances só mostra os lances do time das prefs (passe o `time` do lance). Zonas: `zonaDoPonto` usa y ≥ 0,5 = em cima; o "meio" é |x| < 1/3. Com o goleiro parado no centro (sem `goleiro_x`), o chute no meio é defendido: no Gol Iluminado o carimbo saiu em x 0,29 (alvo (238, 160)). Na 2ª tentativa o goleiro já espera onde foi a 1ª: o carimbo vem na 1ª (Virada em Lima (185, 140); Virada do Século (180, 310), embaixo). Na falta da Copa do Brasil (Corinthians, semente 9), (200, 150) bate na barreira e (255, 138) vai no ângulo. No cara a cara, o toque curto no meio vira cavadinha e o jogo responde "Cavadinha no colo do goleiro!".
    - **Prova sem voz:** o `prova_b.py` não grava log de som; o `sv4raw.mp4.json` tem os momentos do verde (pelo pixel do botão: 3,80 e 9,23 s), usados no `sons_extra`.
    - Brutos em `brutos/` (r1, ld2, ld3, ld4, sv1 a sv4) e logs em `sons/`.

## Sem voz, 2ª conversa (02/12): sv5 a sv11

23. **Casa, vestiário e como jogar sem voz** (`specs_sv.json`, ids `sv5` a `sv11`; brutos e logs em `brutos/` e `sons/`):
    - `sv_rt.py casa <time> <saida>` (estádio, sala de troféus com o total, Cores e manto) e `sv_rt.py vest <time> <numero> <saida>` (Uniforme 2, número novo, Salvar): screencasts em tempo real, no molde do `casa_rt.py` e do `vest_rt.py`, com o time por argumento. Como jogar: `comojogar_rt.gravar(saida, '<Nome na lista>', alvo)` (o 1º acesso inteiro até o 1º gol do aquecimento).
    - **Recorde do clube aqui:** a linha da Casa cita a competição (e às vezes uma derrota, como a do Galo). O `sv_rt.py casa` deixa só esse valor borrado (texto transparente com sombra, que aparece no screencast; o `filter` de CSS não aparece). **Nome de estádio com nome de pessoa** (Mineirão, Couto Pereira, Morumbi, Barradão, Maião, Condá, Nabi Abi Chedid…) entra no quadro: escolha para a Casa os times com estádio sem nome de pessoa (Athletico-PR, Atlético-MG, Bahia, Corinthians, Grêmio, Palmeiras, Remo).
    - **Como jogar aberto no gol (regra 1):** 1º corte no chute e no balão "É GOL!" (raw ~7,1 a 8,9), depois o começo (time, idade, arraste) e o gol de novo no fim. O corte da idade vai de ~3,3 a 4,88 (a tela troca para o aquecimento em ~4,96).
    - **Volume sem som de jogo:** a Casa e o vestiário só têm a cama; com 2 "festa" (`sons_extra`) o `montar_sv.py` chega a −14,4. No como jogar (chute e festa) e numa Casa ele parou entre −16 e −18: subir depois com `volume` + `alimiter` (limite 0,79), medindo até −14 ±0,3, sem reconverter o vídeo.
    - Capas: o quadro do manto (raw ~10,5) ou do boneco (~9,5) com zoom 1,35 a 1,5; a etiqueta "CORES E MANTO" fica cortada na beirada (aceito). Folha 3:4 em `capas/grade-sv2.png` e `c/folha-2026-12-02-sv.jpg`.

# Calendário das redes (interno do Chat)

> Fonte única do que vai para o TikTok, o Instagram e o YouTube. Quem mexe: o Chat. Quem aprova: o Kauê, por lote. Criado em 29/11/2026 (15h40). A tarefa diária de agenda lê este arquivo e só agenda post com status **aprovado**.

## Regras do calendário

- **3 posts por dia** no TikTok e no Instagram (11h30, 18h e 21h); **2 no YouTube** (o Buffer não aceita mais): o Desafio e o Lance. Nos sábados de vídeo longo, o YouTube fica com o longo e o Lance.
- **Fase 1, Funcionalidades (30/11 a 05/12):** cada modo e cada tela do jogo, sempre com um time como protagonista.
- **Fase 2, Rodada das torcidas (06 a 21/12):** cada post é de um time, variando o modo e o gancho. Meta: **3 aparições de cada um dos 20 times** até 21/12 (o clássico conta para os dois). Palmeiras e Grêmio só depois da final de 06/12.
- **Fase 3, Dias temáticos (a partir de 14/12):** seg pênaltis, ter faltas, qua Prova, qui cara a cara, sex defesa e desafio, sáb clássicos, dom tabela da semana. Os times seguem girando dentro do tema.
- **Narração:** a voz do Narrador (ElevenLabs, plano Free): fala curta, até ~220 caracteres por vídeo curto; os sons do jogo ficam por baixo; a legenda da fala substitui a faixa. **Free exige crédito:** "Voz: ElevenLabs (elevenlabs.io)" na legenda e na descrição do YouTube. Selo de IA nos três.
- **Série "Lembra desse?" (30/11, 14h32, decisão do Kauê):** 3 por semana (terça, quinta e domingo, 18h, a partir de dom 06/12), sempre um time diferente, até passar pelos 19 da série antes de repetir (a Chapecoense fica fora: os lances dela são da campanha de 2016). É o lance histórico do catálogo recriado no jogo, com a memória do lance real na placa, na capa e na legenda, para emocionar a torcida daquele time e puxar comentário; o fecho é o desafio de carimbar (+8). Sem nome de pessoa e sem nome de competição (título do lance que cita competição vira chamada própria); a ficha não aparece. Regras completas, ordem dos times e modelo de legenda: `claude/serie-lembra-desse.md` (base do Chat) e `gravacao/LEIA.md`, item 18.
- **Capa (30/11, rota B aprovada pelo Kauê):** todo vídeo começa com a capa por 0,3 s (arquivo `v/<nome>-c.mp4`; o `-n` é a versão sem capa e não vai mais para o Buffer). Moldura fixa: etiqueta do jogo (PÊNALTI, FALTA, CARA A CARA, PROVA DE BOLEIRO, TIME DO DIA…), chamada de 2 linhas (branco + amarelo), faixa amarela inclinada e o lance embaixo; tudo que importa dentro do recorte 3:4 (y 240 a 1680). Ao agendar no Buffer: `assets` com `metadata.thumbnailOffset: 100` no Instagram e no TikTok (o YouTube não aceita escolher a capa pelo Buffer). Como fazer: `gravacao/LEIA.md`, item 17.
- **Cartões (Ofensiva, 01/12; gerador no `gravacao/LEIA.md`, item 20):** carrosséis do Instagram às 13h30 e às 16h (1 em 02/12, 1 em 03/12 e 2 por dia de 04 a 13/12), em 1080×1440, ids `ct`; Photo Mode no TikTok com os mesmos cartões, 1 por dia a partir de 04/12; Stories de 3 cartões por dia a partir de 04/12 **só com o teste "passou" e o ok do Kauê** (ids `st`). Imagens em `c/<id>.jpg` (JPEG: o Instagram não publica PNG pela API), servidas em `guerra-de-torcidas-midia.vercel.app/c/`. Cada carrossel testa **uma variável**, com a hipótese escrita antes (`legendas/<id>.md` e a tabela abaixo); a leitura só descreve. O mesmo modo nunca a menos de 24 h no mesmo canal vale também para os cartões (o rodízio está na tabela). Hashtags e palavra de busca como nos vídeos; sem a linha "Voz: ElevenLabs".
- **Hashtags e título do YouTube (marcadores, 30/11; `gravacao/LEIA.md`, item 19):** Instagram e TikTok com 3 a 5 hashtags, YouTube com 3; a do time sai da tabela dos 20 (uma por post; `#ecbahia`, `#santosfc`, `#clubedoremo`, `#saopaulofc`, `#ecvitoria`, `#cruzeiroesporteclube`…) e, no YouTube, entra no lugar de `#futebol`; Time do Dia e Prova sem time não levam time; título do YouTube com o time como torcida ("pro Vasco"), até 60 caracteres.
- **Nunca:** número inventado (tabela só com dado real), nome de pessoa real, nome de competição, escudo, Palpite. Tela da Casa sem as fichas com nome de jogador. Checklist de tom do `docs/narrador.md` em toda legenda e narração.

## Fluxo (antecedência)

| Quando | O quê | Quem |
|---|---|---|
| D-4 | roteiro por cena + texto da narração aqui | Chat |
| D-3 | narração, gravação, montagem, vídeo em `v/`, legendas em `legendas/` | Chat |
| D-2 | o lote vai numa mensagem só para o Kauê aprovar | Kauê |
| D-1 | agendar no Buffer (tarefa diária, 22h13) | Chat |
| D+1 | "chegou" e "entrou" por rede; ajusta o lote seguinte | Chat |

**Lotes:** A = 30/11 a 01/12 (hoje, 29/11) · B = 02 a 06/12 (produzir até 01/12) · C = 07 a 13/12 (produzir até 05/12) · D = 14 a 21/12 (produzir até 11/12).

Status: `ideia` → `roteiro` → `pronto` (vídeo e legendas no repositório) → `aprovado` → `agendado` → `publicado`.

## Posts

| Dia | Hora | Id | Time(s) | Modo | Gancho | Lote | Status |
|---|---|---|---|---|---|---|---|
| 30/11 a 06/12 | já agendado\* | a1 | (Fortaleza, resposta de 24/11) | Time do Dia | adivinhe o time em 6 chutes | A | agendado |
| 30/11 a 06/12 | já agendado\* | a2 | — | Prova | 3 segundos pra pensar | A | agendado |
| 30/11 a 06/12 | já agendado\* | a0 | vários | apresentação (~30 s) | cada gol vai pro placar da sua torcida | A | agendado |
| 30/11 a 06/12 | já agendado\* | a5 | Coritiba | falta com barreira | na barreira, depois no ângulo | A | agendado · **TikTok qua 02/12 19h: agendado no TikTok Studio (teste de entrega, ok do Kauê em 02/12, 08h28), sem post no Buffer** |
| 30/11 a 06/12 | já agendado\* | a3 | São Paulo | cavadinha | o goleiro aprende | A | agendado |
| 30/11 a 06/12 | já agendado\* | a7 | Internacional | como jogar | do link ao 1º gol | A | agendado |
| 30/11 a 06/12 | já agendado\* | a4 | Corinthians | goleiro aprende | 3 cavadinhas, a 3ª ele encaixa | A | agendado |
| ter 01/12 | 18h | b1 | Botafogo | cara a cara | na trave, defesa e no ângulo (`v/s1-b1-cara-a-cara-c.mp4`) | B1 | agendado (IG 18h); **aprovado** TikTok seg 07/12 9h30 (grade do item 5, ok 01/12 13h56) |
| ter 01/12 | 21h | b2 | Vasco | como a torcida pontua (sem ranking) | canto +8, defesa +7, a tabela de PONTOS do "?" (`v/s1-b2-como-pontua-c.mp4`) | B1 | agendado (IG 21h, TikTok 21h) |
| qua 02/12 | 11h30 | b3 | Bahia | Prova (2 perguntas de regra) | largura do gol e grande área, leva 16 ou segue? (`v/s1-b3-pergunta-regra-c.mp4`) | B1 | agendado IG qua 11h30 (publicado) e TikTok qua 21h (conferido no Buffer em 02/12) · **TikTok: o Kauê relatou em 03/12 que o TikTok removeu o b3 com a 1ª advertência (02/12); no Buffer o post de qua 21h está como erro ("media hit some delays"). TikTok em observação (passo k-tiktok-pausa)** |
| qua 02/12 | 18h | b4 | Atlético-MG | cara a cara (no catálogo não há falta do Atlético) | carimbou o lance, 124 pro Galo (`v/s1-b4-carimbou-c.mp4`) | B1 | agendado IG qua 18h e TikTok sex 04/12 9h30 (TikTok pela tarefa das 22h13 de 02/12) |
| qua 02/12 | 21h | b5 | Santos | Casa do time | Vila Belmiro, 38 taças, manto de 1913 (`v/s1-b5-casa-santos-c.mp4`) | B1 | agendado TikTok qua 11h30 e IG qua 21h (conferido no Buffer em 02/12) |
| qua 02/12 | 13h30 | ct1 | — | carrossel do Instagram (`type: post`, várias imagens) · como jogar | 3 toques até o pênalti (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct1-1.jpg` a `ct1-6.jpg`, 6 no total; legenda em `legendas/ct1.md`) | CT | publicado IG qua 02/12 13h32 (Buffer: sent, sem erro, 6 imagens, type post, selo de IA; https://www.instagram.com/p/Dgc_X7LlBlw/; como o app mostra, só o Kauê confirma) |
| qui 03/12 | 11h30 | b6 | Fluminense | Prova | para ou segue? seguiu e acertou, +12 (`v/s1-b6-para-ou-segue-c.mp4`) | B1 | agendado YouTube qui 11h30, IG qui 11h30 e TikTok qui 21h (o TikTok pela tarefa das 22h13 de 01/12) |
| qui 03/12 | 18h | b7 | Athletico-PR | pênalti | no ângulo +12, defesa +7, canto +8 (`v/s1-b7-no-angulo-c.mp4`) | B1 | agendado YouTube qui 18h e IG qui 18h (conferido no Buffer em 02/12); **aprovado** TikTok dom 06/12 18h (grade do item 5, ok 01/12 13h56) |
| qui 03/12 | 21h | b8 | Remo | Perfil (vestiário) | o seu boneco: camisa 27 em campo, uniforme e número no vestiário (`v/s1-b8-seu-boneco-c.mp4`) | B1 | agendado IG qui 21h e TikTok qui 11h30 (conferido no Buffer em 02/12) |
| qui 03/12 | 13h30 | ct2 | Coritiba | carrossel do Instagram (`type: post`) · lance (falta) | barreira ou ângulo? (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct2-1.jpg` a `ct2-5.jpg`, 5 no total; legenda em `legendas/ct2.md`) | CT | agendado IG qui 13h30 (tarefa das 22h13 de 01/12) |
| sex 04/12 | 11h30 | b9 | Vitória (o clube de 03/12, nº 45; sem hashtag de time) | Time do Dia | adivinhe o de ontem: Flamengo → Sport → Bahia → Vitória, no 4º chute (+55) (`v/s1-b9-time-de-ontem-c.mp4`, sem voz, T3) | B | **pronto** (03/12, item 1) · IG sex 04/12 11h30 · TikTok sex 04/12 11h30 (espera a decisão do TikTok, k-tiktok-pausa) · sem YouTube |
| sex 04/12 | 18h | b10 | Cruzeiro | pênalti, defesa | você no gol: 2 defesas (+7 cada) e 1 pra fora (`v/s1-b10-voce-no-gol-c.mp4`) | B2 | agendado YouTube sex 04/12 18h (tarefa das 22h13 de 01/12); Instagram e TikTok **aprovados sem hora**: o lote C (item 7) encaixa numa vaga de pênalti de 07/12 em diante (ok do Kauê 01/12 13h57, horários pela grade do item 5) |
| sex 04/12 | 21h | b11 | Mirassol | **Manda pro grupo** (peça C, card) · Lances cara a cara | 36 pontos, o card e o texto que vai junto (`v/s1-b11-manda-pro-grupo-c.mp4`) | B2 | agendado YouTube sex 04/12 21h (tarefa das 22h13 de 01/12); **aprovado** TikTok sáb 05/12 21h; IG seg 07/12 9h30 (a vaga da grade onde cara a cara cabe; sex 21h batia no carrossel ct3) (ok do Kauê 01/12 13h57, horários pela grade do item 5) |
| sex 04/12 | 13h30 | ct3 | Botafogo | carrossel do Instagram (`type: post`) · lance (cara a cara) | canto ou cavadinha? (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct3-1.jpg` a `ct3-5.jpg`, 5 no total; legenda em `legendas/ct3.md`) | CT | agendado IG sex 13h30 (tarefa das 22h13 de 02/12) |
| sex 04/12 | 16h | ct4 | — | carrossel do Instagram (`type: post`) · como pontua | quanto vale cada gol (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct4-1.jpg` a `ct4-7.jpg`, 7 no total; legenda em `legendas/ct4.md`) | CT | aprovado IG sex 16h |
| sex 04/12 | 12h30 a 13h | st1 | — | Stories do Instagram (3 posts `type: story`, um por cartão) | pergunta, resposta e Bora pro jogo com link (`https://guerra-de-torcidas-midia.vercel.app/c/st1-1.jpg`, `st1-2.jpg`, `st1-3.jpg`; textos e adesivo em `legendas/st1.md`) | CT | agendado IG sex 04/12 12h30, 12h45 e 13h (um post por cartão, na ordem st1-1, st1-2, st1-3; tarefa das 22h13 de 02/12) |
| sáb 05/12 | 11h30 | b12 | Vitória | Prova | vitoria-f-02 e vitoria-c-02, leva 16 ou segue? (`v/s1-b12-prova-vitoria-c.mp4`) | B2 | **aprovado** IG sáb 05/12 11h30; agendado TikTok sáb 05/12 11h30 (tarefa das 22h13 de 02/12); agendado YouTube sáb 05/12 11h30 (tarefa das 22h13 de 01/12) (ok do Kauê 01/12 13h57, horários pela grade do item 5) |
| sáb 05/12 | 13h30 | ct5 | (clube de 04/12) | carrossel do Instagram (`type: post`) · Time do Dia de ontem | chute a chute, você acertava? | CT | spec pronta: **gerar em 04/12, depois da 0h**; IG sáb 13h30; TikTok (Photo Mode: as mesmas imagens, na ordem) sáb 13h30 |
| sáb 05/12 | 16h | ct6 | — | carrossel do Instagram (`type: post`) · os 3 jogos | 3 jogos, um placar só (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct6-1.jpg` a `ct6-5.jpg`, 5 no total; legenda em `legendas/ct6.md`) | CT | aprovado IG sáb 16h; agendado TikTok (Photo Mode: as mesmas imagens, na ordem) sex 04/12 13h30 (tarefa das 22h13 de 02/12) |
| 30/11 a 06/12 | já agendado\* | a6 | Flamengo × Fluminense | último pênalti | história nova: 3 a 2 na frente, perde a cobrança, o rival empata, faz o 4 a 3 e defende | B | agendado |
| sáb 05/12 | 21h IG/TT · YT longo | b13 / L1 | Chapecoense · todos | b13: **troca proposta** de Galeria e Carreira (sem dado honesto) para pênalti "três jeitos de bater" · L1: longo "todos os modos" (item 1; rota A, 16:9, 1:46, 9 capítulos, sem voz: o ElevenLabs não renovou em 03/12) | b13: canto +8, ângulo +12, cavadinha +13 (`v/s1-b13-tres-jeitos-c.mp4`) | B2 | b13 **aprovado** (troca aceita) TikTok ter 08/12 9h30 (se o lote C não puser pênalti no TikTok de 07 9h30 a 09 9h30); Instagram **aprovado sem hora**: o lote C encaixa numa vaga de pênalti de 07/12 em diante; sem YouTube (ok do Kauê 01/12 13h57, horários pela grade do item 5) · L1 **pronto** (03/12, item 1) YouTube sáb 05/12 18h (`v/l1-todos-os-modos-c.mp4`; Buffer `regularVideo`, categoryId 20, madeForKids false, notifySubscribers ligado, isAiGenerated ligado; capa 16:9 o Kauê sobe no Studio) |
| dom 06/12 | 11h30 | b14 | Bragantino | **Manda pro grupo** (peça A, grade) · Time do Dia de 30/11 (#42) | achou no 4º chute, +55, a grade que vai pro grupo (`v/s1-b14-manda-pro-grupo-c.mp4`) | B2 | **aprovado** IG dom 06/12 11h30; TikTok dom 06/12 11h30; sem YouTube (domingo já tem 2) (ok do Kauê 01/12 13h57, horários pela grade do item 5) |
| dom 06/12 | 13h30 | ct7 | — | carrossel do Instagram (`type: post`) · Prova | goleiro com a bola mais de 8 s (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct7-1.jpg` a `ct7-4.jpg`, 4 no total; legenda em `legendas/ct7.md`) | CT | aprovado IG dom 13h30; TikTok (Photo Mode: as mesmas imagens, na ordem) dom 13h30 |
| dom 06/12 | 16h | ct8 | Corinthians | carrossel do Instagram (`type: post`) · lance (pênalti) | canto ou cavadinha? (imagens, na ordem: `https://guerra-de-torcidas-midia.vercel.app/c/ct8-1.jpg` a `ct8-5.jpg`, 5 no total; legenda em `legendas/ct8.md`) | CT | aprovado IG dom 16h |
| dom 06/12 | 18h | LD1 | São Paulo | **Lembra desse?** falta (`sao-paulo-2011-gol-100`) | Gol 100 do goleiro: 27/03/2011, Barueri, 8' do 2º tempo, no ângulo, 2 a 1 no Corinthians; carimba no mesmo ângulo (+8). Legendas prontas em `legendas/ld1.md` | B | **pronto** (03/12, item 1; `v/s1-ld1-gol-100-c.mp4`, sem voz, T3; barreira e depois o carimbo no ângulo, +50 na tela) · IG dom 06/12 18h · YouTube dom 06/12 18h (título a escolher, legendas/ld1.md) · TikTok: proposta seg 14/12 9h30 (a semana de 07/12 não tem vaga livre) e espera a decisão do TikTok |
| dom 06/12 | 21h | b16 | todos | Tabela da semana → **troca proposta** "a semana fecha à meia-noite", sem ranking (na semana só 1 pessoa de fora jogou, e é do Grêmio, que no domingo não aparece) | gol no ângulo +12 e a regra: média dos 30 melhores, ganha quem joga melhor (`v/s1-b16-semana-fecha-c.mp4`, sem voz, T3) | B | **pronto** (03/12, item 1; troca a aprovar) · IG dom 06/12 21h · TikTok dom 06/12 21h (espera a decisão do TikTok) · sem YouTube |
| qua 02/12 | 20h | r1 | — (sem time) | **reativo**, pênalti, sem voz | antes do apito: a rodada final começa 21h30; ângulo +12, defesa +7, ângulo +12; placar da disputa fora do quadro (IG `v/r1-antes-do-apito-ig-c.mp4`, TikTok `v/r1-antes-do-apito-tt-c.mp4`; `legendas/r1.md`) | SV | agendado IG qua 02/12 20h e TikTok qua 02/12 20h (tarefa das 22h13 de 01/12; ok do Kauê 01/12, 13h56, a menos de 24 h do b2 e do b7, sem mexer em post agendado) |
| sex 04/12 | 18h IG · 21h TikTok | sv1 | Corinthians | falta, sem voz | na barreira, depois no ângulo, +42 pro Timão (`v/sv1-falta-timao-c.mp4`; `legendas/sv1.md`) | SV | **aprovado** IG sex 04/12 18h; agendado TikTok sex 04/12 21h (tarefa das 22h13 de 02/12) |
| sáb 05/12 | 21h | sv2 | Santos | cara a cara, sem voz | cavadinha defendida, no poste e a 3ª estufou, +42 pro Peixe (`v/sv2-cara-a-cara-peixe-c.mp4`; `legendas/sv2.md`) | SV | **aprovado** IG sáb 05/12 21h; TikTok sáb 12/12 9h30 |
| qua 09/12 | 9h30 | sv3 | Bahia | pênalti (cavadinha), sem voz | cavadinha +13, defesa +7, na trave e no ângulo +12 (`v/sv3-cavadinha-bahia-c.mp4`; `legendas/sv3.md`) | SV | **aprovado** IG qua 09/12 9h30; TikTok qua 09/12 9h30 |
| sex 11/12 | 9h30 | sv4 | Remo | Prova, sem voz | `remo-f-02` e `remo-c-02`, para e leva 16 ou segue? (`v/sv4-prova-remo-c.mp4`; `legendas/sv4.md`) | SV | **aprovado** IG sex 11/12 9h30; TikTok sex 11/12 9h30 |
| sex 04/12 | 9h30 | sv5 | Athletico-PR | **Casa do time**, sem voz | A Casa do Furacão: Arena da Baixada, 42 mil lugares, 33 taças, o manto de 1924 (`v/sv5-casa-furacao-c.mp4`; `legendas/sv5.md`) | SV | agendado IG sex 04/12 9h30 (tarefa das 22h13 de 02/12) |
| sex 04/12 | 21h | sv6 | Coritiba | **Perfil (vestiário)**, sem voz | uniforme 2 e a 11 nas costas, Salvou (`v/sv6-vestiario-coxa-c.mp4`; `legendas/sv6.md`) | SV | aprovado IG sex 04/12 21h |
| sáb 05/12 | 18h | sv7 | Atlético-MG | **Casa do time**, sem voz | A Casa do Galo: arena de 2023, 44 mil lugares, 61 taças, listras pretas e brancas (`v/sv7-casa-galo-c.mp4`; `legendas/sv7.md`) | SV | aprovado IG sáb 05/12 18h; TikTok sáb 05/12 18h |
| dom 06/12 | 9h30 | sv8 | Chapecoense | **como jogar**, sem voz | abre no 1º gol e volta: time, idade e o arraste (`v/sv8-do-link-ao-gol-chape-c.mp4`; `legendas/sv8.md`) | SV | aprovado IG dom 06/12 9h30 |
| qui 10/12 | 9h30 | sv9 | Palmeiras | **Casa do time**, sem voz | A Casa do Verdão: arena de 2014, 43 mil lugares, 51 taças, o verde de 1915 (`v/sv9-casa-verdao-c.mp4`; `legendas/sv9.md`) | SV | aprovado TikTok qui 10/12 9h30 |
| sáb 12/12 | 9h30 | sv10 | Grêmio | **Perfil (vestiário)**, sem voz | uniforme 2 e a 7 nas costas, Salvou (`v/sv10-vestiario-imortal-c.mp4`; `legendas/sv10.md`) | SV | aprovado IG sáb 12/12 9h30 |
| dom 13/12 | 9h30 | sv11 | Bragantino | **como jogar**, sem voz | abre no 1º gol e volta: time, idade e o arraste (`v/sv11-do-link-ao-gol-braga-c.mp4`; `legendas/sv11.md`) | SV | aprovado TikTok dom 13/12 9h30 |
| seg 07/12 | 11h30 | c1 | Palmeiras | pênalti | | C | ideia |
| seg 07/12 | 18h | c2 | Grêmio | falta | | C | ideia |
| seg 07/12 | 21h | c3 | todos | Tabela | zerou: semana nova (depende do A03) | C | ideia |
| 08 a 13/12 | 3 por dia | c4–c21 | 2ª volta dos 20 (clássicos: Fla-Flu, Grenal, Atletiba, Majestoso, Dérbi) | todos os modos | | C | ideia |
| ter 08/12 | 18h | LD2 | Flamengo | Lembra desse? (`flamengo-2019-virada-em-lima`), sem voz | A virada em Lima: placa 23/11/2019 · LIMA · ACRÉSCIMOS, carimba no meio (+8), a 2ª o goleiro pega (`v/ld2-virada-em-lima-c.mp4`; legendas em `legendas/ld2.md`) | SV | **aprovado** IG ter 08/12 18h; agendado YouTube ter 08/12 18h (tarefa das 22h13 de 01/12); **aprovado** TikTok ter 15/12 9h30 |
| qui 10/12 | 18h | LD3 | Internacional | Lembra desse? (`internacional-1975-gol-iluminado`), sem voz | O Gol Iluminado: placa 14/12/1975 · BEIRA-RIO · 11' DO 2º TEMPO, carimba (+8), a 2ª entra fora da marca (`v/ld3-gol-iluminado-c.mp4`; `legendas/ld3.md`) | SV | **aprovado** IG qui 10/12 18h; agendado YouTube qui 10/12 18h (tarefa das 22h13 de 01/12); **aprovado** TikTok qui 17/12 9h30 |
| sáb 12/12 | YT longo | L2 | — | longo "10 cavadinhas contra o goleiro que aprende" | | C | ideia |
| dom 13/12 | 18h | LD4 | Vasco | Lembra desse? (`vasco-2000-virada-do-seculo`), sem voz | A Virada do Século: placa 20/12/2000 · PALESTRA ITÁLIA · 48' DO 2º TEMPO, carimba embaixo no meio (+8), a 2ª o goleiro pega (`v/ld4-virada-do-seculo-c.mp4`; `legendas/ld4.md`) | SV | **aprovado** IG dom 13/12 18h; agendado YouTube dom 13/12 18h (tarefa das 22h13 de 02/12); **aprovado** TikTok dom 20/12 9h30 |
| ter 15/12 | 18h | LD5 | Corinthians | Lembra desse? (`corinthians-1977-fim-do-jejum`) | O gol que acabou com o jejum: rebote aos 36, quase 23 anos depois | D | ideia |
| qui 17/12 | 18h | LD6 | Atlético-MG | Lembra desse? (`atletico-mg-2013-a-cabecada-dos-penaltis`) | A cabeçada que levou aos pênaltis: 2 a 0 no Olimpia no fim do jogo | D | ideia |
| dom 20/12 | 18h | LD7 | Botafogo | Lembra desse? (`botafogo-1989-gol-da-libertacao`) | O gol da libertação: 1 a 0 no Flamengo, 21 anos sem título | D | ideia |
| 14 a 21/12 | 3 por dia | d1–d24 | 3ª volta dos 20 | dias temáticos | | D | ideia |

\* Os 8 vídeos do lote A (a0 a a7) estão agendados no Buffer com a versão narrada (22 posts, horários no `claude/divulgacao-redes.md` §7 da base do Chat). Os outros posts entram nos horários livres do dia.

**Lote B, 2ª parte antecipada (01/12, B2, item 6 da Ofensiva):** b10 a b14 gravados e narrados com os créditos que venciam em 03/12 (1.133 dos 1.423; sobram ~290 até quinta 4h23). **Folha aprovada pelo Kauê (01/12, 13h57): "aprovado; troca do b13 sim; horários pela grade do item 5"** (horários na coluna de status; o b10 e o b13 no Instagram, e o b10 no TikTok, ficam aprovados sem hora até o lote C achar vaga de pênalti de 07/12 em diante). Antes da folha, os horários eram proposta (o modo pênalti já ocupa IG e TikTok em sex 04 e sáb 05/12 com o a4 e o a6). b11 e b14 são os 2 primeiros "Manda pro grupo" (peças C e A). **b13 troca de Galeria e Carreira para pênalti**: sem servidor, a Galeria e a Carreira de mentira mostram troféus, medalhas e XP que não existem. Exportação dos 5 `-c` com a matriz BT.709 etiquetada e áudio em 48 kHz (`gravacao/capas/prepor709.sh`; teste no `gravacao/LEIA.md`, item 21). Linha de palavras-chave do TikTok em `legendas/` (regra 13), também nos b1 a b8.

**Lote B, 1ª parte (30/11, B1):** b1 a b8 gravados e narrados (voz: 1.964 créditos). Legendas por rede em `legendas/b1.md` a `b8.md`. O Kauê aprovou o b1 e o b2 às 08h50 e o b3 ao b8 às 09h50. Agendados no mesmo dia, até o limite de 10 por canal: b1 e b2 (IG e TikTok), b3 e b4 (IG), b5 (TikTok), b6 e b7 (YouTube). O resto está como **aprovado** na coluna de status, com a rede e a hora: a tarefa diária das 22h13 agenda quando abrir vaga. Trocas aprovadas: b3 sem pergunta do Bahia (todas citam competição ou pessoa) vira 2 perguntas de regra; b4 vira cara a cara (sem falta do Atlético no catálogo). **Encaixe:** no TikTok, quarta e quinta trocam a ordem (b5 às 11h30 e b3 às 21h; b8 às 11h30 e b6 às 21h) para nenhuma Prova ficar a menos de 24 h da outra; os vídeos das 18h (b1, b4, b7) ficam para o TikTok da semana de 07/12. YouTube: só quinta (b6 11h30, b7 18h). A tarefa diária das 22h13 existe desde 30/11 (agenda só o que estiver **aprovado**).

**Lote A ajustado e agendado (29/11):** os 8 vídeos `-n` foram remontados pelo parecer de direção às 17h50 (pausa no balão, moldura, cartão de 2,5 s, apresentação nova que abre no gol; detalhes no `gravacao/LEIA.md`). O Kauê aprovou às 18h16 e, às 18h19, o vídeo dos 22 posts do Buffer foi trocado pela versão narrada, sem mudar dia, hora nem canal, com "Voz: ElevenLabs (elevenlabs.io)" no fim da legenda e o selo de IA ligado nas três redes.

## Cartões: hipóteses e teste de formatos (01/12)

**Sem voz (01/12, item 5 da Ofensiva, ids `r` e `sv`; prefixo SV no lote):** vídeos só com o som do jogo, o fundo de torcida e a legenda da fala na tela, sem a linha "Voz: ElevenLabs" e com o selo de IA ligado; montagem `gravacao/montar_sv.py` (`specs_sv.json`) e capa `gravacao/capas/prepor709_sv.sh` (`gravacao/LEIA.md`, item 22). Status **pronto** até o ok do Kauê na folha; aprovado, vira `aprovado` e a tarefa das 22h13 agenda (o "aplica" do texto novo dela veio em 01/12, 11h34: ela não acrescenta a linha "Voz" em vídeo sem voz). O r1 precisa do ok antes das 22h13 de hoje para sair quarta às 20h. **Folha aprovada pelo Kauê (01/12, 13h56):** "aprovado" para r1, LD2 a LD4 e sv1 a sv4; r1 a menos de 24 h do b2 e do b7, sem mexer em post agendado; horários pela grade de 04 a 13/12; palavra de busca no 3º bloco da legenda do "Lembra desse?"; sv1 com 14,9 s.

**Sem voz, 2ª conversa (02/12, item 5; sv5 a sv11):** as 8 vagas da grade viraram 7 vídeos (a de sáb 05/12, 18h, é o mesmo vídeo no Instagram e no TikTok), nos 3 modos que cabiam: Casa do time (`gravacao/sv_rt.py casa`, com o valor de "Recorde do clube aqui" borrado porque cita competição), Perfil/vestiário (`sv_rt.py vest`) e como jogar (`comojogar_rt.py`, aberto no 1º gol). Casa só de estádio sem nome de pessoa (Arena da Baixada, Arena do Atlético-MG, Arena do Palmeiras). **Som refeito em 02/12, ~08h40** (Kauê: "o som do sv11 ficou duplicado e barulhento"): sv6, sv7, sv8, sv10 e sv11 tinham o fundo de torcida a −16 LUFS; agora todos os sete ficam com o fundo em −33 e o som do jogo por cima, como os aprovados, e o gol repetido do sv8 e do sv11 ficou sem som. **Às ~08h45, sem o fundo de torcida** (Kauê: "parece um chiado; melhor sem som"): Casa e vestiário mudos (sv5, sv6, sv7, sv9, sv10), como jogar só com o chute e a festa do gol (sv8, sv11). **Às ~17h15, com a torcida de verdade** (T3, escolhida pelo Kauê às 17h09; `gravacao/torcida/LICENCA.md`): os sete com o fundo gravado a −28 LUFS e, no sv8 e no sv11, o gol por cima. Status **pronto** até o ok do Kauê; **as de sex 04/12 (sv5 e sv6) só entram com o ok até qui 03/12, 22h13**. Nenhum crédito de voz.

### Grade de 04 a 13/12 (item 5, 01/12; aprovada pelo Kauê às 13h56)

Instagram e TikTok com 4 vídeos por dia (9h30, 11h30, 18h e 21h) e YouTube com 2. "Agendado" e "aprovado" vêm do Buffer e deste calendário (lidos em 01/12, 13h); "proposta" é dos itens 4 e 6, que ainda passam pela folha; **VAGA** é o que falta gravar. O mesmo modo nunca a menos de 24 h no mesmo canal (vale para os cartões: carrosséis às 13h30 e às 16h, Photo Mode no TikTok).

| Dia | Instagram (Reels) | TikTok | YouTube |
|---|---|---|---|
| sex 04/12 | 9h30 sv5 (Casa; pronto) · 11h30 b9 · 18h sv1 · 21h sv6 (Perfil, 24 h depois do b8; pronto) | 9h30 b4 (guardado) · 11h30 b9 · 19h a4 (agendado) · 21h sv1 | b10 18h e b11 21h |
| sáb 05/12 | 9h30 a6 (agendado) · 11h30 b12 · 18h sv7 (Casa; pronto) · 21h sv2 | 9h30 a6 (agendado) · 11h30 b12 · 18h sv7 (Casa; pronto) · 21h b11 | L1 (item 1) e b12 11h30 |
| dom 06/12 | 9h30 sv8 (como jogar; pronto) · 11h30 b14 · 18h LD1 (item 1) · 21h b16 (item 1) | 9h30 a7 (agendado) · 11h30 b14 · 18h b7 (guardado; o b13 fica para 08/12) · 21h b16 | a6 9h30 (agendado) e LD1 18h |
| seg 07/12 | 9h30 b11 (Manda pro grupo, cara a cara) · c1 11h30 · c2 18h · c3 21h | 9h30 b1 (guardado) · c1 · c2 · c3 | 2 do lote C |
| ter 08/12 | c4 · c5 · LD2 18h · c6 (dia do "Lembra desse?": o LD2 é o 4º) | 9h30 b13 (pênalti, se o lote C não puser pênalti entre 07 9h30 e 09 9h30 no TikTok) · c4 · c5 · c6 | LD2 18h e 1 do lote C |
| qua 09/12 | 9h30 sv3 · c7 · c8 · c9 (lote C sem pênalti de 08 9h30 a 10 9h30) | 9h30 sv3 · c7 · c8 · c9 | 2 do lote C |
| qui 10/12 | c10 · c11 · LD3 18h · c12 | 9h30 sv9 (Casa; pronto) · c10 · c11 · c12 | LD3 18h e 1 do lote C |
| sex 11/12 | 9h30 sv4 · c13 · c14 · c15 (lote C sem Prova de 10 9h30 a 12 9h30) | 9h30 sv4 · c13 · c14 · c15 | 2 do lote C |
| sáb 12/12 | 9h30 sv10 (Perfil; pronto) · c16 · c17 · c18 | 9h30 sv2 (cara a cara) · c16 · c17 · c18 | L2 e 1 do lote C |
| dom 13/12 | c19 · c20 · LD4 18h · c21 | 9h30 sv11 (como jogar; pronto) · c19 · c20 · c21 | LD4 18h e 1 do lote C |

**O que a grade pede aos outros itens:** (1) o b11 no TikTok vai para sáb 21h (o b4, guardado, fica na sexta 9h30) e no Instagram bate no carrossel ct3 (cara a cara, mesmo dia): mover um dos dois; (2) o b13 (pênalti) sai do Instagram de domingo (bate no ct8) e vai ao TikTok de ter 08/12 9h30; (3) o lote C respeita as janelas de pênalti (08 a 10/12) e de Prova (10 a 12/12) acima e, nos dias de "Lembra desse?", fica com 3 no Instagram; (4) o b10 fica no YouTube de sexta e entra no Instagram e no TikTok numa vaga de 07/12 em diante (pênalti). **Vagas da 2ª conversa do item 5: preenchidas em 02/12** com o sv5 a sv11 (aprovados pelo Kauê em 02/12, 17h32, com a torcida T3). Sobram o sv1, o sv2 e o sv3 para o TikTok de 14/12 em diante, se o lote D tiver vaga. **Achado na releitura de 02/12 (Time do Dia a menos de 24 h, não mexido):** no TikTok, o a1 (agendado, qui 03/12 19h) e o b9 (sex 04/12 11h30, item 1) ficam a 16,5 h; no Instagram e no TikTok, o ct5 (sáb 05/12 13h30) e o b14 (dom 06/12 11h30) ficam a 22 h. **Decisão do Kauê (02/12, 17h32): "Time do Dia: deixa"**; o b9 e o ct5 ficam nas horas da grade.

**Teste de formatos no Buffer (01/12, 11h45, só rascunho, com o ok do Kauê das 10h24; nada agendado nem publicado; rascunho só se apaga com ordem dele):**
- Teste de formatos: **passou** · carrossel do Instagram (post com 6 imagens, `ct1`; rascunho `6b0edd648083b9c2f07b91d3`). O Buffer aceitou o `post` com vários JPEG 1080×1440 e guardou o selo de IA. O que só se confirma no 1º post de verdade: que o Instagram o mostre como carrossel (o conector não nomeia "carrossel").
- Teste de formatos: **passou** · Photo Mode do TikTok (4 imagens, `ct7`; rascunho `6b0edd6dcfd049ab072d0584`). O Buffer aceitou e guardou o título. **O selo de IA não existe em foto no TikTok pelo Buffer** (o campo é só de vídeo; voltou desligado). O que só se confirma publicando: que saia como fotos (Photo Mode), e não como vídeo.
- Teste de formatos: **passou** · Story do Instagram (`st1-3`, com o adesivo de link `?de=ig` e o texto "Bora pro jogo"; rascunho `6b0edd6e8083b9c2f07b966c`). O Buffer guardou o link e o texto do adesivo. Enquete, pergunta e quiz em Story o Buffer não faz. O que só se confirma publicando: o adesivo aparecer no Story.
- **Rascunho não conta no limite de 10 agendados:** o TikTok estava com 10 de 10 agendados às 11h40 e aceitou o rascunho (ficou com 10 agendados + 1 rascunho). Um Story é um post por cartão: 3 Stories por dia ocupam 3 vagas da fila do Instagram (com 4 Reels e 2 carrosséis, 9 por dia contra 10 de limite).

**Folha de cartões aprovada pelo Kauê (01/12, 12h06):** "aprovado" (os 4 modelos: Prova, Time do Dia, como jogar e lance), "selo: ligar" (selo de IA ligado onde o canal aceita; no Photo Mode do TikTok o Buffer não tem o campo) e "stories: sim" (3 cartões por dia, do st2 em diante, pelo item 4, 2ª parte). O ct5 vira `aprovado` quando for gerado e passar pela folha de sexta.

**Hipóteses (uma variável por carrossel; leitura descritiva em 13/12):** ct1, formato (carrossel de passos x Reel de como jogar); ct2, capa com pergunta x capa de afirmação; ct3 x ct4, horário 13h30 x 16h no mesmo dia; ct4, 7 cartões x 5; ct5, Time do Dia em carrossel; ct6, o jogo inteiro x um lance só (visitas ao perfil); ct7, resposta só no último cartão (quem chega ao fim); ct8, domingo à tarde.

## Contagem por time (meta: 3 até 21/12)

| Time | 1ª | 2ª | 3ª |
|---|---|---|---|
| Athletico-PR | b7 | sv5 |  |
| Atlético-MG | b4 | LD6 | sv7 |
| Bahia | b3 | sv3 | |
| Botafogo | b1 | LD7 | |
| Bragantino | b14 | sv11 |  |
| Chapecoense | b13 | sv8 |  |
| Corinthians | a4 | LD5 | sv1 |
| Coritiba | a5 | sv6 |  |
| Cruzeiro | b10 | | |
| Flamengo | a6 | LD2 | |
| Fluminense | b6 | a6 | |
| Grêmio | c2 | sv10 |  |
| Internacional | a7 | LD3 | |
| Mirassol | b11 | | |
| Palmeiras | c1 | sv9 |  |
| Remo | b8 | sv4 | |
| Santos | b5 | sv2 | |
| São Paulo | a3 | LD1 | |
| Vasco | b2 | LD4 | |
| Vitória | b12 | | |

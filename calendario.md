# Calendário das redes (interno do Chat)

> Fonte única do que vai para o TikTok, o Instagram e o YouTube. Quem mexe: o Chat. Quem aprova: o Kauê, por lote. Criado em 29/11/2026 (15h40). A tarefa diária de agenda lê este arquivo e só agenda post com status **aprovado**.

## Regras do calendário

- **3 posts por dia** no TikTok e no Instagram (11h30, 18h e 21h); **2 no YouTube** (o Buffer não aceita mais): o Desafio e o Lance. Nos sábados de vídeo longo, o YouTube fica com o longo e o Lance.
- **Fase 1, Funcionalidades (30/11 a 05/12):** cada modo e cada tela do jogo, sempre com um time como protagonista.
- **Fase 2, Rodada das torcidas (06 a 21/12):** cada post é de um time, variando o modo e o gancho. Meta: **3 aparições de cada um dos 20 times** até 21/12 (o clássico conta para os dois). Palmeiras e Grêmio só depois da final de 06/12.
- **Fase 3, Dias temáticos (a partir de 14/12):** seg pênaltis, ter faltas, qua Prova, qui cara a cara, sex defesa e desafio, sáb clássicos, dom tabela da semana. Os times seguem girando dentro do tema.
- **Narração:** a voz do Narrador (ElevenLabs, plano Free): fala curta, até ~220 caracteres por vídeo curto; os sons do jogo ficam por baixo; a legenda da fala substitui a faixa. **Free exige crédito:** "Voz: ElevenLabs (elevenlabs.io)" na legenda e na descrição do YouTube. Selo de IA nos três.
- **Capa (30/11, rota B aprovada pelo Kauê):** todo vídeo começa com a capa por 0,3 s (arquivo `v/<nome>-c.mp4`; o `-n` é a versão sem capa e não vai mais para o Buffer). Moldura fixa: etiqueta do jogo (PÊNALTI, FALTA, CARA A CARA, PROVA DE BOLEIRO, TIME DO DIA…), chamada de 2 linhas (branco + amarelo), faixa amarela inclinada e o lance embaixo; tudo que importa dentro do recorte 3:4 (y 240 a 1680). Ao agendar no Buffer: `assets` com `metadata.thumbnailOffset: 100` no Instagram e no TikTok (o YouTube não aceita escolher a capa pelo Buffer). Como fazer: `gravacao/LEIA.md`, item 17.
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
| 30/11 a 06/12 | já agendado\* | a5 | Coritiba | falta com barreira | na barreira, depois no ângulo | A | agendado |
| 30/11 a 06/12 | já agendado\* | a3 | São Paulo | cavadinha | o goleiro aprende | A | agendado |
| 30/11 a 06/12 | já agendado\* | a7 | Internacional | como jogar | do link ao 1º gol | A | agendado |
| 30/11 a 06/12 | já agendado\* | a4 | Corinthians | goleiro aprende | 3 cavadinhas, a 3ª ele encaixa | A | agendado |
| ter 01/12 | 18h | b1 | Botafogo | cara a cara | na trave, defesa e no ângulo (`v/s1-b1-cara-a-cara-c.mp4`) | B1 | agendado (IG 18h; TikTok guardado p/ semana seguinte) |
| ter 01/12 | 21h | b2 | Vasco | como a torcida pontua (sem ranking) | canto +8, defesa +7, a tabela de PONTOS do "?" (`v/s1-b2-como-pontua-c.mp4`) | B1 | agendado (IG 21h, TikTok 21h) |
| qua 02/12 | 11h30 | b3 | Bahia | Prova (2 perguntas de regra) | largura do gol e grande área, leva 16 ou segue? (`v/s1-b3-pergunta-regra-c.mp4`) | B1 | agendado IG qua 11h30; **aprovado** TikTok qua 21h |
| qua 02/12 | 18h | b4 | Atlético-MG | cara a cara (no catálogo não há falta do Atlético) | carimbou o lance, 124 pro Galo (`v/s1-b4-carimbou-c.mp4`) | B1 | agendado IG qua 18h; TikTok guardado p/ semana seguinte |
| qua 02/12 | 21h | b5 | Santos | Casa do time | Vila Belmiro, 38 taças, manto de 1913 (`v/s1-b5-casa-santos-c.mp4`) | B1 | agendado TikTok qua 11h30; **aprovado** IG qua 21h |
| qui 03/12 | 11h30 | b6 | Fluminense | Prova | para ou segue? seguiu e acertou, +12 (`v/s1-b6-para-ou-segue-c.mp4`) | B1 | agendado YouTube qui 11h30; **aprovado** IG qui 11h30 e TikTok qui 21h (TikTok só depois que a Prova de ter 19h sair) |
| qui 03/12 | 18h | b7 | Athletico-PR | pênalti | no ângulo +12, defesa +7, canto +8 (`v/s1-b7-no-angulo-c.mp4`) | B1 | agendado YouTube qui 18h; **aprovado** IG qui 18h; TikTok guardado p/ semana seguinte |
| qui 03/12 | 21h | b8 | Remo | Perfil (vestiário) | o seu boneco: camisa 27 em campo, uniforme e número no vestiário (`v/s1-b8-seu-boneco-c.mp4`) | B1 | **aprovado** IG qui 21h e TikTok qui 11h30 |
| sex 04/12 | 11h30 | b9 | (dia anterior) | Time do Dia | adivinhe o de ontem | B | ideia |
| sex 04/12 | 18h | b10 | Cruzeiro | defesa | você no gol | B | ideia |
| sex 04/12 | 21h | b11 | Mirassol | desafio por link | manda pro grupo e encara | B | ideia |
| sáb 05/12 | 11h30 | b12 | Vitória | Prova | pergunta do Vitória | B | ideia |
| 30/11 a 06/12 | já agendado\* | a6 | Flamengo × Fluminense | último pênalti | história nova: 3 a 2 na frente, perde a cobrança, o rival empata, faz o 4 a 3 e defende | B | agendado |
| sáb 05/12 | 21h IG/TT · YT longo | b13 / L1 | Chapecoense · todos | Galeria e Carreira · longo "todos os modos" | | B | ideia |
| dom 06/12 | 11h30 | b14 | Bragantino | desafio por link | antes do jogo, manda o link | B | ideia |
| dom 06/12 | 18h | b15 | Bahia × Vitória | pênalti de decisão | clássico na marca da cal | B | ideia |
| dom 06/12 | 21h | b16 | todos | Tabela da semana | fecha hoje (número real) | B | ideia |
| seg 07/12 | 11h30 | c1 | Palmeiras | pênalti | | C | ideia |
| seg 07/12 | 18h | c2 | Grêmio | falta | | C | ideia |
| seg 07/12 | 21h | c3 | todos | Tabela | zerou: semana nova (depende do A03) | C | ideia |
| 08 a 13/12 | 3 por dia | c4–c21 | 2ª volta dos 20 (clássicos: Fla-Flu, Grenal, Atletiba, Majestoso, Dérbi) | todos os modos | | C | ideia |
| sáb 12/12 | YT longo | L2 | — | longo "10 cavadinhas contra o goleiro que aprende" | | C | ideia |
| 14 a 21/12 | 3 por dia | d1–d24 | 3ª volta dos 20 | dias temáticos | | D | ideia |

\* Os 8 vídeos do lote A (a0 a a7) estão agendados no Buffer com a versão narrada (22 posts, horários no `claude/divulgacao-redes.md` §7 da base do Chat). Os outros posts entram nos horários livres do dia.

**Lote B, 1ª parte (30/11, B1):** b1 a b8 gravados e narrados (voz: 1.964 créditos). Legendas por rede em `legendas/b1.md` a `b8.md`. O Kauê aprovou o b1 e o b2 às 08h50 e o b3 ao b8 às 09h50. Agendados no mesmo dia, até o limite de 10 por canal: b1 e b2 (IG e TikTok), b3 e b4 (IG), b5 (TikTok), b6 e b7 (YouTube). O resto está como **aprovado** na coluna de status, com a rede e a hora: a tarefa diária das 22h13 agenda quando abrir vaga. Trocas aprovadas: b3 sem pergunta do Bahia (todas citam competição ou pessoa) vira 2 perguntas de regra; b4 vira cara a cara (sem falta do Atlético no catálogo). **Encaixe:** no TikTok, quarta e quinta trocam a ordem (b5 às 11h30 e b3 às 21h; b8 às 11h30 e b6 às 21h) para nenhuma Prova ficar a menos de 24 h da outra; os vídeos das 18h (b1, b4, b7) ficam para o TikTok da semana de 07/12. YouTube: só quinta (b6 11h30, b7 18h). A tarefa diária das 22h13 existe desde 30/11 (agenda só o que estiver **aprovado**).

**Lote A ajustado e agendado (29/11):** os 8 vídeos `-n` foram remontados pelo parecer de direção às 17h50 (pausa no balão, moldura, cartão de 2,5 s, apresentação nova que abre no gol; detalhes no `gravacao/LEIA.md`). O Kauê aprovou às 18h16 e, às 18h19, o vídeo dos 22 posts do Buffer foi trocado pela versão narrada, sem mudar dia, hora nem canal, com "Voz: ElevenLabs (elevenlabs.io)" no fim da legenda e o selo de IA ligado nas três redes.

## Contagem por time (meta: 3 até 21/12)

| Time | 1ª | 2ª | 3ª |
|---|---|---|---|
| Athletico-PR | b7 | | |
| Atlético-MG | b4 | | |
| Bahia | b3 | b15 | |
| Botafogo | b1 | | |
| Bragantino | b14 | | |
| Chapecoense | b13 | | |
| Corinthians | a4 | | |
| Coritiba | a5 | | |
| Cruzeiro | b10 | | |
| Flamengo | a6 | | |
| Fluminense | b6 | a6 | |
| Grêmio | c2 | | |
| Internacional | a7 | | |
| Mirassol | b11 | | |
| Palmeiras | c1 | | |
| Remo | b8 | | |
| Santos | b5 | | |
| São Paulo | a3 | | |
| Vasco | b2 | | |
| Vitória | b12 | b15 | |

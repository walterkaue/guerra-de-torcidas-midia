# Proposta de capas novas (04/12/2026, Chat) — ainda não é regra

Três rotas desenhadas para o `c-capas-novas` (diagnóstico e decisão em `claude/capas-novas.md`, na base do Chat). **Nada aqui vale para os vídeos até o ok do Kauê na rota**; até lá, o `capa.py` segue com a rota B.

- `rotas.py`: protótipo das 3 rotas (r1 Close, r2 Torcida, r3 Número), com os 4 exemplos (b10 Cruzeiro, sv4 Remo, sv7 Galo, LD1 São Paulo). Uso: `python3 gravacao/capas/proposta/rotas.py` (precisa das fontes e da marca do jogo em `$JOGO/public`, padrão `/home/claude/jogo`). Sai em `saida/*.png`.
- `fundos/`: os quadros exatos usados (`ffmpeg -i bruto -ss t -frames:v 1`): b10raw 16,8 s; ld1raw 7,67 s; sv7raw 9,0 s; sv4raw 1,0 s; e as versões `-blur` (GaussianBlur 28, PIL).
- `saida/*.jpg`: as 12 capas 1080×1920.
- `folha-comparacao.jpg`: atuais × rotas no tamanho real da miniatura no celular (prateleira de Shorts ~170×255; grade 3:4 ~128×171). `rotas-detalhe.jpg`: as 16 capas lado a lado.

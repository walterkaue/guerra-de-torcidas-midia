#!/bin/bash
# prepor709.sh capa.png entrada.mp4 saida.mp4 -> igual ao prepor.sh, mas converte RGB->YUV com a matriz BT.709,
# etiqueta a cor (bt709, faixa tv) e sai com áudio em 48 kHz (regra 12, teste de 01/12/2026).
set -e
CAPA=$1; IN=$2; OUT=$3
ffmpeg -loglevel error -y -loop 1 -framerate 30 -t 0.3 -i "$CAPA" -i "$IN" -f lavfi -t 0.3 -i "anullsrc=r=48000:cl=stereo" \
 -filter_complex "[0:v]scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,fps=30[c];[1:v]fps=30,scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p,setsar=1[v];[c][v]concat=n=2:v=1:a=0[vo];[1:a]aresample=48000[a1];[2:a][a1]concat=n=2:v=0:a=1[ao]" \
 -map "[vo]" -map "[ao]" -c:v libx264 -preset veryfast -crf 18 -profile:v high -pix_fmt yuv420p \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"

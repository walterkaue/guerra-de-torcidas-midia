#!/bin/bash
# prepor.sh capa.png entrada.mp4 saida.mp4  -> capa por 0,3 s (9 quadros a 30 fps) + o vídeo, mesmo áudio atrasado
set -e
CAPA=$1; IN=$2; OUT=$3
SR=$(ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate -of csv=p=0 "$IN")
ffmpeg -loglevel error -y -loop 1 -framerate 30 -t 0.3 -i "$CAPA" -i "$IN" -f lavfi -t 0.3 -i "anullsrc=r=$SR:cl=stereo" \
 -filter_complex "[0:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30[c];[1:v]fps=30,format=yuv420p,setsar=1[v];[c][v]concat=n=2:v=1:a=0[vo];[2:a][1:a]concat=n=2:v=0:a=1[ao]" \
 -map "[vo]" -map "[ao]" -c:v libx264 -preset veryfast -crf 18 -profile:v high -pix_fmt yuv420p -c:a aac -b:a 192k -ar $SR -movflags +faststart "$OUT"

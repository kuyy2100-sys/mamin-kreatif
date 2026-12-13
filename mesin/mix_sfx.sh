#!/bin/sh
# Pakai: sh mix_sfx.sh visual.mp4 vo.mp3 sfx.wav out.mp4   (tanpa musik, VO jauh lebih keras dari SFX)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
ffmpeg -y -loglevel error -i "$1" -i "$2" -i "$3" -filter_complex \
"[1:a]aresample=44100,adelay=150|150,apad,atrim=0:$DUR,loudnorm=I=-15:TP=-1.5[vo];\
[2:a]aresample=44100,atrim=0:$DUR,volume=0.30[fx];\
[vo][fx]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.0,aresample=44100[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t "$DUR" "$4.tmp.mp4" && mv "$4.tmp.mp4" "$4"

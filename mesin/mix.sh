#!/bin/sh
# Pakai: sh mix.sh visual.mp4 vo.mp3 musik.wav out.mp4
# VO di -14 LUFS, musik ditekan (sidechain) supaya VO jauh lebih keras.
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1")
ffmpeg -y -loglevel error -i "$1" -i "$2" -i "$3" -filter_complex \
"[1:a]aresample=44100,adelay=150|150,apad,atrim=0:$DUR,asplit=2[vo][sc];\
[2:a]aresample=44100,volume=0.22,atrim=0:$DUR[m];\
[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];\
[vo][md]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.0,aresample=44100[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -t "$DUR" "$4.tmp.mp4" && mv "$4.tmp.mp4" "$4"

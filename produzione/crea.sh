#!/bin/bash
# uso: crea.sh NN   (es. 02). Variabili: M=cartella modelli, W=cartella di lavoro
set -e; cd "$(dirname "$0")"; N=$1; O=$W/ep$N; mkdir -p $O; PY=$M/v/bin/python
$PY voce.py $M episodi/ep$N.json $O 2>&1 | grep -E "=>|durata|Error"
$PY audio.py $O/tempi.json $O/fx.wav & $PY music.py $O/tempi.json $O/mu.wav & (rm -rf $O/f; FR=$O/f node render.js $O/tempi.json) & wait
bash mix.sh $O/f $O/fx.wav $O/voce.wav $O/mu.wav ../video/ep$N.mp4
ffmpeg -v error -y -i ../video/ep$N.mp4 -vf "fps=1/3,scale=230:-1,tile=7x3" -frames:v 1 $O/fogli.png
ffprobe -v error -show_entries format=duration -of csv=p=0 ../video/ep$N.mp4
ffmpeg -hide_banner -i ../video/ep$N.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"

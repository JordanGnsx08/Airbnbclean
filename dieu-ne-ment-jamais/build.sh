#!/bin/bash
# build.sh <workdir> [vertical]: frames + score -> two mp4 (with music / silent)
set -e; cd "$(dirname "$0")"; D=$1; N=dieu-ne-ment-jamais; A=""; FR=$D/fr; WAV=$D/score.wav; mkdir -p $D
if [ "$2" = vertical ]; then export VERTICAL=1; N=${N}_vertical; A=--fence; FR=$D/fr_v; WAV=$D/score_v.wav; fi
[ -f $WAV ] || python3 score.py $WAV $A &
[ -d $FR ] || node render.js $FR all 4
wait
ffmpeg -v error -y -framerate 12 -i $FR/%04d.png -i $WAV -vf "eq=gamma=1.14:contrast=1.03,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 21 -maxrate 5M -bufsize 12M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 224k -t 60 -movflags +faststart -metadata title="Dieu ne ment jamais" $D/$N.mp4
ffmpeg -v error -y -i $D/$N.mp4 -an -c copy $D/${N}_muet.mp4

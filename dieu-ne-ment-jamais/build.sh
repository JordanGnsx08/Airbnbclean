#!/bin/bash
# build.sh <workdir>: frames + score -> two mp4 (with music / silent)
set -e; cd "$(dirname "$0")"; D=$1; mkdir -p $D
[ -f $D/score.wav ] || python3 score.py $D/score.wav
[ -d $D/fr ] || node render.js $D/fr all 4
ffmpeg -v error -y -framerate 12 -i $D/fr/%04d.png -i $D/score.wav -vf "eq=gamma=1.14:contrast=1.03,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 21 -maxrate 5M -bufsize 12M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 224k -t 60 -movflags +faststart -metadata title="Dieu ne ment jamais" $D/dieu-ne-ment-jamais.mp4
ffmpeg -v error -y -i $D/dieu-ne-ment-jamais.mp4 -an -c copy $D/dieu-ne-ment-jamais_muet.mp4

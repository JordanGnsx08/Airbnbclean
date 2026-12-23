#!/bin/bash
# contact sheet: sheet.sh out.png frames cols rows [width]
D=$(mktemp -d); node "$(dirname "$0")/render.js" $D $2 4 && ffmpeg -v error -y -pattern_type glob -i "$D/*.png" -vf "eq=gamma=1.14:contrast=1.03,scale=${5:-800}:-1,tile=$3x$4" -frames:v 1 $1; rm -rf $D

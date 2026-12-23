#!/bin/bash
# Full film: score + 4 parallel picture segments -> OUT/master.mp4 (1080x1920, 24 fps)
set -e; cd "$(dirname "$0")"; OUT=${1:-out}; mkdir -p "$OUT"
python3 audio.py "$OUT/score.wav" &
B=(0 21 42 64 85); : > "$OUT/list.txt"; pids=()
for i in 0 1 2 3; do
  python3 render.py "$OUT/seg$i.mp4" --from ${B[i]} --to ${B[i+1]} --jobs 1 --crf 14 --preset veryfast > "$OUT/seg$i.log" 2>&1 & pids+=($!)
  echo "file 'seg$i.mp4'" >> "$OUT/list.txt"
done
for p in "${pids[@]}"; do wait $p; done; wait
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list.txt" -i "$OUT/score.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart "$OUT/master.mp4"

# The Last Letter

55 s animated short, 1920x1080, 24 fps. `The-Last-Letter.mp4` is the finished film.
Everything is drawn and synthesised by the code here; no stock images, samples or generators.

- `src/lib.js` paint, ink and crayon toolkit; `src/bertil.js` the puppet, walk and lamp
- `src/scene*.js` the eight shots; `src/film.js` the cut; `src/post.js` paper and pigment finish
- `audio.py` piano, string note, creaks, wind, birds (needs numpy, scipy)

Rebuild (needs Node with Playwright, ffmpeg):

    ./render.sh /tmp/frames all 4
    python3 audio.py /tmp/score.wav
    ffmpeg -framerate 24 -i /tmp/frames/%05d.jpg -i /tmp/score.wav -vf format=yuv420p -c:v libx264 -crf 24 -c:a aac -b:a 224k -t 55 The-Last-Letter.mp4

Stills: `./render.sh /tmp/stills 12.5,53 2` (times in seconds). Title font: IM Fell English (SIL OFL, see `fonts/`).

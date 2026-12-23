# The red thread – 90 s watercolour animation (9:16, 24 fps, 88 BPM)

Fully procedural: no footage, fonts, samples or stock assets.

| File | Role |
|---|---|
| `engine.py` | Beat clock, pigment simulation (rose + blue → violet), red thread, transitions |
| `figures.py` | Puppet rig for both characters, profiles, heart, flower, glyphs |
| `scenes.py` | Storyboard: 28 shots and their bar timings (`SHOTS`) |
| `audio.py` | Original score, synthesised |
| `render.py` | Renders frames in parallel into H.264 |

```sh
apt-get install -y ffmpeg libegl1 libgl1 libfontconfig1
pip install numpy opencv-python-headless skia-python numba
python audio.py score.wav
python render.py film.mp4 --audio score.wav
python render.py stills/ --stills 9 57.5 121      # single frames, by beat
```

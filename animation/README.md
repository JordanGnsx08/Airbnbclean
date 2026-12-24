# Two 90 s watercolour animations (9:16, 24 fps, 88 BPM, 33 bars)

Fully procedural: no footage, samples or stock assets. One font (Cormorant Garamond, OFL-1.1, in `fonts/`) draws the luminous name in the second film.

| | The red thread | The best enemy |
|---|---|---|
| `FILM=` | `red_thread` (default) | `best_enemy` |
| Storyboard | `scenes.py`, 28 shots | `scenes_enemy.py`, 29 shots |
| Score | `audio.py` | `audio_enemy.py` |

| Shared file | Role |
|---|---|
| `engine.py` | Beat clock, pigment simulation (rose + blue → violet), red thread, transitions |
| `figures.py` | Puppet rig, two pairs of characters (`STYLE`), profiles, heart, flower, letters |
| `synth.py` | Instruments and mix bus |
| `render.py` | Renders frames in parallel into H.264 |

```sh
apt-get install -y ffmpeg libegl1 libgl1 libfontconfig1
pip install numpy opencv-python-headless skia-python numba
python audio_enemy.py score.wav
FILM=best_enemy python render.py film.mp4 --audio score.wav
FILM=best_enemy python render.py stills/ --stills 9 57.5 121      # single frames, by beat
```

Shot timings are the `SHOTS` list in each storyboard. The name in verse 2 is `NAME` in `scenes_enemy.py` (five letters fit the layout).

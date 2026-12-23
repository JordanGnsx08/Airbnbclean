# Animation « le cœur-évier »

70 s, 1080×1920, 12 i/s. Tout est dessiné et sonorisé par le code (aucune image ni son externe).

    pip install skia-python numpy scipy pillow      # + ffmpeg, libegl1, libgl1
    python3 audio.py son.wav
    python3 render.py film.mp4 son.wav              # ~5 min sur 4 cœurs
    python3 render.py --still 30,410,700 planche.png .5   # aperçu de quelques images

- `engine.py` : crayon, pastel, papier, palette
- `cast.py` : enfant, cœur, mains, maisons, accessoires
- `shots.py` : les 12 plans (`s1` … `s12`)
- `render.py` : transitions, courbe de tension `TK`, export
- `audio.py` : piano, voix étouffées, pluie, flûte

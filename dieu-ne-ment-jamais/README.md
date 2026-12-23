# Dieu ne ment jamais

Clip animé 2D, 60 s, 1920x1080, 12 i/s. Tout est dessiné par code (Canvas), musique originale synthétisée.

- `lib.js` : pinceau, gouache, grain papier, fumée
- `chars.js` : Elias et les autres figures
- `shots.js` : les 12 plans, le montage
- `score.py` : musique (numpy, scipy), 120 BPM
- `sheet.sh` : planche-contact, ex. `./sheet.sh out.png 0,60,120 3 1`
- `build.sh <dossier>` : images + musique -> MP4 avec son et MP4 muet. Pour refaire les images, supprimer `<dossier>/fr`.

Requis : Node + Playwright (Chromium), ffmpeg, Python 3.

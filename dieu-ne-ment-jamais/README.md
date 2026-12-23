# Dieu ne ment jamais

Clip animé 2D, 60 s, 12 i/s, en 16:9 (1920x1080) et 9:16 (1080x1920). Tout est dessiné par code (Canvas), musique originale synthétisée.

- `lib.js` : pinceau, gouache, grain papier, fumée
- `chars.js` : Elias et les autres figures
- `shots.js` : les 12 plans, le montage
- `shots_v.js` : version verticale, avec le grillage devant la maison-cœur (plan 2)
- `score.py` : musique (numpy, scipy), 120 BPM
- `sheet.sh` : planche-contact, ex. `./sheet.sh out.png 0,60,120 3 1`
- `build.sh <dossier> [vertical]` : images + musique -> MP4 avec son et MP4 muet. Pour refaire les images, supprimer `<dossier>/fr` (ou `fr_v`).

Requis : Node + Playwright (Chromium), ffmpeg, Python 3.

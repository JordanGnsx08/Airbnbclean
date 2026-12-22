// shot list on a 0.75 s beat (one footfall): [shot, start, end]
const SHOTS = [[1, 0, 7.5], [2, 7.5, 14.25], [3, 14.25, 18], [4, 18, 30.75], [5, 30.75, 36], [6, 36, 42], [7, 42, 45.75], [8, 45.75, 55]];
const _init = {}; let _cv, _cur;
async function boot() { initTex(); initPost(); await document.fonts.load('italic 40px Fell'); await document.fonts.load('40px Fell'); _cv = mk(W, H); }
function shotAt(T) { return SHOTS.find(s => T >= s[1] && T < s[2]) || SHOTS[SHOTS.length - 1]; }
function frame(n) { const T = n / FPS + 1e-6, s = shotAt(T), t = T - s[1], sc = SC[s[0]]; if (_cur !== s[0]) { SPR.clear(); sc.init(); _cur = s[0]; } const x = _cv.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none'; x.fillStyle = PAL.haze; x.fillRect(0, 0, W, H); sc.draw(x, t, n); return post(_cv, { boil: (n / 3 | 0) % 3, fade: Math.max(1 - smooth(0, 1.5, T), smooth(53.9, 54.95, T)) }); }

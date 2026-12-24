"""Lyrics cut into the block: every word lands on the beat grid.

LINES = (first beat, last beat, y centre, text).  Beats count from 0:00 at 145 BPM (4 per bar).
Marks on a word:  *ember*  _cold_  +bigger   |  = new row   word@104 = land exactly on beat 104.
Words without @ are spread by syllables and snapped to the half beat (quarter beat when it is dense)."""
import os, re, math
import numpy as np
import skia
from engine import W, H, BEAT, clamp, rnd, SOLID, eout, lerp

LINES = [
 # A
 (1, 7.5, 330, "Mon ressenti ne|+change +pas,|ça m’inquiète"),
 (8.5, 15.5, 1610, "J’ai de *l’amour,*|mais y a +_la_ +_haine_|qui empiète"),
 (16, 18.2, 215, "+Oh +Seigneur,|où on va?"), (18.5, 20, 215, "Don’t know yet"),
 (20.5, 27, 1640, "+*Souvenirs*|*dans* *la* *fumée*"), (28, 31.5, 1610, "Les remords|+aux +oubliettes"),
 # B
 (32, 35.7, 330, "+Hmm,|j’sais pas trop|c’que j’ai"), (36, 39.6, 330, "J’suis pas|dans mon +assiette"),
 (40, 42, 1560, "J’suis pas|+d’humeur"), (42, 47.5, 1560, "J’suis pas d’humeur|+à@45 +la +fête"),
 (48, 51.6, 330, "+Non, j’sais pas trop|c’que j’ai"), (52, 55.6, 330, "J’ai un peu|+mal à la +tête"),
 (56, 58.8, 330, "J’suis pas|+d’humeur,"), (59, 63.5, 1600, "J’suis pas d’humeur|+à@61.5 +la +fête"),
 # C
 (64, 67.8, 270, "Car trop peu|me comprennent,|+*maman*"), (68, 71.6, 270, "Trop de +peine,|+*maman*"),
 (72, 75.7, 1590, "Mon +cœur +saigne,|+*maman*"), (76, 79.7, 1590, "Je sais que j’peux pas|+fuir +maintenant"),
 (80, 83.6, 1610, "Dans les|+pires +moments"), (84, 87.6, 1610, "J’prie le|+firmament"),
 # D
 (88, 91.8, 380, "Et j’me sens +seul|au cœur du +peloton"), (92, 95.7, 380, "La +pression|a haussé le +ton"),
 (96, 99, 330, "+J’coule +pas,"), (100, 106, 330, "j’ai déjà|+touché +le +fond@104"),
 (106, 108, 330, "J’paie les frais|d’ma +dévotion"), (108.5, 111.7, 330, "Du mal à dire|+*“je* +*t’aime”*"),
 (112, 114.8, 330, "Du mal à exprimer|mes +émotions"), (115, 117, 1650, "Moi j’ai pas toutes|les +notions"), (117, 119.3, 1650, "J’ai pas toutes|les +solutions"),
 (119.5, 123, 330, "La vie +enseigne,|la mort +corrige"), (123, 127.6, 330, "Chaque jour, j’apprends,|j’retiens les +leçons|(yeah)"),
 # E
 (128, 135, 330, "Comme quand j’étais|au +fond de la +classe"), (136, 143, 1690, "Quand j’voulais faire|l’tour de +*l’Atlas*"),
 (144, 147.6, 330, "J’pars à la +chasse|pour ma +place"), (148, 153.5, 290, "J’me déplace,|tout +s’efface@150|comme les +traces"),
 (154, 159.5, 290, "Mais toutes mes valeurs|sont +tenaces (yeah)"),
 # F
 (160.5, 167.5, 1650, "J’vois la +même +face|dans la _glace_"), (168, 175.5, 330, "Le même +_cœur_ +_froid_|comme la +_glace_ (yeah)"),
 (177, 183.8, 380, "Comme celle qui fond|dans les +_océans@182.5_"),
 (184, 188.2, 330, "L’impression que ma vie|n’est qu’un +fardeau|+géant"), (188.25, 192, 330, "Tous mes sentiments|sont réduits à +néant"),
 # G
 (193, 197.6, 1610, "+Tout +est +cher,"), (198, 200.8, 1050, "+bien-être"), (201, 203.8, 1660, "et +bonheur|sont +payants"),
 (204, 207.8, 330, "On vit dans un système|assez +malveillant"), (208, 211.8, 330, "À croire qu’le +paradis|n’est plus attrayant"),
 (212, 215.8, 400, "J’ai +_froid_|+_dans_ +_l’dos,_"), (216, 223.4, 380, "le +futur|est +effrayant"),
 # H  the question
 (224, 228, 1500, "Ne vois-tu pas|que j’ai +autre +chose|à faire?"), (228, 232, 1500, "Ne vois-tu pas|que j’ai +autre +chose|à +penser?"),
 (232, 236, 1560, "Ne vois-tu pas|que le monde|+se +meurt"), (236, 240, 1560, "Et que les +étoiles|ont arrêté|de +danser?"),
 (240, 247.6, 1500, "Ne vois-tu pas@241|qu’il@243 n’y a plus rien|+de +sensé?@246"), (248, 255.6, 1560, "Ne vois-tu pas@249|que@251 je n’arrive plus|+à +pioncer?@254"),
 (256, 263.6, 1500, "Ne vois-tu pas@257|que@259 les routes sont|pavées +de +ronces@262"), (264, 268.6, 1560, "Et qu’on a +arrêté|+d’avancer?"), (269, 271.6, 1560, "+Oh-ooh"),
 # I
 (273, 279.6, 330, "Je m’suis +trompé|tellement de fois"), (280, 287.6, 330, "J’ai toujours +mal|au même +*endroit*"), (288, 293.4, 330, "Beaucoup trop|de +peine en moi"),
 (294, 300, 330, "~(Si ~seulement,|~si ~seulement)"), (300.5, 307.5, 330, "~(Si ~seulement,|~si ~seulement)"),
 # J
 (309, 314.6, 330, "J’me sens mieux|dans +l’isolement"), (315, 319.8, 330, "Chaque jour|j’me demande|+*si* +*seulement*"),
 (320, 324, 330, "~(Si ~seulement,|~si ~seulement)|~yeah, ~yeah"), (324, 328, 1640, "~(Si ~seulement,|~si ~seulement)|~ouais, ~yeah"),
 (332, 334.8, 300, "~(Si ~seulement)"),
]
CHANT = [328, 329, 330, 331, 335, 336, 337]          # J.O.S  J.O.S ...: the initials on the door answer

FONT = skia.Typeface.MakeFromFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'LondrinaSolid-Black.ttf'))
SIZE, MAXW, BIG = 112, 900, 1.32
def syl(w):
    w = re.sub(r'[^a-zà-ÿœ-]', '', w.lower()); n = len(re.findall(r'[aeiouyàâéèêëîïôöùûüœ]+', w))
    if n > 1 and re.search(r'[^aeiouyéèà](e|es|ent)$', w) and not w.endswith('ment'): n -= 1
    return max(1, n)
def parse(line):
    b0, b1, y, txt = line; rows = []
    for r in txt.split('|'):
        ws = []
        for w in r.split():
            d = dict(big='+' in w, em=('*' in w) or w.startswith('~'), cold='_' in w, free=w.startswith('~'), at=None); w = re.sub(r'[+*_~]', '', w)
            if '@' in w: w, a = re.match(r'(.*)@([\d.]+)$', w).groups(); d['at'] = float(a)
            d['t'] = w.upper(); d['n'] = syl(w); ws.append(d)
        rows.append(ws)
    al = [w for r in rows for w in r]; al[0]['at'] = b0
    # leave the end of the phrase to breathe
    ends = min(b1 - .75, b0 + sum(w['n'] for w in al) * (.5 if b1 - b0 > 5 else .42) + .2); i = 0
    while i < len(al):
        j = next((k for k in range(i + 1, len(al)) if al[k]['at'] is not None), None); stop = al[j]['at'] if j else max(ends, al[i]['at'] + .5 * (len(al) - i)) if ends > al[i]['at'] else al[i]['at'] + 1
        if j is None: stop = min(stop, b1 - .75)
        tot = sum(w['n'] for w in al[i:j]); c = 0; g = .5 if (stop - al[i]['at']) / max(1, len(al[i:j])) > .62 else .25; last = al[i]['at']
        for w in al[i + 1:j]:
            c += al[al.index(w) - 1]['n']; q = al[i]['at'] + round((stop - al[i]['at']) * c / tot / g) * g; w['at'] = last = max(q, last + (.25 if g == .25 else .25))
        i = j if j else len(al)
    for ws in rows:
        for w in ws: w['t0'] = ws[0]['at']
    # layout
    laid = []; wid = lambda r, s: sum(skia.Font(FONT, s * (BIG if w['big'] else 1)).measureText(w['t']) for w in r) + (len(r) - 1) * s * .32
    s = min(SIZE, *(SIZE * MAXW / wid(r, SIZE) for r in rows)); hs = [s * (BIG if any(w['big'] for w in r) else 1) * .93 for r in rows]; yy = y - sum(hs) / 2
    for r, h in zip(rows, hs):
        x = W / 2 - wid(r, s) / 2; yy += h
        for w in r:
            z = s * (BIG if w['big'] else 1); ww = skia.Font(FONT, z).measureText(w['t']); laid.append((w, x, yy - h * .12, ww, z)); x += ww + s * .32
    return b0, b1, laid
ALL = [parse(l) for l in LINES]

def overlay(gb, S):
    """RGBA material layer (premultiplied) for this moment, or None."""
    live = [l for l in ALL if l[0] <= gb < l[1]]
    if not live: return None
    sf = skia.Surface(int(W * S), int(H * S)); c = sf.getCanvas(); c.clear(0); c.scale(S, S); beat = math.exp(-5 * (gb % 1))
    ps = (skia.Paint(AntiAlias=True, Color=0xff000000, Style=skia.Paint.kStroke_Style, StrokeWidth=42, StrokeJoin=skia.Paint.kRound_Join), None)
    for halo in (True, False):
        for b0, b1, laid in live:
            out = clamp((gb - (b1 - .35)) / .35)
            for i, (w, x, y, ww, z) in enumerate(laid):
                a = gb - w['at']
                if a < 0: continue
                k = 1 + .30 * math.exp(-a * 9) + (.018 * beat if w['big'] else 0); r = (rnd(i, b0) - .5) * 3.4 * (1 + 3 * math.exp(-a * 8)); dy = 300 * out * out; al = 1 - out ** 3
                if w['free']:      # “si seulement” will not stay put
                    q = gb - w['t0']; dy = -15 * q - 340 * out; r += 3 * math.sin(a * 1.1 + i * 2); x = x + 18 * math.sin(q * .9 + w['t0'])
                c.save(); c.translate(x + ww / 2, y - z * .36 + dy); c.rotate(r); c.scale(k, k); f = skia.Font(FONT, z); f.setEdging(skia.Font.Edging.kAntiAlias); bl = skia.TextBlob.MakeFromString(w['t'], f)
                if halo: p = ps[0]; p.setAlphaf(al)
                else:
                    cool = .95 if w['cold'] else .04; em = 1. if w['em'] else 0.; p = skia.Paint(AntiAlias=True, Color=skia.Color4f(1, cool if not em else 0, em, al).toColor())
                c.drawTextBlob(bl, -ww / 2, z * .36, p); c.restore()
    return sf.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType) if True else None

def imprint(res, gb, S):
    o = overlay(gb, S)
    if o is None: return res
    m, i, k, st, fx = res; rows = np.where(o[..., 3].any(1))[0]
    if len(rows) == 0: return res
    a, b = rows[0], rows[-1] + 1; o = o[a:b]; al = o[..., 3:4].astype(np.uint16); m[a:b] = (m[a:b] * (255 - al) // 255 + o[..., :3]).clip(0, 255).astype(np.uint8)
    h = al[..., 0] > 110; i[a:b][h] = 126; k[a:b] = (k[a:b] * (255 - al[..., 0]) // 255).astype(np.uint8); st[126] = 0; st[126, 0] = SOLID
    return m, i, k, st, fx
if __name__ == '__main__':
    for (b0, b1, laid) in ALL: print(f'{b0 * BEAT:6.2f}s ', ' '.join(f"{w['t']}@{w['at']:g}" for w, *_ in laid), ' ->', b1)

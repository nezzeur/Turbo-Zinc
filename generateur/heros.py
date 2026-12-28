"""Dessine le héros sur chaque avion et dans chaque tenue, les icônes d'armes et le logo :
cd generateur && python3 heros.py"""
import os
import numpy as np
from PIL import Image
from art import Cv, HERO, HC, RAD, hx, ramp, sprite
from police import G

HC.update(cuve='#e8edf2', rebord='#ffffff', mousse='#dff4ff', pied='#e0a030', canard='#ffd23a', bec='#ff8a1e',
          disque='#9aa6bc', dessous='#59657e', lampe='#3fe8ff', antenne='#c9d2da')
RAD.update(cuve=9, rebord=2, mousse=4, pied=2, canard=3, bec=1, disque=8, dessous=5, lampe=2, antenne=2)
P = {n: (n, d, o) for n, d, o in HERO}
rond = lambda n, x, y, r: (n, f'M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z', 0)
BUSTE = [P[n] for n in ('gun', 'barrel', 'muzzle', 'arm', 'glove', 'collar', 'head', 'nose', 'grin', 'pom', 'hat', 'cuff', 'goggle', 'lens')]
AVIONS = {
    'luge': HERO,
    'baignoire': [P['scarf'], P['nozzle'], P['engine'], P['body'],
        ('pied', 'M-78 38L-60 38L-58 60L-70 62L-86 58Z', 0), ('pied', 'M44 38L62 38L70 58L56 62L44 58Z', 0),
        ('cuve', 'M-98 4H88Q88 40 58 46H-68Q-96 42 -98 4Z', 0), ('rebord', 'M-106 0H96V10H-106Z', 0),
        *[rond('mousse', x, y, r) for x, y, r in ((-62, -4, 11), (-44, -2, 9), (28, -3, 10), (72, -4, 9))],
        ('canard', 'M54 -8Q54 -20 64 -20Q74 -20 73 -10L80 -4L70 2H58Z', 0), ('bec', 'M73 -15H82V-10H73Z', 0), *BUSTE],
    'soucoupe': [P['scarf'], P['nozzle'], P['engine'], ('antenne', 'M-74 -40L-69 -40L-62 0H-68Z', 0), rond('lampe', -71, -43, 7), P['body'],
        ('dessous', 'M-52 26H52L34 54H-34Z', 0), ('disque', 'M-116 14Q-60 -8 0 -8Q60 -8 106 14Q60 40 0 40Q-60 40 -116 14Z', 0),
        *[rond('lampe', x, y, 6) for x, y in ((-80, 15), (-44, 21), (-4, 23), (36, 21), (74, 15))], *BUSTE],
}
TENUES = {
    'classique': {},
    'nuit': dict(hat='#2a3050', cuff='#3fe8ff', pom='#3fe8ff', scarf='#ff3f9a', collar='#ff3f9a', body='#2c2c44', arm='#3a3a58', glove='#3fe8ff', leg='#22263e', lens='#ff7ac8',
                 deck='#3b4660', wing='#ff3f9a', tail='#ff3f9a', cuve='#3b4660', rebord='#3fe8ff', pied='#ff3f9a', disque='#3b4660', dessous='#28304a', lampe='#ff3f9a'),
    'glace': dict(hat='#e8f4ff', cuff='#7fd0f0', pom='#ffffff', scarf='#3a8fd0', collar='#3a8fd0', body='#a8d8f0', arm='#c8e8f8', glove='#3a76a8', leg='#4a7aa8', lens='#ffd23a',
                  deck='#8fd0ea', wing='#e8f4ff', tail='#3a8fd0', cuve='#a8dcf4', rebord='#ffffff', pied='#3a8fd0', disque='#b8e0f4', dessous='#4a8ab8', lampe='#ffffff'),
    'or': dict(hat='#c23b2c', cuff='#ffe27a', pom='#ffe27a', scarf='#c23b2c', collar='#c23b2c', body='#7a2a3a', arm='#9a3a4a', glove='#ffe27a', leg='#4a2030', lens='#59ffb0',
               deck='#f0b429', wing='#ffd84a', tail='#f0b429', engine='#e0a030', nozzle='#a87020', cuve='#f0b429', rebord='#ffe27a', pied='#a87020', disque='#f0b429', dessous='#a87020', lampe='#c23b2c'),
}
os.makedirs('../sprites/heros', exist_ok=True)
base = sprite(HERO, .3, 130, 90, 64, 48, 0, True); y, x = np.where(base.a)
# Même cadre pour tous, centré comme l'image d'origine : canon, flamme et collisions restent en place.
CX, CY = x.min() + 40, y.min() + 29.5
x0, y0 = int(CX - 44), int(CY - 33.5)
for avion, pieces in AVIONS.items():
    for tenue, couleurs in TENUES.items():
        s = sprite(pieces, .3, 130, 90, 64, 48, 0, avion == 'luge', colors=couleurs)
        im = np.dstack([np.clip(s.c, 0, 255), s.a * 255]).astype('uint8')
        haut, bas = np.where(s.a)[0].min(), np.where(s.a)[0].max()
        assert haut >= y0 and bas < y0 + 67, (avion, haut, bas, y0)
        Image.fromarray(im[y0:y0 + 67, x0:x0 + 88], 'RGBA').save(f'../sprites/heros/{avion}_{tenue}.png')

def icone(nom, dessin):
    s = Cv(44, 30); dessin(s); s.outline()
    Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a * 255]).astype('uint8'), 'RGBA').save(f'../sprites/arme_{nom}.png')
def balle(s, x, y, l, h, bord, coeur):
    s.flat(s.mask([[(x, y), (x + l, y), (x + l + 2, y + h / 2), (x + l, y + h), (x, y + h)]]), bord); s.flat(s.mask([[(x + 1, y + h / 3), (x + l, y + h / 3), (x + l, y + h * .67), (x + 1, y + h * .67)]]), coeur)
def mitrailleuse(s):
    for a, b in ((6, 4), (20, 12), (8, 20)): balle(s, a, b, 14, 5, '#ff8a1e', '#fff7c2')
def canon(s):
    yy, xx = np.indices((30, 44)); s.vol((xx - 26) ** 2 + (yy - 15) ** 2 < 90, '#6b7480', 9); s.flat((xx - 23) ** 2 + (yy - 11) ** 2 < 5, '#ffffff')
    for b in (9, 14, 19): s.flat(s.mask([[(4, b), (13, b), (13, b + 2), (4, b + 2)]]), '#ff8a1e')
def laser(s):
    for a, b in ((4, 7), (12, 18)): balle(s, a, b, 26, 5, '#2fd0ff', '#ffffff')
for f in (mitrailleuse, canon, laser): icone(f.__name__, f)

# Logo : les lettres de la police du jeu, agrandies, en dégradé.
def mot(texte, k):
    L = len(texte) * 6 * k - k; m = np.zeros((7 * k, L), bool)
    for i, lettre in enumerate(texte):
        for y, ligne in enumerate(G[lettre].split()):
            for x, b in enumerate(ligne):
                if b == '1': m[y * k:(y + 1) * k, (i * 6 + x) * k:(i * 6 + x + 1) * k] = True
    return m
def peindre(s, m, x, y, haut, bas):
    plein = np.zeros((s.h, s.w), bool); plein[y:y + m.shape[0], x:x + m.shape[1]] = m
    ombre = np.zeros_like(plein)
    for d in range(1, 5): ombre |= np.roll(plein, (d, d), (0, 1))
    s.flat(ombre, '#7a1f2e'); a, b = hx(haut), hx(bas)
    for yy in range(m.shape[0]):
        t = np.floor(yy / m.shape[0] * 6) / 5; s.c[y + yy][plein[y + yy]] = a * (1 - t) + b * t
    s.a |= plein; lisere = plein & ~np.roll(plein, 1, 0); s.c[lisere] = 255
s = Cv(300, 92); a, b = mot('TURBO', 6), mot('ZINC', 6)
peindre(s, a, 8, 4, '#fff3a6', '#ff8a1e'); peindre(s, b, 84, 46, '#c8f4ff', '#2f8fe0'); s.outline(); s.outline()
yy, xx = np.where(s.a)
Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a * 255]).astype('uint8')[yy.min():yy.max() + 1, xx.min():xx.max() + 1], 'RGBA').save('../sprites/logo.png')

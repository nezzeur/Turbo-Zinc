"""Dessine les 5 boss, leurs tirs et le nuage de transition : cd generateur && python3 boss.py"""
import math, random
import numpy as np
from PIL import Image
from art import Cv, FOE, HC, RAD, hx, sprite

HC.update(canon='#59616e', plaque='#8a93a0', tuyere='#454c58', pointe='#c9d2da', dome='#9fd25a')
RAD.update(canon=3, plaque=4, tuyere=3, pointe=3, dome=4)
# Pièces ajoutées au gros avion ennemi. Il regarde vers la gauche, comme les petits.
CANON = ('canon', 'M-62 20L-6 18V32L-62 30Z', 0)
DOUBLE = ('canon', 'M-54 32L-2 30V40L-54 40Z', 0)
TUYERE = ('tuyere', 'M70 -10L94 -16V14L70 8Z', 0)
BLINDAGE = ('plaque', 'M-4 -26L38 -20L36 -8L-2 -10Z', 0)
TOURELLE = ('plaque', 'M20 -40Q34 -48 44 -36L42 -20L18 -22Z', 0)
FUT = ('canon', 'M-18 -40L24 -38V-31L-18 -33Z', 0)
AILERON = ('ftail', 'M30 18L74 48L82 40L62 10Z', 0)
PICS = [('pointe', f'M{x} -24L{x + 5} -42L{x + 11} -21Z', 0) for x in (-2, 12, 26)]
CORNE = ('pointe', 'M-60 -6L-92 -14L-58 8Z', 0)
SOUCOUPE = ('plaque', 'M-30 22Q20 40 70 18L64 34Q20 52 -22 36Z', 0)
BOSS = {
    'hangar': (dict(fcock='#9fd25a'), [TUYERE, AILERON], [BLINDAGE, CANON]),
    'ocean': (dict(fbody='#7a8a4a', ftail='#5c6a38', fwing='#c23b2c', fcock='#8fd0e6'), [TUYERE], [TOURELLE, FUT, CANON, DOUBLE]),
    'ville': (dict(fbody='#3b4660', ftail='#28304a', fwing='#ff3f9a', fcock='#3fe8ff', teeth='#3fe8ff', plaque='#5a4a90', canon='#ff3f9a', tuyere='#3fe8ff'), [TUYERE, AILERON], [BLINDAGE, TOURELLE, CANON]),
    'espace': (dict(fbody='#4f9a6a', ftail='#35704c', fwing='#8a5ad0', fcock='#ff7ac8', plaque='#b8c6de'), [TUYERE, AILERON], [SOUCOUPE, BLINDAGE]),
    'desert': (dict(fbody='#a87038', ftail='#7a4a28', fwing='#5a5048', fcock='#d8402a'), [TUYERE, CORNE], [*PICS, CANON, DOUBLE]),
}

def rogner(s, nom):
    y, x = np.where(s.a); im = np.dstack([np.clip(s.c, 0, 255), s.a * 255]).astype('uint8')[y.min():y.max() + 1, x.min():x.max() + 1]
    im = Image.fromarray(im, 'RGBA'); im.save(f'../sprites/{nom}.png'); print(nom, im.size)

for nom, (couleurs, derriere, devant) in BOSS.items():
    rogner(sprite([*derriere, *FOE, *devant], .72, 170, 110, 80, 58, 0, colors=couleurs), f'boss_{nom}')

s = Cv(15, 15); yy, xx = np.indices((15, 15)); d = np.hypot(xx - 7, yy - 7)
for r, c in ((5.4, '#ff3f6a'), (3.9, '#ff9ab0'), (2.4, '#ffffff')): s.flat(d < r, c)
s.outline('#4a0d28'); rogner(s, 'obus')

# Nuage : un bord gauche cotonneux et un milieu plein qui boucle. 290 px de haut, comme les décors.
L, H = 480, 290
def boules(graine, places):
    q = random.Random(graine); c = np.zeros((H, L, 3)); a = np.zeros((H, L), bool); yy, xx = np.indices((H, L))
    for x, y, r in places(q):
        dx = (xx - x + L / 2) % L - L / 2 if graine == 1 else xx - x
        d = np.hypot(dx, yy - y); m = d < r; k = np.clip((-(yy - y) - dx * .35) / r * .5 + .55 + ((xx + yy) % 2) * .05, 0, 1)
        t = np.floor(k * 5) / 5; c[m] = (hx('#a9b8d8') * (1 - t[..., None]) + hx('#ffffff') * t[..., None])[m]; a |= m
    return c, a
milieu = lambda q: [(q.uniform(0, L), q.uniform(-10, H + 10), q.uniform(26, 54)) for _ in range(170)]
c, a = boules(1, milieu); c[~a] = hx('#dfe6f4')
Image.fromarray(c.astype('uint8')).save('../sprites/nuage_milieu.png')
def bord(q): # posé par-dessus le milieu, qui commence à x = 120 : le raccord est caché
    p = [(120 + q.uniform(-34, 40), y + q.uniform(-8, 8), q.uniform(24, 42)) for y in range(-10, H + 20, 8)]
    p += [(q.uniform(20, 80), q.uniform(0, H), q.uniform(5, 13)) for _ in range(16)]
    return p
c, a = boules(2, bord)
Image.fromarray(np.dstack([c, a * 255]).astype('uint8')[:, :240], 'RGBA').save('../sprites/nuage_bord.png')

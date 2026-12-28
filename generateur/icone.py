"""Dessine l'icône du jeu, pour ordinateur, web et Android : cd generateur && python3 icone.py"""
import numpy as np
from PIL import Image
from art import HERO, sprite

T = 54  # le dessin fait 54 x 54 gros pixels
HAUT, BAS = np.array([255, 214, 106]), np.array([226, 74, 60])


def fond():
    y, x = np.indices((T, T)); t = np.floor(y / T * 7) / 6
    c = HAUT * (1 - t[..., None]) + BAS * t[..., None]
    # Rayons qui partent du héros.
    rayon = np.floor((np.arctan2(y - 27, x - 27) + np.pi) / (np.pi / 8)) % 2 == 0
    c[rayon] = c[rayon] * .86 + np.array([255, 245, 200]) * .14
    return Image.fromarray(np.dstack([c, np.full((T, T), 255)]).astype('uint8'), 'RGBA')


def tete():
    noms = ('scarf', 'collar', 'head', 'nose', 'grin', 'pom', 'hat', 'cuff', 'goggle', 'lens')
    morceaux = [m for n in noms for m in HERO if m[0] == n]
    # La tête tient dans le rond central, que tous les téléphones montrent en entier.
    s = sprite(morceaux, .42, T, T, 28, 57, 0, False)
    return Image.fromarray(np.dstack([np.clip(s.c, 0, 255), s.a * 255]).astype('uint8'), 'RGBA')


def grand(im, taille): return im.resize((taille, taille), Image.NEAREST)


devant = tete()
f = fond()
# Android recadre l'icône en rond ou en carré : il lui faut le fond et le dessin séparés, avec de la marge.
grand(f, 432).save('../icones/android_fond.png'); grand(devant, 432).save('../icones/android_devant.png')
entier = f.copy(); entier.alpha_composite(devant); entier = entier.crop((3, 3, 51, 51))
grand(entier, 192).save('../icones/android_192.png')
# Coins arrondis pour l'ordinateur et le web.
a = np.array(entier); y, x = np.indices((48, 48)); d = np.hypot(np.maximum(np.abs(x - 23.5) - 14.5, 0), np.maximum(np.abs(y - 23.5) - 14.5, 0)); a[d > 9.3, 3] = 0
grand(Image.fromarray(a), 480).save('../icones/icone.png')

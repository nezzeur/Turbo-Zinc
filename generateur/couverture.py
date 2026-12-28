"""Compose l'image de couverture pour itch.io (630 x 500) : cd generateur && python3 couverture.py"""
import math
from PIL import Image

L, H = 315, 250
ouvrir = lambda nom: Image.open(f'../{nom}.png').convert('RGBA')
grand = lambda im, k: im.resize((im.width * k, im.height * k), Image.NEAREST)
im = Image.new('RGBA', (L, H))
for i, x in enumerate((0, 90, 250, 0)):
    plan = ouvrir(f'fonds/plans/ocean_{i}'); im.alpha_composite(plan.crop((x, 30, x + L, 30 + H)))
boss = ouvrir('sprites/boss_ocean'); im.alpha_composite(boss, (L - boss.width - 6, 98))
for i in range(6):  # une vague de pièces
    im.alpha_composite(ouvrir('sprites/piece_0'), (190 + i * 19, round(214 + 10 * math.sin(i * 1.1))))
flamme = ((14, '#ff6a1e'), (9, '#ffb52e'), (5, '#fff3b0'))
for t, c in flamme:
    im.paste(Image.new('RGBA', (t * 2, max(2, t // 2 * 2)), c), (26 - t * 2, 176 - t // 2))
im.alpha_composite(grand(ouvrir('sprites/heros/luge_classique'), 2), (12, 96))
balle = Image.new('RGBA', (16, 5), '#ff8a1e'); balle.paste('#fff7c2', (2, 2, 16, 4)); im.alpha_composite(balle, (196, 163))
logo = ouvrir('sprites/logo'); im.alpha_composite(logo, ((L - logo.width) // 2, 8))
grand(im, 2).convert('RGB').save('../itch/couverture.png')

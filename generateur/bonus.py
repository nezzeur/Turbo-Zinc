"""Dessine les bulles de bonus : python3 generateur/bonus.py (depuis la racine du projet)."""
from PIL import Image
N = 22
PAL = {'k': '#241a30', 'w': '#ffffff', 'y': '#ffd23a', 'o': '#ff8a1e', 'r': '#e0392f', 'd': '#a3202a',
       'g': '#c9d2da', 'c': '#5fd0ff', 'b': '#2f7fd6'}
ICONES = {
 'triple': ('#ff9a2a', ["............", ".......kkk..", "..kkkkkyywk.", "..kooyyywwk.", "..kkkkkkkk..",
                        ".kkkkkkk....", "koooyyywwk..", ".kkkkkkk....", "..kkkkkkkk..", "..kooyyywwk.",
                        "..kkkkkyywk.", ".......kkk.."]),
 'aimant': ('#ff5a6a', ["............", ".kkkk..kkkk.", ".kggk..kggk.", ".kggk..kggk.", ".krrk..krrk.",
                        ".krrk..krrk.", ".krrk..krrk.", ".krrrkkrrdk.", ".kkrrrrrdkk.", "..kkrrddkk..",
                        "...kkkkkk...", "............"]),
 'bouclier': ('#4fc3ff', [".....kk.....", "..kkkcckkk..", ".kccccbbbbk.", ".kcwccbbbbk.", ".kcwccbbbbk.",
                          ".kccccbbbbk.", ".kccccbbbbk.", "..kcccbbbk..", "..kkccbbkk..", "...kkcbkk...",
                          "....kkkk....", "............"]),
}
rgb = lambda s: tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
for nom, (teinte, dessin) in ICONES.items():
    im = Image.new('RGBA', (N, N))
    t = rgb(teinte)
    for y in range(N):
        for x in range(N):
            dx, dy = x - (N - 1) / 2, y - (N - 1) / 2
            d = (dx * dx + dy * dy) ** .5
            if d < 11:
                if d > 9.9:
                    c = (36, 26, 48, 255)
                elif d > 8.6:
                    k = 1.15 if dx + dy < 0 else .75
                    c = tuple(min(255, int(v * k)) for v in t) + (255,)
                else:
                    k = .30 + .16 * (dy < -2) + .1 * ((x + y) % 2 and -4 < dy < -1)
                    c = tuple(int(v * k + 40) for v in t) + (235,)
                im.putpixel((x, y), c)
    for y, ligne in enumerate(dessin):
        for x, car in enumerate(ligne):
            if car != '.':
                im.putpixel((x + 5, y + 5), rgb(PAL[car]) + (255,))
    for x, y in ((5, 5), (6, 4), (7, 3), (4, 6)):
        im.putpixel((x, y), (255, 255, 255, 230))
    im.save(f'sprites/bonus_{nom}.png')

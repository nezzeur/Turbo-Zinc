"""Dessine les décors en 4 plans qui bouclent : cd generateur && python3 plans.py [univers...]
Chaque plan fait 960 px de large. 10 px sont ajoutés en haut et en bas pour les tremblements d'écran."""
import os, sys, math, random
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from art import Cv, FOE, BAY, hx, ramp, sprite

W, H, MARGE = 960, 270, 10
YS, XS = np.indices((H, W))
TRAME = BAY[YS % 4, XS % 4]


class Plan:
    """Une image transparente dont le bord droit rejoint le bord gauche."""
    def __init__(s):
        s.c = np.zeros((H, W, 3)); s.a = np.zeros((H, W)); s.lumiere = np.zeros((H, W, 3))

    def rect(s, x, y, w, h, c, al=1.0):
        y0, y1 = max(0, int(y)), min(H, int(y + h))
        if y1 <= y0 or w < 1: return
        i = np.ix_(range(y0, y1), np.arange(int(x), int(x + w)) % W)
        c = hx(c) if isinstance(c, str) else np.asarray(c, float)
        s.c[i] = s.c[i] * (1 - al) + c * al
        s.a[i] = np.maximum(s.a[i], al)

    def point(s, x, y, c): s.rect(x, y, 1, 1, c)

    def trou(s, x, y, w, h): s.a[np.ix_(range(y, y + h), np.arange(x, x + w) % W)] = 0

    def masque(s, m, c): s.c[m] = hx(c) if isinstance(c, str) else c; s.a[m] = 1

    def put(s, sp, x, y):
        x, y = int(x - sp.w / 2), int(y - sp.h / 2)
        yy, xx = np.where(sp.a); ok = (yy + y >= 0) & (yy + y < H); yy, xx = yy[ok], xx[ok]
        s.c[yy + y, (xx + x) % W] = sp.c[yy, xx]; s.a[yy + y, (xx + x) % W] = 1

    def dist(s, x, y, rx, ry): return np.hypot(((XS - x + W / 2) % W - W / 2) / rx, (YS - y) / ry)

    def glow(s, x, y, r, c, k=1.0, ry=None, dehors=0.0):
        """Éclaire le plan. « dehors » : la lueur déborde aussi sur les plans derrière."""
        f = np.clip(1 - s.dist(x, y, r, ry or r), 0, 1) ** 2
        s.lumiere += f[..., None] * hx(c) * k
        if dehors:
            vide = s.a < 1; al = f * dehors; plus = vide & (al > s.a)
            s.c[plus] = hx(c); s.a[plus] = al[plus]

    def cone(s, x, y, h, w0, w1, c, k):
        t = (YS - y) / h; w = w0 + (w1 - w0) * t; d = np.abs((XS - x + W / 2) % W - W / 2)
        e = np.clip((1 - d / np.maximum(w, 1)) * 3, 0, 1)
        s.lumiere += (e * np.clip(1 - t, 0, 1) * (t >= 0))[..., None] * hx(c) * k

    def ciel(s, cols, h=H):
        c = np.array([hx(q) for q in cols]); n = len(c) - 1
        t = np.minimum(YS / h * n, n - 1e-6); i = t.astype(int)
        f = np.clip(np.round((t - i + TRAME * .16) * 7) / 7, 0, 1)[..., None]
        s.c = c[i] + (c[i + 1] - c[i]) * f; s.a[:] = 1

    def image(s, amb=(1, 1, 1)):
        c = np.clip(s.c * np.array(amb) + s.lumiere * (.35 + s.c / 255 * .9), 0, 255)
        im = np.dstack([c, np.clip(s.a, 0, 1) * 255]).astype('uint8')
        im[im[..., 3] == 0] = 0
        return Image.fromarray(np.pad(im, ((MARGE, MARGE), (0, 0), (0, 0)), 'edge'), 'RGBA')


def bruit1(graine, lissage):
    t = nd.gaussian_filter1d(np.random.default_rng(graine).random(W), lissage, mode='wrap')
    return (t - t.min()) / (np.ptp(t) + 1e-9)

def bruit2(graine, lissage):
    n = nd.gaussian_filter(np.random.default_rng(graine).random((H, W)), lissage, mode=('reflect', 'wrap'))
    return (n - n.mean()) / n.std()

def crete(P, base, amp, sc, graine, col, rugueux=1.0, ombre=.8, bas=H):
    top = (base - amp * bruit1(graine, sc) + (bruit1(graine + 50, 1.2) - .5) * rugueux * 6).astype(int)
    g = np.gradient(nd.gaussian_filter1d(top.astype(float), 2, mode='wrap'))
    for x in range(W): P.rect(x, top[x], 1, bas - top[x], hx(col) * (1.12 if g[x] < -.1 else ombre if g[x] > .1 else 1))
    return top

def nuage(P, x, y, k, col, graine):
    q = random.Random(graine); n = int(5 + 4 * k); s = Cv(int(130 * k), int(70 * k)); yy, xx = np.indices((s.h, s.w)); m = np.zeros((s.h, s.w), bool)
    cx, cy = s.w / 2, s.h * .68
    for i in range(n):
        t = i / (n - 1) * 2 - 1; r = (7 + 12 * (1 - t * t) * q.uniform(.75, 1.2)) * k
        m |= (xx - cx - t * 42 * k) ** 2 + (yy - cy + q.uniform(0, 16 * k) * (1 - t * t)) ** 2 < r * r
    m &= yy < cy + 5 * k
    s.vol(m, col, 8 * k, edge=False); P.put(s, x, y)

def caisse(P, x, y, t, c):
    R = ramp(c); P.rect(x - 1, y - 1, t + 2, t + 1, '#1a1220'); P.rect(x, y, t, t, R[2]); P.rect(x, y, t, 3, R[4]); P.rect(x, y + t - 3, t, 3, R[1]); P.rect(x, y, 3, t, R[4]); P.rect(x + t - 3, y, 3, t, R[1])
    for i in range(3, t - 3):
        P.point(x + i, y + i, R[4]); P.point(x + i + 1, y + i, R[3])
        if i > 3: P.point(x + i - 1, y + i, R[0])

def fut(P, x, y, c):
    s = Cv(22, 36); R = ramp(c)
    for i in range(2, 20): s.c[3:34, i] = R[[1, 3, 4, 5, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 0, 0][i - 2]]
    s.a[3:34, 2:20] = True
    for yy in (3, 12, 23, 32): s.c[yy, 2:20] *= 1.25; s.c[yy + 1, 2:20] *= .6
    s.c = np.clip(s.c, 0, 255); s.outline(); P.put(s, x, y)

def tuyau(P, y, h, c, pas):
    R = ramp(c)
    for j in range(h): P.rect(0, y + j, W, 1, R[[3, 5, 4, 3, 2, 2, 1, 1, 0][min(8, int(j * 9 / h))]])
    for x in range(30 + y * 3, 30 + y * 3 + W, pas):
        for j in range(h + 2): P.rect(x, y - 1 + j, 6, 1, R[[3, 5, 5, 4, 3, 2, 2, 1, 1, 0, 0][min(10, j)]] * .85)


def hangar():
    amb = (.74, .72, .84); SOL, HAUT = 224, 30
    f = Plan(); f.ciel(['#c96f4a', '#f29a5a', '#ffd6a0'], 200)
    for base, amp, sc, g, c, neige in ((176, 86, 20, 3, '#c78f8e', '#f7dcc8'), (182, 58, 14, 8, '#7e6b8e', '#e6d3dc')):
        top = crete(f, base, amp, sc, g, c, 1.6, .86)
        for x in range(W): f.rect(x, top[x], 1, max(2, (base - top[x]) * .34 + 2 * math.sin(x * .9)), hx(neige) * (.9 if (x // 9) % 3 == 0 else 1))
    # Mur : les vitres sont des trous, on voit les montagnes bouger derrière.
    m = Plan(); m.c[:] = hx('#5f7f88'); m.a[:SOL] = 1; m.c *= 1 + bruit2(1, (1, 9))[..., None] * .035
    for x in range(-20, W - 20, 40):
        for y, h in ((HAUT, 62), (HAUT + 62, 72), (HAUT + 134, 60)):
            m.rect(x, y, 1, h, '#33474f'); m.rect(x + 1, y, 1, h, '#86a5ab'); m.rect(x, y, 40, 1, '#33474f'); m.rect(x + 1, y + 1, 39, 1, '#86a5ab')
            for a in (4, 35):
                for b in (4, h - 5): m.rect(x + a, y + b, 2, 2, '#33474f'); m.rect(x + a, y + b, 1, 1, '#a9c4c8')
    r = random.Random(6)
    for _ in range(50):
        x, y, l = r.randrange(W), r.choice([HAUT + 62, HAUT + 134]), r.randrange(6, 24)
        for j in range(l): m.rect(x, y + j, 1, 1, '#8a4f2c', .45 * (1 - j / l))
    for i, wx in enumerate(range(70, W, 192)):
        if i == 3: # un panneau à la place d'une fenêtre
            m.rect(wx + 6, 66, 84, 62, '#1a1220'); m.rect(wx + 7, 67, 82, 60, '#24343c')
            for k in range(5): m.rect(wx + 13, 76 + k * 10, r.randrange(20, 60), 3, ['#58e0f0', '#9fd25a', '#ffd23a', '#58e0f0', '#e0572f'][k])
            m.glow(wx + 48, 98, 70, '#58e0f0', .25); continue
        m.rect(wx - 5, 56, 108, 92, '#2a3a42'); m.rect(wx - 4, 57, 106, 2, '#9ab5ba'); m.rect(wx - 4, 57, 2, 90, '#7f9ca3'); m.rect(wx - 1, 61, 100, 83, '#17212a')
        m.trou(wx, 62, 98, 81)
        for k in range(81): m.rect(wx + max(0, 40 - k // 2), 62 + k, 16 if k < 80 else 0, 1, '#fff0d8', .14); m.rect(wx + max(0, 62 - k // 2), 62 + k, 5, 1, '#fff0d8', .14)
        for a in (32, 65): m.rect(wx + a, 62, 3, 81, '#33474f'); m.rect(wx + a, 62, 1, 81, '#86a5ab')
        m.rect(wx, 101, 98, 3, '#33474f'); m.rect(wx, 101, 98, 1, '#86a5ab')
        m.rect(wx - 7, 146, 112, 5, '#40555d'); m.rect(wx - 7, 146, 112, 1, '#a9c4c8'); m.glow(wx + 49, 102, 95, '#ffb070', .2)
    m.rect(0, 204, W, 20, '#3b4d55'); m.rect(0, 204, W, 1, '#9ab5ba')
    for x in range(W):
        for y in range(207, 213): m.point(x, y, hx('#f0b429' if (x + y) // 8 % 2 else '#2a2420') * (.95 - (y - 207) * .05))
    for x in range(23, W, 192): m.cone(x, HAUT + 6, 190, 14, 52, '#ffdf9a', .34); m.glow(x, HAUT + 7, 40, '#ffe9b0', .5)
    # Piliers, plafond et lampes, plus proches.
    p = Plan(); g = [.5, .75, 1.05, 1.25, 1.15, 1, .9, .8, .7, .6, .5, .42]
    for cx in range(150, W, 320):
        for i in range(24): p.rect(cx + i, HAUT, 1, SOL + 6 - HAUT, hx('#8b7a63') * g[i // 2])
        for y in range(HAUT + 8, SOL, 28):
            p.rect(cx - 2, y, 28, 5, '#54483a'); p.rect(cx - 2, y, 28, 1, '#c7b290')
            for k in range(3): p.rect(cx + 2 + k * 8, y + 2, 2, 2, '#2f271f')
        for k in range(24):
            for y in range(170, 186): p.point(cx + k, y, hx('#f0b429' if (k + y) // 6 % 2 else '#2a2420') * g[k // 2] * .95)
    p.rect(0, 0, W, HAUT, '#26333a')
    for a in ((4, 9, '#9a4f34', 96), (17, 7, '#5b8a72', 96), (26, 4, '#7d858c', 96)): tuyau(p, *a)
    for x0, x1, s in ((40, 150, 16), (200, 300, 22), (340, 470, 14), (520, 640, 20), (690, 790, 15), (830, 940, 21)):
        for x in range(x0, x1): t = (x - x0) / (x1 - x0); p.rect(x, int(30 + s * 4 * t * (1 - t)), 1, 2, '#1b2328')
    for x in range(70, W, 160): p.rect(x - 15, HAUT, 30, 5, '#2a2420'); p.rect(x - 13, HAUT + 5, 26, 3, '#fff6d0'); p.glow(x, HAUT + 7, 34, '#ffe9b0', .9, dehors=.35)
    # Sol poli et objets posés dessus.
    s = Plan()
    for y in range(SOL, H): s.rect(0, y, W, 1, hx('#6a6260') * (1 - .45 * (y - SOL) / 46))
    for x in range(W):
        for y in range(233, 243): s.rect(x, y, 1, 1, '#c79a30' if (x - y) // 8 % 2 else '#2a2420', .22 * (1 - abs(y - 238) / 6))
    s.rect(0, SOL, W, 1, '#d6c6b2'); s.rect(0, SOL + 1, W, 2, '#8c7f76')
    for x in range(0, W, 60):
        for y in range(SOL + 3, H): s.rect(x - (y - SOL) * .6, y, 1, 1, '#1a1220', .35)
    for y in (SOL + 14, SOL + 30): s.rect(0, y, W, 1, '#1a1220', .25); s.rect(0, y + 1, W, 1, '#ffffff', .07)
    for x in range(120, W, 240): s.glow(x, SOL + 12, 70, '#ffdf9a', .3, 14)
    for a in ((40, 196, 28, '#a8743f'), (70, 200, 24, '#8d6a48'), (48, 172, 24, '#b98549'), (420, 198, 26, '#8d6a48'), (760, 196, 28, '#a8743f'), (789, 202, 22, '#b98549')): caisse(s, *a)
    for x, y, c in ((250, 207, '#c23b2c'), (459, 207, '#c23b2c'), (480, 208, '#3a76a8'), (700, 207, '#3a9a6a'), (900, 208, '#3a76a8')): fut(s, x, y, c)
    s.put(sprite(FOE, .42, 90, 60, 44, 34, 0, colors=dict(fbody='#8a8f96', ftail='#6c7178', fwing='#6c7178', fcock='#59616e', eye='#8a8f96', pupil='#6c7178', teeth='#8a8f96')), 320, 206)
    s.rect(560, 214, 74, 3, '#1a1220'); s.rect(561, 206, 72, 9, '#c23b2c'); s.rect(561, 206, 72, 2, '#f0786a') # établi roulant
    s.rect(566, 217, 5, 8, '#2a2420'); s.rect(622, 217, 5, 8, '#2a2420')
    for k, c in enumerate(('#c9d2da', '#ffd23a', '#58e0f0', '#c9d2da')): s.rect(567 + k * 16, 200, 9, 6, '#1a1220'); s.rect(568 + k * 16, 201, 7, 5, c)
    return [(f, (.95, .92, .95)), (m, amb), (p, amb), (s, amb)]


def palmier(P, bx, by, k, sens):
    s = Cv(130, 190); yy, xx = np.indices((190, 130)); x0, y0 = 65, 180
    for i in range(70):
        t = i / 70; x = x0 + 18 * t * t * k * sens; y = y0 - 92 * t * k; m = (np.abs(xx - x) < 3.4 - 1.4 * t) & (np.abs(yy - y) < 1.2); s.c[m] = hx('#8a5a34') * (1.15 - .35 * ((i // 5) % 2)); s.a |= m
    for a in range(8):
        an = a / 8 * 6.28 + .3; L = 40 * k
        pts = [(x + math.cos(an) * L * t, y + math.sin(an) * L * .45 * t + 22 * t * t * k - 9 * math.sin(t * 3.1)) for t in np.linspace(0, 1, 9)]
        up = [(px, py - 6 * math.sin(i / 8 * 3.1)) for i, (px, py) in enumerate(pts)]; dn = [(px, py + 3 * math.sin(i / 8 * 3.1) + (i % 2) * 2) for i, (px, py) in enumerate(pts)]
        s.vol(s.mask([up + dn[::-1]]), ['#3f9a4c', '#2f7f44'][a % 2], 3)
    s.outline('#12301f'); P.put(s, bx, by - 85)

def eau(P, y0, haut, bas, seuil=1.45):
    for y in range(y0, H):
        t = (y - y0) / max(1, H - y0); P.rect(0, y, W, 1, hx(haut) * (1 - t) + hx(bas) * t)
        u = np.arange(W) * 2 * math.pi / W # fréquences entières : la mer boucle
        a, b = max(4, round(150 / (.5 + t * 1.6))), max(3, round(64 / (.5 + t * 1.4)))
        v = np.sin(u * a + y * 2.1) + np.sin(u * b - y * 1.3)
        P.c[y][v > seuil] = P.c[y][v > seuil] * .45 + hx('#bff2f2') * .55; P.c[y][v < -1.4] *= .82

def cuirasse(P, X):
    s = Cv(230, 90); Q = lambda *p: s.mask([list(p)])
    for q, c, r in ((Q((60, 58), (60, 36), (74, 36), (74, 26), (98, 26), (98, 36), (122, 36), (122, 58)), '#8b98a5', 4), (Q((78, 26), (78, 10), (94, 10), (94, 26)), '#98a5b2', 3), (Q((104, 36), (106, 16), (118, 16), (118, 36)), '#6f7c89', 4), (Q((126, 58), (126, 42), (150, 42), (150, 58)), '#8b98a5', 4), (Q((4, 52), (226, 50), (212, 82), (22, 82)), '#74828f', 9)): s.vol(q, c, r)
    for x in (40, 52, 166, 178):
        s.vol(Q((x - 9, 54), (x - 7, 44), (x + 7, 44), (x + 9, 54)), '#8b98a5', 4); d = -1 if x < 100 else 1; s.vol(Q((x, 46), (x + d * 22, 40), (x + d * 22, 43), (x, 50)), '#59656f', 1)
    s.c[74:82][s.a[74:82]] = hx('#a03a30')
    for x in range(30, 205, 9):
        if s.a[61, x]: s.c[61:63, x:x + 2] = hx('#ffe79a')
    s.a[2:22, 86] = True; s.c[2:22, 86] = hx('#4a545e'); s.outline('#22303c'); P.put(s, X, 168)
    for x in range(X - 110, X + 114):
        for y in range(204, 209):
            if math.sin(x * .7 + y * 2) > .1: P.point(x, y, '#e8fbfa')

def ocean():
    amb = (.95, .95, .97)
    c = Plan(); c.ciel(['#1c6fc4', '#3fa0e0', '#8fd4ee', '#fbe8b8'], 196); c.glow(430, 150, 150, '#ffd890', .22)
    for a in ((70, 96, 1.7, 1), (240, 66, 1.2, 2), (400, 104, 2, 3), (560, 56, 1.1, 4), (150, 150, 1, 5), (690, 100, 1.8, 6), (850, 62, 1.3, 7), (520, 152, .8, 8), (800, 156, .9, 9)): nuage(c, *a[:3], '#dfeef6', a[3])
    v = Plan()
    for cx, w, h, col in ((130, 130, 62, '#5f9fb8'), (520, 160, 84, '#4f8fa8'), (800, 110, 46, '#6aa8be')):
        for x in range(cx - w, cx + w):
            d = abs(x - cx) / w; hh = int(h * (1 - d) ** 1.7 + 1.5 * math.sin(x * .8) + 1); hh = min(hh, int(h * .82)) if d < .1 else hh
            for y in range(196 - max(0, hh), 197): v.point(x, y, hx(col) * (1.13 if x < cx else .84) * (.88 if (x * 3 + y * 2 + int(4 * math.sin(x * .4))) % 17 < 2 else 1))
    for x, k in ((340, 1), (690, .8)): # petites voiles
        for i in range(int(20 * k)): v.rect(x, 194 - i, max(1, int((20 * k - i) * .55)), 1, '#f4f8fa')
        v.rect(x - 7, 194, 20, 3, '#7a4a30')
    m = Plan(); eau(m, 196, '#2e9fc0', '#14598c')
    r = np.random.default_rng(4)
    for y in range(196, H):
        k = np.abs(np.arange(W) - 330) < (60 + (y - 196) * .8) * r.random(W); m.c[y][k] = m.c[y][k] * .6 + hx('#ffe9b0') * .4
    cuirasse(m, 560); m.rect(100, 200, 26, 6, '#c23b2c'); m.rect(105, 194, 16, 6, '#f4f8fa'); m.rect(112, 186, 1, 8, '#22303c') # chalutier
    s = Plan(); eau(s, 240, '#1f7fae', '#0a3a66', 1.3)
    for x in range(W): # crête d'écume au ras des vagues proches
        y = 238 + int(1.6 * math.sin(x * 2 * math.pi * 12 / W) + 1.2 * math.sin(x * 2 * math.pi * 31 / W)); s.rect(x, y, 1, 242 - y, '#2f93bd'); s.rect(x, y, 1, 1, '#d8f6f6')
    for cx, w in ((170, 74), (640, 96)): # îlots de sable
        for x in range(cx - w, cx + w):
            hh = int(18 * (1 - (abs(x - cx) / w) ** 2) ** .6 + math.sin(x * .9) * .8); s.rect(x, 252 - hh, 1, hh, hx('#ecd28e')); s.rect(x, 252 - hh, 1, 2, '#fff0bc'); s.rect(x, 251, 1, 3, '#c9a868'); s.rect(x, 254, 1, 1, '#d8f6f6')
    for a in ((150, 242, 1.0, 1), (196, 244, .72, -1), (610, 240, .95, -1), (672, 242, 1.1, 1)): palmier(s, *a)
    for x in (400, 860): # bouées
        fut(s, x, 240, '#d8322a'); s.rect(x - 1, 212, 2, 12, '#22303c'); s.rect(x - 2, 210, 4, 4, '#ffe79a'); s.glow(x, 211, 20, '#ffd23a', .5, dehors=.4)
    return [(c, amb), (v, amb), (m, amb), (s, amb)]


def immeuble(P, r, x, w, top, c, win, p):
    P.rect(x, top, w, H, c); P.rect(x, top, 1, H, hx(c) * 1.7); P.rect(x + w - 3, top, 3, H, hx(c) * .7); P.rect(x, top, w, 1, hx(c) * 2)
    for yy in range(top + 5, 262, 5):
        for xx in range(x + 4, x + w - 5, 4):
            if r.random() < p: P.rect(xx, yy, 2, 3, r.choice(win))
    if r.random() < .7: a = x + w // 2; P.rect(a, top - 14, 1, 14, hx(c) * 1.4); P.rect(a, top - 15, 1, 2, '#ff4050'); P.glow(a, top - 14, 9, '#ff4050', .5, dehors=.45)

def rangee(P, r, larg, ecart, haut, c, win, p):
    x = 0
    while x < W - larg[0]:
        w = min(r.randrange(*larg), W - x); immeuble(P, r, x, w, r.randrange(*haut), c, win, p); x += w + r.randrange(*ecart)

def enseigne(P, r, x, y, w, h, c, n):
    P.rect(x - 2, y - 2, w + 4, h + 4, '#0d0a1a')
    for a in ((x - 1, y - 1, w + 2, 1), (x - 1, y + h, w + 2, 1), (x - 1, y, 1, h), (x + w, y, 1, h)): P.rect(*a, c)
    for i in range(n):
        for a in range(4):
            for b in range(7):
                if r.random() < .6:
                    for X in (x + w // 2 - 4 + a, x + w // 2 + 3 - a): P.point(X, y + 3 + i * 10 + b, c)
    P.glow(x + w / 2, y + h / 2, max(w, h) * 1.1, c, .42, dehors=.12)

def voiture(P, x, c):
    s = Cv(60, 26); s.vol(s.mask([[(3, 16), (10, 10), (20, 9), (26, 3), (42, 3), (48, 10), (57, 12), (57, 19), (3, 19)]]), c, 4); s.vol(s.mask([[(23, 9), (28, 5), (40, 5), (44, 9)]]), '#8fe6f5', 2); s.outline(); P.put(s, x, 211)
    P.glow(x + 31, 214, 26, '#fff0b0', .6, dehors=.4); P.glow(x - 28, 214, 10, '#ff3040', .7, dehors=.4)

def ville():
    amb = (.95, .92, 1); r = random.Random(8)
    c = Plan(); c.ciel(['#120a2c', '#2b1450', '#6b2468', '#d8506a', '#ff9a62'], 230); c.glow(330, 190, 190, '#ff6a7a', .4)
    for _ in range(120): c.point(r.randrange(W), r.randrange(90), r.choice(['#8a78b0', '#5a4a80', '#c8b8f0']))
    d = c.dist(700, 52, 17, 17); c.masque(d < 1, '#f4d8e8'); c.masque((d < 1) & (c.dist(707, 48, 16, 16) < 1), '#e0a8c8'); c.glow(700, 52, 60, '#ffb0d8', .35) # lune
    a = Plan(); rangee(a, r, (16, 34), (1, 2), (70, 140), '#4a2358', ['#8f4a80', '#b8608a'], .3)
    b = Plan(); rangee(b, r, (26, 48), (2, 12), (92, 176), '#2c1a48', ['#ffc86a', '#ff8a6a', '#6ad8e8'], .42); rangee(b, r, (44, 70), (8, 30), (140, 196), '#1a1230', ['#ffd98a', '#58e0f0', '#ffd98a'], .34)
    for e in ((38, 140, 14, 54, '#ff3f9a', 5), (178, 158, 13, 43, '#3fe8ff', 4), (402, 132, 14, 54, '#ffb03a', 5), (280, 170, 34, 14, '#59ffb0', 1), (520, 160, 13, 33, '#ff3f9a', 3), (640, 136, 14, 54, '#3fe8ff', 5), (740, 172, 34, 14, '#ffb03a', 1), (860, 150, 13, 43, '#59ffb0', 4)): enseigne(b, r, *e)
    # Voie rapide aérienne, voitures et rue mouillée.
    s = Plan(); s.rect(0, 236, W, 34, '#120e22', .82)
    for _ in range(420):
        y = r.randrange(240, H); s.rect(r.randrange(W), y, r.randrange(2, 9), 1, r.choice(['#ff3f9a', '#3fe8ff', '#ffb03a', '#8f4a80', '#6ad8e8']), r.uniform(.12, .5))
    for x in range(40, W, 120): s.rect(x, 232, 20, 38, '#1a1430'); s.rect(x, 232, 2, 38, '#5a4a80')
    s.rect(0, 218, W, 16, '#241c38'); s.rect(0, 218, W, 1, '#8a78b0'); s.rect(0, 219, W, 2, '#4a3c68'); s.rect(0, 232, W, 3, '#120e20')
    for x in range(6, W, 24): s.rect(x, 224, 12, 2, '#3fe8ff')
    s.lumiere[218:232] += hx('#3fe8ff') * .1
    for x in range(100, W, 240): # lampadaires
        s.rect(x, 176, 2, 42, '#6a5a94'); s.rect(x, 176, 16, 2, '#6a5a94'); s.rect(x + 9, 178, 8, 2, '#fff0d0'); s.glow(x + 13, 180, 34, '#ffd0a0', .6, dehors=.4)
    for x, q in ((60, '#e23b5a'), (300, '#3a8fd0'), (500, '#e0a030'), (690, '#59b078'), (890, '#9a5ad0')): voiture(s, x, q)
    return [(c, amb), (a, amb), (b, amb), (s, amb)]


def asteroide(P, x, y, w, h):
    s = Cv(80, 66); Y, X = np.indices((66, 80)); a = np.arctan2(Y - 33, X - 40); rr = 1 + .13 * np.sin(a * 3 + x) + .09 * np.sin(a * 5 + y)
    s.vol(((X - 40) / w) ** 2 + ((Y - 33) / h) ** 2 < rr ** 2, '#8a7480', min(w, h) * .8)
    for p, q, t in ((-.3, -.2, .24), (.35, .2, .18), (.1, -.5, .13)):
        m = ((X - 40 - p * w) ** 2 + ((Y - 33 - q * h) * 1.2) ** 2 < (t * w) ** 2) & s.a; s.c[m] *= .62; b = nd.binary_dilation(m) & ~m & s.a & (Y > 33 + q * h); s.c[b] *= 1.25
    s.c = np.clip(s.c, 0, 255); s.outline('#150f22'); P.put(s, x, y)

def planete(P, cx, cy, R, c1, c2, anneaux):
    n = bruit2(12, 9) * .02; dx = (XS - cx + W / 2) % W - W / 2; dy = YS - cy; d = np.hypot(dx, dy); m = d < R
    z = np.sqrt(np.clip(R * R - d * d, 0, None)) / R; l = np.clip(-dx / R * .62 - dy / R * .5 + z * .6, 0, 1)
    k = np.clip(np.round(l * 8 - .6 + TRAME * .9), 0, 7).astype(int); bande = (np.sin(dy * 21 / R + n * 40 + np.sin(dx * .05) * .8) + 1) / 2
    P.masque(m, np.where((bande > .5)[..., None], ramp(c1, 8)[k], ramp(c2, 8)[k])[m]); P.glow(cx, cy, R * 1.5, c1, .2, dehors=.16)
    if anneaux:
        u = dx * math.cos(-.3) + dy * math.sin(-.3); v = -dx * math.sin(-.3) + dy * math.cos(-.3); e = np.hypot(u, v * 4.2) / R
        a = (e > 1.27) & (e < 1.85) & ~((e > 1.53) & (e < 1.59)) & ((v > 0) | ~m); t = ((e - 1.27) / .58)[..., None]
        P.masque(a, ((hx('#f2d0a0') * (1 - t) + hx('#8a5a80') * t) * (.75 + .25 * np.sin(e * 72))[..., None])[a])

def espace():
    f = lambda n: np.clip(n * .5 + .35, 0, 1.3); q = lambda a: np.round((a + TRAME * .12) * 8) / 8
    c = Plan(); c.a[:] = 1; n3 = f(bruit2(12, 9))
    c.c[:] = hx('#0a0c22'); c.c += q(f(bruit2(4, 34)) * (.5 + .5 * n3))[..., None] * hx('#4a2a6a') * .8 + q(f(bruit2(9, 22)) * n3)[..., None] * hx('#1a5a7a') * .55
    r = random.Random(2)
    for _ in range(600): c.point(r.randrange(W), r.randrange(H), r.choice(['#ffffff', '#a8c0e8', '#ffe0b0', '#6a78a8']))
    for _ in range(18): x, y = r.randrange(W), r.randrange(10, 200); c.rect(x - 2, y, 5, 1, '#c8dcff'); c.rect(x, y - 2, 1, 5, '#c8dcff'); c.glow(x, y, 12, '#a8c8ff', .35)
    p = Plan(); planete(p, 330, 100, 64, '#e08a4a', '#b8506a', True); planete(p, 760, 66, 26, '#5ab0c8', '#3a6aa8', False)
    a = Plan()
    for e in ((60, 40, 14, 10), (150, 190, 17, 13), (270, 56, 22, 16), (420, 200, 24, 18), (520, 34, 11, 8), (640, 120, 18, 14), (760, 186, 26, 19), (880, 70, 15, 12), (930, 170, 10, 8)): asteroide(a, *e)
    s = Plan(); s.rect(0, 236, W, 34, '#39415a'); s.rect(0, 236, W, 2, '#b8c6de'); s.rect(0, 238, W, 3, '#6a7898'); s.rect(0, 264, W, 6, '#1c2236')
    for i, x in enumerate(range(0, W, 48)):
        s.rect(x, 238, 2, 32, '#1c2236'); s.rect(x + 2, 238, 1, 32, '#7a88a8'); s.rect(x + 8, 246, 30, 12, '#1c2236'); s.rect(x + 8, 246, 30, 1, '#0c1020')
        for k in range(4): s.rect(x + 11 + k * 7, 249, 5, 6, '#ffd98a' if (i + k) % 3 else '#4a6a8a')
        if i % 2 == 0: s.glow(x + 23, 252, 22, '#ffd98a', .32)
    for x in (112, 420, 800):
        s.rect(x, 206, 4, 30, '#8a98b4'); s.rect(x, 206, 1, 30, '#dfe8f5')
        for sx in (-46, 8):
            s.rect(x + sx, 196, 42, 20, '#b8c6de'); s.rect(x + sx + 1, 197, 40, 18, '#1f4a9a')
            for i in range(5): s.rect(x + sx + 1 + i * 8, 197, 1, 18, '#6a9ae0')
            s.rect(x + sx + 1, 206, 40, 1, '#6a9ae0')
            for i in range(14): s.rect(x + sx + 10 + i, 198 + i, 6, 1, '#a8d0ff', .4)
    for x, l in ((250, 1), (640, 1.25)):
        d = Cv(100, 50); Y, X = np.indices((50, 100)); d.vol((((X - 50) / (34 * l)) ** 2 + ((Y - 46) / (28 * l)) ** 2 < 1) & (Y < 46), '#7a88a8', 14); d.outline(); s.put(d, x, 214); s.rect(x - 22 * l, 226, 44 * l, 3, '#58e0f0'); s.glow(x, 227, 34, '#58e0f0', .35)
    s.rect(540, 190, 2, 46, '#8a98b4'); s.rect(536, 188, 10, 3, '#dfe8f5'); s.rect(540, 184, 2, 3, '#ff4050'); s.glow(541, 185, 12, '#ff4050', .6, dehors=.5)
    return [(c, (1, 1, 1)), (p, (1, 1, 1)), (a, (.8, .8, .9)), (s, (1, 1, 1))]


def ruine(P, r, x, w, top, c, lean=0):
    t = [top + r.randrange(-5, 14) + (6 if (i // 5) % 3 == 0 else 0) for i in range(w)]
    for i in range(w):
        for y in range(max(0, t[i]), 250):
            k = (1.18 if i < 3 else .72 if i > w - 6 else 1) * (.93 if (y * 7 + i * 3) % 11 < 2 else 1)
            if (y - top) % 9 in (3, 4, 5, 6) and i % 8 in (2, 3, 4, 5) and i < w - 6 and y > t[i] + 3: k = .42 if (i // 8 * 5 + (y - top) // 9 * 3) % 7 else 1.6
            P.point(int(x + i + (250 - y) * lean), y, hx(c) * k)
    for i in range(3, w, 9): P.rect(x + i + (250 - t[i]) * lean, t[i] - 8, 1, 9, hx(c) * .5)

def epave(P, X, Y):
    s = Cv(200, 80); Q = lambda *p: s.mask([list(p)]); yy, xx = np.indices((80, 200))
    s.vol(Q((150, 40), (168, 4), (184, 6), (178, 46)), '#b04a38', 4); s.vol(Q((6, 52), (22, 36), (60, 30), (178, 36), (182, 48), (160, 62), (60, 68), (16, 64)), '#cfc4b4', 13); s.vol(Q((78, 54), (120, 54), (150, 78), (118, 78)), '#a89c8c', 4)
    for x in range(40, 160, 9): s.c[43:47, x:x + 4] = hx('#3a2a2a')
    s.c[44:50, 14:24] = hx('#3a2a2a'); s.c[51:54, 30:170][s.a[51:54, 30:170]] = hx('#b04a38')
    for a, b, q in ((66, 40, 7), (132, 58, 6)): s.c[((xx - a) ** 2 + ((yy - b) * 1.4) ** 2 < q * q) & s.a] = hx('#2e2024')
    s.outline('#2a1418'); P.put(s, X, Y)

def desert():
    amb = (.95, .92, .95); r = random.Random(5)
    c = Plan(); c.ciel(['#8f3f34', '#d0683c', '#f0a050', '#ffd890'], 214); c.masque(c.dist(400, 104, 40, 40) < 1, '#fff2c0'); c.glow(400, 104, 180, '#ffd070', .55)
    for a in ((90, 60, 1.4, 11), (260, 44, 1.1, 12), (520, 54, 1.2, 13), (680, 84, 1.6, 14), (860, 50, 1.1, 15)): nuage(c, *a[:3], '#e8a070', a[3])
    a = Plan(); crete(a, 200, 34, 16, 3, '#c87850', 1)
    for q in ((6, 38, 96, 0), (90, 30, 124, .06), (210, 44, 84, 0), (330, 30, 132, -.05), (440, 40, 112, .04), (570, 46, 90, -.03), (690, 34, 120, 0), (800, 48, 100, .03), (900, 30, 136, 0)): ruine(a, r, *q[:3], '#a86850', q[3])
    b = Plan()
    for q in ((96, 46, 142, 0), (384, 36, 152, .05), (620, 52, 134, -.03), (850, 40, 150, 0)): ruine(b, r, *q[:3], '#6e4038', q[3])
    crete(b, 224, 16, 20, 7, '#b87848', .6)
    s = Plan(); epave(s, 300, 206); top = (242 - 10 * bruit1(21, 26)).astype(int)
    for x in (560, 610, 690, 740, 40, 90): # barrière de ferraille
        s.rect(x, 210, 3, 40, '#5a3a30'); s.rect(x, 210, 1, 40, '#a87858')
        for k in range(4): s.rect(x - 3 + k * 3, 216 + k % 2 * 2, 2, 1, '#5a3a30')
    s.rect(40, 218, 52, 1, '#5a3a30'); s.rect(560, 218, 52, 1, '#5a3a30'); s.rect(690, 218, 52, 1, '#5a3a30')
    for x, h in ((480, 44), (820, 52)): # cactus
        k = Cv(50, 70)
        for z in ([(21, 66), (21, 66 - h), (29, 66 - h), (29, 66)], [(8, 66 - h * .7), (13, 66 - h * .7), (13, 66 - h * .45), (22, 66 - h * .45), (22, 66 - h * .33), (8, 66 - h * .33)], [(28, 66 - h * .5), (36, 66 - h * .5), (36, 66 - h * .8), (41, 66 - h * .8), (41, 66 - h * .38), (28, 66 - h * .38)]): k.vol(k.mask([z]), '#4f7a48', 4)
        k.outline('#1f2a18'); s.put(k, x, 212)
    for x in range(W):
        n = np.arange(top[x], H); u = x * 2 * math.pi / W; v = np.sin((n - top[x]) * .9 + math.sin(u * 7) * 4 + u * 5); f = 1 - (n - top[x]) * .009
        s.c[n, x] = np.where((v < .75)[:, None], hx('#d89850'), hx('#eab868')) * f[:, None]; s.a[n, x] = 1; s.point(x, top[x], '#ffdf98')
    k = Cv(60, 40); yy, xx = np.indices((40, 60))
    for x, y, q, col in ((16, 28, 100, '#3a3034'), (16, 28, 20, '#d89850'), (34, 31, 64, '#463a3e'), (34, 31, 12, '#d89850')): k.vol((xx - x) ** 2 + (yy - y) ** 2 < q, col, 4)
    k.outline(); s.put(k, 170, 234)
    return [(c, amb), (a, amb), (b, amb), (s, amb)]


if __name__ == '__main__':
    os.makedirs('../fonds/plans', exist_ok=True)
    for nom in sys.argv[1:] or ('hangar', 'ocean', 'ville', 'espace', 'desert'):
        for i, (plan, amb) in enumerate(globals()[nom]()): plan.image(amb).save(f'../fonds/plans/{nom}_{i}.png', optimize=True)
        print(nom)

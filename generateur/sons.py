"""Fabrique tous les sons et les musiques du jeu, à partir de rien : cd generateur && python3 sons.py [effets|musique...]
Demande numpy, scipy et ffmpeg."""
import os, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

F = 22050   # effets
FM = 32000  # musiques
SORTIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sons')
rng = np.random.default_rng(7)

def temps(d, f=F): return np.arange(int(d * f)) / f
def phase(freq, f=F): return np.cumsum(freq) / f
def carre(p, r=.5): return np.where(p % 1 < r, 1., -1.)
def triangle(p): return 4 * np.abs(p % 1 - .5) - 1
def scie(p): return 2 * (p % 1) - 1
def passe(x, type_, fc, f=F): return sosfilt(butter(2, fc, type_, fs=f, output='sos'), x)
def env(t, attaque, chute): return np.minimum(t / attaque, 1) * np.exp(-t / chute)
def glisse(t, a, b, d): return b + (a - b) * np.exp(-t / d)
def bruit(t): return rng.uniform(-1, 1, len(t))

def suite(notes, d, chute, forme=lambda p: carre(p, .25)):
    n = int(d * F); s = np.zeros(n * len(notes) + int(chute * 5 * F))
    for i, h in enumerate(notes):
        t = temps(chute * 5); s[i * n:i * n + len(t)] += forme(phase(np.full(len(t), h))) * env(t, .002, chute)
    return s

def effets():
    e = {}
    t = temps(.09); e['tir'] = (carre(phase(glisse(t, 900, 220, .03)), .3) * .6 + bruit(t) * .5) * env(t, .001, .02)
    t = temps(.16); e['tir_canon'] = passe(np.sin(2 * np.pi * phase(glisse(t, 260, 70, .04))) + bruit(t) * .5, 'low', 1800) * env(t, .001, .05)
    t = temps(.12); e['tir_laser'] = carre(phase(glisse(t, 2400, 500, .035)), .5) * env(t, .001, .03) * .7
    t = temps(.08); e['impact'] = passe(bruit(t), 'band', (1500, 6000)) * env(t, .001, .015) + triangle(phase(np.full(len(t), 1400.))) * env(t, .001, .01) * .4
    t = temps(.7); e['explosion'] = passe(bruit(t), 'low', 1400) * env(t, .002, .16) * 1.6 + np.sin(2 * np.pi * phase(glisse(t, 150, 38, .1))) * env(t, .002, .2)
    t = temps(1.5); e['grosse_explosion'] = np.tanh((passe(bruit(t), 'low', 900) * env(t, .003, .4) * 2.4 + np.sin(2 * np.pi * phase(glisse(t, 120, 28, .2))) * env(t, .003, .5) * 1.2) * 1.5)
    t = temps(.6); e['choc'] = np.tanh(passe(bruit(t), 'band', (200, 3500)) * env(t, .001, .09) * 2 + carre(phase(glisse(t, 420, 45, .12)), .4) * env(t, .001, .16))
    e['piece'] = suite([1318.5, 1975.5], .05, .06, lambda p: triangle(p) + .3 * carre(p, .5))
    e['bonus'] = suite([523.3, 659.3, 784, 1046.5, 1318.5], .055, .09)
    e['mission'] = suite([784, 784, 1046.5, 1318.5, 1568], .09, .16)
    e['achat'] = suite([1046.5, 1318.5, 1568, 2093], .045, .1, triangle)
    e['refus'] = suite([196, 147], .1, .07)
    e['clic'] = suite([880], .03, .018, triangle)
    e['alerte'] = suite([988, 740], .11, .06, lambda p: carre(p, .5))
    e['alerte_boss'] = suite([196, 0, 196, 0, 196, 0], .22, .15, lambda p: carre(p, .5) + scie(p * 1.01))
    t = temps(.5); e['bouclier'] = passe(bruit(t), 'high', 3000) * env(t, .001, .09) + np.sin(2 * np.pi * phase(glisse(t, 1500, 300, .12))) * env(t, .002, .14)
    t = temps(.9); k = np.sin(np.pi * t / .9) ** 2; e['nuage'] = passe(bruit(t), 'band', (300, 1800)) * k
    t = temps(.8); e['charge'] = passe(scie(phase(np.linspace(60, 260, len(t)))) + bruit(t) * .4, 'low', 1500) * (t / .8) ** .7 * np.minimum((.8 - t) / .05, 1)
    t = temps(.14); e['obus'] = triangle(phase(glisse(t, 520, 160, .05))) * env(t, .002, .045)
    # Moteur : une boucle d'une seconde, toutes les fréquences sont entières.
    t = temps(1.0); b = np.fft.irfft(np.fft.rfft(bruit(t)) * np.exp(-((np.fft.rfftfreq(F, 1 / F) - 260) / 200) ** 2), F)
    e['moteur'] = b / np.abs(b).max() * .8 + .5 * triangle(t * 55) + .25 * scie(t * 110)
    for nom, s in e.items():
        if nom != 'moteur': s = s * np.minimum(np.arange(len(s))[::-1] / (F * .004), 1)
        s = s / np.abs(s).max() * .85
        wavfile.write(f'{SORTIE}/{nom}.wav', F, (s * 32767).astype('int16')); print(nom, f'{len(s) / F:.2f} s')

GAMMES = dict(majeur=(0, 2, 4, 5, 7, 9, 11), mineur=(0, 2, 3, 5, 7, 8, 10), dorien=(0, 2, 3, 5, 7, 9, 10), phrygien=(0, 1, 4, 5, 7, 8, 10), lydien=(0, 2, 4, 6, 7, 9, 11))
# tonique (note midi), gamme, tempo, accords (degrés), graine, timbre du chant, batterie (grosse caisse, caisse claire, charley sur 16 pas)
DROIT = ('x...x...x...x...', '....x.......x...', '..x...x...x...x.'); COURSE = ('x..x..x.x..x..x.', '....x.......x..x', 'x.xxx.xxx.xxx.xx')
CASSE = ('x.....x..xx.....', '....x..x.x..x...', 'xxxxxxxxxxxxxxxx'); LENT = ('x.......x.......', '........x.......', '..x...x...x...x.')
MORCEAUX = dict(
    menu=(60, 'majeur', 104, (0, 5, 3, 4, 0, 5, 1, 4), 3, 'triangle', LENT),
    hangar=(57, 'dorien', 132, (0, 0, 3, 3, 0, 0, 6, 4), 11, 'carre', DROIT),
    ocean=(62, 'majeur', 126, (0, 4, 5, 3, 0, 4, 3, 4), 22, 'triangle', DROIT),
    ville=(54, 'mineur', 138, (0, 5, 2, 6, 0, 5, 3, 4), 31, 'fin', CASSE),
    espace=(59, 'lydien', 112, (0, 1, 0, 4, 5, 1, 3, 4), 42, 'triangle', LENT),
    desert=(52, 'phrygien', 128, (0, 1, 0, 6, 0, 1, 3, 1), 57, 'carre', COURSE),
    boss=(50, 'mineur', 156, (0, 0, 5, 6, 0, 0, 3, 4), 64, 'fin', COURSE))

def musique(nom):
    tonique, gamme, tempo, accords, graine, timbre, batterie = MORCEAUX[nom]; g = GAMMES[gamme]; r = np.random.default_rng(graine)
    pas = int(60 / tempo / 4 * FM); mesures = 16; N = pas * 16 * mesures; mix = np.zeros((N, 2))
    hz = lambda degre, octave=0: 440 * 2 ** ((tonique + g[degre % 7] + 12 * (degre // 7 + octave) - 69) / 12)
    def pose(s, debut, volume, cote=0.): # la fin déborde sur le début : la boucle est parfaite
        i = (debut + np.arange(len(s))) % N; np.add.at(mix[:, 0], i, s * volume * (1 - max(0, cote))); np.add.at(mix[:, 1], i, s * volume * (1 + min(0, cote)))
    def note(h, d, forme, chute, vib=0.):
        t = temps(d, FM); p = phase(h * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.minimum(t / .25, 1)), FM)
        return forme(p) * np.minimum(t / .004, 1) * np.exp(-t / chute) * np.minimum((d - t) / .01, 1)
    chant = dict(triangle=lambda p: triangle(p) + .25 * carre(p * 2, .5) * .5, carre=lambda p: carre(p, .5) * .55, fin=lambda p: carre(p, .2) * .6)[timbre]
    # Mélodie : un motif de 2 mesures, repris et varié (A A' B A').
    def motif():
        m, deg = [], int(r.choice([0, 2, 4]))
        for q in range(0, 32, 2):
            if q % 8 == 0 or r.random() < .52:
                deg = int(np.clip(deg + r.choice([-2, -1, -1, 1, 1, 2]), -1, 8)); m.append([q, deg])
        return m
    A, B = motif(), motif(); A2 = A[:-3] + [[q, int(np.clip(d + r.choice([-1, 1]), -1, 8))] for q, d in A[-3:]]
    t = temps(.22, FM); gc = np.sin(2 * np.pi * phase(glisse(t, 170, 45, .03), FM)) * np.exp(-t / .07)
    t = temps(.16, FM); cc = passe(bruit(t), 'high', 1200, FM) * np.exp(-t / .045) + np.sin(2 * np.pi * 190 * t) * np.exp(-t / .03) * .6
    t = temps(.05, FM); ch = passe(bruit(t), 'high', 7000, FM) * np.exp(-t / .012)
    for m in range(mesures):
        acc = accords[m % 8]; d0 = m * 16 * pas; calme = m < 2 and nom != 'boss'
        for q in range(16):
            d = d0 + q * pas
            if batterie[0][q] == 'x': pose(gc, d, .5)
            if batterie[1][q] == 'x' and not calme: pose(cc, d, .22)
            if batterie[2][q] == 'x': pose(ch, d, .09, .3)
            if m == mesures - 1 and q >= 12: pose(cc, d, .13 + .03 * (q - 12))
            if q % 2 == 0: # basse
                deg = acc + (7 if q % 8 == 6 else 4 if q % 16 == 12 else 0)
                pose(passe(note(hz(deg, -2 if tonique > 55 else -1), pas * 1.8 / FM, scie, .16), 'low', 700, FM), d, .34)
            pose(note(hz(acc + (0, 2, 4, 7, 4, 2)[(q + m) % 6], 1), pas * .9 / FM, lambda p: carre(p, .25), .07), d, .055, -.45 if q % 2 else .45) # arpège
        for k in (0, 2, 4): pose(passe(note(hz(acc + k), pas * 16 / FM, lambda p: scie(p) + scie(p * 1.006), 2.5), 'low', 1100, FM), d0, .035, .3 * (k - 2) / 2) # nappe
        if m % 2 == 0:
            forme = (A, A2, B, A2)[m // 2 % 4] if m >= 2 else A
            for i, (q, deg) in enumerate(forme):
                fin = forme[i + 1][0] if i + 1 < len(forme) else 32; long = min(fin - q, 6) * pas * .95 / FM; base = accords[(m + q // 16) % 8]
                if q % 8 == 0: deg = min((base + k for k in (-7, -5, -3, 0, 2, 4, 7, 9)), key=lambda v: abs(v - deg)) # temps forts : note de l'accord
                s = note(hz(deg, 1 if tonique < 58 else 0), long, chant, .5, .006); pose(s, d0 + q * pas, .15 if not calme else .08); pose(s, d0 + (q + 3) * pas, .045, .6); pose(s, d0 + (q + 6) * pas, .02, -.6)
    mix = np.tanh(mix / np.abs(mix).max() * 1.5); mix *= .7 / np.abs(mix).max()
    brut = f'{SORTIE}/musique_{nom}.tmp.wav'; wavfile.write(brut, FM, (mix * 32767).astype('int16'))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', brut, '-c:a', 'libvorbis', '-q:a', '2', '-map_metadata', '-1', f'{SORTIE}/musique_{nom}.ogg'], check=True); os.remove(brut)
    print('musique', nom, f'{N / FM:.1f} s, volume moyen {20 * np.log10(np.sqrt((mix ** 2).mean())):.1f} dB')

if __name__ == '__main__':
    os.makedirs(SORTIE, exist_ok=True); choix = sys.argv[1:] or ['effets', *MORCEAUX]
    for c in choix: effets() if c == 'effets' else musique(c)

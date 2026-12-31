"""Petite animation de la grue : elle tourne, avance son chariot et bouge son crochet. Usage : tourne.py [images] [processus]"""
import math, multiprocessing, os, subprocess, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from pieces import DON, RACINE
D = os.path.join(DON, "anime_grue"); L, H = 900, 720


def etat(t):
    """Position à l'instant t (0 à 1) : un tour complet, le chariot va au bout et revient, le crochet monte et descend."""
    return 360 * t, .5 - .38 * math.cos(2 * math.pi * t), .62 + .22 * math.sin(4 * math.pi * t)


def une(a):
    k, n = a
    from assemble import MODULES, construit
    from rendu import Tampon, Vue
    m = construit(MODULES, *etat(k / n), lambda *_: None); v = Vue(-55, 14, L, H, 2); c = v.R @ [0, 0, 44]; v.c = c[:2]; v.k = 6.3
    Tampon(v).ajoute(m.P).ficelles([c["points"] for c in m.infos["cordes"]]).image(ombre=.35).save(os.path.join(D, f"{k:03d}.png")); return k


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 72; p = int(sys.argv[2]) if len(sys.argv) > 2 else 3; os.makedirs(D, exist_ok=True)
    with multiprocessing.get_context("spawn").Pool(p) as P: list(P.imap_unordered(une, [(k, n) for k in range(n)]))
    s = os.path.join(RACINE, "out", "lego", "grue-tourne.gif"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "14", "-i", os.path.join(D, "%03d.png"), "-frames:v", str(n), "-vf", "scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=bayer:bayer_scale=4", s], check=True); print(s, round(os.path.getsize(s) / 1e6, 1), "Mo")

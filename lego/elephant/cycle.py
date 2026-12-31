"""Fait tourner un modèle : à chaque angle, collisions, dents, nombre d'emboîtements. Usage : cycle.py coeur,peau_pattes [nombre d'angles], ou cycle.py module.fonction [n]"""
import fcntl, importlib, multiprocessing, os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from controle import Etat, calages, collisions, liaisons, nom, prises


def _un(a):
    """Un angle : textes des défauts, et les couples emboîtés."""
    mod, fon, phi, montre = a; E = Etat((importlib.import_module('assemble').construit(mod.split(','), phi) if fon is None else getattr(importlib.import_module(mod), fon)(phi)).P); V = E.voisins(.06); C = collisions(E, V); L = liaisons(E, V); H = prises(E); K = calages(E, H); T = []
    for i, j, v, p, c in C[:montre]: T.append(f"   {v:6.1f} mm3 {p:.1f} LDU ({c[0]:.1f}, {c[1]:.1f}, {c[2]:.1f}) {nom(E, i)}  X  {nom(E, j)}")
    for i, j, v, t in K[:montre]: T.append(f"   dents {v:.1f} mm3 {nom(E, i)}  X  {nom(E, j)}")
    return phi, len(E.P), len(L), len(H), len(C), len(K), T, {(l["i"], l["j"], l["sorte"]) for l in L}


def cycle(mod, fon, phis, montre=6, sortie=print, proc=4):
    """mod.fon(phi) rend un modèle. Collisions par angle ; les emboîtements doivent rester les mêmes. Rend le nombre d'angles à corriger."""
    verrou = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data/lego/cycle.verrou"), "w"); fcntl.flock(verrou, fcntl.LOCK_EX)      # un seul cycle à la fois sur la machine
    with multiprocessing.get_context("spawn").Pool(proc) as p: R = p.map(_un, [(mod, fon, x, montre) for x in phis], chunksize=2)
    ref = R[0][7]; mal = 0; sortie(f"{R[0][1]} pièces, {R[0][2]} emboîtements, {R[0][3]} engrènements")
    for phi, n, l, h, c, k, T, q in R:
        if c or k or q != ref: mal += 1; sortie(f"phi {phi:6.1f} : {c} collisions, {k} calages, {len(ref - q)} emboîtements perdus {list(ref - q)[:3]}, {len(q - ref)} nouveaux {list(q - ref)[:3]}"); [sortie(t) for t in T]
    sortie(f"cycle propre sur {len(R)} angles" if not mal else f"cycle À CORRIGER : {mal} angles sur {len(R)}"); return mal


if __name__ == "__main__":
    a, b = sys.argv[1].rsplit(".", 1) if "." in sys.argv[1] else (sys.argv[1], None); n = int(sys.argv[2]) if len(sys.argv) > 2 else 24; sys.exit(bool(cycle(a, b, [360 * k / n + .7 * (k % 3) for k in range(n)])))

"""L'éléphant entier : le cœur et ses modules. Chaque module est un fichier <nom>.py qui définit <nom>(phi=0., **pose) et rend un Modele en coordonnées générales.
Réserves : le volume réservé à chaque module, en boîtes (x0, x1, y0, y1, z0, z1) ; y0 et y1 se comptent en |y| des deux côtés, sauf si la boîte a un 7e terme « g » (côté gauche seulement)."""
import importlib, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from modele import Modele, T4, rot
from volume import dedans
MODULES = ("coeur", "peau_pattes", "corps", "machine", "avant", "tete", "trompe", "chateau")
PIVOT = np.array([28., 0, 27.])                                          # axe de hochement de la tête (parallèle à y)
RESERVES = dict(
    peau_pattes=[(-10, 25, 3.3, 9.2, .3, 19.6)],
    corps=[(18.5, 24.4, 4.4, 8.2, 20.2, 30.6), (-10.4, -6.6, 4.4, 6, 20.2, 30.6), (-6.6, 24.4, 3.6, 8.2, 29.5, 30.6), (-6, 24.6, 1.4, 4, 20.4, 30.6), (-10, 24.4, 0, 9.5, 30.6, 34.01), (-10, 24.4, 8.2, 9.5, 20.2, 30.6), (-10, 2, 9.5, 10.5, 20.2, 34.), (16, 24.4, 9.5, 10.5, 20.2, 34.), (-10, -6.6, 4.6, 10.5, 20.2, 34.), (22, 24.4, 3.6, 10.5, 20.2, 34.), (7.4, 10.9, 3.4, 9.5, 15.5, 24.2), (-4, 17, 0, 3.4, 13.5, 20.4), (-13.5, -9.5, .9, 3.4, 13., 34., "g"), (-6.4, 24.4, 0, 3.6, 27.5, 30.6)],
    chateau=[(3.4, 14.6, 8.4, 9.6, 21.4, 24.6), (2, 16, 9.5, 15, 17, 34), (-1, 19, 10.6, 15, 17, 34), (-7, 19, 0, 15, 34, 48), (-3, 15, 9.5, 15, 30, 34)],
    tete=[(24.4, 37, 0, 7, 18, 38), (19.3, 31, 6, 17, 16, 38), (29, 44, 2.9, 8, 10, 27), (24.4, 30.4, 0, 3.6, 17.4, 19), (22, 24.6, 0, 3.6, 20.3, 34)],
    trompe=[(30.4, 46, 0, 2.9, 0.3, 30), (30.4, 36, 0, 3.6, 21, 30)],
    avant=[(16.5, 24.8, 0, 3.4, .3, 21.6), (24.8, 32.6, 0, 6, .3, 17.4), (23.4, 32.6, 0, 5, .3, 17.4), (24.4, 25.6, 0, 4.6, 17, 20.6)],
    machine=[(-6.6, -5.2, 3.4, 4.6, 20.4, 29.6), (-6.6, -5.9, 0, .7, 26.3, 27.7), (-10, -6.4, 0, 4.6, 19.4, 31), (-13.6, -6.4, 0, 3.3, .3, 31), (-13.6, -10, 0, 4.6, 8, 31), (-40, -13.6, 0, 13, .3, 40)])


def construit(noms, phi=0., **pose):
    """Assemble les modules demandés à l'angle phi. pose : hoche (tête, degrés, + = lève), courbe (trompe, 0 à 1), braquage (degrés)…"""
    m = Modele("elephant")
    for n in noms:
        a = getattr(importlib.import_module(n), n)(phi, **({} if n == "coeur" else pose)); M = T4(None, PIVOT) @ T4(rot("y", -pose.get("hoche", 0.))) @ T4(None, -PIVOT) if n == "trompe" else None; m.ajoute(a, M)
    return m


def hors_reserve(m, nom, montre=12, sortie=print, tol=.12):
    """Pièces d'un module qui débordent de sa réserve."""
    B = RESERVES.get(nom); R = []
    if not B: return R
    for q in m.P:
        P = dedans(q.p, .4, 2) @ q.M[:3, :3].T + q.M[:3, 3]; ok = np.zeros(len(P), bool)
        for b in B: y = P[:, 1] if len(b) > 6 else np.abs(P[:, 1]); ok |= (P[:, 0] > b[0] - tol) & (P[:, 0] < b[1] + tol) & (y > b[2] - tol - (1e9 if b[2] == 0 and len(b) < 7 else 0)) & (y < b[3] + tol) & (P[:, 2] > b[4] - tol) & (P[:, 2] < b[5] + tol)
        if (~ok).mean() > .02: R.append((q, P[~ok]))
    sortie(f"  réserve : {len(R)} pièce(s) qui débordent")
    for q, P in R[:montre]: sortie(f"     {q.p} ({q.s}, ét. {q.e} {q.nom}) déborde vers ({', '.join(f'{v:.1f}' for v in P.mean(0))})")
    return R


if __name__ == "__main__":
    # assemble.py coeur,corps [phi] : contrôle complet de l'ensemble ; dernier module de la liste : sa réserve, son montage, son image
    from controle import montage, rapport
    from modele import DON
    import rendu
    noms = sys.argv[1].split(","); phi = float(sys.argv[2]) if len(sys.argv) > 2 else 20.; m = construit(noms, phi); rapport(m, 25, mob=len(m.P) < 900); d = construit(noms[-1:], phi); hors_reserve(d, noms[-1]); s = {q.s for q in d.P}; montage(m.filtre(lambda q: q.s in s or q.s in {b for a in s for b in m.sur.get(a, [])}))
    os.makedirs(DON + "/vues", exist_ok=True); rendu.planche(m.P, DON + f"/vues/{noms[-1]}.png", larg=900, haut=800); print("image :", DON + f"/vues/{noms[-1]}.png")

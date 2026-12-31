"""Contrôle à part : tenons libres qui entrent dans la matière d'une autre pièce, ce que le contrôle de collision ne signale pas. Usage : tenons.py tour | module,module…"""
import collections, math, os, sys
import numpy as np
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), d) for d in ("", "elephant", "tour")]
from controle import Etat, males, nom
from volume import lit, volume


def tenons(m, seuil=1.2, mini=6, montre=30, sortie=print):
    """Rend les couples (tenon de i dans la matière de j) plus profonds que seuil, en LDU."""
    E = Etat(m.P); R = collections.OrderedDict(); a = np.arange(12) * math.pi / 6; D = np.array([[0, 0]] + [[r * math.cos(t), r * math.sin(t)] for r in (2, 3.5, 5) for t in a]); pts = {}
    for p in {q.p for q in m.P}:
        L = []
        for k, a_, b_ in males(p):
            if k != "tenon": continue
            d = (b_ - a_) / np.linalg.norm(b_ - a_); u = np.cross(d, [1., 0, 0] if abs(d[0]) < .9 else [0, 1., 0]); u /= np.linalg.norm(u); w = np.cross(d, u); L.append(np.concatenate([a_ + d * h + D[:, :1] * u + D[:, 1:] * w for h in (1, 2, 3)]))
        pts[p] = np.array(L) if L else None
    for i0, j0 in E.voisins(.3):
        for i, j in ((i0, j0), (j0, i0)):
            Q = pts[E.P[i].p]
            if Q is None: continue
            N = E.I[j] @ E.M[i]; o, s = volume(E.P[j].p); v = lit(s, o, Q.reshape(-1, 3) @ N[:3, :3].T + N[:3, 3]).reshape(len(Q), -1); n = (v < -seuil).sum(1)
            if n.max() >= mini: R.setdefault((E.P[i].p, E.P[j].p, E.P[i].s, E.P[j].s), []).append((int(n.max()), round(float(-v.min()), 1), nom(E, i), nom(E, j)))
    sortie(f"{len(m.P)} pièces, {sum(map(len, R.values()))} tenon(s) dans la matière")
    for k, l in sorted(R.items(), key=lambda x: -max(y[1] for y in x[1]))[:montre]: sortie(f"  {len(l)} fois, {max(l)[1]} LDU : {max(l)[2][:75]}  DANS  {max(l)[3][:75]}")
    return R


if __name__ == "__main__":
    a = sys.argv[1]; phi = float(sys.argv[2]) if len(sys.argv) > 2 else 20.
    if a == "tour": from tour import tour; m = tour()
    else: from assemble import construit; m = construit(a.split(","), phi)
    tenons(m)

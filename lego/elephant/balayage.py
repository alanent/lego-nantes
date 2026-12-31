"""Volume balayé par le cœur sur un tour complet : grille d'un demi-tenon, écrite dans data/lego/balayage.npz. libre(x, y, z) dit si un point reste toujours libre."""
import os, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from modele import DON
from volume import dedans
F = DON + "/balayage.npz"; O, N, PAS = np.array([-16., -10., 0.]), (92, 40, 64), .5


def calcule(n=48):
    from coeur import coeur
    fixe, mobile = np.zeros(N, bool), np.zeros(N, bool)
    for k in range(n):
        for q in coeur(360 * k / n).P:
            if k and q.s in ("chassis",): continue
            P = dedans(q.p, .2, 2) @ q.M[:3, :3].T + q.M[:3, 3]; i = np.floor((P - O) / PAS).astype(int); i = i[((i >= 0) & (i < N)).all(1)]; (fixe if q.s == "chassis" else mobile)[tuple(i.T)] = True
    np.savez_compressed(F, fixe=fixe, mobile=mobile)


def carte(z0, z1, y0, y1, quoi="xz"):
    """Dessine en texte ce que le cœur occupe entre deux cotes. # fixe, o balayé."""
    d = np.load(F); a = lambda v, k: int(round((v - O[k]) / PAS)); T = []
    if quoi == "xz":
        f, m = [d[k][:, a(y0, 1):a(y1, 1), :].any(1) for k in ("fixe", "mobile")]
        for z in range(a(z1, 2) - 1, a(z0, 2) - 1, -1): T.append(f"{O[2] + z * PAS:5.1f} " + "".join("#" if f[x, z] else "o" if m[x, z] else "." for x in range(N[0])))
        T.append("      " + "".join(f"{O[0] + x * PAS:<4.0f}" for x in range(0, N[0], 4)))
    return "\n".join(T)


if __name__ == "__main__":
    calcule()
    for y0, y1 in ((3.5, 5), (5, 8.5)): print(f"|y| de {y0} à {y1} (côté gauche)"); print(carte(0, 31, y0, y1))

"""Contrôles : collisions, emboîtements, solidarité et mobilité d'un modèle, à partir de la vraie forme des pièces."""
import functools, math, re, sys
import numpy as np, numba as nb, scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy.sparse.csgraph import connected_components
from modele import B, DENTS, U, VIS, Modele, unit
from pieces import boite, piece, titre
from volume import dedans, lit, tenon_pris, volume

# --- ce qui entre dans autre chose : (sorte, début, fin) dans le repère LDraw de la pièce
X = lambda a, b: ((a, 0, 0), (b, 0, 0))
MALES = {"2780": [("pion", *X(-20, 20))], "3673": [("pionl", *X(-20, 20))], "6558": [("pion", *X(-30, 30))], "42924": [("pion", *X(-30, 30))], "32556b": [("pionl", *X(-30, 30))], "39888": [("pionl", *X(-30, 30))],
         "43093": [("pion", *X(-20, 0)), ("axe", *X(0, 20))], "3749": [("pionl", *X(-20, 0)), ("axe", *X(0, 20))], "11214": [("pion", *X(-30, 10)), ("axe", *X(10, 30))], "18651": [("pion", *X(-30, -10)), ("axe", *X(-10, 30))],
         "32054": [("pion", *X(-10, 30))], "65304": [("pion", *X(-10, 30))], "87082": [("pion", *X(-30, -10)), ("pion", *X(10, 30))], "15100": [("pion", *X(10, 30))], "65487": [("pion", *X(10, 30))], "4274": [("pion", *X(-20, 0))], "89678": [("pion", *X(-20, 0))], "32002": [("pion", *X(-20, 10))],
         "48989": [("pionl", (0, y, s * 10), (0, y, s * 30)) for y in (-20, 20) for s in (-1, 1)], "55615": [("pion", (0, 0, -10), (0, 0, -30)), ("pion", (0, -40, -10), (0, -40, -30)), ("pion", (0, 10, 0), (0, 30, 0)), ("pion", (0, 10, 40), (0, 30, 40))],
         "32138": [("pion", (s * 10, y, 0), (s * 30, y, 0)) for y in (-10, 10) for s in (-1, 1)], "65098": [("pion", (s * 10, y, 0), (s * 30, y, 0)) for y in (-10, 10) for s in (-1, 1)], "22961": [("axe", *X(10, 30))], "5713": [("axe", *X(10, 70))], "27940": [("axe", *X(-30, -10)), ("axe", *X(10, 30))],
         "6587": [("axe", *X(-30, 29))], "2736": [("axe", *X(0, 17.5))], "6628": [("pion", *X(0, 20))]}
TENONS = {"stud", "stud2", "stud2a", "studa", "stud6", "stud6a", "stud9", "stud10", "stud13", "stud15", "stud17", "stud17a", "stud26", "studel", "studh", "studp01"}


@functools.lru_cache(None)
def males(p):
    if p in MALES: r = [(k, np.array(a, float), np.array(b, float)) for k, a, b in MALES[p]]
    elif titre(p).startswith("Technic Axle") and re.match(r"Technic Axle\s+[\d.]+( with (Middle Cylindrical )?Stop.*| Notched)?$", titre(p)): a, b = boite(p); r = [("axe", np.array([a[0], 0, 0.]), np.array([b[0], 0, 0.]))]
    else: r = []
    for n, M in piece(p)["prims"]:
        if n in TENONS: a = M[:3, 3]; r.append(("tenon", a, a + M[:3, :3] @ [0, -4., 0]))
    return tuple(r)


class Etat:
    """Tableaux numériques d'un modèle, prêts pour les contrôles ; D : déplacement 4x4 (en tenons) de chaque pièce, pour les poses d'un mouvement."""
    def __init__(self, P, D=None):
        self.P = list(P); self.M = np.array([q.M for q in self.P]) if D is None else np.einsum("nij,njk->nik", D, np.array([q.M for q in self.P])); self.I = np.linalg.inv(self.M); bo = []
        for q, M in zip(self.P, self.M): a, b = boite(q.p); C = np.array([[x, y, z, 1.] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]) @ M.T; bo.append((C[:, :3].min(0), C[:, :3].max(0)))
        self.a = np.array([x for x, _ in bo]); self.b = np.array([x for _, x in bo])
    def voisins(self, jeu=.02, seuls=None):
        """Couples (i < j) dont les boîtes se touchent."""
        n = len(self.P); R = []; o = np.argsort(self.a[:, 0]); a, b = self.a[o] - jeu / 2, self.b[o] + jeu / 2
        for k in range(n):
            m = np.searchsorted(a[:, 0], b[k, 0], "right"); q = np.arange(k + 1, m); q = q[(a[q, 1] <= b[k, 1]) & (b[q, 1] >= a[k, 1]) & (a[q, 2] <= b[k, 2]) & (b[q, 2] >= a[k, 2])]
            if len(q): R.append(np.stack([np.full(len(q), o[k]), o[q]], 1))
        if not R: return np.zeros((0, 2), int)
        R = np.sort(np.concatenate(R), 1); return R if seuls is None else R[[bool(seuls[i]) != bool(seuls[j]) or bool(seuls[i]) for i, j in R]]


@functools.lru_cache(None)
def matiere(p):
    """Points du dedans d'une pièce pour le test de collision ; plus serrés quand elle est mince."""
    for creux, pas in ((1.3, 2), (1.0, 1), (.7, 1), (.4, 1)):
        q = dedans(p, creux, pas)
        if len(q) >= 40: return q, pas ** 3
    return q, 1


@nb.njit(cache=True)
def _perce(Q, M, s, o, seuil):
    """Nombre de points de Q qui tombent à plus de seuil dans la matière de l'autre, et profondeur la plus grande."""
    n = 0; pire = 0.; c = np.zeros(3)
    for i in range(len(Q)):
        x = M[0, 0] * Q[i, 0] + M[0, 1] * Q[i, 1] + M[0, 2] * Q[i, 2] + M[0, 3]; y = M[1, 0] * Q[i, 0] + M[1, 1] * Q[i, 1] + M[1, 2] * Q[i, 2] + M[1, 3]; z = M[2, 0] * Q[i, 0] + M[2, 1] * Q[i, 1] + M[2, 2] * Q[i, 2] + M[2, 3]
        a, b, d = int(np.round(x - o[0])), int(np.round(y - o[1])), int(np.round(z - o[2]))
        if 0 <= a < s.shape[0] and 0 <= b < s.shape[1] and 0 <= d < s.shape[2] and s[a, b, d] < -seuil * 10:
            n += 1; c += Q[i]
            if -s[a, b, d] * .1 > pire: pire = -s[a, b, d] * .1
    return n, pire, c / max(n, 1)


def dents(q): return DENTS.get(q.p)


def engrene(E, i, j, tol=.09):
    """Deux engrenages en prise ? Rend (sorte, rapport signé ou None) d'après les entraxes LEGO (rayon primitif = dents / 16 tenons)."""
    P, Q = E.P[i], E.P[j]; vi, vj = P.p in VIS, Q.p in VIS; zi, zj = dents(P), dents(Q)
    if not ((zi or vi) and (zj or vj)) or (vi and vj): return None
    axe = lambda M, q: unit(M[:3, 1] if q.p in ("99010", "18938") else M[:3, 2]); ai, aj, ci, cj = axe(E.M[i], P), axe(E.M[j], Q), E.M[i][:3, 3], E.M[j][:3, 3]; w = cj - ci
    if vi or vj:
        if vi: z, av, ar = zj, ai, aj
        else: z, av, ar, w = zi, aj, ai, -w
        if abs(av @ ar) > .02: return None
        n = np.cross(av, ar); return ("vis", z) if abs(abs(w @ n) - (z / 16 + .5)) < tol and abs(w @ ar) < .3 and abs(w @ av) < .8 else None
    if abs(abs(ai @ aj) - 1) < 1e-3:
        h = abs(w @ ai); r = np.linalg.norm(w - (w @ ai) * ai); return ("droit", -zi / zj * np.sign(ai @ aj)) if h < .6 and abs(r - (zi + zj) / 16) < tol else None
    if abs(ai @ aj) < .02:
        n = np.cross(ai, aj); a, b = abs(w @ ai), abs(w @ aj); return ("conique", zi / zj) if abs(w @ n) < .05 and abs(a - zj / 16 - .25) < .16 and abs(b - zi / 16 - .25) < .16 else None
    return None


def collisions(E, couples=None, seuil=1.3, mini=12, ignore=None):
    """Pièces qui se traversent : (i, j, volume commun mm3, profondeur LDU, point). Les engrenages en prise sont mis à part."""
    R = []
    for i, j in (E.voisins() if couples is None else couples):
        p, q = E.P[i], E.P[j]
        if p.souple or q.souple or (ignore and ignore(i, j)): continue
        A, B_ = (i, j) if len(matiere(p.p)[0]) <= len(matiere(q.p)[0]) else (j, i); pts, v = matiere(E.P[A].p); o, s = volume(E.P[B_].p)
        n, pr, c = _perce(pts.astype(float), E.I[B_] @ E.M[A], s, o, min(seuil, 1.0 if v == 1 else seuil))
        if n * v < mini: continue
        if engrene(E, i, j): continue
        R.append((int(i), int(j), n * v * .064, pr, (E.M[A] @ np.append(c, 1))[:3]))
    return sorted(R, key=lambda r: -r[2])


AN = np.arange(32) * 2 * math.pi / 32


def _anneau(o, s, P0, d, r, angles=AN):
    v = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); v /= np.linalg.norm(v); w = np.cross(d, v); return lit(s, o, P0 + r * (np.cos(angles)[:, None] * v + np.sin(angles)[:, None] * w)) < 0


@functools.lru_cache(None)
def _milieux(p): return np.array([(a + b) / 2 for _, a, b in males(p)])


@functools.lru_cache(None)
def _demi(p): return np.array([[np.linalg.norm(b - a) / 2] for _, a, b in males(p)])


def liaisons(E, couples=None):
    """Emboîtements : dictionnaires i (mâle), j (femelle), sorte (tenon, rond, croix), p (point), d (axe), l (longueur en prise, LDU), m (sorte du mâle)."""
    R = []; V = E.voisins(.06) if couples is None else couples
    for i0, j0 in V:
        for i, j in ((i0, j0), (j0, i0)):
            MA = males(E.P[i].p)
            if not MA: continue
            N = E.I[j] @ E.M[i]; lo, hi = boite(E.P[j].p); tn = []; mi = _milieux(E.P[i].p) @ N[:3, :3].T + N[:3, 3]; bons = ((mi > lo - 1 - _demi(E.P[i].p)) & (mi < hi + 1 + _demi(E.P[i].p))).all(1)
            if not bons.any(): continue
            o, s = volume(E.P[j].p)
            for (k, a, b), bon in zip(MA, bons):
                if not bon: continue
                a1, b1 = N[:3, :3] @ a + N[:3, 3], N[:3, :3] @ b + N[:3, 3]; g = np.stack([a1, b1])
                if (g.max(0) < lo - 1).any() or (g.min(0) > hi + 1).any(): continue
                d = unit(b1 - a1); L = np.linalg.norm(b1 - a1)
                if k == "tenon":
                    if not tenon_pris(s, o, a1, d): continue
                    tn.append((a, b))
                else:
                    q = np.arange(1., L, 2.); fr = np.array([_anneau(o, s, a1 + d * x, d, 7.2).mean() for x in q]); ok = fr > (.3 if E.P[j].p in PETITS else .7)
                    if ok.sum() * 2 < 5: continue                                    # les pièces d'un demi-tenon n'offrent que 5 à 7 LDU de prise
                    c = a1 + d * q[ok].mean(); u = N[:3, :3] @ np.array([0, 1., 0]) if abs(np.dot(unit(b - a), [0, 1, 0])) < .5 else N[:3, :3] @ np.array([1., 0, 0]); u = unit(u - d * (u @ d)); w = np.cross(d, u); cr = 0; al = 0
                    for x in q[ok]:
                        z = np.array([lit(s, o, (a1 + d * x + 5. * (math.cos(t) * u + math.sin(t) * w))[None])[0] for t in np.arange(8) * math.pi / 4]); cr += (z[1::2] < .4).all(); al += (z[::2] > -.3).all()
                    croix = cr >= .5 * ok.sum() and k == "axe"; R.append(dict(i=int(i), j=int(j), sorte="croix" if croix else "rond", p=(E.M[j] @ np.append(c, 1))[:3], d=unit(E.M[j][:3, :3] @ d), l=2. * ok.sum(), m=k, mal=croix and al < .5 * ok.sum() and E.P[j].p not in PETITS))
            for a, b in tn: R.append(dict(i=int(i), j=int(j), sorte="tenon", p=(E.M[i] @ np.append(a, 1))[:3], d=unit(E.M[i][:3, :3] @ (b - a)), l=4., m="tenon", mal=False, n=len(tn)))
    return R + particuliers(E, V)


PETITS = {"10928", "3647", "11955"}                                      # pignons de 8 dents : l'anneau de contrôle passe dans le creux des dents
FIGURINE = [{"973", x} for x in ("3815b", "3818", "3819", "3626")] + [{"3815b", "3816c"}, {"3815b", "3817c"}, {"3820", "3818"}, {"3820", "3819"}, {"4592", "4593"}]


def particuliers(E, V):
    """Emboîtements que la recherche de trous ne sait pas voir : figurines, pneu sur sa jante, cardan, couronnes pivotantes. Reconnus au numéro des pièces et à leur position."""
    R = []; F = lambda p: "3626" if p.startswith("3626") else p
    for i, j in V:
        p, q = E.P[i].p, E.P[j].p; k = {F(p), F(q)}; o1, o2 = E.M[i][:3, 3], E.M[j][:3, 3]; lien = lambda sorte, d, m, n=2: R.append(dict(i=int(i), j=int(j), sorte=sorte, p=(o1 + o2) / 2, d=unit(d), l=4., m=m, mal=False, n=n))
        if k in FIGURINE: lien("tenon", E.M[i][:3, 1], "tenon")
        elif k == {"56898", "56904"} and np.linalg.norm(o1 - o2) < .7 and abs(unit(E.M[i][:3, 2]) @ unit(E.M[j][:3, 2])) > .999: lien("tenon", E.M[i][:3, 2], "tenon")
        elif k == {"62519", "62520"} and np.linalg.norm(o1 - o2) < .1: lien("rond", E.M[i if p == "62520" else j][:3, 0], "pionl")
        elif k in ({"99009", "99010"}, {"18938", "18939"}) and np.linalg.norm(np.cross(o1 - o2, unit(E.M[i][:3, 1]))) < .05 and abs(unit(E.M[i][:3, 1]) @ unit(E.M[j][:3, 1])) > .999: lien("rond", E.M[i][:3, 1], "pionl")
    return R


def pions_doubles(E, V, mini=.06):
    """Pions ou axes qui occupent le même bout de trou. Ils sont creux : le test de collision peut les laisser passer."""
    R = []
    for i, j in V:
        A, B_ = ([(E.M[k] @ np.append(a, 1))[:3] for _, a, b in males(E.P[k].p) if _ != "tenon" for a in (a, b)] for k in (i, j)); pire = 0.
        for a, b in zip(A[::2], A[1::2]):
            u = unit(b - a); l = np.linalg.norm(b - a)
            for c, d in zip(B_[::2], B_[1::2]):
                if abs(abs(u @ unit(d - c)) - 1) > 1e-3 or np.linalg.norm(np.cross(c - a, u)) > .3: continue
                s, t = sorted((u @ (c - a), u @ (d - a))); pire = max(pire, min(l, t) - max(0, s))
        if pire > mini: R.append((int(i), int(j), pire))
    return R


def groupes(E, L, libre=None):
    """Pièces solidaires. Union directe (axe dans un trou en croix, deux tenons), puis deux articulations d'axes différents entre deux groupes. Rend (numéro de groupe par pièce, articulations restantes)."""
    n = len(E.P); g = np.arange(n)
    def r(a):
        while g[a] != a: g[a] = g[g[a]]; a = g[a]
        return a
    def u(a, b): g[r(a)] = r(b)
    par = {}                                                             # un pion (ou un axe lisse servant de pivot) tourne sans effet : on le rattache à la pièce qu'il traverse le plus longuement
    for l in L:
        if l["m"] != "tenon": par.setdefault(l["i"], []).append(l)
    for i, q in par.items():
        if all(l["sorte"] == "rond" and abs(l["d"] @ q[0]["d"]) > .999 and np.linalg.norm(np.cross(l["p"] - q[0]["p"], l["d"])) < .05 for l in q): u(i, max(q, key=lambda l: l["l"])["j"])
    for l in L:
        if libre and libre(l): continue
        if l["sorte"] == "croix" or (l["sorte"] == "tenon" and l["n"] >= 2): u(l["i"], l["j"])
    while True:                                                          # deux axes non confondus entre deux groupes : bloqués (deux pions parallèles, deux tenons…)
        K = {}
        for l in L:
            a, b = r(l["i"]), r(l["j"])
            if a != b: K.setdefault((min(a, b), max(a, b)), []).append(l)
        ch = False
        for (a, b), q in K.items():
            if r(a) == r(b): continue
            l0 = q[0]
            for l in q[1:]:
                w = l["p"] - l0["p"]
                if (abs(l["d"] @ l0["d"]) > .999 and np.linalg.norm(w - (w @ l0["d"]) * l0["d"]) > .2) or abs(l["d"] @ l0["d"]) < .999:
                    if {l["m"], l0["m"]} == {"axe"} and abs(l["d"] @ l0["d"]) > .999 and all(x["sorte"] == "rond" for x in q): continue      # deux axes lisses peuvent coulisser ensemble
                    u(a, b); ch = True; break
        if not ch: break
    G = np.array([r(k) for k in range(n)]); _, G = np.unique(G, return_inverse=True); return G, [l for l in L if G[l["i"]] != G[l["j"]]]


def contraintes(E, G, A, engr=(), tenu=True):
    """Matrice des vitesses interdites (lignes) pour les groupes (6 inconnues chacun : vitesse à l'origine, rotation)."""
    n = G.max() + 1; I, J, V = [], [], []; k = 0
    def ligne(a, b, f, p):                                               # f·(v_a(p) − v_b(p)) = 0
        nonlocal k
        for q, s in ((a, 1.), (b, -1.)): m = np.cross(p, f) * s; I.extend([k] * 6); J.extend(range(6 * q, 6 * q + 6)); V.extend([*(np.asarray(f) * s), *m])
        k += 1
    def tour(a, b, f):
        nonlocal k
        for q, s in ((a, 1.), (b, -1.)): I.extend([k] * 3); J.extend(range(6 * q + 3, 6 * q + 6)); V.extend(np.asarray(f) * s * 1.)
        k += 1
    for l in A:
        a, b, p, d = G[l["i"]], G[l["j"]], l["p"], l["d"]; v = unit(np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0])); w = np.cross(d, v)
        for f in (v, w): ligne(a, b, f, p); tour(a, b, f)
        if tenu or l["m"] != "axe": ligne(a, b, d, p)
    for i, j, t in engr:
        a, b = G[i], G[j]
        if a == b: continue
        ci, cj = E.M[i][:3, 3], E.M[j][:3, 3]; ax = lambda q: unit(E.M[q][:3, 1] if E.P[q].p in ("99010", "18938") else E.M[q][:3, 2])
        if t[0] == "droit": zi, zj = dents(E.P[i]), dents(E.P[j]); d = ax(i); w = cj - ci; w = w - (w @ d) * d; c = ci + w * zi / (zi + zj); ligne(a, b, np.cross(d, unit(w)), c)
        elif t[0] == "conique": ai, aj = ax(i), ax(j); w = cj - ci; x0 = ci + ai * (w @ ai); si, sj = np.sign(w @ ai), np.sign(w @ aj); c = x0 - ai * si * dents(E.P[j]) / 16 + aj * (sj * dents(E.P[i]) / 16 - (w @ aj)) * 0 - aj * 0; c = ci + aj * sj * dents(E.P[i]) / 16 + ai * si * .25; ligne(a, b, np.cross(ai, aj), c)
        elif t[0] == "vis": v, r = (i, j) if E.P[i].p in VIS else (j, i); av, ar = ax(v), ax(r); cv, cr = E.M[v][:3, 3], E.M[r][:3, 3]; nv = np.cross(av, ar); sg = np.sign((cv - cr) @ nv); c = cr + nv * sg * dents(E.P[r]) / 16; p_ = VIS[E.P[v].p] * 0 + .392699; f = unit(av + np.cross(av, unit(c - (cv + av * ((c - cv) @ av)))) * p_ / (2 * math.pi * .5)); ligne(G[v], G[r], f, c)
    return sp.csr_matrix((V, (I, J)), shape=(max(k, 1), 6 * n))


def prises(E):
    """Couples d'engrenages en prise."""
    g = np.flatnonzero([bool(dents(q)) or q.p in VIS for q in E.P]); R = []
    for a in range(len(g)):
        for b in range(a + 1, len(g)):
            if np.linalg.norm(E.M[g[a]][:3, 3] - E.M[g[b]][:3, 3]) < 6 and (t := engrene(E, g[a], g[b])): R.append((int(g[a]), int(g[b]), t))
    return R


def mobilite(E, G, A, fixe, engr=(), n_max=60, tenu=True):
    """Mouvements encore possibles quand le groupe « fixe » est tenu : base orthonormée (6 n, k). tenu : les axes sont supposés arrêtés en long par leurs bagues."""
    J = contraintes(E, G, A, engr, tenu); n = J.shape[1]; garde = np.setdiff1d(np.arange(n), np.arange(6 * fixe, 6 * fixe + 6)); K = (J[:, garde].T @ J[:, garde]).tocsc()
    w, v = np.linalg.eigh(K.toarray()) if len(garde) < 5000 else spl.eigsh(K, k=n_max, sigma=-1e-6); m = w < 1e-7; N = np.zeros((n, m.sum())); N[garde] = v[:, m]; return N


def calages(E, H, mini=1.5):
    """Engrenages en prise dont les dents se chevauchent : (i, j, mm3, sorte). Test plus fin que celui des collisions."""
    R = []
    for i, j, t in H:
        A, B_ = (i, j) if len(matiere(E.P[i].p)[0]) <= len(matiere(E.P[j].p)[0]) else (j, i); pts = dedans(E.P[A].p, .4, 1); o, s = volume(E.P[B_].p); n, pr, c = _perce(pts.astype(float), E.I[B_] @ E.M[A], s, o, .4); R.append((i, j, n * .064, t))
    return [r for r in R if r[2] >= mini]


def nom(E, i): q = E.P[i]; return f"#{i} {q.p} {titre(q.p)[:38]} ({q.s or '-'}, ét. {q.e}{', ' + q.nom if q.nom else ''}) en ({', '.join(f'{v:.2f}' for v in E.M[i][:3, 3])})"


def rapport(m, montre=12, fixe=None, engr=True, sortie=print, mob=True):
    """Contrôle complet d'un modèle : collisions, pièces isolées, groupes, mouvements libres. Rend un dictionnaire."""
    E = Etat(m.P); V = E.voisins(.06); C = collisions(E, V); L = liaisons(E, V); sortie(f"{len(E.P)} pièces, {len(L)} emboîtements, {len(C)} collisions")
    for i, j, v, p, c in C[:montre]: sortie(f"  COLLISION {v:.1f} mm3, {p:.1f} LDU vers ({c[0]:.2f}, {c[1]:.2f}, {c[2]:.2f}) :\n     {nom(E, i)}\n     {nom(E, j)}")
    for i, j, v in pions_doubles(E, V): sortie(f"  DEUX PIONS DANS LE MÊME TROU ({v:.2f} tenon) :\n     {nom(E, i)}\n     {nom(E, j)}")
    for l in L:
        if l["mal"]: sortie(f"  AXE MAL TOURNÉ : {nom(E, l['i'])} dans {nom(E, l['j'])}")
    n = len(E.P); k, comp = connected_components(sp.coo_matrix((np.ones(len(L)), ([l["i"] for l in L], [l["j"] for l in L])), shape=(n, n)), directed=False); t = np.bincount(comp)
    if k > 1:
        sortie(f"  {k} morceaux séparés")
        for q in np.argsort(-t)[1:montre + 1]: sortie(f"     {t[q]} pièce(s) : {nom(E, np.flatnonzero(comp == q)[0])}")
    G, A = groupes(E, L); s = np.bincount(G); F = int(np.argmax(s)) if fixe is None else int(G[fixe]); H = prises(E) if engr else []
    sortie(f"  {len(s)} groupes solidaires, le plus gros : {s.max()} pièces ; {len(H)} engrènements"); K = calages(E, H)
    for i, j, v, t in K: sortie(f"  DENTS QUI SE CHEVAUCHENT {v:.1f} mm3 ({t[0]}) :\n     {nom(E, i)}\n     {nom(E, j)}")
    cr = {l["i"] for l in L if l["sorte"] == "croix"}
    for i, q in enumerate(E.P):
        if titre(q.p).startswith("Technic Axle") and "Stop" not in titre(q.p) and i not in cr: sortie(f"  AXE QUE RIEN NE RETIENT : {nom(E, i)}")
    from couleurs import existe
    for p, c in sorted({(q.p, q.c) for q in E.P}):
        if not existe(p, c): sortie(f"  COULEUR INTROUVABLE : {p} {titre(p)} en couleur {c}")
    if mob and len(s) < 700:
        N = mobilite(E, G, A, F, H); sortie(f"  {N.shape[1]} mouvement(s) libre(s), bagues supposées serrées")
        if N.shape[1]: sortie("     groupes mobiles : " + " ; ".join(f"{E.P[np.flatnonzero(G == g)[0]].p}×{s[g]}" for g in np.flatnonzero((np.abs(N.reshape(len(s), 6, -1)).max((1, 2)) > 1e-4))[:20]))
    return dict(E=E, L=L, C=C, G=G, A=A, F=F, H=H, K=K, comp=comp)


@functools.lru_cache(None)
def trous(p):
    """Trous d'une pièce, trouvés dans sa matière : (sorte rond/croix, axe LDraw 0-1-2, centre en tenons, longueur en LDU)."""
    o, s = volume(p); a, b = boite(p); R = []; G = [np.arange(math.ceil(a[k] / 10 - .2) * 10, b[k] + 2, 10.) for k in range(3)]; t = np.arange(16) * math.pi / 8
    for ax in range(3):
        u, v = [k for k in range(3) if k != ax]; c = np.zeros((len(t), 3)); c[:, u], c[:, v] = np.cos(t), np.sin(t); L = np.arange(a[ax] + 1.5, b[ax] - 1, 2.)
        for i in G[u]:
            for j in G[v]:
                P = np.zeros(3); P[u], P[v] = i, j; run = []; k_ = []
                for w in L:
                    P[ax] = w
                    if lit(s, o, P[None])[0] < 1 or (lit(s, o, P + 7.4 * c) < 0).mean() < .8: ok = False
                    else: ok = True
                    if ok: run.append(w); k_.append((lit(s, o, P + 5. * c)[2::4] < 0).all())
                    if (not ok or w == L[-1]) and run:
                        if len(run) * 2 >= 6: q = np.zeros(3); q[u], q[v], q[ax] = i, j, (run[0] + run[-1]) / 2; R.append(("croix" if np.mean(k_) > .5 else "rond", ax, tuple((q / 20).round(3)), round(run[-1] - run[0] + 2)))
                        run, k_ = [], []
    return R


def montage(m, sortie=print, montre=12, pas=(.35, .8, 1.4, 2.2, 3.2, 4.5, 6.)):
    """Ordre de montage, sous-ensemble par sous-ensemble : à chaque étape, la pièce touche ce qui est déjà là et peut être glissée en ligne droite jusqu'à sa place.
    Rend (pièces en l'air, pièces impossibles à glisser). Une pièce de la même étape ne gêne que si elle vient avant dans la liste."""
    ordre = list(dict.fromkeys(q.s for q in m.P)); air, blo = [], []
    def dessous(s, vu=()): return {b for a in m.sur.get(s, []) if a not in vu for b in {a} | dessous(a, (*vu, s))}
    for s in ordre:
        D = dessous(s); P = [q for q in m.P if q.s in D]; n0 = len(P); P += sorted([q for q in m.P if q.s == s], key=lambda q: q.e); E = Etat(P); V = E.voisins(.06); L = liaisons(E, V); et = np.array([0] * n0 + [q.e for q in P[n0:]]); n = len(P); lie = [set() for _ in range(n)]
        for l in L: lie[l["i"]].add(l["j"]); lie[l["j"]].add(l["i"])
        for e in sorted(set(et)):
            k, comp = connected_components(sp.coo_matrix(([1] * sum(len([j for j in lie[i] if et[j] <= e]) for i in np.flatnonzero(et <= e)), ([i for i in np.flatnonzero(et <= e) for j in lie[i] if et[j] <= e], [j for i in np.flatnonzero(et <= e) for j in lie[i] if et[j] <= e])), shape=(n, n)), directed=False)
            if e == et.max():
                t = np.bincount(comp); g = int(np.argmax(t)); air += [P[i] for i in range(n) if comp[i] != g]
        for i in range(n0, n):
            if P[i].souple: continue
            ok = False; dirs = [unit(E.M[i][:3, k]) * sg for k in range(3) for sg in (1, -1)]; dirs = [np.sign(np.array(d)) * np.abs(d) for d in dirs]
            for l in L:
                if i in (l["i"], l["j"]) and not any(abs(d @ l["d"]) > .999 for d in dirs): dirs += [l["d"], -l["d"]]
            av = np.arange(i); av = av[et[av] <= et[i]]
            if not len(av): continue
            pts, v = matiere(P[i].p)
            for d in dirs:
                libre = True
                for t in pas:
                    a, b = E.a[i] + d * t, E.b[i] + d * t; c = av[(E.a[av] < b).all(1) & (E.b[av] > a).all(1)]; M = E.M[i].copy(); M[:3, 3] += d * t; Mi = np.linalg.inv(M)
                    for j in c:
                        q2, v2 = matiere(P[j].p)
                        if len(pts) <= len(q2): o, sv = volume(P[j].p); nb_, pr, _ = _perce(pts.astype(float), E.I[j] @ M, sv, o, 1.8); w = nb_ * v
                        else: o, sv = volume(P[i].p); nb_, pr, _ = _perce(q2.astype(float), Mi @ E.M[j], sv, o, 1.8); w = nb_ * v2
                        if w > 40: libre = False; break
                    if not libre: break
                if libre: ok = True; break
            if not ok: blo.append(P[i])
    sortie(f"  montage : {len(air)} pièce(s) détachée(s) du reste de leur sous-ensemble, {len(blo)} pièce(s) impossible(s) à glisser à leur place dans l'ordre donné")
    for t, R in (("DÉTACHÉE", air), ("COINCÉE", blo)):
        for q in R[:montre]: sortie(f"     {t} : {q.p} {titre(q.p)[:40]} ({q.s}, ét. {q.e}{', ' + q.nom if q.nom else ''}) en ({', '.join(f'{v:.1f}' for v in q.M[:3, 3])})")
    return air, blo

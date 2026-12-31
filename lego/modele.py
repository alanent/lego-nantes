"""Un modèle LEGO : des pièces posées une à une, rangées en sous-ensembles et en étapes.
Repère du modèle : x vers l'avant, y vers la gauche, z vers le haut ; tout se dit en TENONS (1 tenon = 8 mm = 20 LDU). Une plaque fait 0,4 tenon, une brique 1,2."""
import collections, csv, functools, gzip, json, math, os, re
import numpy as np
from pieces import DON, boite, cible, piece, texte, titre
U = 20.; PL = .4                                                         # un tenon, une plaque (en tenons)
B = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])                        # repère LDraw d'une pièce → repère du modèle (rotation propre)
AX = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
dire = lambda d: unit(AX[d]) if isinstance(d, str) else unit(d)
incl = lambda deg, plan="xz": np.array([math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))]) if plan == "xz" else (np.array([0, math.cos(math.radians(deg)), math.sin(math.radians(deg))]) if plan == "yz" else np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0]))

COUL = dict(noir=0, bleu=1, vert=2, rouge=4, brun=6, gris_clair_ancien=7, jaune=14, blanc=15, beige=19, beige_fonce=28, gris=71, gris_fonce=72, brun_rouge=70, nougat=84, nougat_moyen=84, orange_fonce=484, bleu_fonce=272, rouge_fonce=320, vert_fonce=288, brun_fonce=308, or_perle=297, or_metal=82, argent=179, bleu_clair=212, bleu_azur=322, bleu_moyen=73, lavande=31, lavande_moyen=30, rose=29, vert_sable=378, bleu_sable=379, trans=47, trans_bleu=41, trans_noir=40, trans_jaune=46, acier=80, orange=25, rouge_corail=353, bleu_aqua=323, olive=330, ivoire=19, chair=78, trans_bleu_clair=43)


def rot(axe, deg):
    a = dire(axe); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def base(u, v):
    """Rotation dont les colonnes sont u, v, u×v."""
    u = dire(u); v = dire(v); v = unit(v - u * (u @ v)); return np.stack([u, v, np.cross(u, v)], 1)


def T4(R=None, t=(0, 0, 0)):
    M = np.eye(4); M[:3, :3] = np.eye(3) if R is None else R; M[:3, 3] = t; return M


class Pose:
    """Une pièce posée. M : repère LDraw de la pièce (en LDU) → repère du modèle (en tenons)."""
    __slots__ = ("p", "c", "M", "e", "s", "nom", "souple")

    def __init__(self, p, c, M, e=0, s="", nom="", souple=False): self.p, self.c, self.M, self.e, self.s, self.nom, self.souple = p, c, M, e, s, nom, souple
    def boite(self):
        a, b = boite(self.p); C = np.array([[x, y, z, 1.] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]) @ self.M.T; return C[:, :3].min(0), C[:, :3].max(0)


# --- formes Technic les plus courantes : longueur → numéro
POUTRE = {2: "43857", 3: "32523", 5: "32316", 7: "32524", 9: "40490", 11: "32525", 13: "41239", 15: "32278"}                        # trous en z LDraw, axe des trous en y LDraw
FINE = {2: "41677", 3: "6632", 4: "32449", 5: "11478", 6: "32063", 7: "32065"}                                                          # demi-épaisseur
AXE = {2: "32062", 3: "4519", 4: "3705", 5: "32073", 6: "3706", 7: "44294", 8: "3707", 9: "60485", 10: "3737", 11: "23948", 12: "3708", 16: "50451", 32: "50450"}
AXE_ARRET = {3: "24316", 4: "87083", 5: "15462", 8: "55013"}
PION = {"2": "2780", "2l": "3673", "3": "6558", "3l": "32556b", "ap": "43093", "apl": "3749", "3a": "11214", "3b": "32054", "2a1p": "18651", "3p": "87082"}   # l : sans friction ; ap : un axe, un pion ; 3a : deux pions, un axe ; 3b : arrêt percé
DENTS = {"3647": 8, "10928": 8, "32270": 12, "69778": 12, "69779": 20, "69762": 14, "6589": 12, "94925": 16, "4019": 16, "6542b": 16, "18946": 16, "32269": 20, "32198a": 20, "87407": 20, "18575": 20, "3648b": 24, "24505": 24, "3650c": 24, "46372": 28, "65413": 28, "32498": 36, "3649": 40, "34432": 40, "76019": 24, "76244": 24, "60c01": 24, "99010": 28, "18938": 60}
VIS = {"4716": 2, "32905": 2, "27938": 1}


class Modele:
    def __init__(self, nom="modele"): self.nom, self.P, self.e, self.s, self.notes, self.titres, self.C, self.sur = nom, [], 1, "", {}, {}, np.eye(4), {}
    # --- étapes et sous-ensembles
    def etape(self, note=None):
        """Ouvre l'étape suivante du sous-ensemble courant (sauf si l'étape en cours est vide)."""
        if any(q.e == self.e and q.s == self.s for q in self.P): self.e += 1
        if note: self.notes[(self.s, self.e)] = note
        return self
    def note(self, t): self.notes[(self.s, self.e)] = (self.notes.get((self.s, self.e), "") + " " + t).strip(); return self
    def sous(self, nom, titre_=None, sur=None):
        """Change de sous-ensemble ; les étapes y reprennent après la dernière déjà faite. sur : sous-ensembles déjà montés sur lesquels celui-ci se construit en place (sinon il se monte à part, sur la table)."""
        self.s = nom; self.e = max([q.e for q in self.P if q.s == nom], default=0) + 1
        if titre_: self.titres[nom] = titre_
        if sur: self.sur[nom] = [sur] if isinstance(sur, str) else list(sur)
        return self
    # --- pose
    def pose(self, p, c, pos, R=None, nom="", souple=False):
        """Pose brute : R tourne le repère « redressé » de la pièce (x LDraw, z LDraw, haut) ; pos : l'origine LDraw de la pièce, en tenons."""
        M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else R) @ B / U; M[:3, 3] = pos; q = Pose(cible(p), COUL.get(c, c), self.C @ M, self.e, self.s, nom, souple); self.P.append(q); return q
    def poutre(self, n, a, d="x", axe="y", c="noir", nom=""):
        """Poutre de n trous : a = centre du premier trou, d = sens de la longueur, axe = axe des trous."""
        d = dire(d); q = np.asarray(a, float) + d * (n - 1) / 2; return self.pose(POUTRE[n], c, q, base(np.cross(d, dire(axe)), d), nom)
    def fine(self, n, a, d="x", axe="y", c="noir", nom=""):
        """Poutre mince (½ tenon) : a = centre du premier trou, au milieu de l'épaisseur. L'origine LDraw varie : elle est lue sur la boîte."""
        d = dire(d); p = FINE[n]; bo = boite(p); z0 = bo[0][2] + 9; return self.pose(p, c, np.asarray(a, float) - d * z0 / U, base(np.cross(d, dire(axe)), d), nom)
    def axe(self, n, a, d="y", c=None, nom="", arret=False, phase=0.):
        """Axe de longueur n qui part de a dans le sens d ; arret : la tête est du côté de l'arrivée ; phase : rotation autour de d, en degrés."""
        d = dire(d); p = (AXE_ARRET if arret else AXE)[n]; c = c if c is not None else ("gris" if n % 2 else "noir"); v = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); return self.pose(p, c, np.asarray(a, float) + d * n / 2, rot(d, phase) @ base(d, v), nom)
    def pion(self, t, a, d="y", c=None, nom=""):
        """Pion : a = milieu de la pièce, d = sens +x LDraw (côté axe pour « ap », « 3a », « 2a1p » ; côté libre pour « 3b »)."""
        d = dire(d); v = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); defaut = {"2": "noir", "2l": "gris", "3": "bleu", "3l": "beige", "ap": "bleu", "apl": "beige", "3a": "noir", "3b": "noir", "2a1p": "beige", "3p": "noir"}; return self.pose(PION[t], c if c is not None else defaut[t], a, base(d, v), nom)
    def roue(self, p, a, axe="y", phase=0., c="gris_fonce", nom=""):
        """Engrenage, bague ou pièce dont l'axe est le z LDraw : a = centre, phase en degrés autour de l'axe."""
        d = dire(axe); v = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); w = np.cross(d, v); R = np.stack([rot(d, phase) @ np.cross(v, d), d, rot(d, phase) @ v], 1); R = R if np.linalg.det(R) > 0 else R @ np.diag([-1, 1, 1]); return self.pose(p, c, a, R, nom)
    def bague(self, a, d="y", demi=False, c=None): return self.roue("32123b" if demi else "3713", a, d, 0, c if c is not None else ("jaune" if demi else "gris"))
    def brique(self, p, c, x, y, z, r=0, nom=""):
        """Pièce « système » : coin bas (x, y) en tenons et dessous z en PLAQUES après r quarts de tour ; les tenons du dessus ne comptent pas."""
        a, b = boite(p); R = np.round(rot("z", 90 * r)); C = np.array([[i, k, -j] for i in (a[0], b[0]) for j in (min(b[1], b[1]), max(a[1], 0)) for k in (a[2], b[2])]) @ R.T / U; m = C.min(0); return self.pose(p, c, np.array([x, y, z * PL]) - np.array([m[0], m[1], m[2]]), R, nom)
    # --- repère local : with m.dans(M): les poses qui suivent sont prises dans M
    def dans(self, M):
        m = self
        class D:
            def __enter__(s): s.o = m.C; m.C = m.C @ M; return m
            def __exit__(s, *a): m.C = s.o
        return D()
    def ajoute(self, autre, M=None, s=None):
        """Verse un autre modèle, déplacé par M ; ses sous-ensembles gardent leur nom, ou prennent le nom s."""
        M = np.eye(4) if M is None else M
        for q in autre.P: self.P.append(Pose(q.p, q.c, self.C @ M @ q.M, q.e, s or q.s, q.nom, q.souple))
        for k, v in autre.notes.items(): self.notes[(s or k[0], k[1])] = v
        self.titres.update({(s or k): v for k, v in autre.titres.items()}); self.sur.update(autre.sur); return self
    def pions_longs(self):
        """Deux pions de 2 bout à bout dans le même trou ne tiennent pas en vrai : un pion de 3 les remplace, à l'étape du premier posé. Dans une file de trois, le plus éloigné du milieu (y = 0) disparaît."""
        C = [(i, q.M[:3, 3], unit(q.M[:3, 0])) for i, q in enumerate(self.P) if q.p == PION["2"]]; pris, ote = set(), set()
        for i, a, d in sorted(C, key=lambda c: abs(c[1][1])):
            if i in pris: continue
            for j, b, e in sorted(C, key=lambda c: abs(c[1][1])):
                w = b - a
                if j == i or j in pris or abs(abs(d @ e) - 1) > 1e-3 or abs(abs(w @ d) - 1) > .02 or np.linalg.norm(np.cross(w, d)) > .02: continue
                k, l = min(i, j), max(i, j); q = self.P[k]; M = q.M.copy(); M[:3, 3] = (a + b) / 2; self.P[k] = Pose(PION["3"], COUL["bleu"], M, q.e, q.s, q.nom); pris |= {i, j}; ote.add(l)
                for f, c, g in C:                                         # le troisième de la file
                    if f not in pris and abs(abs(d @ g) - 1) < 1e-3 and np.linalg.norm(np.cross(c - a, d)) < .02 and abs(abs((c - (a + b) / 2) @ d) - 1.5) < .02: pris.add(f); ote.add(f)
                break
        self.P = [q for i, q in enumerate(self.P) if i not in ote]; return self
    def filtre(self, f): m = Modele(self.nom); m.P = [q for q in self.P if f(q)]; m.notes, m.titres, m.sur = self.notes, self.titres, self.sur; return m
    # --- sorties
    def inventaire(self): return collections.Counter((q.p, q.c) for q in self.P)
    def ldraw(self, f, titre_=None):
        """Fichier .ldr en étapes, lisible par BrickLink Studio, LDCad ou LeoCAD."""
        L = [f"0 {titre_ or self.nom}", f"0 Name: {os.path.basename(f)}", "0 Author: Notice Nantes", "0 // Tous droits réservés, usage personnel permis : voir LICENSE"]; K = {}
        for q in self.P: K.setdefault((q.s, q.e), []).append(q)
        ordre = list(dict.fromkeys(q.s for q in self.P))
        for s, e in sorted(K, key=lambda k: (ordre.index(k[0]), k[1])):
            if self.notes.get((s, e)): L.append(f"0 // {s} · étape {e} : {self.notes[(s, e)]}")
            for q in K[(s, e)]:
                M = np.linalg.inv(B) @ q.M[:3, :3] * U; t = np.linalg.inv(B) @ q.M[:3, 3] * U; L.append("1 %d " % q.c + " ".join(f"{v:.5g}" for v in (*t, *M.ravel())) + f" {q.p}.dat")
            L.append("0 STEP")
        open(f, "w").write("\n".join(L) + "\n")

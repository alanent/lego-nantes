"""Trompe du Grand Éléphant : onze vertèbres qui s'enroulent toutes ensemble quand on tourne un seul bouton.
Principe : chaque vertèbre porte un maillon coudé ; une biellette croise un maillon sur deux et relie ses deux voisins, si bien que chaque articulation répète l'angle de la précédente. Une vis sans fin tourne la première articulation et tient la position toute seule.
Repère d'un maillon : u vers l'avant de la trompe, y vers la gauche, v vers le haut de la chaîne, origine à son articulation du haut ; en tenons."""
import math, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from modele import *
from coeur import R_xz, roue_a
N, PAS = 11, 2.                                                          # nombre de vertèbres, distance entre deux articulations
RACINE = np.array([34., 0, 25.])                                         # première articulation
CAP0 = math.degrees(math.atan2(3, 4))                                    # pente du socle (triangle 3-4-5), comptée vers l'avant depuis la verticale
A_BAS, A_HAUT, EXPO = -2.5, 12., 4.                                      # angle de la première articulation, trompe pendante puis levée ; loi du paramètre courbe. Plus bas que -2,5, les doigts toucheraient le sol quand la tête se baisse
OUVERT = 20.                                                             # ouverture du doigt mobile de la pince
X, Y, Z = np.eye(3)
BOIS, BORD, BRAS = "beige_fonce", "brun_rouge", "beige"                  # planches, bords des anneaux, bras des petits anneaux


def suivant(a, i):
    """Angle (degrés) de l'articulation i + 1 quand l'articulation i est pliée de a. La biellette (racine de 2) croise le maillon i (2) et tient un bras de 1 à chaque bout. Point mort à -11,8 degrés, hors de la course."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); x, z = (-s, 2 - c) if i % 2 else (c, 2 - s); n = math.hypot(x, z); q, w = math.degrees(math.atan2(z, x)), math.degrees(math.acos((n * n - 1) / (2 * n))); return q - w if i % 2 else q + w - 90


def posture(courbe):
    """Angle de la première articulation, puis caps et articulations hautes des maillons 0 (socle) à 11 ; le dernier point est le bas du maillon 11."""
    a = [0., A_BAS + (A_HAUT - A_BAS) * courbe ** EXPO]
    for i in range(1, N): a.append(suivant(a[-1], i))
    cap = CAP0 + np.cumsum(a); pas = lambda h: PAS * np.array([math.sin(math.radians(h)), 0, -math.cos(math.radians(h))]); J = [RACINE - pas(CAP0), RACINE]
    for k in range(1, N + 1): J.append(J[-1] + pas(cap[k]))
    return a[1], cap, J


cote = lambda k: 1 if k % 2 == 0 else -1                                 # le maillon k est à gauche s'il est pair
P_BAS = lambda k: (0, -3) if k % 2 == 0 else (1, -2)                     # pivot (u, v) de la biellette du dessous
Q_HAUT = lambda k: (1, 0) if k % 2 == 0 else (0, 1)                      # pivot (u, v) de la biellette du dessus


def tourne(zl, haut):
    """Orientation d'une pièce dont le z LDraw pointe vers zl et le dessus vers haut."""
    return np.stack([np.cross(zl, haut), zl, haut], 1)


class Trompe:
    """Pose les pièces d'une vertèbre dans le repère de son maillon, pour une posture donnée."""
    def __init__(self, m, courbe): self.m = m; self.a1, self.cap, self.J = posture(courbe)
    def ici(self, k, v=0.): return self.m.dans(T4(R_xz(self.cap[k]), self.J[k]) @ T4(None, (0, 0, v)))
    def point(self, k, q): return self.J[k] + R_xz(self.cap[k]) @ np.array([q[0], 0, q[1]])

    def pivot(self, k, q, rond):
        """Pivot d'une biellette sur le maillon k : pion trois quarts dans un trou rond, axe de 2 dans un trou en croix."""
        s = cote(k)
        with self.ici(k): self.m.pose("32002", "gris_fonce", (q[0], s, q[1]), base(s * Y, Z)) if rond else self.m.axe(2, (q[0], 0, q[1]), s * Y, "noir")

    def biellette(self, i):
        """Biellette qui croise le maillon i : elle joint le bas du maillon i - 1 au haut du maillon i + 1."""
        P, Q, s = self.point(i - 1, P_BAS(i - 1)), self.point(i + 1, Q_HAUT(i + 1)), cote(i + 1); d = (Q - P) / 2; C = (P + Q) / 2 + np.cross(d, Y); e, f = P - C, Q - C
        self.pivot(i - 1, P_BAS(i - 1), i == 1 or i % 2 == 0); self.pivot(i + 1, Q_HAUT(i + 1), i % 2 == 1); self.m.pose("32056", "noir", C + s * 1.25 * Y, np.stack([e, f, np.cross(e, f)], 1), "biellette")

    def maillon(self, k):
        """Maillon k, son axe du bas et la clavette qui les rend solidaires."""
        m, s = self.m, cote(k); n = 5 if k < 9 else (4 if k < 11 else 3)
        with self.ici(k):
            m.pose("32140", "noir", (0, .5 * s, -3 if s > 0 else 1), np.stack([X, s * Z, -s * Y], 1), "maillon")
            if k == 1: m.fine(3, (0, -1.25, 0), "-z", "y", "noir", "clavette"); m.pose("32002", "gris_fonce", (0, -1, -1), base(-Y, Z)); m.axe(4, (0, -1.5, -2), "y", "noir", "articulation")
            else:
                with m.dans(T4(R_xz(self.cap[k - 1] - self.cap[k]))): m.bague((0, 1.25 * s, 0), "y", True, "noir")      # elle tourne avec l'axe de la vertèbre du dessus
                m.axe(n, (0, -n / 2, -2), "y", "noir", "articulation")
                if k < 11: m.fine(2, (0, 1.25 * s, -2), "z", "y", "noir", "clavette"); m.pion("ap", (0, s, -1), s * Y, "noir")

    # --- habillage : chaque anneau est serré sur l'axe du bas de sa vertèbre
    def bloc(self, p, c, u, y, zl=Y, v=0.):
        """Pièce empilée tenons vers l'avant : u = son dessus, zl = direction de son z LDraw."""
        self.m.pose(p, c, (u, y, v), tourne(zl, X))

    def anneau_large(self, k):
        """Anneau de cinq tenons (presque six avec les planches des côtés) : deux colonnes de briques empilées vers l'avant, fermées par une plaque devant et une derrière. Vertèbres 1 à 8, de moins en moins profondes."""
        m = self.m
        with self.ici(k, -2):
            for s in (1, -1):
                y = 2 * s
                if (k, s) != (1, -1): self.bloc("73230", "brun_rouge", .5, y)                    # à droite de la première, la place est prise par la roue de 24 dents
                if k < 4: self.bloc("87087", BOIS, 1.7, y, -s * Y); self.bloc("87087", BOIS, -.7, y, -s * Y)
                else: self.bloc("3005", BOIS, 1.7, y); [self.bloc("3024", BOIS, u, y) for u in (-.7, -1.1)]
            self.bloc("78329", BORD, -1.9 if k < 4 else -1.5, 0, Z); self.bloc("78329", BORD, 2.1, 0, Z)
            if k < 4: m.etape()
            if k < 6: self.bloc("3623", BORD, 2.5, 0, Z); [self.bloc("11477", BOIS, 2.1, 1.5 * s, -s * Y) for s in (1, -1)]; self.bloc("3070b", BOIS, 2.9, 0)
            else: self.bloc("63864", BOIS, 2.5, 0, Z); [self.bloc("3070b", BOIS, 2.5, 2 * s) for s in (1, -1)]
            if k < 4: [m.pose(p, BOIS, (u, 2.9 * s, 0), np.stack([X, np.cross(s * Y, X), s * Y], 1), "planche du côté") for s in (1, -1) for p, u in (("3069b", .7), ("3070b", -1.2))]

    def anneau_etroit(self, k):
        """Anneau de quatre tenons : deux bras minces et un axe devant, qui enfile trois briques percées. Vertèbres 9 et 10."""
        m = self.m
        with self.ici(k, -2):
            m.fine(3, (0, 1.75, 0), "x", "y", BRAS, "bras de l'anneau"); m.axe(4, (2, -2, 0), "y", "noir")
            for y in (1, 0, -1): m.pose("73230", "nougat_moyen" if y else BORD, (2, y, .5), tourne(Y, Z))
            m.fine(3, (0, -1.75, 0), "x", "y", BRAS, "bras de l'anneau")

    def pince(self, k=N):
        """Dernière vertèbre, large de trois tenons, et ses deux doigts : un fixe, un qui s'ouvre à la main sur un pion à friction."""
        m = self.m
        with self.ici(k, -2):
            m.fine(3, (0, -1.25, 0), "x", "y", BRAS, "bras de l'anneau"); m.axe(3, (2, -1.5, 0), "y", "noir"); m.pose("41669", "gris_fonce", (0, .5, 0), tourne(Z, Y), "doigt fixe")
            with m.dans(T4(R_xz(OUVERT), (1, 0, 0))): m.pion("3a", (0, -.5, 0), "y", "gris_fonce", "pivot du doigt"); m.pose("41669", "gris_fonce", (0, .5, 0), tourne(Z, Y), "doigt mobile")
            [m.pose("73230", "nougat_moyen", (2, y, .5), tourne(Y, Z)) for y in (-.5, .5)]; m.fine(3, (0, 1.25, 0), "x", "y", BRAS, "bras de l'anneau"); m.etape()

    def jet(self, k=N):
        """Jet d'eau facultatif, planté sous la dernière vertèbre."""
        with self.ici(k, -2): self.m.pose("6141", "trans_bleu", (2, -.5, -.7), tourne(Y, Z)); self.m.pose("4589", "trans_bleu", (2, -.5, -1.1), tourne(Y, Z))


def socle(m, t):
    """Socle glissé entre les deux poutres de la tête : montant de trois couches, jambe de force inclinée (triangle 3-4-5) et traverse de la vis."""
    m.sous("trompe_socle", "Socle de la trompe et bouton d'enroulement"); m.note("Le socle se monte à part, sur la table. Il doit rester mince : trois tenons, pour passer entre les deux poutres de la tête.")
    m.poutre(5, (31, .5, 23), "z", "y", "noir", "montant"); m.pose("32526", "noir", (35, -.5, 27), np.stack([-Z, -X, Y], 1), "équerre"); m.pion("3", (31, 0, 26)); m.axe(3, (31, -1.5, 25), "y", "noir")
    m.poutre(7, (31, .5, 29), R_xz(CAP0) @ -Z, "y", "noir", "jambe de force"); m.fine(5, (31, 1.25, 25), "z", "y", "noir", "montant"); m.axe(2, (31, -.5, 29), "y", "noir"); m.fine(5, (31, -1.25, 27), "x", "y", "noir", "traverse")
    m.etape("La première vertèbre et la roue tournent d'un bloc : l'axe gris traverse la poutre mince noire par ses trous en croix.")
    with t.ici(1): m.axe(5, (0, 1.5, 0), "-y", "gris", "axe d'enroulement"); m.bague((0, 1.25, 0), "y", True, "gris_fonce")


def commande(m, t):
    """Roue de 24 dents, palier, vis sans fin et bouton, montés après le premier maillon."""
    m.etape()
    with t.ici(1): roue_a(m, "3648b", (0, -2, 0), 0., "y", "gris_fonce", "roue de la trompe")
    m.pose("60484", "noir", (34, -3, 25), np.stack([X, Z, -Y], 1), "palier"); [m.pose("27940", "gris_fonce", (x, -2, 27), base(Y, Z), "palier de la vis") for x in (32, 35)]; m.bague((32, -3, 27))
    m.etape("Tournez la vis en la glissant : son filet doit tomber entre deux dents de la roue. Le bouton noir reste à portée de main sous le front ; un tour suffit pour lever toute la trompe, et elle reste où on la laisse.")
    v = vis(t.cap[1]); T = rot("x", v); m.pose("32073", "gris", (34, -2, 27), T, "axe de la vis"); [m.pose(p, c, (x, -2, 27), T @ np.stack([Y, X, -Z], 1), n) for p, c, x, n in (("4716", "gris", 33.5, "vis sans fin"), ("69778", "noir", 36, "bouton"))]


def vis(cap):
    """Rotation (degrés) de la vis pour que son filet tombe entre les dents de la roue : un tour par dent."""
    return (230 + 24 * cap) % 360


NOTES = {2: "Chaque vertèbre se glisse sur l'axe de la précédente, une fois à droite, une fois à gauche. La biellette en équerre saute une vertèbre : elle tourne librement sur ses deux pivots.", 4: "À partir d'ici le montage se répète. Vérifiez à chaque vertèbre que la chaîne se plie sans forcer quand on tourne le bouton."}


def trompe(phi=0., courbe=.35, **p):
    """phi ne sert pas : la trompe ne suit pas le pas. courbe : 0 pendante, 1 levée et enroulée vers l'avant ; toute valeur entre les deux est exacte."""
    m = Modele("trompe"); t = Trompe(m, courbe); socle(m, t); t.maillon(1); commande(m, t)
    m.sous("trompe_chaine", "Chaîne des onze vertèbres", sur="trompe_socle")
    for k in range(2, N + 1): m.etape(NOTES.get(k)); t.maillon(k); t.biellette(k - 1)
    m.sous("trompe_anneaux", "Onze anneaux de bois et la pince", sur="trompe_chaine"); m.note("Les anneaux s'enfilent de chaque côté sur les axes qui dépassent, puis se ferment par une plaque devant et une derrière. Le premier n'a pas de brique percée du côté de la roue dentée.")
    for k in range(1, N): (t.anneau_large if k < 9 else t.anneau_etroit)(k); m.etape("Les deux doigts de la pince : l'un est fixe, l'autre s'ouvre à la main." if k == N - 1 else None)
    t.pince(); m.sous("trompe_eau", "Jet d'eau (facultatif)", sur="trompe_anneaux"); t.jet()
    m.sous("trompe_fixation", "Fixation de la trompe sur la tête", sur=("tete_charpente", "trompe_anneaux")); m.note("Glissez le socle entre les deux poutres de la tête, puis poussez les deux axes gris de part en part. Les trois bagues s'enfilent au passage de l'axe du bas : elles calent le socle entre les poutres.")
    m.bague((31, -.5, 23)); [m.bague((31, y, 23), "y", True, "noir") for y in (-1.25, 1.25)]; [m.axe(5, (31, -2.5, z), "y", "gris") for z in (23, 27)]; return m

"""Tête du Grand Éléphant : cou, crâne, mâchoire, yeux, oreilles, défenses.
Hocher : le bouton de la nuque tourne une vis sans fin, la roue de 40 dents pousse deux bielles et la tête pivote sur ses quatre bras autour de (28, 0, 27). La vis tient la position toute seule.
Battre des oreilles : l'arbre de tête du cœur porte un pignon qui entraîne, de chaque côté, un renvoi tournant sur le pivot même de la tête, puis un arbre vertical à manivelle, une bielle et le levier de l'oreille ; un battement par tour de phi, à tous les hochements.
Ouvrir la gueule : la mâchoire pivote sur deux pions à friction, à la main. Porter la trompe : deux poutres à y = ±2, x = 31."""
import math, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from modele import *
from coeur import TR, arbre_x, roue_a, train
PV = np.array([28., 0, 27.])                                             # pivot de hochement
CT = np.array([28., 0, 31.])                                             # axe de la roue de 40 dents, dans le cou
QT = np.array([31., 0, 33.])                                             # axe des bielles, en haut des deux poutres de la tête
RW, LW = math.hypot(1.5, .5), 3.                                         # maneton de la roue de 40 dents ; longueur des bielles
HO, VO = np.array([30., 6.5]), np.array([28., 2.5])                      # charnière de l'oreille gauche et son arbre à manivelle, vus de dessus
RO, LO, LEV = 1., 2., 4.                                                 # manivelle, bielle et levier de l'oreille
V3 = lambda *q: np.array(q, float)
COINS = {"88293": (1, -1), "5906": (-1, -1), "27925": (1, -1), "25269": (1, -1), "3063b": (1, -1), "5852": (1, -1)}   # quarts de rond : vers où ils s'ouvrent (x et z LDraw)
BOIS, OMBRE, NOUGAT, FENTE, IVOIRE = 19, 28, 84, 70, 15                  # teintes du bois sculpté et des défenses


def bielle(P, C, r, L, br):
    """Angle (degrés, vu de C) du point situé à la distance r de C et L de P ; br = 1 ou -1 choisit l'une des deux solutions."""
    d = np.asarray(P, float) - np.asarray(C, float); D = math.hypot(*d); return math.degrees(math.atan2(d[1], d[0]) + br * math.acos((r * r + D * D - L * L) / (2 * r * D)))


def roue_cou(h):
    """Angle (degrés, plan x–z) du maneton de la roue de 40 dents qui donne le hochement h."""
    q = PV + rot("y", -h) @ (QT - PV); return bielle((q[0], q[2]), (CT[0], CT[2]), RW, LW, 1), q


def vis(psi):
    """Rotation (degrés) de la vis, réglée pour que son filet tombe entre les dents de la roue : un tour de vis fait avancer la roue d'une dent."""
    return (318 + 40 * psi) % 360


def rotations(phi, h):
    """Angles des engrenages des oreilles : pignon du cœur, renvois gauche et droit, manivelles gauche et droite (degrés). Le hochement h fait rouler les roues dentées sur les renvois : il décale un peu les manivelles."""
    A = 15 - (phi + 90 + math.degrees(math.atan2(.5, 1.5))) * 5 / 3; return A, {1: A + 15, -1: 15 - A}, {1: -90 - .6 * (A + h) + 36, -1: 108 - .6 * (A - h) - 54}


def oreille(phi, h, s):
    """Ouverture (degrés) d'une oreille, comptée vers l'extérieur depuis l'arrière."""
    th = math.radians(s * rotations(phi, h)[2][s]); P = VO + RO * V3(math.cos(th), math.sin(th)); return 180 - (bielle(P, HO, LEV, LO, -1) - 90)


class Cote:
    """Un côté de la tête (s = 1 à gauche, -1 à droite) : on écrit (x, |y|, z), le même dessin sert des deux côtés."""
    def __init__(self, m, s): self.m, self.s = m, s
    def v(self, *q): return np.array([q[0], self.s * q[1], q[2]], float)
    def d(self, a): return self.v(*dire(a))
    def poutre(self, n, a, d, axe, c="noir", nom=""): return self.m.poutre(n, self.v(*a), self.d(d), self.d(axe), c, nom)
    def pion(self, t, a, d="y", c=None, nom=""): return self.m.pion(t, self.v(*a), self.d(d), c, nom)
    def axe(self, n, a, d="y", c=None, nom="", arret=False, phase=0.): return self.m.axe(n, self.v(*a), self.d(d), c, nom, arret, self.s * phase)
    def bague(self, a, d="y", demi=False, c=None): return self.m.bague(self.v(*a), self.d(d), demi, c)
    def pose(self, p, c, a, lx, lz, nom=""):
        """Pièce dont le x LDraw pointe vers lx et le z LDraw vers lz (le troisième axe suit la main droite)."""
        x, z = self.d(lx), self.d(lz); return self.m.pose(p, c, self.v(*a), np.stack([x, z, np.cross(x, z)], 1), nom)
    def dresse(self, p, c, a, lx, haut, nom=""):
        """Pièce dont le x LDraw pointe vers lx et le dessus vers haut."""
        x, h = self.d(lx), self.d(haut); return self.m.pose(p, c, self.v(*a), np.stack([x, np.cross(h, x), h], 1), nom)
    def cale(self, p, c, coin, av="x", haut="z", nom=""):
        """Pièce rangée par le coin de sa boîte : coin = plus petites valeurs de x, |y|, z ; tenons vers haut ; le bout bas des pentes (z LDraw négatif) vers av."""
        h, z = self.d(haut), -self.d(av); x = np.cross(z, h); lo, hi = (v / 20 for v in boite(p)); t = np.zeros(3)
        for e, a, b in ((x, lo[0], hi[0]), (z, lo[2], hi[2]), (-h, hi[1], hi[1])): i = int(np.argmax(abs(e))); g = e[i] * (self.s if i == 1 else 1); t[i] = (coin[i] - min(a * g, b * g)) * (self.s if i == 1 else 1)
        return self.m.pose(p, c, t, np.stack([x, z, h], 1), nom)
    def rond(self, p, c, coin, vers, haut="z", nom=""):
        """Pièce d'angle arrondie : l'arrondi regarde dans les deux directions de vers."""
        ex, ez = COINS[p]; but = self.d(vers[0]) + self.d(vers[1]); h = self.d(haut)
        for av in ("x", "-x", "y", "-y", "z", "-z"):
            z = -self.d(av)
            if abs(z @ h) < .1 and np.allclose(ex * np.cross(z, h) + ez * z, but): return self.cale(p, c, coin, av, haut, nom)
    def tenon(self, a, vers):
        """Demi-pion dont le tenon dépasse de la face en a : c'est là que la peau s'accroche."""
        return self.m.pose("4274", "gris_fonce", self.v(*a), base(self.d(vers), (0, 0, 1)), "demi-pion à tenon")


def cou(m, h):
    """Partie fixe : cadre boulonné au caisson, bras du pivot, roue de 40 dents et vis sans fin."""
    m.sous("cou", "Cou et commande du hochement", sur=["engrenages", "chassis"]); K = [Cote(m, s) for s in (1, -1)]
    a, _ = roue_cou(h); psi = a - math.degrees(math.atan2(.5, 1.5)); u = rot("y", -psi) @ dire("x")
    m.etape("Sur la table : enfiler la vis sans fin et la bague sur l'axe à butée, butée en bas, entrer le tout dans le cadre, puis remonter l'axe par le trou du haut.")
    m.pose("39794", "noir", (25, 0, 29), TR, "cadre du cou"); v = vis(psi); m.pose("32905", "gris", (25, 0, 31.4), np.stack([rot("z", v) @ dire("x"), dire("-z"), rot("z", v) @ dire("y")], 1), "vis sans fin"); m.roue("3713", (25, 0, 33), "z", v, "gris"); m.axe(8, (25, 0, 38), "-z", "gris_fonce", "axe de la vis", arret=True, phase=-v)
    m.etape("Palier du haut, puis le bouton : il se tourne du bout des doigts, à la nuque.")
    [m.pion("2", (25, s * 2, 34.5), "z") for s in (1, -1)]; m.poutre(5, (25, -2, 35), "y", "z", "noir", "palier haut de la vis"); m.roue("10928", (25, 0, 36.5), "z", v, "gris_fonce", "bouton du hochement")
    m.etape("Pousser le cadre sur les pions du caisson, puis le serrer avec quatre pions de plus.")
    for k in K: [k.pion("2", (24.5, 3, z), "x") for z in (28, 30)]
    m.etape("Les quatre bras : les deux du bas portent le pivot de la tête, les deux du haut la grande roue.")
    for k in K:
        for y, z, b in ((4, 27, "bras du pivot"), (2, 31, "bras de la roue")): [k.pion("2", (25, (y + 3) / 2, q)) for q in (z - 2, z)]; k.pose("32526", "noir", (29, y, z), "-z", "-x", b)
    m.etape("Glisser l'axe de 5 à travers les bras en enfilant au passage la roue de 40 dents entre deux bagues.")
    roue_a(m, "3649", CT, psi, "y", "gris", "roue du hochement"); m.axe(5, CT - [0, 2.5, 0], "y", "gris", phase=-psi)
    for s in (1, -1): m.pose("3713", "gris", CT + [0, s, 0], np.stack([u, dire("y"), np.cross(u, dire("y"))], 1))


def pivots(m, phi, h):
    """Ce qui tourne sur l'axe du pivot : pignon au bout de l'arbre de tête, un renvoi et un demi-axe de chaque côté."""
    S = rotations(phi, h)[1]; t = arbre_x(20, train(phi, 1)[4], 1); m.pose("69778", "gris", (27, 0, 27), np.stack([rot("x", t) @ dire("y"), dire("x"), rot("x", t) @ dire("-z")], 1), "pignon des oreilles")
    for s in (1, -1):
        u = rot("y", S[s]) @ dire("-x"); R = np.stack([u, dire("y"), np.cross(u, dire("y"))], 1); m.pose("69778", "gris", (28, s, 27), R, "renvoi"); m.pose("3713", "gris", (28, 2 * s, 27), R)
        m.pose("3706", "noir", (28, s * 3.5, 27), np.stack([dire("y"), u, np.cross(dire("y"), u)], 1), "pivot de la tête"); m.pose("3713", "gris", (28, s * 5.97, 27), R)


def charpente(m, k, phi, h):
    """Un côté de ce qui hoche : poutre qui porte la trompe, cadre de joue, paliers de l'oreille."""
    m.etape(f"Côté {'gauche' if k.s > 0 else 'droit'} : la poutre de 11 portera la trompe ; trois pions longs, deux courts et un pion à axe la serrent au cadre de joue et à l'équerre qui attend le crâne.")
    k.poutre(11, (31, 2, 23), "z", "y", "noir", "poutre de la trompe"); [k.pion("3", (31, 3, z)) for z in (25, 29, 31)]; [k.pion("2", (31, 2.5, z)) for z in (26, 30)]; k.pion("ap", (31, 2.5, 28))
    k.pose("32526", "noir", (27, 3, 27), "-z", "x", "bras de la tête"); k.pose("32140", "noir", (31, 3, 28), "x", "z", "attache du crâne"); k.pose("64179", "noir", (33, 4, 26), "x", "z", "cadre de joue")
    m.etape("Les paliers de l'arbre à manivelle.")
    for z in (24, 25): k.dresse("32557", "gris", (29, 3, z), "y", "x", "palier de l'arbre")
    for x in (29, 30): k.pion("3", (x, 4, 25)); k.pion("2", (x, 3.5, 24)); k.poutre(2, (x, 4, 24), "z", "y", "noir")
    m.etape("Trois poutres de côté : elles tiennent la joue et les deux paliers de l'oreille.")
    [k.pion("2", (35, 4.5, z)) for z in (25, 27, 29)]; k.poutre(9, (27, 5, 27), "x", "y", "noir"); [k.poutre(7, (29, 5, z), "x", "y", "noir") for z in (25, 29)]
    for z in (27, 29): k.pion("2a1p", (29, 6, z), "y", "noir"); k.dresse("6536", "gris", (29, 6.5, z), "y", "-x", "palier de l'oreille")


def commande(m, k, phi, h):
    """Un côté : arbre vertical à manivelle, bielle, levier et charnière de l'oreille."""
    m.etape("L'arbre à manivelle, sa bielle rouge et le levier de l'oreille. Régler les dents comme sur l'image : les deux oreilles doivent s'ouvrir ensemble.")
    w, s = rotations(phi, h)[2][k.s], k.s; u = rot("z", w) @ dire("x"); g, e = V3(28, s * 2.5, 0), V3(30, s * 6.5, 0); al = math.radians(oreille(phi, h, s)); U, N = k.v(-math.cos(al), math.sin(al), 0), k.v(-math.sin(al), -math.cos(al), 0)
    m.pose("69779", "beige", g + [0, 0, 26], np.stack([u, dire("z"), np.cross(u, dire("z"))], 1), "roue de l'oreille"); m.pose("3705", "noir", g + [0, 0, 24.5], np.stack([dire("z"), u, np.cross(dire("z"), u)], 1), "arbre de l'oreille")
    m.pose("60483", "gris_fonce", g + [0, 0, 23], np.stack([np.cross(dire("z"), u), u, dire("z")], 1), "manivelle"); P, E = g + u + [0, 0, 22], e + LEV * N + [0, 0, 22]
    m.pose("32526", "gris_fonce", E + [0, 0, 1], np.stack([U, -N, np.cross(U, -N)], 1), "levier de l'oreille"); [m.pion("2l", q + [0, 0, .5], "z") for q in (P, E)]; m.poutre(3, P, unit(E - P), "z", "rouge", "bielle de l'oreille")


def bielles(m, h):
    """Les deux bielles qui font hocher la tête, entre la roue de 40 dents et les poutres de la trompe."""
    a, _ = roue_cou(h); a = math.radians(a); q = CT + [RW * math.cos(a), 0, RW * math.sin(a)]; Q = PV + rot("y", h) @ (q - PV); d = unit(QT - Q); ps = math.degrees(math.atan2(d[2], d[0]))
    m.axe(2, Q - [0, 1, 0], "y", "rouge", phase=-ps); [m.fine(4, Q + [0, s * .75, 0], d, "y", "rouge", "bielle du hochement") for s in (1, -1)]; m.axe(5, QT - [0, 2.5, 0], "y", "gris", phase=-ps)


def crane(m, k):
    """Un côté du bas du crâne : un mur percé boulonné à la charpente."""
    k.cale("3894", BOIS, (30, 3.5, 30.3), "y"); k.pion("2", (32, 3.5, 31)); [k.pion("2", (x, 4.5, 31)) for x in (33, 35)]; k.poutre(5, (31, 5, 31), "x", "y", "beige")


def dessus(m, k):
    """Un côté : arcade ronde au-dessus de l'œil, et la tempe qui ferme la mécanique jusqu'à l'oreille."""
    k.cale("3002", BOIS, (28, 3.5, 31.5), "y"); k.cale("3002", NOUGAT, (28, 3.5, 32.7), "y"); k.cale("3003", NOUGAT, (31, 3.5, 31.5)); k.cale("3003", BOIS, (31, 3.5, 32.7)); k.rond("88293", BOIS, (33, 2.5, 31.5), ("x", "y"), nom="arcade"); [k.cale("33243", c, (33, y, 31.5)) for y, c in ((1.5, BOIS), (.5, NOUGAT))]


def bosse(m, k):
    """Une des deux bosses du front."""
    k.cale("63864", BOIS, (28, 4.5, 33.9), "y"); k.cale("3039", BOIS, (32, 2.5, 33.9)); k.cale("3039", NOUGAT, (32, .5, 33.9)); k.cale("3069b", BOIS, (31, 4.5, 33.9), "y"); k.cale("3020", BOIS, (28, .5, 35.1)); k.rond("88293", BOIS, (30, 1.5, 35.1), ("x", "y"), nom="bosse du front"); k.cale("33243", NOUGAT, (30, .5, 35.1))
    [k.cale("3023", BOIS, (29, .5, z)) for z in (35.5, 35.9)]; k.rond("5906", BOIS, (28, 2.5, 35.5), ("-x", "y")); [k.cale("5907", c, (28, y, 35.5), "-x") for y, c in ((.5, NOUGAT), (1.5, BOIS))]; k.cale("1126", BOIS, (30, .5, 37.5), "x")


def milieu(m, etage):
    """Ce qui traverse la tête d'un côté à l'autre : linteau au-dessus de la trompe, planchers, et le creux sombre entre les deux bosses."""
    k = Cote(m, 1); c = lambda *a: k.cale(*a)
    if etage == 0:
        c("3002", BOIS, (34, .5, 30.3)); c("3001", BOIS, (34, -3.5, 30.3)); c("3002", BOIS, (32, -.5, 30.3)); c("3003", BOIS, (32, -2.5, 30.3))
        c("3622", BOIS, (32, .5, 31.5)); c("3622", BOIS, (32, -3.5, 31.5)); c("3004", BOIS, (32, -.5, 31.5), "y"); c("3010", BOIS, (32, -.5, 32.7)); c("3622", BOIS, (32, -3.5, 32.7)); c("3005", OMBRE, (33, -.5, 32.7)); c("3024", OMBRE, (34, -.5, 31.5)); c("11477", OMBRE, (34, -.5, 31.5))
    if etage == 1:
        c("3031", BOIS, (28, .5, 33.9)); c("3031", BOIS, (28, -4.5, 33.9)); c("3710", BOIS, (28, -.5, 33.9), "y"); c("3795", BOIS, (28, -4.5, 34.3)); c("3021", BOIS, (28, 1.5, 34.3)); c("3021", BOIS, (30, -4.5, 34.3)); c("3795", BOIS, (30, -1.5, 34.3))
        [c("3020", BOIS, (x, y, 34.7)) for x in (28, 30) for y in (.5, -4.5)]; c("3710", BOIS, (28, -.5, 34.7), "y"); c("3023", OMBRE, (32, -.5, 33.9), "y"); c("3024", OMBRE, (32, -.5, 34.3)); c("11477", OMBRE, (32, -.5, 34.3))
    if etage == 2: c("50950", OMBRE, (30, -.5, 35.1)); c("3023", OMBRE, (28, -.5, 35.1), "y")


def joue(m, k):
    """Un côté du visage, tenons vers l'extérieur : œil d'ambre entre deux paupières, arcade, rides, lèvre ronde d'où sort la défense."""
    c = lambda p, t, x, y, z, av="z", n="": k.cale(p, t, (x, y, z), av, "y", n)
    m.etape("Neuf demi-pions à tenon dans les poutres de côté, puis le fond de la joue.")
    for x, z in ((32, 25), (33, 25), (34, 25), (32, 27), (34, 27), (32, 29), (34, 29), (32, 31), (34, 31)): k.tenon((x, 5.5, z), "y")
    c("3035", BOIS, 31.5, 5.5, 22.5, "x"); c("3460", BOIS, 35.5, 5.5, 22.5, "x"); c("3022", BOIS, 31.5, 5.5, 30.5); c("3021", BOIS, 33.5, 5.5, 30.5)
    m.etape("L'œil, les paupières et l'arcade.")
    c("15573", "noir", 32.5, 5.9, 29.5, n="fond de l'œil"); k.dresse("85861", "or_perle", (33.5, 6.7, 30), "x", "y", "iris"); c("54200", BOIS, 31.5, 5.9, 29.5, "x"); c("54200", BOIS, 34.5, 5.9, 29.5, "-x")
    c("93273", OMBRE, 31.5, 5.9, 30.5, "x", "paupière du haut"); c("93273", OMBRE, 31.5, 5.9, 28.5, "x", "paupière du bas"); c("3710", FENTE, 32.5, 5.9, 31.5); c("93273", BOIS, 32.5, 6.3, 31.5, "x", "arcade"); c("3070b", BOIS, 31.5, 5.9, 31.5)
    for z in (28.5, 29.5, 30.5): c("3070b", NOUGAT if z == 30.5 else BOIS, 35.5, 5.9, z)
    m.etape("Les rides sous l'œil et la lèvre du haut.")
    c("2412b", NOUGAT, 31.5, 5.9, 27.5, n="rides"); c("2412b", BOIS, 33.5, 5.9, 27.5, n="rides"); c("3070b", BOIS, 35.5, 5.9, 27.5); c("3024", BOIS, 32.5, 5.9, 26.5); c("11477", NOUGAT, 31.5, 5.9, 26.5, "-x"); c("50950", BOIS, 33.5, 5.9, 26.5, "x")
    c("3766", BOIS, 32.5, 5.9, 22.5); c("2431", NOUGAT, 31.5, 5.9, 22.5, "x"); c("3020", BOIS, 32.5, 6.3, 23.5)
    for z, v in ((24.5, "z"), (22.5, "-z")): c("15068", NOUGAT if z < 24 else BOIS, 32.5, 6.3, z, v); c("15068", BOIS, 34.5, 6.3, z, v); k.rond("5852", BOIS, (36.5, 6.3, z), ("x", v), "y", "lèvre du haut")
    for y in (4.7, 3.5): k.rond("3063b", BOIS, (36.5, y, 24.5), ("x", "z"), "y", "lèvre du haut"); c("3062b", BOIS, 37.5, y, 23.5)


def machoire(m, k):
    """Un côté de la mâchoire du bas."""
    c = lambda p, t, x, y, z, av="z", n="": k.cale(p, t, (x, y, z), av, "y", n)
    k.cale("3894", BOIS, (28, 3.5, 19.3), "y"); [k.pion("2", (x, 4.5, 20)) for x in (31, 33)]; k.pose("32526", "noir", (35, 5, 20), "z", "-x", "bras de la mâchoire"); [k.tenon((x, 5.5, 20), "y") for x in (32, 34, 35)]
    c("3020", BOIS, 31.5, 5.5, 19.5); c("3623", BOIS, 31.5, 5.5, 18.5); c("3023", BOIS, 31.5, 5.9, 19.5); c("15068", NOUGAT, 31.5, 5.9, 18.5, "-z"); k.rond("5852", BOIS, (33.5, 5.9, 18.5), ("x", "-z"), "y", "menton"); c("93273", OMBRE, 31.5, 5.9, 20.5, "x", "lèvre du bas")


def ligne(k, p, c, ou, t, dy=0., nom=""):
    """Pièce enfilée sur une défense : ou = (x, |y|, z) de sa face d'entrée, t = angle (degrés) de la direction, 0 = vers l'avant, -90 = vers le bas ; dy : distance de l'entrée à l'origine LDraw."""
    a = math.radians(t); d, n = V3(math.cos(a), 0, math.sin(a)), V3(-math.sin(a), 0, math.cos(a)); return k.m.pose(p, c, k.v(*ou) + dy * d, np.stack([n, np.cross(d, n), d], 1), nom)


def racine(m, k):
    """Quatre blocs vissés au cadre de joue tiennent l'axe vertical de la défense ; le devant de la joue se cale dessus."""
    for z in (26, 28): k.pion("2", (35.5, 4, z), "x")
    for z in (26, 27, 28, 29): k.dresse("6536", BOIS, (36, 5, z), "z", "y", "bloc de la défense")
    k.axe(5, (36, 5, 24.53), "z", "noir", "axe de la défense"); [k.tenon((36.5, 4, z), "x") for z in (27, 29)]; k.cale("87079", BOIS, (36.5, 3.5, 26.5), "y", "x", "devant de la joue")


def defense(m, k):
    """Une défense : un coude, puis des pièces rondes de plus en plus fines enfilées sur des axes, qui descendent vers l'avant et se relèvent. Chaque raccord est un axe en croix : rien ne tourne ni ne se déboîte."""
    u = lambda a: V3(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); axe = lambda n, q, a, dedans: m.axe(n, k.v(*(q - dedans * u(a))), u(a)); q = V3(36, 5, 24) + 1.5 * u(-67.5)
    k.m.pose("32016", IVOIRE, k.v(36, 5, 24), np.stack([np.cross(dire("-z"), dire("x")), dire("-z"), dire("x")], 1), "coude de la défense"); axe(2, q, -67.5, .8)
    ligne(k, "15535", IVOIRE, q, -67.5, .4, "racine de la défense"); q = q + .4 * u(-67.5); ligne(k, "65473", IVOIRE, q, -67.5, 0, "défense"); q = q + 1.0544 * u(22.5) + 2.5456 * u(-67.5)
    axe(2, q, -22.5, .8); ligne(k, "15535", IVOIRE, q, -22.5, .4, "bague de la défense"); q = q + .4 * u(-22.5); ligne(k, "7324", IVOIRE, q, -22.5, 0, "défense"); q = q + 1.1716 * u(67.5) + 2.8284 * u(-22.5)
    axe(2, q, 22.5, .95); ligne(k, "4589", IVOIRE, q, 22.5, 1.2, "pointe de la défense")


TEINTES = dict(n=308, r=320, b=70)                                      # cuir des oreilles : brun foncé, rouge foncé, brun-rouge
ECAILLES = (("n", .5, 32.5, 4), ("b", 4.5, 32.5, 4), ("b", -.5, 28.5, 2), ("n", 1.5, 28.5, 4), ("r", 5.5, 28.5, 4), ("r", -.5, 24.5, 4), ("n", 3.5, 24.5, 4), ("b", -.5, 20.5, 2), ("n", 1.5, 20.5, 4), ("r", .5, 16.5, 4))   # teinte, bord avant, bas, largeur
TROUS = (23, 27)                                                        # hauteurs où le bord avant de l'oreille laisse passer les axes de la trompe


def pavillon(m, k):
    """Une oreille à plat, dans son repère : x vers l'arrière de l'oreille en négatif, y vers l'extérieur, charnière à l'origine. Un fond de plaques, puis dix écailles arrondies bordées d'une rangée de tenons qui font les rivets."""
    def c(p, t, u, w, y, z, av="z", n=""): return k.cale(p, t, (.5 - u - w, y, z), av, "y", n)
    def debout(n, u, z): return c({2: "3023", 3: "3623", 4: "3710"}[n], 308, u, 1, .5, z, "x")
    m.etape("Les deux briques percées sont les gonds ; celle du bas se boulonne sur le levier.")
    for z in (23.5, 30.5): c("3894", "noir", -.5, 6, -.7, z, n="gond de l'oreille")
    for u in (1, 2): k.pion("2", (-u, 0, 23.5), "z")
    m.etape("Le fond de l'oreille, en brun foncé.")
    c("3035", 308, -.5, 8, .5, 29.5); c("3035", 308, .5, 4, .5, 21.5, "x"); c("3795", 308, 4.5, 2, .5, 23.5, "x"); [c("3020", 308, u, 2, .5, 17.5, "x") for u in (.5, 2.5)]; c("3020", 308, 7.5, 2, .5, 28.5, "x"); [c("3021", 308, u, 2, .5, 33.5, "x") for u in (2.5, 4.5)]
    for n, u, z in ((4, 6.5, 25.5), (2, 4.5, 21.5), (2, -.5, 27.5), (3, -.5, 23.5), (2, -.5, 20.5), (2, .5, 33.5), (3, 1.5, 33.5), (3, 6.5, 33.5), (2, 7.5, 33.5)): debout(n, u, z)
    c("3666", 308, 3.5, 1, .1, 17.5, "x"); [c("3020", 308, u, 2, .1, 31.5, "x") for u in (2.5, 5.5)]; c("3623", 308, -.5, 3, .1, 20.5)
    for i, (t, u, z, w) in enumerate(ECAILLES):
        if i in (0, 5): m.etape("Les écailles se posent du haut vers le bas ; la rangée de tenons du haut de chacune dessine les rivets." if i == 0 else "Les cinq dernières écailles ; celles du bord avant laissent deux passages pour les axes de la trompe.")
        t = TEINTES[t]; haut = z + 4 > 36; g, r = u + (haut and u < 1), w - haut; c({4: "3710", 3: "3623", 2: "3023"}[r], t, g, r, .9, z + 3)
        g = u + (u < 0 and z + 2.5 in TROUS); r = w - (g > u); c({4: "2431", 3: "63864", 2: "3069b", 1: "3070b"}[r], t, g, r, .9, z + 2)
        if w == 4: k.rond("27925", t, (-u - 1.5, .9, z), ("x", "-z"), "y"); k.rond("27925", t, (-u - 3.5, .9, z), ("-x", "-z"), "y")
        else: c("3069b", t, u, 2, .9, z + 1)
        g, z = (u + 1, z + 1) if w == 4 else (u, z)
        if t == 308: [k.rond("25269", t, (-g - .5 - d, .9, z), ("-x" if d else "x", "-z"), "y") for d in (0, 1)]
        else: c("1748", t, g, 2, .9, z, "-z")


def tete(phi=0., hoche=0., gueule=0., **p):
    """La tête entière. hoche : degrés, de -8 à 12, positif quand la tête se lève ; gueule : ouverture de la mâchoire en degrés, de 0 à 12 (à 0, la bouche reste entrouverte)."""
    m = Modele("tete"); cou(m, hoche); M = T4(None, PV) @ T4(rot("y", -hoche)) @ T4(None, -PV); K = [Cote(m, s) for s in (1, -1)]
    m.sous("tete_charpente", "Charpente de la tête et mécanisme des oreilles", sur=["cou", "engrenages", "chassis"])
    with m.dans(M): [charpente(m, k, phi, hoche) for k in K]
    m.etape("Enfiler les deux demi-axes du pivot depuis l'extérieur : poutre, bras du cou, bras de la tête, bague, puis renvoi. Le pignon se glisse au bout de l'arbre de tête."); pivots(m, phi, hoche)
    with m.dans(M):
        [commande(m, k, phi, hoche) for k in K]; m.etape("Les deux bielles rouges relient la grande roue aux poutres de la trompe : la tête tient maintenant toute seule."); bielles(m, hoche)
        m.sous("tete_crane", "Crâne", sur=["tete_charpente", "cou"]); m.etape("Un mur percé de chaque côté, puis le linteau qui relie les deux moitiés de la tête."); [crane(m, k) for k in K]; milieu(m, 0)
        m.etape("Les arcades et les tempes."); [dessus(m, k) for k in K]; m.etape("Trois couches de plaques croisées passent au-dessus de la mécanique."); milieu(m, 1); m.etape("Les deux bosses du front, avec leur creux."); milieu(m, 2); [bosse(m, k) for k in K]
        for k in K: m.sous("joue_" + "dg"[k.s > 0], "Joue " + ("gauche" if k.s > 0 else "droite"), sur=["tete_crane", "tete_charpente"]); m.etape("Quatre blocs et un axe : c'est là que s'emboîtera la défense."); racine(m, k); joue(m, k)
        m.sous("machoire", "Mâchoire", sur=["tete_charpente", "tete_crane"]); m.etape("Deux charnières sous les cadres de joue ; les deux pions bleus frottent et la tiennent ouverte ou fermée.")
        for k in K: [k.pion("2", (x, 4, 22.5), "z") for x in (32, 33)]; k.dresse("42003", "noir", (32, 4, 22), "y", "-x", "charnière de la mâchoire"); k.pion("ap", (31, 4.5, 22), "-y")
        with m.dans(T4(None, V3(31, 0, 22)) @ T4(rot("y", gueule)) @ T4(None, V3(-31, 0, -22))):
            m.etape("La mâchoire en U, qui s'ouvre et se ferme à la main."); [machoire(m, k) for k in K]; c = K[0].cale; c("3795", BOIS, (28, -4.5, 18.9), "x"); c("3021", BOIS, (28, 1.5, 18.9), "x"); c("3021", BOIS, (28, -4.5, 18.5), "x"); c("3795", BOIS, (28, -1.5, 18.5), "x")
        for k in K: m.sous("defense_" + "dg"[k.s > 0], "Défense " + ("gauche" if k.s > 0 else "droite"), sur=["joue_" + "dg"[k.s > 0]]); m.etape("Le coude s'emboîte sur l'axe qui dépasse sous la joue ; chaque pièce suivante s'enfile sur un axe de 2, la pointe tournée vers le haut."); defense(m, k)
        for k in K:
            m.sous("oreille_" + "dg"[k.s > 0], "Oreille " + ("gauche" if k.s > 0 else "droite"), sur=["tete_charpente", "tete_crane"])
            with m.dans(T4(None, V3(30, k.s * 6.5, 0)) @ T4(rot("z", -k.s * oreille(phi, hoche, k.s)))): pavillon(m, k)
            m.etape("Glisser l'axe de 12 par le haut à travers les deux gonds, les deux paliers et le levier, puis une bague dessus et une bague dessous. Pour enfiler plus tard les axes de la trompe par le côté, tourner la manivelle jusqu'à ce que les deux oreilles se referment."); e = V3(30, k.s * 6.5, 0); m.axe(12, e + [0, 0, 21.5], "z", "noir", "charnière"); [m.bague(e + [0, 0, z], "z") for z in (22, 32)]
    return m


if __name__ == "__main__":
    from controle import montage, rapport
    m = tete(float(sys.argv[1]) if len(sys.argv) > 1 else 20.); rapport(m, 20, mob=False); montage(m)

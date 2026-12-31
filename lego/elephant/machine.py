"""La machine qui suit l'éléphant et porte son arrière : châssis, grands arcs, transmission, manivelle, moteur, escalier et potence.
Couches en |y| des flancs : 3 et 5 poteaux et montants, 4 longerons et bras des arcs, 5 à 7 moyeu, 8 à 10 roue.
phi : angle du mécanisme en degrés ; un tour = un pas complet. L'arbre d'entrée du cœur fait trois tours par pas, la roue motrice 0,84 tour."""
import math, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from modele import *
from coeur import ZA, arbre_x, train
XV, XE = -24., -24.                                                      # arbre vertical et essieu des roues
ZE, ZT, ZM, ZK = 3., 6., 19., 12.                                        # hauteurs : essieu, arbre des roues, arbre du haut, arbre de la manivelle
C1 = np.array([-7.45, 0, ZA]); LC = 12.9                                 # centre du premier cardan ; distance entre les deux cardans
C2 = C1 - [math.sqrt(LC ** 2 - (ZA - ZM) ** 2), 0, ZA - ZM]
PENTE, NORM = np.array([-.8, 0, -.6]), np.array([.6, 0, -.8])            # sens du bras d'un arc (triangle 3-4-5) et sa perpendiculaire vers le bas
DEBRAYE = .55                                                            # course de l'arbre des roues quand on les débraye


class Arbre:
    """Un arbre qui tourne : o un point de l'axe, d son sens, a son angle continu (degrés) compté depuis e autour de d. Une dent et un bras de la croix pointent toujours vers u."""
    def __init__(s, m, o, d, e, a=0.): s.m, s.o, s.d, s.e, s.a = m, np.asarray(o, float), dire(d), dire(e), a; s.u = rot(s.d, a) @ s.e
    def axe(s, n, p, c=None, nom="", arret=False):
        """Axe de longueur n qui part de l'abscisse p."""
        return s.m.pose((AXE_ARRET if arret else AXE)[n], c if c is not None else ("gris" if n % 2 else "noir"), s.o + s.d * (p + n / 2), base(s.d, s.u), nom)
    def roue(s, p, x, c="gris", nom="", sens=1):
        """Engrenage, bague ou roue centré à l'abscisse x ; sens = -1 retourne la pièce."""
        d = s.d * sens; return s.m.pose(p, c, s.o + s.d * x, base(s.u, d), nom)
    def bague(s, x, demi=False, c=None): return s.roue("32123b" if demi else "3713", x, c if c is not None else ("jaune" if demi else "gris"))
    def mene(s, z1, c1, o, d, z2, c2):
        """L'arbre mené par une roue de z1 dents de celui-ci : axe (o, d), roue de z2 dents ; c1 et c2 : du centre de chaque roue vers le contact. Les dents de l'une tombent dans les creux de l'autre."""
        c1, c2, d = dire(c1), dire(c2), dire(d); a0 = math.degrees(math.atan2(np.cross(s.e, c1) @ s.d, s.e @ c1)); f = (s.a - a0) * z1 / 360; g = np.sign(np.cross(s.d, c1) @ np.cross(d, c2)); return Arbre(s.m, o, d, c2, g * 360 / z2 * (f + .5))


def arbres(m, phi, debraye=False):
    """Les arbres de la machine à l'angle phi. debraye : roues libres (l'arbre des roues est écarté, les roues ne tournent plus)."""
    psi = train(phi, 1)[2]; t = arbre_x(36, psi, -1); vrai = 15 - (psi - 180) * 3                     # t : ce que pose le cœur ; vrai : le même angle sans saut de 30 degrés
    H = Arbre(m, (0, 0, ZM), "x", "y", t); H0 = Arbre(m, (0, 0, ZM), "x", "y", vrai); V = H0.mene(12, "-z", (XV, 0, 0), "z", 20, "x")
    K = V.mene(20, "-x", (0, 0, ZK), "x", 12, "-z"); M = K.mene(24, "-z", (0, 0, ZK - 3), "x", 24, "z"); T = V.mene(12, "y", (XE, 0, ZT), "y", 36, "z"); W = (T if not debraye else V.mene(12, "y", (XE, 0, ZT), "y", 36, "z")).mene(28, "-z", (XE, 0, ZE), "y", 20, "z")
    if debraye: T.o = T.o + [0, DEBRAYE, 0]
    return dict(entree=Arbre(m, (0, 0, ZA), "x", "y", t), haut=H, vertical=V, renvoi=K, manivelle=M, roues=T, essieu=W)


def cardan(m, C, d1, p1, d2, p2):
    """Un cardan au point C : la fourche du côté d1 a son axe le long de p1, l'autre, du côté d2, le long de p2."""
    m.pose("62520", "gris", C, base(p1, d1), "fourche"); m.pose("62519", "gris", C, base(p1, p2), "croisillon"); m.pose("62520", "gris", C, base(p2, d2), "fourche")


CO = base("y", "x"); FL = base("x", "z"); TR = base("y", "z"); LA = base("x", "y")     # cadres : couché en long, debout de flanc, debout en travers, couché en large


def flanc(m, s):
    """Un flanc du châssis bas : longerons et bras arrière dans la couche 4, jambe et poteaux dans la couche 3, moyeu de roue."""
    y = lambda k: s * k
    for z in (5, 7): m.poutre(15, (-15, y(4), z), "-x", nom="longeron")
    m.pose("67491", "noir", (-16, y(3), 12), FL, "jambe de l'arc"); [m.pion("2", (x, y(3.5), z)) for x in (-15, -17) for z in (5, 7)]; m.etape()
    for x, n in ((-23, 13), (-25, 13), (-27, 9)): m.poutre(n, (x, y(3), 5), "z", nom="poteau"); [m.pion("2", (x, y(3.5), z)) for z in (5, 7)]
    m.etape()
    m.poutre(5, (XE, y(3), 3), "z", nom="palier d'essieu"); [m.pion("2", (XE, y(3.5), z)) for z in (5, 7)]
    m.poutre(11, (-17, y(4), 13), "-x", nom="entretoise"); [m.pion("2", (x, y(3.5), 13)) for x in (-17, -25, -27)]; m.etape()
    for x in (-31, -33): m.poutre(5, (x, y(4), 5), "z", nom="montant arrière")
    for z in (5, 7): m.poutre(7, (-28, y(3), z), "-x", nom="longeron arrière"); m.pion("2", (-28, y(3.5), z))
    [m.pion("3", (x, y(4), z)) for x in (-31, -33) for z in (5, 7)]; m.etape()
    for z in (5, 7): m.poutre(11, (-25, y(5), z), "-x", nom="longeron arrière"); m.pion("2", (-28, y(4.5), z)); m.pion("3", (-26, y(5), z))
    m.pose("15458", "noir", (-30, y(6), 6), FL, "tablier"); [m.pion("2", (-34, y(5.5), z)) for z in (5, 7)]; m.etape()
    for k in (5, 6, 7): m.poutre(5, (XE, y(k), 3), "z", nom="moyeu")
    for z in (5, 7): m.pion("2", (XE, y(4.5), z)); m.pion("2", (XE, y(6.5), z))
    m.pion("3", (XE, y(6), 4)); m.etape()


def ossature(m):
    """Le châssis : deux flancs réunis par des cadres couchés."""
    m.sous("machine_chassis", "Châssis de la machine")
    for s in (1, -1): flanc(m, s)
    for z, xc, X in ((7, -30, (-32, -30, -28)), (9, -25, (-27, -25, -23)), (12, -25, (-27, -25, -23)), (16, -23, (-25, -23)), (5, -17, (-15, -17)), (11, -17, (-15, -17)), (19, -17, (-15, -17))):
        m.pose("64179", "noir", (xc, 0, z), CO, "cadre couché"); [m.pion("2", (x, s * 2.5, z)) for x in X for s in (1, -1)]
        if z in (9, 16, 11): m.note("Les cadres couchés réunissent les deux flancs : les enfiler d'un côté, puis rabattre l'autre flanc." if z == 9 else ""); m.etape()
    m.pose("64179", "noir", (-32, 0, 9), LA, "cadre arrière"); [m.pion("2", (x, s * 3.5, 9)) for x in (-31, -33) for s in (1, -1)]; m.etape()


RAIDE = np.array([-.6, 0, -.8])                                          # sens du bas de l'arc, plus raide (l'autre triangle 3-4-5)


def coude(m, coin, long, court, nom):
    """Poutre coudée à 53,13 degrés (6 et 4 trous) : trou du coin, sens de la grande branche, sens de la petite. Les trous des deux bouts sont en croix."""
    h, q = -dire(long), unit(court); X = (q - .6 * h) / .8; return m.pose("6629", "noir", np.asarray(coin, float) - 5 * h, np.stack([X, h, np.cross(X, h)], 1), nom)


def arcs(m):
    """Les deux grands arcs : un cadre boulonné derrière celui du corps, un bras en pente 3-4-5, puis un treillis qui se redresse jusqu'au châssis."""
    m.sous("machine_arcs", "Grands arcs", sur=["machine_chassis", "chassis"])
    m.pose("39794", "noir", (-7, 0, 25), TR, "cadre d'attache"); m.note("Ce cadre s'enfile sur les pions qui dépassent à l'arrière du corps."); m.etape()
    for s in (1, -1):
        y = lambda k: s * k; ex = "y" if s > 0 else "-y"; ph = base(ex, RAIDE); I = lambda k, c=5: np.array([-15, y(c), 17]) + k * RAIDE; O = lambda k, c=5: np.array([-20, y(c), 17]) + k * RAIDE
        m.poutre(9, (-9, y(3), 21), "z", nom="montant d'attache"); m.pose("67491", "noir", np.array([-7, y(4), 27]) + 9 * PENTE + NORM, base(NORM, PENTE), "bras de l'arc"); m.pion("2", (-7, y(3.5), 27)); m.pion("2", (-9, y(3.5), 23))
        for z in (21, 29): m.poutre(5, (-6, y(4), z), "-x", nom="éclisse"); [m.pion("2", (x, y(3.5), z)) for x in (-6, -7, -9)]
        m.pion("3", (-15, y(3), 21)); m.pion("2", (-17, y(3.5), 17)); m.etape()
        for x, z in ((-15, 17), (-17, 21)): m.pose("18654", "noir", (x, y(4), z), FL, "entretoise"); m.pion("3", (x, y(4), z))
        m.poutre(7, I(-1), RAIDE, nom="semelle de l'arc"); m.poutre(11, O(-5), RAIDE, nom="semelle de l'arc"); m.pion("2", I(5, 4.5)); m.pion("3", O(5, 4)); m.etape()
        for x in (-18, -23): m.poutre(9, (x, y(5), 4), "z", nom="pied de l'arc"); [m.pion("2", (x, y(4.5), z)) for z in (5, 7)]
        m.poutre(5, (-16, y(5), 4), "z", nom="pied de l'arc"); [m.pion("2", (-16, y(4.5), z)) for z in (5, 7)]
        m.poutre(5, (-26, y(5), 9), "z", nom="attache de l'aile"); m.pion("2", (-26, y(4.5), 13)); m.etape()
        coude(m, O(-1, 6), "x", RAIDE, "treillis"); m.pion("ap", I(-1, 5.5), ex); m.pion("2", O(-1, 5.5)); m.pose("43093", "bleu", O(2, 5.5), ph)
        coude(m, I(4, 6), "-x", -RAIDE, "treillis"); m.pion("ap", O(4, 5.5), ex); m.pion("2", I(4, 5.5)); m.pose("43093", "bleu", I(1, 5.5), ph); m.etape()


def escalier(m):
    """La plateforme entre les arcs et l'escalier qui descend vers l'arrière, au-dessus de la transmission."""
    m.sous("machine_escalier", "Plateforme et escalier", sur=["machine_chassis", "machine_arcs"]); L = lambda k, c, n=0: np.array([-19, c, 23]) + k * PENTE - n * NORM
    for s in (1, -1):
        y = lambda k: s * k
        m.poutre(5, (-15, y(2), 20), "-x", "z", nom="socle"); m.pose("64179", "noir", (-17, y(2), 24), FL, "garde-corps de la plateforme"); [m.pion("3", (x, y(2), 20), "z") for x in (-16, -18)]
    m.note("Les deux cadres se plantent debout sur le châssis : ils servent de garde-corps."); m.etape()
    for y in (1, 0, -1): m.poutre(7, (-14, y, 23), "-x", nom="plancher")
    m.pion("3", (-15, 1, 23)); m.pion("2", (-15, -1.5, 23)); m.pion("3", (-17, 0, 23)); [m.pion("3", (-19, y, 23)) for y in (2, -2)]
    m.etape()
    for s in (1, -1):
        y = lambda k: s * k
        m.poutre(5, (-23, y(2), 17), "z", nom="support de l'escalier"); m.pion("2", (-23, y(2.5), 17)); m.poutre(5, (-27, y(2), 13), "z", nom="support de l'escalier"); m.pion("2", (-27, y(2.5), 13)); m.pion("2", L(10, y(2.5)))
        m.poutre(13, L(0, y(3)), PENTE, nom="limon"); m.etape()
    for k in (1, 3, 5, 7, 9, 11):
        [m.pose("3713", "noir", L(k, s * (1 if k == 5 else 2)), base(PENTE, "y"), "bague de marche") for s in (1, -1)]; m.pose("3706", "noir", L(k, 0), base("y", PENTE), "marche")
        if k == 5: m.etape()
    m.note("Tenir les deux bagues entre les limons, puis enfiler l'axe : c'est une marche."); m.etape()
    for s in (1, -1):
        y = lambda k: s * k
        for k in (1, 7):
            m.pion("2", L(k + 1, y(3.5))); m.pose("6536", "noir", L(k, y(4)), base(-NORM, "-y"), "pied de rampe"); m.pose("3705", "noir", L(k, y(4), 1.5), base(-NORM, "y"), "montant de rampe")
            m.pose("6536", "noir", L(k, y(4), 2.95), base(-NORM, -s * PENTE), "tête de rampe")
        for k in (0, 8): m.pose("3713", "noir", L(k, y(3), 2.95), base("y", PENTE), "bague")
        m.pose("3708", "noir", L(4, y(3), 2.95), base(PENTE, "y"), "main courante"); m.etape()


def potence(m):
    """La potence : deux mâts coudés, une traverse, et une chaîne de chaque côté jusqu'au bout des arcs."""
    m.sous("machine_potence", "Potence et chaînes", sur=["machine_chassis", "machine_arcs"]); INC = np.array([-5, 0, 12.]) / 13; u = unit([-18, 0, 1.])
    for s in (1, -1):
        y = lambda k: s * k
        m.poutre(7, (-23, y(4), 17), "-x", nom="console du mât"); m.pion("2", (-23, y(3.5), 17)); m.pion("2", (-25, y(3.5), 17)); m.poutre(15, (-28, y(5), 17), "z", nom="mât"); m.pion("2", (-28, y(4.5), 17))
        m.poutre(15, (-23, y(6), 12), INC, nom="pied du mât"); m.pion("2", (-23, y(5.5), 12)); m.pion("2", (-28, y(5.5), 24)); m.etape()
    [m.roue("3713", (-28, y, 29), "y", 0, "noir", "bague") for y in (-4, 4)]; m.axe(12, (-28, -6, 29), "y", "noir", "traverse"); m.etape()
    for s in (1, -1):
        y = lambda k: s * k; bas = np.array([-10, y(3), 29]) + 2 * u; h = np.array([-28, y(4.2), 30]); b = bas + [0, y(.8), 0]; d = unit(h - b)
        m.poutre(3, (-10, y(3), 29), u, nom="maillon"); m.pion("2", (-10, y(3.5), 29)); m.pion("2", bas + [0, y(.5), 0]); m.pion("2", (-28, y(4.5), 30)); q = np.cross(dire("y"), d); m.pose("30104", "noir", b, base(q, d), "chaîne", True)
    m.note("Clipser les chaînes en dernier : elles se tendent quand le corps est en place."); m.etape()


def feux(m, y, z):
    """Deux briques à tenon latéral tournées vers l'arrière, avec un feu rouge et un feu orange ; y : bord droit, z : dessous en plaques."""
    for k, c in ((0, 36), (1, "orange")): m.brique("87087", "noir", -34.2, y + k, z, 3); m.pose("98138", c, (-34.4, y + k + .5, z * PL + .7), base("z", "y"), "feu arrière")


def cadre_briques(m, s, x0, n, y0, l, z, c="noir", feu=False):
    """Un rang de briques en rectangle creux : n tenons le long de x depuis x0, l tenons le long de y depuis |y| = y0, dessous à z plaques. feu : les feux remplacent la brique arrière."""
    Y = lambda a, b: a if s > 0 else -b; K = {6: "3009", 8: "3008", 4: "3010"}
    for a in (y0, y0 + l - 1): m.brique(K[n], c, x0, Y(a, a + 1), z)
    for x in (x0, x0 + n - 1): feux(m, Y(y0 + 1, y0 + l - 1), z) if feu and x == x0 else m.brique("3004", c, x, Y(y0 + 1, y0 + l - 1), z, 1)


def ailes(m):
    """Les deux ailes au-dessus des roues."""
    for s, n in ((1, "g"), (-1, "d")):
        Y = lambda a, b: a if s > 0 else -b; Z = 7.9 / PL; m.sous("machine_aile_" + n, "Aile " + ("gauche" if s > 0 else "droite"))
        m.brique("3035", "noir", -28, Y(5.5, 9.5), Z); m.brique("3702", "noir", -28, Y(5.5, 6.5), Z + 1); m.brique("3008", "noir", -28, Y(8.5, 9.5), Z + 1)
        for x in (-28, -21): m.brique("3004", "noir", x, Y(6.5, 8.5), Z + 1, 1)
        for x in (-23, -26): m.pion("2", (x, s * 5.5, 9))
        m.etape()
        for x in (-28, -26, -24): m.brique("87079", "noir", x, Y(5.5, 9.5), Z + 4, 1)
        m.brique("88930", "noir", -22, Y(5.5, 9.5), Z + 4, 3, "bourrelet de l'aile")
        m.note("L'aile se pose sur ses deux pions, au-dessus de la roue."); m.etape()


def coffre(m):
    """Le coffre électrique, à droite devant la roue, avec ses quatre grilles d'aération."""
    m.sous("machine_coffre", "Coffre électrique"); Z = 2.7 / PL; s = -1; x0 = -20; Y = lambda a, b: -b
    def face(z):
        for x in (x0, x0 + 4): m.brique("3004", "noir", x, -9.5, z)
        m.brique("11211", "noir", x0 + 2, -9.7, z); m.pose("2412b", "gris", (x0 + 3, -9.9, z * PL + .7), base("x", "z"), "grille")
    dos = lambda p, z, c="noir": m.brique(p, c, x0, -6.5, z); cotes = lambda z, p="3004": [m.brique(p, "noir", x, -8.5, z, 1) for x in (x0, x0 + 5)]
    m.brique("3032", "noir", x0, -9.5, Z); dos("3009", Z + 1); face(Z + 1); cotes(Z + 1); m.etape()
    dos("3894", Z + 4); dos("3666", Z + 7); cotes(Z + 4); cotes(Z + 7, "3023"); [m.brique("3023", c, x, -9.5, Z + 4) for x, c in ((x0, "noir"), (x0 + 2, "jaune"), (x0 + 4, "noir"))]; face(Z + 5); m.brique("3032", "noir", x0, -9.5, Z + 8); m.etape()
    dos("3894", Z + 9); face(Z + 9); cotes(Z + 9); m.brique("3032", "noir", x0, -9.5, Z + 12); [m.pion("2", (x, -5.5, z)) for x in (-16, -18) for z in (5, 7)]; m.etape()
    dos("3009", Z + 13); face(Z + 13); cotes(Z + 13); m.brique("3032", "noir", x0, -9.5, Z + 16); [m.brique("87079", "noir", x0 + 2 * k, -9.5, Z + 17, 1) for k in range(3)]; m.note("Le coffre fini s'enfile sur les pieds de l'arc par ses quatre pions."); m.etape()


def moteur(m):
    """Le moteur diesel, sur le tablier arrière droit : bloc, réservoir d'air couché, radiateur et filtre."""
    m.sous("machine_moteur", "Moteur diesel"); Z = 7.5 / PL
    m.brique("32001", "noir", -34, -7, Z); [m.pose("32002", "gris_fonce", (x, -6, 7.5), base("z", "x")) for x in (-33, -29)]; m.brique("3032", "noir", -34, -9, Z + 1); m.etape()
    Z += 2; m.brique("3001", "gris_fonce", -32, -8, Z); m.brique("3020", "noir", -32, -8, Z + 3); m.brique("87079", "gris_fonce", -32, -8, Z + 4)
    for x, p, c in ((-32, "3062b", "gris"), (-31, "3005", "jaune"), (-30, "3062b", "gris_fonce"), (-29, "3062b", "gris")): m.brique(p, c, x, -9, Z)
    m.brique("3710", "noir", -32, -9, Z + 3); m.brique("3005", "bleu", -31, -9, Z + 4); m.brique("2412b", "gris_fonce", -30, -9, Z + 4); m.etape()
    [m.brique("2453b", "noir", -34, y, Z) for y in (-9, -6)]; feux(m, -8, Z); m.brique("2877", "gris_fonce", -34, -8, Z + 3, 1); m.brique("22885", "noir", -34, -8, Z + 6, 1); m.brique("3023", "noir", -34, -8, Z + 11, 1); m.brique("2877", "gris_fonce", -34, -8, Z + 12, 1); m.brique("3710", "noir", -34, -9, Z + 15, 1); m.etape()
    c = np.array([-33, -7, (Z + 6) * PL + 1])
    for k in range(3): m.pose("3941", "noir", c + [1.2 * (k + 1), 0, 0], base("y", "z"), "réservoir d'air")
    m.axe(4, c + [.65, 0, 0], "x", "noir", "axe du réservoir"); m.pose("25214", "noir", c + [5.1, 0, 0], base("x", "-z"), "tuyau coudé"); m.brique("87087", "noir", -34, -6, Z + 16, 0) if 0 else None
    [m.brique("3062b", "blanc", -34, y, Z + 16) for y in (-8, -7)]; [m.brique("3024", "gris", -34, y, Z + 16) for y in (-9, -6)]; m.note("Le moteur se clipse sur le tablier par ses deux pions."); m.etape()


def reserve_arriere(m):
    """Le coffre à outils, sur le tablier arrière gauche."""
    m.sous("machine_outils", "Coffre à outils"); Z = 7.5 / PL
    m.brique("32001", "noir", -34, 5, Z); [m.pose("32002", "gris_fonce", (x, 6, 7.5), base("z", "x")) for x in (-33, -29)]; m.brique("3032", "noir", -34, 5, Z + 1); m.etape()
    cadre_briques(m, 1, -34, 6, 5, 4, Z + 2, feu=True); m.etape(); cadre_briques(m, 1, -34, 6, 5, 4, Z + 5, c="gris_fonce"); m.brique("3032", "noir", -34, 5, Z + 8); [m.brique("87079", "noir", -34 + 2 * k, 5, Z + 9, 1) for k in range(3)]; m.etape()


def transmission(m, phi, debraye=False):
    """Du cœur à la roue motrice et à la manivelle."""
    A = arbres(m, phi, debraye); H, V, K, M, T, W = (A[k] for k in ("haut", "vertical", "renvoi", "manivelle", "roues", "essieu")); s = unit(C2 - C1); p1 = A["entree"].u; p2 = unit(np.cross(s, p1)); d = DEBRAYE * debraye
    poulie = lambda a, x: a.roue("4185b", x, "gris_fonce", "rondelle")
    m.sous("machine_boite", "Transmission, manivelle et débrayage", sur="machine_chassis")
    V.roue("69778", 8.5, "gris", "pignon des roues"); m.poutre(5, (XV, -2, 10), "y", "z", nom="palier"); [m.pion("2", (XV, y, 9.5), "z") for y in (-2, 2)]; V.roue("69779", 11, "beige", "couronne de la manivelle"); V.axe(11, 8, nom="arbre vertical"); m.etape()
    K.roue("69778", XV - 1.5, "gris", "pignon de la manivelle"); K.roue("6575a", XV - 2.25, "gris_fonce", "rondelle"); m.poutre(3, (-27, -1, ZK), "y", "x", nom="palier"); [m.pion("2", (-27.5, y, ZK), "x") for y in (-1, 1)]; K.roue("3648b", -29, "gris_fonce"); K.bague(-30); K.axe(6, -31, nom="arbre de renvoi"); m.etape()
    V.bague(16); m.poutre(5, (XV, -2, 17), "y", "z", nom="palier"); [m.pion("2", (XV, y, 16.5), "z") for y in (-2, 2)]; V.roue("69779", 18, "beige", "couronne du haut"); m.etape()
    m.poutre(3, (-21, -1, ZM), "y", "x", nom="palier"); [m.pion("2", (-20.5, y, ZM), "x") for y in (-1, 1)]; poulie(H, XV + 2.25); H.roue("69778", XV + 1.5, "gris", "pignon du haut"); H.axe(5, C2[0] - 5.45, nom="arbre du haut"); m.etape()
    T.roue("32498", 1, "gris"); poulie(T, 1.75); T.roue("46372", -1, "gris"); T.bague(-2); T.axe(8, -4, nom="arbre des roues"); m.etape()
    m.poutre(5, (-31, -2, 6), "y", "z", nom="support du levier"); [m.pion("2", (-31, y, 6.5), "z") for y in (-2, 2)]
    with m.dans(T4(rot("z", math.degrees(math.asin(d / 5.7))), (-31, 0, 5))): m.poutre(11, (6, 0, 0), "-x", "z", "rouge", "levier de débrayage")
    m.pion("2", (-31, 0, 5.5), "z"); m.note("Le levier rouge entre dans l'intervalle des deux roues : poussé vers la droite, il débraye les roues."); m.etape()
    W.roue("69779", -1.5, "beige"); W.bague(-.5); poulie(W, -2.25); W.bague(4); W.axe(12, -3, nom="essieu moteur"); E = Arbre(m, W.o, W.d, W.e, W.a); E.bague(-4); E.axe(6, -9, nom="essieu libre"); m.etape()
    for a, x, k in ((W, 8.55, 1), (E, -8.55, -1)): a.roue("56904", x, "rouge_fonce", "jante", k); a.roue("56898", x, "noir", "pneu", k).souple = True
    m.note("Une seule roue est entraînée : l'autre tourne librement, ce qui permet de tourner.")
    M.roue("76019", -29, "blanc", "embrayage de sécurité"); M.bague(-31); M.bague(-33); g = Arbre(m, M.o, "-x", "z", -M.a); m.pose("32140", "noir", g.o + g.d * 35, base(np.cross(g.d, g.u), g.u), "bras de la manivelle"); g.axe(8, 27.5, arret=True, nom="arbre de la manivelle"); b = g.o + g.u * 3; m.pose("32556b", "beige", b + g.d * 36, base(g.d, g.u), "axe de la poignée"); [m.pose("18654", "rouge", b + g.d * k, base(np.cross(g.d, g.u), g.u), "poignée") for k in (36, 37)]; m.note("Vue de l'arrière, la manivelle se tourne dans le sens des aiguilles d'une montre : trois tours font un pas. Pour une démonstration sur place, débrayer les roues avec le levier rouge ou soulever la roue gauche."); m.etape()
    m.sous("machine_cardans", "Cardans", sur=["machine_boite", "machine_chassis", "machine_arcs", "engrenages", "chassis"])
    cardan(m, C1, "x", p1, s, p2); m.pose("3708", "noir", (C1 + C2) / 2, base(s, p2), "arbre à cardans"); cardan(m, C2, -s, p2, "-x", p1); m.etape(); return A


def machine(phi=0., debraye=False, **p):
    """La machine entière, en coordonnées générales."""
    m = Modele("machine"); ossature(m); arcs(m); A = transmission(m, phi, debraye); escalier(m); potence(m); ailes(m); coffre(m); moteur(m); reserve_arriere(m); m.pions_longs(); m.infos = A
    for q in m.P:                                                        # les pions bleus deviennent noirs : la machine est noire
        if q.p in ("6558", "43093") and q.c == 1: q.c = 0
    return m

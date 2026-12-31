"""Le train avant : la charpente noire qui porte le poitrail, le train orientable à quatre pneus et la cabine vitrée du pilote.
Tout est fixe sous le caisson, sauf le train de roues qui pivote autour de l'axe vertical (XP, 0). Plans en |y| : 1 équerres du berceau, 2 berceau et arcs, 3 colonne et parois de la cabine.
braquage : angle du train en degrés (de -20 à +20, + = vers la gauche). Le bouton est la poulie posée derrière le toit : elle fait 3,5 tours pour un tour du train."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modele import *
XP, ZE, ZT = 28., 3., 8.                                                 # pivot du train ; hauteur de l'essieu ; plan des dents de la platine
ZB, XK, ZK = 9., 25., 15.                                                # berceau couché ; colonne debout derrière la cabine (x, z du centre)
CX_, CZ_, RA = 30., 20., 10.                                              # centre et rayon des deux grands arcs
TROUS = {k: (CX_ - RA * math.cos(math.radians(k)), CZ_ - RA * math.sin(math.radians(k))) for k in (0, 8.13, 15, 30, 36.87, 53.13, 60, 75, 81.87, 90)}   # trous d'un arc, par angle
V3 = lambda *v: np.array(v, float)
COLS = lambda u, v: np.stack([dire(u), dire(v), np.cross(dire(u), dire(v))], 1)      # repère d'une pièce : directions de x LDraw et de z LDraw
P0 = 9.5 / PL                                                            # dessus du berceau, en plaques : la cabine part de là


def coude(m, trou, bout, axe="y", c="noir", double=False):
    """Connecteur rond : trou de pion en « trou » (axe « axe »), douille d'axe tournée vers « bout » (deux douilles opposées si double)."""
    return m.pose("32034" if double else "32013", c, trou, COLS(axe, -dire(bout)), "connecteur")


def oeil(m, trou, vers, axe, c="noir"):
    """Pion à œil 15100 : œil en « trou » (axe « axe »), pion dans la direction « vers »."""
    u, w = dire(vers), dire(axe); return m.pose("15100", c, trou, np.stack([u, np.cross(w, u), w], 1), "pion à œil")


def roues(m, br):
    """Train orientable : platine, traverse, deux jambes et deux demi-essieux indépendants. Les pneus sont souples : les contrôles ne les regardent pas ; ils tiennent dans |x'| < 2,85 et 0,6 < |y'| < 5,4 autour du pivot."""
    m.sous("avant_train", "Train avant orientable")
    with m.dans(T4(rot("z", br), (XP, 0, 0))):
        m.pose("99010", "noir", (0, 0, ZT), COLS("x", "-y"), "couronne"); coude(m, (0, 0, 7), "z", double=True)
        for s in (1, -1): m.poutre(5, (-2, s, 7), "x", nom="traverse")
        for x in (-1, 0, 1): m.pion("3", (x, 0, 7), c="noir")
        m.axe(3, (0, 0, 7.5), "z", "noir", "pivot central"); m.note("Le pivot central entre dans la platine et tourne dans le trou du berceau."); m.etape()
        m.axe(3, (0, 0, 3.5), "z", "noir"); coude(m, (0, 0, ZE), "z")
        for s in (1, -1):
            m.poutre(5, (-2, 2 * s, 7), "x", nom="traverse"); m.pion("2", (-2 * s, 1.5 * s, 7)); m.pose("32526", "noir", (0, 3 * s, ZE), COLS(V3(s, 0, 0), "z"), "jambe"); m.pion("3", (2 * s, 2 * s, 7), c="noir")
            for x in (0, s): m.pion("2", (x, 2.5 * s, 7))
        m.note("Une jambe part vers l'avant, l'autre vers l'arrière."); m.etape()
        for s in (1, -1):
            e = V3(0, s, 0); m.axe(5, (0, 0, ZE), e, "brun_rouge", "demi-essieu", arret=True)
            for y in (1.5, 4.5): q = COLS(V3(s, 0, 0), e); m.pose("56904", "gris_fonce", (0, s * y, ZE), q, "jante"); m.pose("56898", "noir", (0, s * y, ZE), q, "pneu", souple=True)
        m.note("Chaque demi-essieu traverse la roue du dehors, la jambe, puis la roue du dedans. Vérifier que les deux côtés tournent librement."); m.etape()


def berceau(m):
    """Cadre couché qui repose sur la platine et reçoit la colonne, les arcs et la cabine."""
    m.sous("avant_berceau", "Berceau")
    m.pose("99009", "gris", (XP, 0, ZT), COLS("x", "-y"), "socle de la platine")
    for s in (1, -1): m.pose("32140", "noir", (27, s, ZB), COLS("z", "x"), "équerre du berceau")
    m.axe(3, (27, -1.5, ZB), "y", "noir"); m.pion("3", (29, 0, ZB), c="noir"); m.etape()
    m.pose("64179", "noir", (XP, 0, ZB), COLS("y", "x"), "cadre du berceau")
    for y in (-1, 0, 1): oeil(m, (26, y, ZB), "-x", "z")
    m.note("Les trois yeux restent debout, trou vers le haut."); m.etape()
    for s in (1, -1):
        m.pose("3894", "noir", (29, 3 * s, 9.5), COLS("x", "y"), "bas de paroi")
        for x in (28, 30): m.pion("3", (x, 2 * s, ZB), c="noir")
    m.note("Chaque pion de 3 traverse la brique, le cadre et l'équerre."); m.etape()


def charpente(m):
    """Cadre debout sous le caisson, deux grands arcs dentés et leurs rayons."""
    m.sous("avant_charpente", "Charpente et grands arcs"); h, b = TROUS[8.13], TROUS[30]
    m.pose("39794", "noir", (XK, 0, ZK), COLS("y", "z"), "colonne"); oeil(m, (26, -1, 10), "-x", "z")
    for s in (1, -1): m.pion("2", (XK, 2 * s, 9.5), "z"); m.pion("2", (XK - .5, s, 20), "x"); m.pion("2", (XK - .5, 3 * s, 20), "x")
    m.note("Les quatre pions du haut entreront plus tard dans le caisson, les deux du bas dans le berceau. L'œil seul, devant, guide l'arbre de direction : trou vers le haut."); m.etape()
    for s in (1, -1):
        for z in (12, 14, 16, 18): oeil(m, (24, 3 * s, z), "x", "y")
    m.note("Quatre yeux de chaque côté, derrière le cadre, trou en travers."); m.etape()
    for s in (1, -1): m.pose("24121", "noir", (CX_, 2 * s, CZ_), COLS("x", "-z") if s > 0 else COLS("z", "-x"), "grand arc"); m.pion("2", (24, 2.5 * s, 12))
    m.note("Les arcs passent en biais dans le cadre, dents vers le haut et l'avant."); m.etape()
    m.axe(5, (22, -2.5, 14), "y", "noir"); m.axe(7, (24, -3.5, 14), "y", "noir")
    for s in (1, -1): m.poutre(3, (22, s, 14), "x", nom="rayon")
    for x in (22, 24): m.bague((x, 0, 14), c="noir")
    m.note("Rayon du bas : deux poutres de 3 à plat, entre les arcs. Enfiler les pièces dans l'ordre en poussant les axes."); m.etape()
    e = V3(h[0] - 24, 0, h[1] - 16); L = np.linalg.norm(e); e = e / L; m.axe(7, (24, -3.5, 16), "y", "noir"); m.axe(5, (h[0], -2.5, h[1]), "y", "noir"); coude(m, (24, 0, 16), e); coude(m, (h[0], 0, h[1]), -e); m.axe(3, V3(24, 0, 16) + (L - 3) / 2 * e, e, "noir", "rayon")
    for s in (1, -1): m.bague((24, 2 * s, 16), c="noir"); m.bague((24, s, 16), c="noir"); m.bague((h[0], s, h[1]), c="noir")
    m.note("Rayon du milieu : son axe n'entre qu'aux deux tiers dans chaque connecteur, c'est la bonne longueur."); m.etape()
    d = unit(V3(b[0] - 24, 0, b[1] - 18)); m.axe(7, (24, -3.5, 18), "y", "noir"); m.axe(5, (b[0], -2.5, b[1]), "y", "noir"); m.bague((24, 0, 18), c="noir"); m.bague((b[0], 0, b[1]), c="noir")
    for s in (1, -1): coude(m, (24, s, 18), d); coude(m, (b[0], s, b[1]), -d); m.axe(3, V3(24, s, 18) + .5 * d, d, "noir", "rayon"); m.bague((24, 2 * s, 18), c="noir")
    m.note("Rayons du haut, un de chaque côté : ils croisent celui du milieu."); m.etape()


def fixation(m):
    """Têtes des arcs : elles se verrouillent sous le caisson."""
    m.sous("avant_fixation", "Fixation du train avant sous le caisson", sur=["avant_charpente", "chassis"])
    for s in (1, -1): oeil(m, (20, 3 * s, 20), "z", "y"); m.poutre(2, (20, s, 20), "z"); m.pion("2", (20, 1.5 * s, 21))
    m.note("Lever tout le train avant, puis le reculer d'un cran : les quatre pions de la colonne entrent dans le cadre d'about."); m.etape()
    for s in (1, -1): m.axe(3, (20, 3.5 * s, 20), V3(0, -s, 0), "noir", "tête de l'arc")
    m.note("Chaque axe de 3 traverse l'œil, l'arc et la petite poutre."); m.etape()


def direction(m, br):
    """Pignon de 8 sur la couronne, arbre vertical derrière le pilote, poulie au-dessus du toit."""
    m.sous("avant_direction", "Assemblage et direction", sur=["avant_train", "avant_berceau", "avant_charpente"]); t = PHASE - br * 28 / 8; a = lambda z: (26, -1, z)
    m.pose("42003", "noir", (29, 0, 10), COLS("y", "z"), "guide du pivot"); m.axe(5, (CX_, -2.5, 10), "y", "noir", "pied des arcs"); m.note("La platine s'emboîte d'un clic, le pivot central entre dans le guide. L'axe de 5 traverse les deux arcs, les équerres et le guide."); m.etape()
    m.roue("10928", a(ZT), "z", t, "gris_fonce", "pignon de direction"); m.axe(10, a(7.5), "z", c="noir", nom="arbre de direction", phase=t); m.roue("3713", a(11), "z", t, "noir"); m.note("Le pignon se glisse par l'arrière, sous le berceau, puis l'arbre descend par le haut."); m.etape()


def figurine(m, S, leve=(-35., -55.)):
    """Le pilote assis. S : repère LDraw de la figurine (origine au milieu des hanches, en tenons) ; leve : bras droit et bras gauche, en degrés."""
    Rx = lambda t: rot("x", t); C_ = lambda M: B @ M @ B.T
    def pose(p, c, pos, M=np.eye(3), nom=""): m.pose(p, c, S[:3, 3] + S[:3, :3] @ B @ (V3(*pos) / U), S[:3, :3] @ C_(M), nom)
    pose("3815b", "noir", (0, 0, 0), nom="hanches"); q = V3([1, 0, 0], [0, 0, 1], [0, -1, 0])
    pose("3816c", "noir", (0, 12, 0), q, "jambe droite"); pose("3817c", "noir", (0, 12, 0), q, "jambe gauche"); pose("973", "noir", (0, -32, 0), nom="buste")
    for s, bras, t in ((-1, "3818", leve[0]), (1, "3819", leve[1])):
        A = V3([.985, .17 * s, 0], [-.17 * s, .985, 0], [0, 0, 1]); H = V3([.985, .12 * s, -.12 * s], [-.17 * s, .696, -.696], [0, .707, .707]); a, h = V3(15.552 * s, 9, 0), V3(23.69 * s, 26.774, -9.898); N = A @ Rx(t) @ A.T
        pose(bras, "noir", a + (0, -32, 0), N @ A, "bras"); pose("3820", "chair", a + N @ (h - a) + (0, -32, 0), N @ H, "main")
    pose("3626b", "chair", (0, -56, 0), nom="tête"); pose("62810", "noir", (0, -56, 0), nom="cheveux")


FACE = COLS("y", "-x")                                                   # pièce ou figurine dont l'avant LDraw regarde vers l'avant de l'éléphant
goujon = lambda m, a, d, c="gris_fonce": m.pose("4274", c, a, COLS(d, "x" if abs(dire(d)[0]) < .5 else "y"), "demi-pion à tenon")


def poste(m):
    """Plancher, siège, volant, manette et pilote."""
    m.sous("avant_poste", "Poste de pilotage", sur="avant_direction")
    for y in (0, 1): goujon(m, (26, y, 9.5), "z")
    m.brique("3010", "noir", 25.5, .5, P0); m.brique("3004", "noir", 25.5, -.5, P0); m.note("Deux demi-pions à tenon dans les yeux du berceau portent le plancher."); m.etape()
    m.brique("3020", "gris_fonce", 26.5, -.5, P0 + 3); m.brique("3623", "gris_fonce", 29.5, -1.5, P0 + 4, 1); zs = (P0 + 5) * PL
    m.pose("4079", "noir", (28.5, .5, zs), FACE, "siège"); m.pose("3829c01", "noir", (30, .5, (P0 + 6) * PL), FACE, "volant"); m.pose("4592", "noir", (30, -1, (P0 + 6) * PL), FACE, "manette"); m.pose("4593", "noir", (30, -1, (P0 + 6) * PL), FACE, "manette"); m.etape()
    figurine(m, T4(FACE, (28.1, .5, zs + 1.04))); m.note("Main droite sur la manette, main gauche sur le volant."); m.etape()


def aile(m, s):
    """Un garde-boue en arc ; ses deux gradins servent de marchepied."""
    m.sous("avant_aile_" + ("g" if s > 0 else "d"), "Garde-boue et marchepied, côté " + ("gauche" if s > 0 else "droit")); y = lambda a, l=1: a if s > 0 else -a - l
    m.pose("62361", "noir", (28, 5 * s, (P0 - 5) * PL), COLS("y" if s > 0 else "-y", "-x" if s > 0 else "x"), "garde-boue")
    for x in (25, 30): m.brique("3024", "noir", x, y(4.5), P0 - 7); m.brique("3024", "noir", x, y(4.5), P0 - 6)
    for x in (26, 29): m.brique("3024", "noir", x, y(4.5), P0 - 6)
    m.note("Les six petites plaques remettent les deux bouts de l'arc à la hauteur du milieu."); m.etape()
    m.brique("3795", "noir", 25, y(3.5, 2), P0 - 5); m.brique("3795", "noir", 26, y(2.5, 2), P0 - 4)
    for x, p, c in ((26, "3069b", "noir"), (28, "2412b", "gris_fonce"), (30, "2412b", "gris_fonce")): m.brique(p, c, x, y(3.5), P0 - 3); m.brique(p, c, x - 1, y(4.5), P0 - 4)
    m.note("La plaque du dessus avance d'un tenon. Les tuiles rainurées sont les deux marches de la porte."); m.etape()


def cabine(m, br):
    """Parois vitrées, phares et toit débordant."""
    m.sous("avant_cabine", "Cabine du pilote", sur=["avant_poste", "avant_aile_g", "avant_aile_d"])
    for s in (1, -1):
        goujon(m, (25.5, 3 * s, 10), "x")
        m.pose("3069b", "noir", (25.9, 3 * s, 10.5), np.stack([dire("z"), dire("y"), dire("x")], 1) @ np.diag([1, -1, 1]), "joint de la colonne")
        y = 2.5 if s > 0 else -3.5; m.brique("87552", "trans", 26, y, P0, 0 if s > 0 else 2); m.brique("87544", "trans", 26, y, P0 + 6, 0 if s > 0 else 2); m.brique("63864", "noir", 28, y, P0, 0, "seuil")
    m.note("Les vitres se posent bord contre bord, le côté plein vers l'extérieur."); m.etape()
    m.brique("3710", "noir", 31, -3.5, P0, 1); m.brique("3623", "noir", 31, .5, P0, 1)
    for y in (-2.5, 1.5): m.brique("4070", "noir", 31, y, P0 + 1, 1, "phare"); m.pose("98138", "trans", (32.2, y + .5, (P0 + 1) * PL + .6), COLS("y", "z"), "phare")
    m.brique("3622", "noir", 31, -1.5, P0 + 1, 1); m.brique("3005", "noir", 31, -.5, P0 + 4); [m.brique("2877", "noir", 31, y, P0 + 4, 1, "calandre") for y in (-2.5, .5)]; m.etape()
    for y in (-2.5, .5): m.brique("87544", "trans", 31, y, P0 + 7, 3)
    m.brique("14716", "noir", 31, -.5, P0 + 7)
    for y in (-3.5, 2.5): m.brique("2453b", "noir", 31, y, P0 + 1, nom="montant")
    m.etape()
    for y in (-3.5, 2.5): m.brique("78329", "noir", 26, y, P0 + 15, nom="linteau")
    for x in (26, 28, 30):
        for y in (-3.5, 1.5): m.brique("87580", "noir", x, y, P0 + 16)
    m.brique("87580", "noir", 30, -1.5, P0 + 16); m.brique("3070b", "noir", 31, .5, P0 + 16); m.etape()
    m.brique("10202", "gris_fonce", 26.5, -4, P0 + 17, nom="toit"); m.brique("69729", "gris_fonce", 26.5, 2, P0 + 17, nom="toit"); m.note("Le toit dépasse d'un demi-tenon devant et sur les côtés."); m.etape(); m.roue("4185a", (26, -1, 17), "z", PHASE - br * 28 / 8, "gris_fonce", "bouton de direction"); m.note("La poulie sert de bouton : elle fait 3,5 tours pour un tour du train."); m.etape()


PHASE = 7.                                                               # calage du pignon de direction sur la couronne


def avant(phi=0., braquage=0., **p):
    m = Modele("avant"); roues(m, braquage); berceau(m); charpente(m); direction(m, braquage); poste(m); aile(m, 1); aile(m, -1); cabine(m, braquage); fixation(m); return m


if __name__ == "__main__":
    from controle import *; import rendu
    b = float(sys.argv[1]) if len(sys.argv) > 1 else 0.; m = avant(0., b); rapport(m, 30); montage(m); rendu.planche(m.P, DON + "/brouillons/avant/avant.png", vues=((-60, 20), (-90, 0), (0, 0), (150, 20)), larg=900, haut=900)

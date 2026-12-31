"""La tour tournante de la grue Titan jaune : une traverse posée sur la butée du mât porte tout, deux murs de tôle descendent autour du mât jusqu'à la sole, deux baies en ogive le laissent voir.
Dessinée à azimut 0, x vers la flèche ; l'assembleur la tourne. Couches : |y| = 4 murs, |y| = 3 poteaux et nœuds, |y| = 5 nervures ; x = 4 et x = -4 façades avant et arrière.
Chaque mur se monte à plat sur la table avec sa moitié d'ogive, puis s'enfile par le côté sur les pions de la sole, de la traverse et de la façade. À l'arrière, au-dessus de l'ogive, c'est la salle des machines qui ferme la tour."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cotes import *
PLAN_YZ = base("y", "z")                                                 # pièce debout dans une façade : x LDraw suivant y, z LDraw vers le haut, face lisse vers l'avant
ZCAD, ZOG, ZNO = 51., 62., 58.                                           # cadre bas de la baie ; coin haut des demi-ogives ; centre des nœuds
PANNEAUX, REGLES = (65., 68., 71.), (63., 73.)                           # façade avant : centres des trois panneaux 3 x 7, règles qui les bordent
RACCORDS = (64, 65, 68, 69, 72)                                          # rangs des pions entre la façade avant et les murs
COLONNES = {-4: ((50, 13), (63, 7)), -3: ((44, 15), (59, 11)), 3: ((44, 13), (57, 9)), 4: ((50, 13),)}      # x : (premier trou, longueur) ; jamais deux joints voisins à la même hauteur
RANGS7, RANGS9 = range(66, 70), range(70, 76)                            # rangs couchés du haut : de x = -2 à 4, puis sur toute la profondeur
POTEAUX = {-4: (68, 9), -3: (68, 9), 3: (64, 13), 2: (68, 9)}            # |y| = 3 ; dernier trou à z = 76, pour la flèche
LIENS = {-4: (68, 69, 71, 75), -3: (68, 70, 71, 73, 74, 75), 3: (64, 65, 66, 67, 69, 70, 71, 73, 74, 75), 2: (68, 72, 75)}      # pions entre poteaux et mur ; z = 72 reste libre derrière pour la salle des machines
NERVURES = [(56, -4, 9, (-4, -3, -2, 2, 3, 4)), (62, -4, 9, (-4, -3, 3, 4)), (72, 0, 5, (0, 3))]                 # z, premier x, longueur, x des pions
NERVURE_G, NERVURE_BAS = (53, -3, 7, (-3, -2, -1, 1, 2, 3)), (47, -3, 7, (-3, 3))      # la première à gauche seulement : à droite, la commande d'orientation prend sa place


def traverse(m):
    """Bloc central sur la butée, pris dans un cadre ; un second cadre au-dessus double le premier et laisse la place de la bague. Quatre pions par mur."""
    m.sous("tour_traverse", "Traverse de la tour", sur="butee"); m.pose("39793", "jaune", (0, 0, ZTR), rot("z", 90), "bloc central")
    for s in (1, -1): m.poutre(3, (-1, s * 2, ZTR), "x", "y", "jaune", "cale"); [m.pion("3", (x, s * 2, ZTR), "y") for x in (1, -1)]
    m.pose("64179", "jaune", (0, 0, ZTR), np.eye(3), "cadre porteur"); m.note("Cette pièce porte toute la partie tournante. Montez-la sur la table : le bloc et ses deux cales entrent dans le cadre, et les quatre pions longs traversent le tout."); m.etape()
    [m.pion("2", (x, y, ZTR + .5), "z") for x in (2, -2) for y in (3, -3)]; m.pose("64179", "jaune", (0, 0, ZTR + 1), np.eye(3), "cadre porteur"); m.bague((0, 0, ZTR + 1), "z", c="gris")
    m.note("Le second cadre double le premier. Enfilez la traverse sur l'axe du pivot, jusqu'à la poulie, puis la bague par le dessus : l'axe doit la dépasser."); m.etape()
    for s in (1, -1): m.pion("2", (0, s * 3.5, ZTR), "y"); [m.pion("2", (x, s * 3.5, ZTR + 1), "y") for x in (-1, 0, 1)]


def facade(m):
    """Haut de la façade avant : trois panneaux et deux règles, accrochés à la traverse par quatre pions longs."""
    m.sous("tour_facades", "Haut de la façade avant", sur="tour_traverse")
    for z in (ZTR, ZTR + 1): m.poutre(5, (3, -2, z), "y", "x", "jaune", "cale"); [m.pion("3", (3, y, z), "x") for y in (2, -2)]
    m.etape()
    for z in PANNEAUX: m.pose("71709", "jaune", (4, 0, z), PLAN_YZ, "tôle"); [m.pion("2", (4, y, z - 1.5), "z") for y in (1, -1)]
    [m.pion("2", (4, y, REGLES[1] - .5), "z") for y in (1, -1)]; [m.pose("2391", "jaune", (4, 0, z), np.eye(3), "règle") for z in REGLES]
    m.note("Assemblez d'abord les trois panneaux et les deux règles à plat, avec les huit pions dans leurs tranches. Les poutres à trous croisés se posent trous des bouts vers les panneaux."); m.etape()
    for z in RACCORDS: [m.pion("2", (4, s * 3.5, z), "y") for s in (1, -1)]
    m.note("Ces pions attendent les murs."); m.etape(); [m.poutre(3, (4, s * 4, 63), "z", "y", "jaune", "mur") for s in (1, -1)]; m.note("Deux petites poutres, une de chaque côté, sur les quatre pions du bas : elles compléteront le bord avant des murs.")


def baie(m, f):
    """Bas d'une baie : un cadre, qui donne les deux traverses, et un V fait de deux coudes de 22,5 degrés et de deux axes. f : +1 devant, -1 derrière."""
    m.pose("64179", "jaune", (f * 4, 0, ZCAD), base("z", "y"), "cadre de baie")
    for s in (1, -1):
        v = np.array([0, -s, 0.]); a = np.array([f * 4, s * 2, 47.]); d = rot("x", -s * 22.5) @ dire("-z"); m.pion("ap", a + [0, 0, 1.5], "-z"); m.pose("32016", "jaune", a, np.stack([np.cross(dire("-z"), v), dire("-z"), v], 1), "coude"); m.axe(3, a + d / 2, d, "jaune", "branche du V")
        [m.pion("2", (f * 4, s * 3.5, ZCAD + k), "y") for k in (-1, 1)]


def mur(m, s):
    """Un mur monté à plat, de l'intérieur vers l'extérieur : poteaux et nœuds, demi-ogives, tôles, nervures. s : +1 à gauche, -1 à droite (le côté de la commande, avec sa fenêtre et les deux cadres de baie)."""
    P = lambda x, y, z: m.pion("2", (x, s * y, z), "y"); T = lambda x, z, n: m.poutre(n, (x, s * 4, z), "z", "y", "jaune", "mur")
    m.sous("tour_gauche" if s > 0 else "tour_droit", "Mur gauche" if s > 0 else "Mur droit")
    for X in ((-4, -3), (3,), (2,)):
        for x in X: z, n = POTEAUX[x]; m.poutre(n, (x, s * 3, z), "z", "y", "jaune", "poteau"); [P(x, 3.5, k) for k in LIENS[x]]
        m.note({-4: "Le mur se monte à plat, face extérieure vers vous. Le dernier trou des poteaux, en haut, attend la flèche ; le cinquième trou de ces deux-là reste vide pour la salle des machines.", 3: "Ce poteau descend quatre trous plus bas que les autres.", 2: "Le trou vide du sommet doit s'aligner avec celui des trois autres poteaux."}[X[0]]); m.etape()
    for f in (1, -1):                                                    # nœud : poutre à trous croisés, qui prend l'ogive d'un côté et le mur de l'autre
        m.pose("2391", "jaune", (f * 3, s * 3, ZNO), base("x", "z"), "nœud"); [m.pion("2", (f * 3.5, s * 3, ZNO + k), "x") for k in (-2, 0, 2)]; [P(f * 3, 3.5, ZNO + k) for k in (-3, -1, 1, 3) if f < 0 or k != -1]; m.pose("3916", "jaune", (f * 4, s * 3, ZOG), base((0, -s, 0), "-z"), "demi-ogive")
        m.note("La poutre à trous croisés tient la demi-ogive par la façade et le mur par le côté." if f > 0 else "La même chose, en miroir."); m.etape()
    for L in COLONNES.items(): [T(L[0], *a) for a in L[1]]
    m.pose("64782", "jaune", (0, s * 4, 60), base((0, 0, s), "x"), "tôle")
    if s > 0: T(-2, 44, 11); T(2, 44, 11); m.pose("15458", "jaune", (0, 4, 49), base("z", "x"), "tôle")
    m.note("Les poutres debout. Entre le grand panneau et le bas du mur, une fenêtre reste ouverte : la commande d'orientation y passera." if s < 0 else "Les poutres debout et les deux panneaux. Les joints ne sont jamais face à face."); m.etape()
    [m.poutre(7, (-2, s * 4, z), "x", "y", "jaune", "mur") for z in RANGS7]; [m.poutre(9, (-4, s * 4, z), "x", "y", "jaune", "mur") for z in RANGS9]; m.note("Dix poutres couchées, quatre de 7 puis six de 9 : c'est la partie qui porte la flèche. Enfoncez bien tous les pions."); m.etape()
    for a in NERVURES[:2]: nervure(m, s, *a)
    m.note("Les nervures se voient sur la vraie grue. Ici, elles tiennent aussi le grand panneau et les poutres debout."); m.etape(); nervure(m, s, *NERVURES[2])
    if s > 0: nervure(m, s, *NERVURE_G)
    m.etape()


def nervure(m, s, z, x, n, X): [m.pion("2", (k, s * 4.5, z), "y") for k in X]; m.poutre(n, (x, s * 5, z), "x", "y", "jaune", "nervure")


def murs(m):
    """Les deux murs, puis leur mise en place."""
    mur(m, -1)
    for f in (1, -1): baie(m, f); m.note("Un cadre de baie, avec son V de renfort, sur le bord du mur droit. Il attend l'autre mur." if f > 0 else "Le même à l'arrière."); m.etape()
    mur(m, 1); m.sous("tour_murs", "Mise en place des murs", sur=["sole", "tour_traverse", "tour_facades", "tour_droit", "tour_gauche"])
    for x, z, n in ((-2, 44, 11), (2, 45, 5)): m.poutre(n, (x, -4, z), "z", "y", "jaune", "mur")
    m.note("À droite, enfilez d'abord ces deux poutres sur les pions de la sole. Présentez ensuite le mur droit un tenon à l'écart et poussez-le d'un bloc sur les pions de la sole, de la traverse et de la façade. Fermez avec le mur gauche, qui prend aussi les deux cadres de baie."); m.etape()
    for s in (1, -1): nervure(m, s, *NERVURE_BAS)


def cabine(m):
    """Cabine du grutier : un cadre gris boulonné sur la façade, un plancher et un toit pris sur ses barres, un dessous rétréci, des vitres, un siège et un pupitre."""
    m.sous("tour_cabine", "Cabine du grutier", sur="tour_facades"); G, F, V = "gris", "gris_fonce", "trans_noir"; b = lambda p, c, x, y, k, r=0, nom="": m.brique(p, c, x, y, 64.5 / PL + k, r, nom)
    m.pose("64179", G, (5, 0, 67), PLAN_YZ, "cadre de la cabine"); [m.pion("2", (4.5, y, z), "x") for y in (2, -2) for z in (64, 70)]; [m.pose("4274", G, (5, y, z), base("z", "x"), "demi-pion à tenon") for z in (64.5, 70.5) for y in (-1, 0, 1)]
    m.note("Le cadre gris se fixe sur les panneaux de la façade. Six demi-pions, tenon vers le haut, attendent le plancher et le toit."); m.etape()
    b("11212", G, 4.5, -1.5, 0, 0, "plancher"); b("3660b", G, 5.5, .5, 1, 0, "dessous rétréci"); b("3660b", G, 5.5, -2.5, 1, 2, "dessous rétréci"); b("3665b", G, 6.5, -.5, 1, 1, "dessous rétréci"); m.etape()
    b("11212", F, 5.5, -2.5, 4); b("3021", F, 5.5, .5, 4); m.pose("4079", "rouge", (6.5, -.5, 66.9), base("y", "-x"), "siège"); b("54200", G, 5.5, .5, 5, 0, "pupitre"); [m.pose(p, c, (7, 1, 66.9), nom="manette") for p, c in (("4592", G), ("4593", "noir"))]; m.etape()
    for y, r in ((1.5, 0), (-2.5, 2)): b("87544", V, 5.5, y, 5, r, "vitre")
    [b("87544", V, 7.5, y, 5, 1, "vitre") for y in (-2.5, .5)]; b("14716", G, 7.5, -.5, 5, 0, "montant"); m.etape()
    b("78329", G, 7.5, -2.5, 14, 1); [b("3023b", G, 5.5, y, 14) for y in (1.5, -2.5)]; [b("87079", F, 4.5, y, 15, 0, "toit") for y in (-2.5, .5)]; b("2431", F, 4.5, -.5, 15, 0, "toit"); m.note("Le toit se pose sur les vitres et sur les trois demi-pions du haut : il ferme la cabine et la bloque sur son cadre.")


def tour(azimut=0., avance=.5, crochet=.5): m = Modele("tour"); traverse(m); facade(m); murs(m); cabine(m); return m


if __name__ == "__main__":
    from controle import montage, rapport; import rendu
    m = tour(); rapport(m, 20); montage(m); M, G = masse(m.P); print(f"  {M:.0f} g, centre {G.round(1)}"); rendu.planche(m.P, DON + "/vues/grue_tour_seule.png", vues=((0, 0), (-35, 12), (-90, 0), (145, 12)), larg=600, haut=1100)

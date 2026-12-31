"""La flèche de la grue Titan jaune : deux fermes en treillis de 120 tenons reliées par des cadres, plate au-dessus de la tour puis en pente vers les deux bouts, avec son contrepoids à l'arrière et la poulie de renvoi du chariot à l'avant.
Dessinée à azimut 0, x vers l'avant ; l'assembleur la tourne. Couches : |y| = 2 bord des cadres, |y| = 3 barres et cales, |y| = 4 membrures, |y| = 5 éclisses, passerelles et nervures du bac.
Trois tronçons se montent à plat sur la table, puis coulissent l'un vers l'autre : les cadres 79767 qui dépassent de leur tronçon servent de guides, et la réunion pose les barres et les éclisses à cheval sur les coupures.
Un trou est désigné par (« b », x) sur la membrure basse, (« p », x) sur la partie plate du haut, (« av » ou « ar », rang) sur les pentes."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cotes import *
RIVET, TERRE, PLANCHER = "noir", "beige_fonce", "beige_fonce"            # pions ; bac du contrepoids ; planchers
CO, AR, FE, BO, RE = "fleche_fermes", "fleche_arriere", "fleche_avant", "fleche_contrepoids", "fleche_reunion"
SENS = dict(av=1, ar=-1)

# --- membrures : (plan, premier trou, longueur) par tronçon. Coupures : x = 34,5 et -23,5 en bas, rangs 25,5 et 12,5 en haut
MEMBRURES = {CO: [("b", -23, 15), ("b", -8, 15), ("b", 7, 13), ("b", 20, 15), ("p", -5, 9), ("av", 0, 11), ("av", 11, 15), ("ar", 0, 13)],
             FE: [("b", 35, 13), ("b", 48, 11), ("b", 59, 13), ("av", 26, 15), ("av", 41, 13), ("av", 54, 15)],
             AR: [("b", -49, 11), ("b", -38, 15), ("ar", 13, 15), ("ar", 28, 15)]}
# --- cadres entre les fermes : (pièce, plan, centre). 79767 : 15 x 5 à treillis ; 64179 : 7 x 5
CADRES_F = {CO: [("79767", "b", -11), ("79767", "b", 4), ("79767", "b", 19), ("79767", "b", 34), ("64179", "p", 0), ("79767", "av", 7), ("79767", "av", 22), ("79767", "ar", 7)],
            FE: [("79767", "b", 49), ("64179", "b", 60), ("64179", "b", 67), ("79767", "av", 37), ("79767", "av", 52), ("64179", "av", 63)],
            AR: [("79767", "b", -26), ("64179", "b", -37), ("79767", "ar", 22), ("64179", "ar", 33)]}
TROUS_CADRE = {"79767": (-7, -6, 0, 6, 7), "64179": (-2, 0, 2)}          # trous d'axe y, comptés depuis le centre
# --- cales et éclisses intérieures, en |y| = 3 : (plan, premier trou, longueur, trous chevillés)
CALES = {CO: [("b", -18, 2, (-18, -17)), ("b", -11, 5, (-11, -10, -8, -7)), ("b", 5, 5, (5, 6, 7, 9)), ("b", 12, 2, (12, 13)), ("b", 19, 3, (19, 20, 21)), ("b", 26, 3, (26, 27, 28)), ("p", -2, 5, (-2, 2)), ("av", 1, 2, (1, 2)), ("ar", 1, 2, (1, 2))],
         FE: [("b", 41, 3, (42, 43)), ("b", 47, 3, (47, 48, 49)), ("b", 54, 2, (54, 55)), ("b", 58, 2, (58, 59)), ("b", 69, 2, (69, 70)), ("av", 31, 2, (31, 32)), ("av", 45, 2, (45, 46)), ("av", 59, 3, (59, 61))],
         AR: [("b", -33, 2, (-33, -32)), ("b", -36, 2, (-36, -35)), ("ar", 31, 3, (31, 33))],
         RE: [("b", 33, 3, (33, 34, 35))]}
GUIDES_F = {CO: "Deux d'entre eux dépassent vers l'avant et un vers l'arrière : ils guideront les tronçons voisins.", FE: "Aucun ne dépasse vers l'arrière.", AR: "Celui du bas dépasse vers l'avant : il guidera la réunion."}
CALE_D = ("b", -2, 2, (-2, -1))                                          # ferme droite seulement : à gauche, la diagonale centrale prend cette place
# --- éclisses extérieures, en |y| = 5
ECLISSES = {CO: [("av", 8, 5, (10, 11, 12))], FE: [("av", 38, 5, (39, 40, 41)), ("av", 51, 5, (51, 53, 54, 55))], AR: [("b", -41, 5, (-40, -38, -37)), ("ar", 26, 5, (26, 27, 30))],
            RE: [("b", -26, 5, (-26, -25, -23, -22)), ("av", 23, 5, (24, 25, 26, 27)), ("ar", 11, 5, (11, 12, 13, 15))]}
DEHORS = {("av", 0), ("ar", 0), ("ar", 28)}                              # trous où le pion de 3 prend la couche 5 plutôt que le cadre
SANS_CADRE = {("b", -19), ("av", 29)}                                    # trous d'un cadre guide laissés vides : leur barre est chevillée avant que le cadre n'arrive
A_CHEVAL = {("av", 28), ("ar", 14)}                                      # barres posées à la réunion, désignées par leur trou du haut
FUT, PORTIQUES = (4., -6.), 83.                                          # les deux cadres debout contre la torsion : montants du centre, hauteur
PASSAGE = {CO: [(-21, -16, -12), (-9, -6, -1), (3, 5, 14), (15, 18, 24), (27, 29, 35)], FE: [(39, 44, 48), (51, 54, 61)], AR: [(-33, -31, -25)]}      # passerelle centrale : premier tenon de chaque planche de 12, puis ses deux traverses, sur les trous verticaux des cadres
ZGARDE = 78.                                                             # trous des briques des passerelles latérales
BAC, ZBAC, SUSPENTES = -45., 72., (-47., -45., -43.)                     # contrepoids : centre et hauteur du fond, places des nervures
RANGS = {73: (-47, -43), 74: (-45, -43), 75: (-47, -45), 76: (-47, -45, -43), 77: (-47, -43), 78: (-45, -43), 79: (-47, -45), 80: (-47, -43), 81: (-47, -45)}      # rangs de tôle du bac et leurs pions ; le rang 76 est la membrure
ZCOUV, XBOUT = 81., 70.                                                  # couvercle ; poulie de bout


def lieu(k):
    """Un trou → (x, z)."""
    p, r = k; return (r, ZF) if p == "b" else (r, ZH) if p == "p" else haut(r, SENS[p])


def sens(p): return dire("x") if p in "bp" else pente(SENS[p])


def barres(s):
    """Toutes les barres d'une ferme : (trou du haut, trou du bas, longueur). s : +1 à gauche, -1 à droite."""
    h, b = DIAGONALE_C[s < 0]; return [((p, r), ("b", x), L) for p, T in (("av", MONTANTS_AV + DIAGONALES_AV), ("ar", MONTANTS_AR + DIAGONALES_AR)) for r, x, L in T] + [(("p", h), ("b", b), 13)]


def troncon(k):
    """Tronçon d'une barre, d'après son trou du haut."""
    p, r = k; return RE if k in A_CHEVAL else FE if p == "av" and r > 25 else AR if p == "ar" and r > 12 else CO


def table(s):
    """Couches occupées autour de chaque trou d'une ferme : c'est elle qui choisit la longueur et la place des pions."""
    C = {}; met = lambda p, a, n, c: [C.setdefault((p, a + i), set()).add(c) for i in range(n)]
    for L in MEMBRURES.values(): [met(p, a, n, 4) for p, a, n in L]
    for L in CALES.values(): [met(p, a, n, 3) for p, a, n, _ in L]
    for L in ECLISSES.values(): [met(p, a, n, 5) for p, a, n, _ in L]
    for L in CADRES_F.values(): [met(p, c + t, 1, 2) for q, p, c in L for t in TROUS_CADRE[q] if (p, c + t) not in SANS_CADRE]
    if s < 0: met(*CALE_D[:3], 3)
    [met(p, r, 1, 3) for h, b, _ in barres(s) for p, r in (h, b)]; met("p", -5, 9, 5); [met(p, 0, 1, 5) for p in SENS]; return C


class Ferme:
    """Une des deux fermes : pose les pièces d'après leur trou, et choisit les pions d'après la table."""
    def __init__(f, m, s): f.m, f.s, f.C, f.pris = m, s, table(s), set()
    def en(f, k, y): x, z = lieu(k); return np.array([x, f.s * y, z])
    def poutre(f, k, n, y, nom): f.m.poutre(n, f.en(k, y), sens(k[0]), "y", "jaune", nom)
    def pion(f, *K):
        """Cheville des trous : pion de 3 du cadre à la membrure ou de la barre à l'éclisse, pion de 2 sinon."""
        for k in K:
            if k in f.pris: continue
            c = f.C[k]; f.pris.add(k); trois = 3 in c and (2 in c or 5 in c); f.m.pion("3" if trois else "2", f.en(k, (4 if 5 in c and (k in DEHORS or 2 not in c) else 3) if trois else (3.5 if 3 in c else 4.5)), "y", RIVET)
    def barre(f, h, b, L): a, u = f.en(b, 3), f.en(h, 3); f.m.poutre(min(n for n in POUTRE if n >= L + 1), a, u - a, "y", "jaune", "montant" if abs(u[0] - a[0]) < 1.6 else "diagonale")
    def membrures(f, t): [f.poutre((p, a), n, 4, "membrure") for p, a, n in MEMBRURES[t]]
    def cales(f, L): [(f.poutre((p, a), n, 3, "cale" if n < 3 else "éclisse"), f.pion(*[(p, r) for r in R])) for p, a, n, R in L]
    def eclisses(f, L): [(f.poutre((p, a), n, 5, "éclisse"), f.pion(*[(p, r) for r in R])) for p, a, n, R in L]


def cadre(m, p, plan, c): x, z = lieu((plan, c)); m.pose(p, "jaune", (x, 0, z), base("y", sens(plan)), "cadre")


def passage(m, t):
    """Passerelle centrale : planches de 12 posées sur des traverses, elles-mêmes sur les demi-pions à tenon des cadres."""
    for x0, *X in PASSAGE[t]:
        for x in X: [m.pose("4274", "gris", (x, s * 2, ZF + .5), base("z", "x"), "demi-pion à tenon") for s in (1, -1)]; m.brique("78329", "jaune", x - .5, -2.5, (ZF + .5) / PL, 1, "traverse")
        m.brique("60479", PLANCHER, x0 - .5, -.5, (ZF + .5) / PL + 1, 0, "planche"); m.etape()


def portiques(m):
    """Deux cadres debout au droit de la tour : ils empêchent la flèche de se tordre et laissent passer la passerelle."""
    for x in FUT: m.pose("64179", "jaune", (x, 0, PORTIQUES), base("y", "z"), "portique"); [m.pion("2", (x, s * 2.5, PORTIQUES + k), "y") for s in (1, -1) for k in (-2, 0, 2)]


def attentes(m, s):
    """Sur la ferme : pions à collerette pour les poteaux de la tour, butée arrière du chariot, garde-corps du sommet, passerelle latérale."""
    P = lambda t, x, y, z: m.pion(t, (x, s * y, z), "y", RIVET)
    for x in XPOTEAU: m.pion("3b", (x, s * YF, ZF), "-y" if s > 0 else "y", "noir", "attente de la tour")
    m.note("Les quatre pions à collerette relieront la flèche à la tour : laissez-les tirés d'un tenon vers l'extérieur tant qu'elle n'est pas posée. L'équerre arrête le chariot à l'arrière.")
    m.pose("32140", "jaune", (4, s * 4, ZF + 4), base("x", "-z"), "butée arrière"); [P("2", 4, 3.5, ZF + k) for k in (1, 2)]; m.etape()
    for x in (-6, -13): support(m, s, x)
    m.pose("3703", "jaune", (-13, s * 5, ZGARDE + .5), np.eye(3), "passerelle latérale"); [P("3", x, 4, ZGARDE) for x in (-6, -13)]; [m.brique("30055", "jaune", x, s * 5 - .5, (ZGARDE + .5) / PL, 0, "garde-corps") for x in (-21, -17, -13, -9)]; m.note("Sous cette passerelle, deux trous de la membrure restent vides : la salle des machines s'y accrochera."); m.etape()
    [m.brique("30055", "jaune", x, s * 5 - .5, (ZH + .5) / PL, 0, "garde-corps") for x in (-7, -3, 1)]; m.etape()


def support(m, s, x): m.poutre(2, (x, s * 4, ZF + 1), "z", "y", "jaune", "support"); m.pion("2", (x, s * 3.5, ZF + 1), "y", RIVET)


def bout(m):
    """Bout avant : attache fixe du levage, cage de la poulie de renvoi, réglable de deux tenons, et petit balcon."""
    X = XBOUT; m.poutre(5, (X - 2, -2, ZF + 1), "y", "z", "jaune", "attache du levage"); [m.pion("2", (X - 2, y, ZF + .5), "z") for y in (2, -2)]; m.pion("3", (X - 2, 0, ZF), "z", RIVET, "attache du levage"); m.note("La ficelle de levage se nouera au bout du pion qui pend."); m.etape()
    m.fine(5, (X, -2, ZF + .75), "y", "z", "gris_fonce", "tête de cage"); [m.axe(4, (X, y, ZF - 3), "z", "noir", "montant de cage") for y in (2, -2)]; m.pose("99773", "gris_fonce", (X, 0, ZCO + .5), base("y", "x"), "palier"); m.axe(2, (X, 0, ZCO - 1), "z", "noir", "axe de la poulie"); m.roue("4185a", (X, 0, ZCO), "z", 0, "gris", "poulie de bout")
    m.pose("99773", "gris_fonce", (X, 0, ZCO - .5), base("y", "x"), "palier"); [m.bague((X, y, ZCO - 1), "z", True, "gris") for y in (2, -2)]
    m.note("La poulie doit tourner librement entre ses deux plaques. Si la ficelle du chariot prend du mou, passez l'axe de la poulie dans le trou de la pointe, deux tenons plus loin, et descendez-le d'un à deux millimètres pour qu'il ne touche pas le balcon."); m.etape()
    m.poutre(7, (X + 1, -3, ZF), "y", "x", "jaune", "traverse de bout"); m.brique("2730", "jaune", X + 1.5, -5, (ZF - .7) / PL, 1, "bout de la flèche"); [m.pion("3", (X + 1, y, ZF), "x", RIVET) for y in (1, -1)]
    m.brique("3832", PLANCHER, X + 1.5, -5, (ZF + .5) / PL, 1, "plancher du balcon"); [m.brique("30055", "jaune", X + 2.5, y, (ZF + .5) / PL + 1, 1, "garde-corps") for y in (-4, 0)]; m.etape()


def contrepoids(m):
    """Bac suspendu à la membrure basse : fond, six suspentes, rangs de tôle, nervures ; briques lestées dedans et couvercle à charnière dessus."""
    m.sous(BO, "Contrepoids", sur=AR); P = lambda t, x, y, z: m.pion(t, (x, y, z), "y", RIVET)
    for s in (1, -1): m.pose("32526", "jaune", (-47, s * 3, ZF), base("x", "-z"), "suspente en équerre"); m.poutre(5, (-43, s * 3, ZBAC), "z", "y", "jaune", "suspente")
    m.pose("64179", "jaune", (BAC, 0, ZBAC), base("y", "x"), "fond"); m.etape()
    for s in (1, -1): m.poutre(7, (BAC - 3, s * 4, ZBAC), "x", "y", TERRE, "tôle"); [P("3", x, s * 3, ZBAC) for x in SUSPENTES]
    m.poutre(7, (BAC - 4, -3, ZBAC), "y", "x", TERRE, "tôle"); [m.pion("2", (BAC - 3.5, y, ZBAC), "x", RIVET) for y in (1, -1)]; m.etape()
    for s in (1, -1):
        for z in sorted(set(RANGS) - {76}): m.poutre(9 if z == ZCOUV else 7, (BAC - (4 if z == ZCOUV else 3), s * 4, z), "x", "y", TERRE, "tôle")
        m.etape(); [m.poutre(9, (x, s * 5, 73), "z", "y", TERRE, "nervure") for x in SUSPENTES]; m.etape()
        for z, X in RANGS.items():
            if z == 77: m.etape()
            [P(*(("3", x, s * 4, z) if z <= ZF and x != -45 else ("2", x, s * 4.5, z))) for x in X]
        m.etape()
    for x in (-48, -46, -44): [m.pose("4274", "gris", (x, y, ZBAC + .5), base("z", "x"), "demi-pion à tenon") for y in (2, -2)]
    m.etape()
    for k in range(CONTREPOIDS[1]): m.brique("73090b", "noir", BAC - 3.5, (.5, -2.5)[k % 2], (ZBAC + .5) / PL + 6 * (k // 2), 0, "brique lestée")
    m.note("Commencez avec quatre briques lestées ; il y a la place pour deux de plus si l'avant pèse trop, charge au bout. Chargez-les par le haut, en dernier, quand la flèche est posée sur la tour."); m.etape(); m.pose("71709", "jaune", (-46, 0, ZCOUV), np.eye(3), "couvercle")
    for s in (1, -1): m.poutre(7, (-49, s * 2, ZCOUV), "x", "y", "jaune", "bord du couvercle"); [m.pion("2", (x, s * 1.5, ZCOUV), "y") for x in (-47, -45)]
    m.etape()
    for s in (1, -1): m.pion("3l", (-49, s * 3, ZCOUV), "y", nom="charnière"); m.pion("3", (-43, s * 3, ZCOUV), "y", nom="verrou")
    m.note("Les pions beiges tournent, ce sont les charnières. Les deux autres verrouillent le couvercle : tirez-les pour l'ouvrir.")


def fermes(m, t, F):
    """Un tronçon : la ferme gauche à plat, les cadres enfoncés sur ses pions, puis la ferme droite par-dessus."""
    for f in F:
        B = sorted([b for b in barres(f.s) if troncon(b[0]) == t], key=lambda b: b[1][1]); f.membrures(t)
        m.note("La ferme gauche se monte à plat, sa face intérieure vers vous. Repérez bien la longueur de chaque poutre : les joints du haut et du bas ne tombent jamais face à face." if f.s > 0 else "La ferme droite est le miroir de la gauche. Le plus simple est de la monter à plat à côté, puis de l'enfoncer d'un seul bloc sur les pions des cadres."); m.etape("Les barres vont sur la face intérieure. Le bout qui dépasse est toujours en haut." if f.s > 0 and t != CO else None)
        if t == CO: m.pose("3895", "jaune", (-1, f.s * 5, ZH + .5), np.eye(3), "brique du garde-corps"); f.pion(("p", -4), ("p", 0), ("p", 3 if f.s < 0 else -5)); m.etape()
        for k in np.array_split(np.arange(len(B)), math.ceil(len(B) / 4)):
            for h, b, L in [B[i] for i in k]: f.barre(h, b, L); f.pion(h, b)
            m.etape()
        K = CALES[t] + ([CALE_D] if t == CO and f.s < 0 else [])
        if f.s > 0: m.note("Les pions de 3 dépassent d'un tenon vers l'intérieur : ils attendent les cadres.")
        for i in range(0, len(K), 3): f.cales(K[i:i + 3]); m.etape()
        f.eclisses(ECLISSES[t])
        if t == FE: a, h = np.array(lieu(("b", 67))), np.array(lieu(("av", 65))); x, z = a + 2 * unit(h - a); m.pion("3b", (x, f.s * 3, z), "-y" if f.s > 0 else "y", "noir", "butée avant"); m.note("Le pion à collerette va dans le troisième trou de la dernière barre, collerette dehors : il arrête les galets du chariot.")
        m.etape()
        if t == CO: attentes(m, f.s)
        if f.s > 0:
            m.note("Enfoncez les cadres sur les pions qui dépassent. " + GUIDES_F[t]); n = 4 if t == CO else 6
            for i in range(0, len(CADRES_F[t]), n): [cadre(m, *c) for c in CADRES_F[t][i:i + n]]; m.etape()
            if t == CO: portiques(m); m.etape()
            passage(m, t)


def reunion(m, F):
    """Les trois tronçons coulissent l'un vers l'autre ; barres à cheval, éclisses, et dernier appui des passerelles latérales."""
    m.sous(RE, "Réunion des trois tronçons", sur=[CO, FE, AR])
    for f in F:
        for h, b, L in barres(f.s):
            if h in A_CHEVAL: f.barre(h, b, L); f.pion(h, b)
        f.cales(CALES[RE]); f.pion(("b", 41))
        if f.s > 0: m.note("Faites coulisser les tronçons avant et arrière contre celui du centre : les cadres qui dépassent passent entre les deux fermes. Glissez ensuite les deux barres par le haut, puis chevillez de l'extérieur.")
        m.etape(); f.eclisses(ECLISSES[RE][:2]); m.etape(); f.eclisses(ECLISSES[RE][2:]); support(m, f.s, -20); m.pion("3", (-20, f.s * 4, ZGARDE), "y", RIVET); m.etape()


def fleche(azimut=0., avance=.5, crochet=.5):
    """La flèche entière ; les trois réglages ne la changent pas."""
    m = Modele("fleche"); F = [Ferme(m, s) for s in (1, -1)]
    for t, nom in ((CO, "Flèche : tronçon du centre"), (FE, "Flèche : tronçon avant"), (AR, "Flèche : tronçon arrière")):
        m.sous(t, nom); fermes(m, t, F)
        if t == FE: bout(m)
    contrepoids(m); reunion(m, F); m.infos = {}; return m


if __name__ == "__main__":
    from assemble import hors_reserve
    from controle import montage, rapport
    import rendu
    m = fleche(); rapport(m, 25); hors_reserve(m, "fleche"); montage(m); print("masse %.0f g, centre %s" % (lambda r: (r[0], r[1].round(1)))(masse(m.P)))
    rendu.planche(m.P, DON + "/brouillons/grue_fleche/f.png", vues=((-90, 0), (-55, 22)), larg=1600, haut=600)

"""La peau de bois du tronc : ossature en arceaux, dos bombé, flancs, croupe, poitrail, ventre et queue.
Tout tient au caisson par quatre piliers (z = 28 à 31), par l'arceau de ventre (z = 19) et par le cadre d'about arrière (z = 30).
Couche |y| = 9 : au milieu les cadres A et B avec les poteaux des balcons, à l'arrière et à l'avant des cerceaux coudés à 53,13 degrés (triangle 3-4-5).
Le toit est bâti en pièces à tenons, sur un réseau dont les dessus tombent sur des multiples de 0,4 : la plateforme arrive à z = 34,0 (85 plaques)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modele import *
XA, XB = 5., 13.                                                         # centres des cadres A et B dans la couche |y| = 9
ARC, POT = (4., 14.), (4., 14.)                                         # arceaux du dos ; poteaux des balcons pris dans les cadres (celui de x = 9 est une longue poutre)
PLI_AR, PLI_AV = np.array([-6., 9.]), np.array([19., 9.])               # là où les cerceaux tournent, vus de dessus
D_AR, D_AV = np.array([-.6, -.8]), np.array([.6, -.8])                  # direction des pans coupés
FL = np.stack([dire("x"), dire("z"), dire("-y")], 1)                    # cadre debout dans un flanc
Z = dire("z")


def fin(m, note=None):
    """Clôt l'étape en cours, avec sa note."""
    if note: m.note(note)
    m.etape()


def coude(m, p, n, bout, pli, vers, z, c="noir", nom="cerceau"):
    """Poutre coudée à plat (trous verticaux) : grande branche de n trous de « bout » à « pli », petite branche dans le sens « vers »."""
    h = unit(np.array([*(pli - bout), 0.])); X = (dire(vers) - .6 * h) / .8; return m.pose(p, c, (*bout, z), np.stack([X, h, np.cross(X, h)], 1), nom)


def oeil(m, a, n, haut=1, c="noir"):
    """Pion à œil planté dans un cerceau (celui du dessus, ou du dessous si haut = -1) : son trou regarde dans la direction n et reçoit un demi-pion à tenon."""
    n = unit(n); m.pose("15100", c, a, np.stack([Z * haut, np.cross(n, Z * haut), n], 1), "attache de peau"); m.pose("4274", "gris_fonce", np.asarray(a, float) + .5 * n, base(n, Z), "bouton de peau")


def flanc_milieu(m, s):
    """Le mur du milieu, couche |y| = 9 : cadres A et B, poteaux des balcons en x = 4, 9 et 14 dont les cinq trous z = 22 à 26 restent libres."""
    n = "gauche" if s > 0 else "droit"; m.sous("flanc_" + n[0], f"Ossature du flanc {n}")
    for x0, x in ((XA, POT[0]), (XB, POT[1])):
        m.pose("39794", "noir", (x0, s * 9, 26), FL, "cadre du flanc")
        for z in (23, 26, 29): m.pose("39793", "noir", (x, s * 9, z), np.stack([Z, dire("x"), dire("y")], 1), "poteau du balcon")
        for z in (21.5, 24.5, 27.5): [m.pion("2", (x + d, s * 9, z), "z") for d in (-1, 1)]
        fin(m, "Glisser les trois blocs dans le cadre l'un après l'autre, avec leurs pions : ils deviennent un poteau." if x0 == XA else None)
    m.poutre(13, (9, s * 9, 20), "z", "y", "noir", "poteau du balcon"); m.pose("60484", "noir", (9, s * 8, 19), np.stack([dire("x"), Z, dire("-y")], 1), "té d'attache")
    for x, z in ((8, 21), (9, 21), (10, 21), (9, 20)): m.pion("2", (x, s * 8.5, z))
    m.poutre(3, (8, s * 8, 31), "x", "y", "noir", "té d'attache"); [m.pion("2", (x, s * 8.5, 31)) for x in (8, 9, 10)]
    fin(m, "Les deux petites poutres du dedans réunissent les cadres et le poteau du milieu.")


def cerceaux(m, s):
    """Cerceaux coudés de la croupe et du poitrail, pris sur les côtés des cadres A et B, avec les attaches de la peau."""
    n = "gauche" if s > 0 else "droit"; m.sous("flanc_" + n[0]); F = lambda v: np.array([v[0], s * v[1]]); y = s * 9; ey = np.array([0, s, 0.])
    # croupe : poutres droites aux cotes impaires, coudées aux cotes paires
    for z in (22, 26): m.pose("15100", "noir", (1, y, z), base("x", "y"), "prise de cerceau")
    for k, z in enumerate((21, 23, 25, 27)):
        m.poutre(7, (1, y, z), "-x", "z", "noir", "cerceau droit")
        coude(m, "6629", 6, F(PLI_AR + 5 * D_AR), F(PLI_AR), "x", z + 1)
        for x in ((0, -2) if k % 2 == 0 else (-1,)):
            if z < 27: oeil(m, (x, y, z + 1), ey)
        nq = np.array([-.8, s * .6, 0]); [oeil(m, (*F(PLI_AR + j * D_AR), z), nq) for j in ((1, 3) if z in (23, 27) else (2, 4) if z == 25 else ())]
        m.etape()
    [m.pion("3", (1, y, z), "z") for z in (22, 26)]; [m.pion("3", (-4, y, z), "z") for z in (22, 25)]; m.pion("2", (-4, y, 27.5), "z"); m.axe(8, (-3, y, 20.5), "z"); m.etape()
    # poitrail : deux poutres coudées seulement (z = 23 et 25) ; plus haut et plus bas, les bielles de la patte passent
    for z in (22, 24, 26): m.pose("15100", "noir", (17, y, z), base("-x", "y"), "prise de cerceau")
    for z in (23, 25, 27):
        if z == 27: m.poutre(3, (17, y, z), "x", "z", "noir", "cerceau droit")
        else: coude(m, "32271", 7, F(PLI_AV + 6 * D_AV), F(PLI_AV), "-x", z)
        nq = np.array([.8, s * .6, 0]); [oeil(m, (*F(PLI_AV + j * D_AV), v), nq, h) for v, j, h in ((22, 1, 1), (22, 4, 1)) * (z == 23) + ((24, 2, 1), (24, 5, 1), (26, 1, -1), (26, 4, -1)) * (z == 25)]
        if z == 23: oeil(m, (19, y, 22), ey); oeil(m, (18, y, 22), ey)
        if z == 27: oeil(m, (19, y, 26), ey)
        if z in (23, 27): m.etape()
    m.pion("3p", (*F(PLI_AV + 3 * D_AV), 24), "z")
    m.axe(6, (17, y, 21.5), "z"); m.etape()


def arceaux(m):
    """Deux arceaux de 19 trous par-dessus les engrenages, sur quatre piliers posés au sommet du caisson, et un troisième sous le ventre."""
    m.sous("arceaux", "Arceaux et piliers", sur=["engrenages", "chassis"])
    for x0, X in ((ARC[0], (4, 5, 6)), (ARC[1], (12, 13, 14))):
        a = [x for x in X if abs(x - x0) < 1.5]; b = [x for x in X if x not in a][0]
        for s in (1, -1):
            for z in (28, 29, 30, 31): m.poutre(3, (X[0], s * 3, z), "x", "z", "noir", "pilier")
            m.pion("3", (a[0], s * 3, 28), "z"); m.pion("3", (a[0], s * 3, 31), "z", "noir"); m.pion("2", (a[1], s * 3, 27.5), "z"); m.pion("3", (a[1], s * 3, 30), "z"); m.pion("3", (b, s * 3, 29), "z")
            if s > 0: fin(m, "Un pilier : quatre petites poutres empilées ; décaler les pions d'une colonne à l'autre, comme des briques.")
        m.pose("67491", "noir", (x0, 0, 32), np.stack([dire("x"), dire("y"), Z], 1), "arceau du dos"); fin(m, "Le deuxième pilier, puis l'arceau par-dessus les deux.")
    for s in (1, -1):
        m.poutre(11, (4, s * 3, 20), "x", "z", "noir", "longeron de ventre"); [m.pion("2", (x, s * 3, 20.5), "z") for x in (4, 6, 12, 14)]
    m.etape(); m.pose("67491", "noir", (9, 0, 19), np.stack([dire("x"), dire("y"), Z], 1), "arceau de ventre"); [m.pion("2", (x, s * 3, 19.5), "z") for s in (1, -1) for x in (8, 9, 10)]; m.etape()


Q0 = {"76795": 0, "95188": 0, "27507": 0, "65617": 0}      # pièces d'angle : quart de plan de leur arrondi sans rotation
BOIS = ("beige_fonce", "nougat_moyen", "beige_fonce", "beige", "beige_fonce", "nougat_moyen", "beige_fonce")      # les tons du bois, dans l'ordre où ils reviennent


def ton(*k, clair=False):
    """Ton de bois d'une pièce, tiré de sa place : le même à chaque fois. clair : le beige est permis (les grandes pièces courbes n'existent pas dans ce ton)."""
    c = BOIS[int(abs(math.sin(sum((i + 1.7) * 12.9 * v for i, v in enumerate(k)))) * 7919) % len(BOIS)]; return c if clair or c != "beige" else "beige_fonce"


def duo(m, p, c, x, y, z, r=0, nom=""):
    """Une pièce à tenons à gauche et la même en miroir à droite. (x, y, z, r) comme pour « brique », du côté gauche."""
    a, b = boite(p); d = (b[2] - a[2] if r % 2 == 0 else b[0] - a[0]) / U
    m.brique(p, c, x, y, z, r, nom); m.brique(p, c, x, -y - d, z, -r % 4 if p not in Q0 and r % 2 else (2 - r) % 4, nom)


def angle(m, p, c, cx, cy, z, sx, rayon, nom=""):
    """Pièce d'angle arrondie de centre (cx, ±cy), tournée vers l'extérieur ; sx : +1 à l'avant, -1 à l'arrière."""
    for s in (1, -1):
        q = {(1, -1): 0, (1, 1): 1, (-1, 1): 2, (-1, -1): 3}[sx, s]; w = (boite(p)[1][0] - boite(p)[0][0]) / U; far = lambda c0, sg: c0 + rayon - w if sg > 0 else c0 - rayon; m.brique(p, c, far(cx, sx), far(s * cy, s), z, (q - Q0[p]) % 4, nom)


def prise(m, face, sens, y, z, nom="prise du dos"):
    """Le dos se fixe à une poutre par le côté : un pion-axe dans le trou (face, y, z), une brique ronde dessus, deux équerres dont les quatre tenons la tiennent. sens : +1 si le dos est devant la poutre. Les dessus des équerres tombent sur le réseau des plaques."""
    k = face + 2.5 * sens; n = round((z - 30) / .4) + 75; ax = "x" if sens > 0 else "-x"
    m.pion("2a1p", (face + .5 * sens, y, z), ax, "gris"); m.pose("3941", "noir", (k - 1.4 * sens, y, z), np.stack([dire("y"), Z * sens, dire("-x") * sens], 1), nom)
    for p, h in (("99781", n - 1), ("99780", n)): m.pose(p, "noir", (k + .5 * sens, y, (h + 1) * PL), np.stack([dire("-y") * sens, dire("x") * sens, Z], 1), nom)


def frise(m, cx, sx):
    """Sous chaque grand angle, une frise en escalier de deux plaques : elle ferme le jour entre le dos et les panneaux, et coud l'angle au tablier. a et b : distance au centre de l'angle, vers le bout et vers le côté."""
    for s in (1, -1):
        def f(p, a, b, z, r=0):
            la, lb = {"2420": (2, 2), "3022": (2, 2), "3020": (2, 4), "3623": (1, 3), "3023b": (1, 2)}[p]; m.brique(p, "brun_rouge", cx + a if sx > 0 else cx - a - la, 5 + b if s > 0 else -5 - b - lb, z, r, "frise")
        f("3022", 0, 0, 76); f("3020", 1, 0, 75, 1); f("3623", 3, 0, 75, 1); f("2420", 2, 2, 74, {(1, 1): 0, (-1, 1): 1, (-1, -1): 2, (1, -1): 3}[sx, s]); f("3023b", 3, 0, 74, 1)


def dome(m, cx, sx):
    """Une calotte du dos : croupe (sx = -1) ou épaules (sx = +1). cx : centre des grands angles. Trois rangs de pentes (45 degrés, 33 degrés, puis courbe) sur un tablier de plaques croisées."""
    X = lambda x, w: cx + x if sx > 0 else cx - x - w; av = 1 if sx > 0 else 3; ca = cx - 2 * sx             # x compté depuis cx vers le bout, w : largeur de la pièce en x
    if sx > 0: m.brique("3795", "noir", 18, -3, 77, 1)
    m.brique("3832", "brun_rouge", X(3, 2), -5, 77, 1, "linteau")
    if sx < 0:
        duo(m, "3031", "noir", X(-2, 4), 3, 77); m.brique("3031", "noir", -3, -2, 77)
    else: duo(m, "3031", "noir", 16, 3, 77); m.brique("4477", "noir", 20, -5, 77, 1)
    fin(m, "Le tablier : croiser les plaques pour que chaque joint soit couvert.")
    angle(m, "76795", "beige_fonce", cx, 5, 76, sx, 5, "premier rang"); frise(m, cx, sx); fin(m, "Les grands angles et leur frise en escalier, qui se clipse sous le tablier.")
    for k in (0, 2): m.brique("3832", "noir", X(k, 2), -5, 78, 1, "tablier")
    duo(m, "3022", "noir", X(0, 2), 5, 78); m.etape(); [m.brique(p, ton(k, cx), X(4, 1), y, 78, 1, "linteau") for k, (p, y) in enumerate((("6636", -5), ("2431", 1)) if sx > 0 else (("6636", -5), ("3069b", 3)))]
    if sx < 0: m.brique("3700", "beige_fonce", -10, 1, 78, 1, "racine de la queue"); m.brique("3069b", "nougat_moyen", -10, 1, 81, 1, "racine de la queue")
    if sx < 0: duo(m, "3035", "noir", -5, 0, 78, 1, "tablier"); m.brique("4477", "noir", -1, -5, 78, 1, "tablier"); duo(m, "3021", "noir", -1, 5, 78, 1, "tablier"); duo(m, "3039", "beige_fonce", -5, 8, 76, 2, "premier rang"); duo(m, "3020", "brun_rouge", -3, 7, 77); duo(m, "2431", "beige_fonce", -3, 8, 78); duo(m, "3010", "brun_rouge", -3, 8, 74)
    else: duo(m, "3040b", "beige_fonce", 17, 8, 76, 2, "premier rang")
    m.etape()
    angle(m, "95188", "nougat_moyen", ca, 3, 79, sx, 6, "deuxième rang"); [m.brique("3298", ton(y, cx, 2), X(1, 3), y, 79, av, "deuxième rang") for y in (-3, -1, 1)]
    if sx < 0: [duo(m, p, "brun_rouge" if x == -3 else ton(x, 5), x, 6, 79, 2, "deuxième rang") for x, p in ((-3, "4286"), (-2, "3298"), (0, "3298"))]
    m.etape()
    duo(m, "3003", "noir", X(-2, 2), 3, 79)                                # sous les angles du troisième rang
    if sx < 0: m.brique("2456", "noir", -6, -3, 79, 1); duo(m, "3003", "noir", -3, 4, 79); m.brique("3002", "noir", -3, -1, 79); duo(m, "3023b", "noir", -1, 3, 81, 1)
    else: m.brique("3004", "noir", 18, -1, 79, 1); duo(m, "3022", "noir", 16, 3, 78); duo(m, "3023b", "noir", 18, 1, 81, 1)
    fin(m, "Des briques entre le tablier et la dalle : elles portent la terrasse.")


def dalle(m):
    """La dalle du dos, trois couches de plaques croisées ; le dessus est la plateforme de la terrasse, tenons à z = 34,0, x de -3 à 16, |y| < 3."""
    m.etape(); duo(m, "3022", "noir", 8, 3, 81); duo(m, "3003", "noir", 8, 5, 79); duo(m, "3795", "noir", 6, 5, 78); [duo(m, "3298", ton(x, 5, 1), x, 6, 79, 2, "deuxième rang") for x in (6, 10)]; m.etape()
    for x, p in ((-5, "3795"), (0, "3795"), (6, "3795"), (10, "3795")): m.brique(p, "noir", x, -3, 82, 1)
    for x, p in ((-3, "3832"), (-1, "4477"), (2, "3030"), (8, "3832"), (12, "3030")): m.brique(p, "noir", x, -5, 82, 1)
    m.brique("3022", "noir", 16, -1, 82)
    fin(m, "Laisser vides les petites cases où passent les briques rondes.")
    for cx, sx in ((-3, -1), (16, 1)): angle(m, "27507", "beige_fonce", cx, 3, 82, sx, 4, "troisième rang"); angle(m, "65617", "nougat_moyen", cx, 3, 82, sx, 3, "troisième rang"); [duo(m, "3024", "beige_fonce", cx - (sx < 0), 3, h) for h in (82, 83)]; duo(m, "3070b", "beige_fonce", cx - (sx < 0), 3, 84); m.etape()
    for x, p in ((-3, "3033"), (7, "3036"), (15, "3666")): m.brique(p, "noir", x, -3, 83, 0 if x < 15 else 1)
    m.etape()
    for x, p in ((-3, "3666"), (-2, "3036"), (6, "3033")): m.brique(p, "brun_rouge", x, -3, 84, 0 if x > -3 else 1, "plateforme de la terrasse")
    m.etape()
    duo(m, "61678", "brun_rouge", -3, 3, 82, 2, "couture du dos"); duo(m, "61678", "beige_fonce", -2, 3, 82, 2, "troisième rang")
    for x in range(-1, 15, 2):
        if x == 7: fin(m, "Les lames courbes du dos : la partie basse vers l'extérieur.")
        duo(m, "93606", ton(x, 7), x, 3, 82, 2, "troisième rang")
    duo(m, "61678", "brun_rouge", 15, 3, 82, 2, "couture du dos"); m.etape()
    [m.brique("93606", ton(y, x, 3), x, y, 82, r, "troisième rang") for x, r in ((-7, 3), (16, 1)) for y in (-3, -1, 1)]; m.etape()


def toit(m):
    m.sous("jonction", "Pose des deux flancs", sur=["arceaux", "flanc_g", "flanc_d"])
    for s in (1, -1):
        [m.pion("3", (x + d, s * 9, 31), "z", "noir") for x in ARC for d in (-1, 1)]; m.pion("2", (9, s * 8.5, 19))
    fin(m, "Présenter chaque flanc contre les arceaux, puis enfoncer les pions : quatre par le haut, un par le bas.")
    for s in (1, -1):
        m.axe(10, (-5, s * 9, 20.4), "z"); m.axe(6, (18, s * 9, 24.4), "z")
        for x, H in ((-5, (29,)), (18, (26, 28, 29))): [m.bague((x, s * 9, h), "z") for h in H]; [m.brique("4032a", "brun_rouge", x - 1, s * 9 - 1, h, 0, "appui du dos") for h in (74, 75)]
        fin(m, "Ces axes portent les bords du dos sur les cerceaux : enfiler les bagues en même temps que l'axe descend.")
    m.sous("dos", "Dos bombé et plateforme", sur=["jonction", "arceaux", "flanc_g", "flanc_d", "chassis"])
    for face, sens, y, z in ((-5.5, 1, 1, 30.), (2.5, -1, 4, 32.), (5.5, 1, 4, 32.), (12.5, -1, 4, 32.), (15.5, 1, 2, 32.)):
        for s in (1, -1): prise(m, face, sens, y * s, z)
        fin(m, "Deux prises du dos : la brique ronde coulisse sur l'axe, les deux équerres se clipsent dessus par le côté." if face < 0 else None)
    m.brique("3020", "noir", -3, -2, 76, 1)
    dome(m, -5, -1); dome(m, 18, 1); dalle(m)


def pan(m, s, sx, coupe):
    """Repère d'un panneau de peau : rend une fonction de pose dont les coordonnées sont e (le long du panneau, vers le bout du corps), v (hauteur z) et n (plaques, 0 = contre l'ossature).
    s : +1 à gauche ; sx : -1 croupe, +1 poitrail ; coupe : pan coupé ou flanc."""
    P, d = (PLI_AR, D_AR) if sx < 0 else (PLI_AV, D_AV); n = np.array([.8 * sx, .6 * s, 0]) if coupe else np.array([0, s, 0.]); a = np.array([P[0], s * 9, 0.]) if coupe else np.array([0. if sx < 0 else 18., s * 9, 0]); sens = -s * sx; M = T4(np.stack([np.cross(Z, n), Z, n], 1), a + .5 * n)
    def f(p, c, e, v, z, r=0, nom="peau"):
        b0, b1 = boite(p); L = (b1[0] - b0[0], b1[2] - b0[2])[r % 2] / U
        with m.dans(M): m.brique(p, c, e if sens > 0 else -e - L, v, z, r, nom)
    return f


TUILE = {1: "3070b", 2: "3069b", 3: "63864", 4: "2431", 6: "6636", (2, 2): "3068b", (3, 2): "26603", (4, 2): "87079"}      # lames : longueur, ou (longueur, hauteur 2)


def rang(f, e, v, L, haut=1):
    """Un rang de lames posées bout à bout depuis e, à la hauteur v. Un chiffre : longueur d'une lame ; c : couture brun-rouge ; r : rivet. haut = 2 : lames larges, qui cousent deux plaques."""
    for i, x in enumerate(L):
        n = int(x) if x.isdigit() else 1
        if x == "r": [f("98138", "brun_rouge", e, v + k, 1, nom="rivet") for k in range(haut)]
        elif x == "c": f(TUILE[haut], "brun_rouge", e, v, 1, haut - 1, nom="couture")
        elif haut == 2 and n == 1: f(TUILE[2], ton(e, v, i, clair=True), e, v, 1, 1, nom="lame")
        else: f(TUILE[(n, 2) if haut == 2 else n], ton(e, v, i, len(L), clair=True), e, v, 1, nom="lame")
        e += n


# Panneaux de peau : (sorte, sx, pan coupé, bord e0, plaques de fond (pièce, e, v, r), festons, rangs de lames de bas en haut ; « = » devant un rang double)
PEAU = (("croupe", -1, False, -1.5, (("3036", -1.5, 21.5, 0), ("3034", -1.5, 27.5, 0)), (2, 2, 2, 2), ("44", "r1c32", "3c4", "r3c3", "=32c2", "r32c1")),
        ("croupe, pan coupé", -1, True, .5, (("3460", .5, 21.5, 1), ("3035", 1.5, 21.5, 1)), (1, 2, 2), ("32", "4r", "23", "4r", "=32", "4r")),
        ("épaule", 1, False, -1.5, (("3034", -.5, 21.5, 1), ("3460", -1.5, 21.5, 1)), (1, 2), ("3", "r2", "3", "r2", "=3", "r2")),
        ("épaule, pan coupé", 1, True, .5, (("3036", .5, 21.5, 1),), (2, 2, 2), ("6", "33", "1c4", "2c3", "=2c3", "3c2")))


def peau(m, s):
    """Les quatre panneaux d'un côté. Chacun se bâtit sur la table, puis se clipse sur les boutons des cerceaux : on le retire d'un geste pour montrer les engrenages."""
    g = "g" if s > 0 else "d"
    for i, (nom, sx, coupe, e0, fond, fes, R) in enumerate(PEAU):
        m.sous(f"peau_{g}{i + 1}", f"Peau de bois, {nom}, côté {'gauche' if s > 0 else 'droit'}"); f = pan(m, s, sx, coupe)
        for p, e, v, r in fond: f(p, "brun_rouge", e, v, 0, r, nom="fond")
        e = e0
        for k, n in enumerate(fes): f("5520" if n == 2 else TUILE[2], ("nougat_moyen", "beige_fonce")[(k + i) % 2], e, 20.5, 1, 0 if n == 2 else 1, nom="feston"); e += n
        fin(m, "L'ourlet : poser les festons, l'arrondi vers le bas ; ils dépassent du fond d'un rang de tenons." if s > 0 and i == 0 else None); v = 22.5
        for k, L in enumerate(R):
            h = 2 if L[0] == "=" else 1; rang(f, e0, v, L.lstrip("="), h); v += h
            if k == 2: m.etape()
        m.note("Ce panneau reste amovible : il tient seulement par les boutons gris des cerceaux. Appuyer pour le poser, tirer par le bas pour le retirer et montrer les engrenages." if i == 0 else "Clipser le panneau sur ses boutons gris.")


def ventre(m):
    """La coque du ventre, bâtie tenons vers le bas sur huit boutons, sous quatre traverses. Rouge sombre et bruns, comme la nacelle que l'on voit sous les balcons."""
    m.sous("traverses", "Traverses du ventre", sur=["arceaux"])
    for x in (5, 7, 11, 13):
        m.poutre(7, (x, -3, 19), "y", "z", "noir", "traverse"); [m.pion("2", (x, y, 19.5), "z") for y in (-3, 3)]; [m.pose("4274", "gris_fonce", (x, y, 18.5), base("-z", "x"), "bouton du ventre") for y in (-2, 2)]
        fin(m, "Les tenons des petits pions regardent vers le bas." if x == 5 else None)
    m.sous("ventre", "Coque du ventre")
    with m.dans(T4(np.stack([dire("x"), dire("-y"), dire("-z")], 1), (0, 0, 18.5))):
        def f(p, c, x, y, z, r=0): m.brique(p, c, x, y, z, r, "coque du ventre")
        f("3029", "brun_rouge", 3.5, -2.5, 0); f("60479", "brun_rouge", 3.5, 1.5, 0); m.note("La coque se bâtit à l'envers, tenons vers le haut ; elle se clipse ensuite sous les traverses.")
        for x in (3.5, 9.5): [f("3009", "rouge_fonce", x, y, 1) for y in (-2.5, 1.5)]
        for x in (3.5, 14.5): f("3622", "rouge_fonce", x, -1.5, 1, 1)
        m.etape(); f("60479", "brun_fonce", 3.5, -2.5, 4); f("3029", "brun_rouge", 3.5, -1.5, 4); fin(m, "Décaler les deux plaques par rapport au fond : le joint change de côté.")
        for k in range(4): [f("15068", ("rouge_fonce", "brun_rouge")[k % 2], 5.5 + 2 * k, y, 5, r) for y, r in ((-2.5, 0), (.5, 2))]
        f("3460", "brun_fonce", 5.5, -.5, 5); [f("2431", "brun_fonce", x, -.5, 6) for x in (5.5, 9.5)]; m.etape()
        for x, r in ((3.5, 3), (13.5, 1)): [f("15068", "brun_rouge", x, y, 5, r) for y in (-2.5, .5)]; f("11477", "rouge_fonce", x, -.5, 5, r)


def queue(m):
    """La queue : une chaîne de sept maillons articulés, à gauche de l'arbre moteur, et son toupet. Les maillons larges serrent les petits axes ; ceux-ci tournent librement dans les maillons bruns."""
    m.sous("queue", "Queue articulée"); P = np.array([-10.5, 2, 31.9]); m.pose("15100", "noir", P, np.stack([dire("x"), dire("-z"), dire("y")], 1), "racine de la queue")
    for k, a in enumerate((38, 16, 6, 0, -4, -8, -14)):                       # inclinaison de chaque maillon, en degrés, vers l'arrière
        d = np.array([-math.sin(math.radians(a)), 0, -math.cos(math.radians(a))]); Q = P + 2 * d
        if k % 2: m.poutre(3, P, d, "y", "brun_rouge", "maillon de queue")
        else: [m.fine(3, P + [0, y, 0], d, "y", "gris_fonce", "maillon de queue") for y in (-.75, .75)]; [m.pose(AXE[2], "noir", C, base("y", d), "petit axe") for C in (P, Q)]
        if k in (1, 3, 5): fin(m, "Enfiler l'axe dans un maillon gris, puis le maillon brun, puis l'autre maillon gris." if k == 1 else None)
        P = Q
    m.etape(); m.pose("22961", "gris_fonce", P, np.stack([d, np.cross(dire("y"), d), dire("y")], 1), "toupet")
    with m.dans(T4(np.stack([np.cross(dire("y"), d), dire("y"), d], 1), P)): m.brique("3941", "brun_fonce", -1, -1, 1.25, 0, "toupet"); m.brique("3942c", "brun_rouge", -1, -1, 4.25, 0, "toupet"); m.brique("4589", "brun_fonce", -.5, -.5, 10.25, 0, "toupet")
    m.note("Le toupet s'emboîte au bout de la chaîne ; la queue entière se plante dans la brique percée du linteau, un peu à gauche.")


def corps(phi=0., **p):
    m = Modele("corps"); arceaux(m); ventre(m)
    for s in (1, -1): flanc_milieu(m, s); cerceaux(m, s)
    toit(m); [peau(m, s) for s in (1, -1)]; queue(m); return m


if __name__ == "__main__":
    from controle import *; import rendu
    m = corps(); R = rapport(m, 30, mob=False); montage(m); os.makedirs(DON + "/brouillons/corps", exist_ok=True); rendu.planche(m.P, DON + "/brouillons/corps/corps.png", vues=((-90, 5), (-145, 20), (180, 5), (-40, 20)), larg=1300, haut=1000)

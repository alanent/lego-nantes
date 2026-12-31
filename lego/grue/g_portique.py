"""Le portique de la Titan jaune : deux rails, quatre bogies à balanciers, quatre jambes de tôle, deux trémies de lest, l'étoile, la pyramide, le fût octogonal et le cadre de la plateforme. Partie fixe, elle ne tourne pas.
Deux familles de pièces : une ossature Technic (bogies, étoile, colonnes, plateforme) et une tôlerie de briques lisses (jambes, trémies, pyramide). Elles se rejoignent par des briques Technic percées.
Hauteurs de la tôlerie : les rangs de briques partent de z = ZJ (7,3) par pas de 1,2 ; un rang sur cinq a donc ses trous à une hauteur entière : 8, 14 (étoile), 20 (épaule), 26, 32.
Grille : une case de tôlerie est centrée sur un nombre entier de tenons, comme les trous des poutres ; les chariots sont décalés d'un demi-tenon en x."""
import os, sys
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)),) if p not in sys.path]
from cotes import *
ZP, ZT, ZS, ZJ, H = ZG + 1.6, ZG + 3.6, 6.1, 7.3, 1.2                    # pivots des bogies et des chariots ; barre du té qui porte le pied ; dessous de la semelle ; premier rang de briques ; hauteur d'une brique
rang = lambda k: ZJ + H * k                                              # dessous du rang k
ZTO, ZCOL = rang(10), rang(14)                                           # dessous du toit de la pyramide (19,3), dessus (24,1)
SENS = {(0, -1): 0, (1, 0): 1, (0, 1): 2, (-1, 0): 3}                    # quarts de tour d'une brique en pente dont la face penchée regarde (x, y)
PLAT = np.eye(3); DEB_X = np.stack([dire("z"), dire("y"), dire("-x")], 1); DEB_Y = np.stack([dire("z"), dire("x"), dire("y")], 1); PLAT_Y = np.stack([dire("y"), dire("-x"), dire("z")], 1)      # bloc 39793 à plat ou debout


class Coin:
    """Un quart du portique : u, v sont les distances à l'axe en x et en y ; sx, sy donnent le côté."""
    def __init__(s, m, sx, sy): s.m, s.sx, s.sy = m, sx, sy; s.U, s.V = np.array([sx, 0., 0]), np.array([0., sy, 0])
    def pt(s, u, v, z): return np.array([s.sx * u, s.sy * v, z])
    def br(s, p, u, v, z, c="jaune", vers=None, nom=""):
        """Brique posée sur les cases u = (de, à), v = (de, à), dessous en z ; vers : « u+ », « u- », « v+ », « v- », côté de la face penchée."""
        X, Y = sorted((s.sx * u[0], s.sx * u[1])), sorted((s.sy * v[0], s.sy * v[1])); a, b = boite(p)
        if vers: d = {"u": (s.sx, 0), "v": (0, s.sy)}[vers[0]]; e = 1 if vers[1] == "+" else -1; r = SENS[d[0] * e, d[1] * e]
        else: r = 0 if abs((b[0] - a[0]) / U - (X[1] - X[0] + 1)) < .3 else 1
        return s.m.brique(p, c, X[0] - .5, Y[0] - .5, z / PL, r, nom)
    def angle(s, p, u, v, z, c="jaune", nom=""):
        """Brique d'angle 2 x 2, l'angle vers le dehors, sur les cases u - 1 et u, v - 1 et v."""
        r = {(1, -1): 0, (1, 1): 1, (-1, 1): 2, (-1, -1): 3}[s.sx, s.sy] + (0 if p in ("3045", "3685", "87620") else 1); X, Y = min(s.sx * u, s.sx * (u - 1)), min(s.sy * v, s.sy * (v - 1)); return s.m.brique(p, c, X - .5, Y - .5, z / PL, r % 4, nom)


def coins(m): return [Coin(m, sx, sy) for sy in (1, -1) for sx in (1, -1)]


def voie(m):
    """Deux rails de 36 tenons, tenus à l'écart de 14 par trois traverses."""
    m.sous("portique_voie", "La voie")
    for x in (-16.5, .5, 16.5): q = Coin(m, 1, 1); q.br("60479", (x, x), (-8, 3), .1, "gris_fonce", nom="traverse"); q.br("78329", (x, x), (4, 8), .1, "gris_fonce", nom="traverse"); q.br("4477", (x, x), (-4, 5), .5, "gris_fonce", nom="éclisse de traverse")
    m.etape()
    for s in (1, -1):
        q = Coin(m, 1, s)
        for x in (-11, -6, 6, 11): q.br("3021", (x - .5, x + .5), (6, 8), .1, "gris_fonce", nom="semelle de rail")
        for x in (-17.5, -5.5, 6.5): q.br("60479", (x, x + 11), (YR, YR), .5, "gris_fonce", nom="rail")
        m.etape("Les joints du dessus ne tombent jamais sur ceux du dessous : le galet passe sans sauter." if s > 0 else None)
        for x, p, n in ((-17.5, "6636", 6), (-11.5, "4162", 8), (-3.5, "4162", 8), (4.5, "4162", 8), (12.5, "6636", 6)): q.br(p, (x, x + n - 1), (YR, YR), .9, "gris", nom="dessus du rail")
        m.etape()


def chariot(m, q, c, moteur):
    """Chariot de trois galets centré en u = c. Ses joues descendent de part et d'autre du rail et le guident. moteur : le chariot du milieu porte le moteur, celui du bout le volant."""
    a, b = c - 2.5, c + 2.5; joues = (8, 6)
    for v in joues:                                                      # dehors, des briques percées aux seuls trous utiles : le caisson reste lisse
        q.br("3666", (a, b), (v, v), ZR - .4, nom="guide"); q.br("3666", (a, b), (v, v), ZR + H, nom="joue")
        if v == 6: q.br("3894", (a, b), (v, v), ZR, nom="joue du bas"); q.br("3894", (a, b), (v, v), ZR + 1.6, nom="joue du haut")
        else: [q.br(p, (u, u + 1), (v, v), z, nom=n) for z, n, L in ((ZR, "joue du bas", ("3700",) * 3), (ZR + 1.6, "joue du haut", ("3004", "3700", "3004"))) for u, p in zip((a, a + 2, a + 4), L)]
    m.etape("Les galets se glissent entre les deux joues, sur des pions lisses : chacun doit tourner librement." if moteur else None)
    for u in (c - 2, c, c + 2): m.roue("42610", q.pt(u, YR, ZG), "y", 0, "noir", "galet"); m.pion("3l", q.pt(u, YR, ZG), "-y", "gris", "axe du galet")
    m.etape(); z = ZR + 1.6 + H
    if moteur:
        [q.br(p, u, (v, v), z, nom="dessus de joue") for p, u, v in (("6636", (a, b), 8), ("3070b", (a, a), 6), ("3070b", (b, b), 6))]
        for u in (a + 1, b - 1): q.br("6541", (u, u), (6, 6), z, nom="palier du moteur").M[:3, :3] = rot("z", 90) @ B / U
        m.axe(4, q.pt(a + .5, 6, z + .7), q.U, "noir", "arbre du moteur"); [m.bague(q.pt(u, 6, z + .7), "x", c="jaune") for u in (c - .5, c + .5)]
        q.br("54200", (a + 1, a + 1), (6, 6), z + H, vers="u-"); q.br("54200", (b - 1, b - 1), (6, 6), z + H, vers="u+")
    else: q.br("6636", (a, b), (6, 6), z); q.br("2431", (a, b - 2), (8, 8), z); q.br("3023", (b - 1, b), (8, 8), z); q.br("30663", (b - .5, b + .5), (7.5, 8.5), z + .4, nom="volant")
    m.etape()


def bogie(m, q, n):
    """Deux chariots pivotent sur la poutre principale, qui pivote elle-même dans le té du pied."""
    m.sous(f"portique_bogie_{n}", f"Bogie {'gauche' if q.sy > 0 else 'droit'} {'avant' if q.sx > 0 else 'arrière'}")
    for c in (4, 12): chariot(m, q, c, c == 4)
    m.poutre(15, q.pt(1, YR, ZP), q.U, "y", "jaune", "poutre principale"); [m.pion("3l", q.pt(c, YR, ZP), "y", "gris", "pivot du chariot") for c in (4, 12)]
    m.etape("Les pivots sont lisses : le pied et les deux chariots basculent de quelques degrés pour suivre le rail.")
    for v in (6, 8): m.pose("60484", "jaune", q.pt(XB, v, ZP), np.stack([dire("x"), dire("z"), dire("-y")], 1), "té du pied")
    q.br("32000", (XB - 1, XB), (YR, YR), ZT - .7, nom="tête du pied"); [m.pion("3", q.pt(u, YR, ZT), "y") for u in (XB - 1, XB)]; m.pion("3l", q.pt(XB, YR, ZP), "y", "gris", "pivot du bogie"); m.etape()


def jambe(q, bas):
    """Tôles d'une jambe : deux murs en équerre qui s'élargissent vers le haut par des briques en pente inversée. bas : rangs 0 à 4 (et les pentes jusqu'au rang 6) ; sinon rangs 5 et 6, les nervures et les épaules en pente raide."""
    m = q.m; Y = lambda p, u, z, v=(8, 8), **o: q.br(p, u, v, z, **o); X = lambda p, v, z, **o: q.br(p, (8, 8), v, z, **o); pente = lambda k, c: (Y("2449", (c - 1, c), rang(k), vers="u-", nom="tôle en biais"), X("2449", (c - 1, c), rang(k), vers="v-", nom="tôle en biais"))
    coin = lambda k: m.pose("87087", "jaune", q.pt(8, 8, rang(k) + H), np.stack([dire("x") * -q.sy, q.V * -1, dire("z")], 1), "porte-nervure")
    if bas:
        coin(0); Y("3004", (6, 7), rang(0)); X("3004", (6, 7), rang(0)); pente(1, 6); [q.angle("2357", 8, 8, rang(k)) for k in (1, 2, 3)]; m.etape()
        pente(4, 5); Y("3622", (6, 8), rang(4)); X("3004", (6, 7), rang(4)); m.etape()
    else:
        coin(5); X("3622", (6, 8), rang(6)); Y("3004", (6, 7), rang(6)); m.etape()
        m.pose("4162", "jaune", q.pt(8, 8.9, 11.5), np.stack([dire("z"), np.cross(q.V, dire("z")), q.V], 1), "nervure")
        q.angle("3685", 8, 8, rang(7), nom="angle de l'épaule"); Y("3684", (5, 6), rang(7), vers="v+", nom="épaule", v=(7, 8)); q.br("3684", (7, 8), (5, 6), rang(7), vers="u+", nom="épaule"); m.note("Une longue tuile debout fait la nervure de chaque jambe."); m.etape()


def flanc(m, s):
    """Un côté : semelle de plaques croisées d'un pied à l'autre, traverse, trémie et ses quatre briques lestées, bras central, bas des deux jambes."""
    c = "g" if s > 0 else "d"; Q = [Coin(m, 1, s), Coin(m, -1, s)]; q = Q[0]; m.sous(f"portique_flanc_{c}", f"Côté {'gauche' if s > 0 else 'droit'} : jambes et trémie", sur=[f"portique_bogie_{c}v", f"portique_bogie_{c}r"])
    for k in Q: k.br("11212", (6, 8), (6, 8), ZS, nom="platine du pied"); k.br("11212", (6, 8), (6, 8), ZS + .4)
    m.note("Posez les deux bogies sur leur rail avant de commencer : la semelle les réunit."); m.etape()
    for x, n in ((-5, 2), (-3, 4), (1, 4), (5, 1)): q.br({1: "3710", 2: "3020", 4: "3031"}[n], (x, x + n - 1), (5, 8), ZS + .4, nom="semelle")
    for p, x, y in (("3034", (-8, -1), (7, 8)), ("3021", (0, 2), (7, 8)), ("3795", (3, 8), (7, 8)), ("3034", (-5, 2), (5, 6)), ("3021", (3, 5), (5, 6)), ("3623", (6, 8), (6, 6)), ("3623", (-8, -6), (6, 6))): q.br(p, x, y, ZS + .8, nom="semelle")
    m.etape()
    q.br("32000", (0, 1), (YR, YR), ZS - .8, nom="attache du bras")
    for v in (6, 8):
        for k in Q: k.br("3665", (1, 2), (v, v), ZS - .8, vers="u+", nom="gousset du bras")
        m.poutre(5, (0, s * v, 2), "z", "y", "jaune", "bras central")
    m.pion("3", (0, s * YR, ZS - .1), "y"); m.pose("18654", "jaune", (0, s * YR, 4), DEB_Y, "entretoise"); m.pion("3", (0, s * YR, 4), "y"); m.pion("3l", (0, s * YR, 2), "y", "gris", "axe du bras"); m.note("Le bras descend entre les deux bogies, à cheval sur le rail. Sur la vraie grue, c'est sans doute un verrou contre la tempête."); m.etape()
    for x in (-5, -3, -1, 2, 4): q.br("3001", (x, x + 1), (5, 8), rang(0), nom="traverse")
    q.br("3010", (1, 1), (5, 8), rang(0), nom="traverse"); m.etape()
    for k in Q: jambe(k, True)
    for v in (8, 5):                                                     # les deux peaux de la trémie, haut droit et bas en biais
        for k in Q: [k.br("3665", (j, j + 1), (v, v), rang(j), vers="u+", nom="trémie") for j in (1, 2, 3)]; k.br("2877", (3, 4), (v, v), rang(1), "gris_fonce", nom="grillage")
        q.br("3005", (0, 0), (v, v), rang(1)); q.br("3622", (-1, 1), (v, v), rang(2)); q.br("3004", (-2, -1), (v, v), rang(3)); q.br("3622", (0, 2), (v, v), rang(3))
        if v == 8:
            for k in Q: k.br("3005", (4, 4), (v, v), rang(2), "gris_fonce", nom="grillage")
            q.br("3010", (-3, 0), (v, v), rang(4)); q.br("3622", (1, 3), (v, v), rang(4))
        else:
            for j in (1, 2, 3): [k.br(*(("3622", (4, 6)) if j == 2 else ("3004", (5, 6))), (v, v), rang(j)) for k in Q]
            for p, x in (("3622", (-6, -4)), ("3010", (-3, 0)), ("3622", (1, 3)), ("3622", (4, 6))): q.br(p, x, (v, v), rang(4))
        m.etape()
    for k in (1, 2, 3, 4): q.br("3004", (0, 0), (6, 7), rang(k), nom="cloison")
    for z in (rang(1), rang(3)): [k.br("73090b", (1, 6), (6, 7), z, "noir", nom="brique lestée") for k in Q]
    m.note("Le lest : quatre briques de 53 g, posées par le dessus dans la trémie. Elles tiennent sur les tenons de la traverse."); m.etape()
    q.br("87079", (-2, 1), (6, 7), rang(5), nom="couvercle"); q.br("3069b", (2, 2), (6, 7), rang(5), nom="couvercle"); m.etape()


def etoile(m):
    """Cadre horizontal à z = 14 : quatre cadres 5 x 7, une épine au milieu, quatre bras vers les angles. Il se pose d'un bloc sur les jambes, avec ses huit briques percées."""
    m.sous("portique_etoile", "L'étoile de poutres"); m.poutre(13, (-6, 0, ZET), "x", "y", "jaune", "épine")
    for q in coins(m): m.pose("64179", "jaune", q.pt(5, 4, ZET), PLAT, "cadre de l'étoile")
    for x in (-6, -4, 4, 6): m.pion("3", (x, 0, ZET), "y")
    m.etape()
    for q in coins(m):                                                   # bras en équerre 3-4-5 : du trou (3, 3) du cadre à son angle (7, 7)
        o, c = q.pt(7, 7, ZET + 1), q.pt(4, 3, ZET + 1); w = (c - o) / 5; x = (-q.U - .6 * w) / .8; m.pose("6629", "jaune", o, np.stack([x, w, np.cross(x, w)], 1), "bras de l'étoile"); m.pion("2", q.pt(3, 3, ZET + .5), "z"); m.pose(PION["ap"], "bleu", q.pt(7, 7, ZET + .5), base("z", w))
    m.note("Les quatre bras raidissent les cadres en diagonale."); m.etape()
    for q in coins(m): m.pion("2", q.pt(7.5, 6, ZET), "x"); m.pion("2", q.pt(6, 7.5, ZET), "y"); q.br("32000", (8, 8), (6, 7), rang(5), nom="brique d'attache").M[:3, :3] = rot("z", 90) @ B / U; q.br("32000", (6, 7), (8, 8), rang(5), nom="brique d'attache")
    m.note("Les huit briques percées pendent encore : elles se clipsent toutes ensemble quand l'étoile descend sur les quatre jambes."); m.etape()


def epaules(m):
    m.sous("portique_epaules", "Haut des jambes", sur=["portique_flanc_g", "portique_flanc_d", "portique_etoile"])
    for q in coins(m): jambe(q, False)


def fut(m):
    """Âme du fût : huit colonnes, quatre aux points COEUR (trous d'axe x) et quatre en (±1, ±2) (trous d'axe y), liées par des blocs 3 x 3. Le vide central reste libre au-dessus de z = 25,5."""
    m.sous("fut", "Le fût", sur="portique_etoile"); q4 = coins(m)
    for s in (1, -1): m.pose("39793", "jaune", (3 * s, 0, 16), DEB_X, "pied du fût"); [m.pion("2", (3 * s, y, ZET + .5), "z") for y in (1, -1)]; [m.pion("2", (2.5 * s, y, 16), "x") for y in (1, -1)]
    m.etape()
    for x, y in COEUR: m.poutre(11 if x * y > 0 else 13, (x, y, 13), "z", "x", "jaune", "colonne du fût")
    m.note("Les joints des colonnes sont décalés d'une colonne à l'autre."); m.etape()
    for za, zb in ((21, 22), (25, 24)):                                  # deux nœuds : un bloc entre les colonnes d'axe x, un bloc entre celles d'axe y ; le dessus du plus haut porte le mât
        m.pose("39793", "jaune", (0, 0, za), PLAT, "nœud du fût" if za < 25 else "appui du mât"); m.pose("39793", "jaune", (0, 0, zb), PLAT_Y, "nœud du fût"); [m.pion("2", (x, 0, (za + zb) / 2), "z") for x in (1, -1)]
        for x in (1, -1): [m.pion("2", (x * 1.5, y, za), "x") if za < 25 else m.pion("3", (x * 2, y, za), "x") for y in (1, -1)]; [m.pion("2", (x, y * 1.5, zb), "y") for y in (1, -1)]
    m.note("Le dessus du bloc le plus haut reçoit le pied du mât : rien ne doit dépasser au-dessus."); m.etape()
    for x, y in COEUR: m.poutre(15 if x * y > 0 else 13, (x, y, 24 if x * y > 0 else 26), "z", "x", "jaune", "colonne du fût"); m.poutre(5 if x * y > 0 else 7, (y, x, 19), "z", "y", "jaune", "colonne du fût"); m.poutre(15 if x * y > 0 else 13, (y, x, 24 if x * y > 0 else 26), "z", "y", "jaune", "colonne du fût")
    m.etape()
    for s in (1, -1):                                                    # à z = 20, quatre paires de poutres relient les colonnes à la pyramide
        for r, n in ((3, 3), (4, 5)): m.poutre(n, (r * s, -(n // 2), 20), "y", "x", "jaune", "bras de l'épaule"); m.poutre(n, (-(n // 2), r * s, 20), "x", "y", "jaune", "bras de l'épaule")
        for t in (1, -1): m.pion("3", (3 * s, t, 20), "x"); m.pion("3", (t, 3 * s, 20), "y"); m.pion("2", (4.5 * s, 2 * t, 20), "x"); m.pion("2", (2 * t, 4.5 * s, 20), "y")
    m.etape()
    for q in q4: q.br("32000", (5, 5), (1, 2), ZTO, nom="brique d'attache").M[:3, :3] = rot("z", 90) @ B / U; q.br("32000", (1, 2), (5, 5), ZTO, nom="brique d'attache")
    m.etape()
    for s in (1, -1):
        for z in (25, 26, 27): m.poutre(3, (3 * s, -1, z), "y", "x", "jaune", "virole"); [m.pion("2", (2.5 * s, y, z), "x") for y in (1, -1) if z > 25]
        m.poutre(3, (-1, 3 * s, 25), "x", "y", "jaune", "virole"); [m.pion("2", (x, 2.5 * s, 25), "y") for x in (1, -1)]
        m.pose("15458", "jaune", (0, 3 * s, 31), np.stack([dire("z"), dire("x") * s, dire("y") * s], 1), "panneau du fût"); [m.pion("2", (x, 2.5 * s, z), "y") for x in (1, -1) for z in (27, 35)]
    m.etape()


COTE = ((4, 3, 4), (2, 3, 4), (3, 4), (3, 2))              # longueurs des briques en pente d'un côté, rang par rang : les joints ne se superposent pas


def toit(m):
    """La pyramide : quatre rangs de briques à 45 degrés, de 15 tenons de côté à 7, posés sur les jambes et serrés autour du fût."""
    m.sous("portique_toit", "La pyramide", sur=["portique_epaules", "fut"])
    for j, L in enumerate(COTE):
        for q in coins(m): q.angle("3045", 7 - j, 7 - j, ZTO + H * j, nom="angle de la pyramide")
        for s in (1, -1):
            x = -(5 - j)
            for n in L: p = {2: "3039", 3: "3038", 4: "3037"}[n]; Coin(m, 1, s).br(p, (x, x + n - 1), (6 - j, 7 - j), ZTO + H * j, vers="v+", nom="pan de la pyramide"); Coin(m, s, 1).br(p, (6 - j, 7 - j), (x, x + n - 1), ZTO + H * j, vers="u+", nom="pan de la pyramide"); x += n
        if not j:
            for q in coins(m): q.br("2449", (3, 4), (7, 7), rang(7), vers="u-", nom="gousset"); q.br("2449", (7, 7), (3, 4), rang(7), vers="v-", nom="gousset")
        (m.note("Le premier rang se clipse sur les jambes et passe d'une jambe à l'autre ; les goussets pendent dessous.") if not j else None); m.etape()


def habillage(m):
    """Ce qui cache les pions du mât : deux panneaux debout et les quatre angles coupés du fût. Se monte après le mât."""
    m.sous("habillage", "Tôles du fût", sur=["fut", "mat", "portique_toit"])
    for s in (1, -1): m.pose("15458", "jaune", (3 * s, 0, 33), np.stack([dire("z"), dire("-y") * s, dire("x") * s], 1), "panneau du fût")
    m.note("Ces deux panneaux s'enfilent sur les bouts des pions qui tiennent le mât."); m.etape()
    for q in coins(m):
        for k in range(6): q.angle("87620", 3, 3, ZCOL + H * k, nom="angle du fût")
        m.etape()
        q.br("6541", (3, 3), (2, 2), ZCOL + 6 * H, nom="verrou de l'angle"); q.br("3005", (2, 2), (3, 3), ZCOL + 6 * H); m.pion("3b", q.pt(3, 2, 32), -q.V, "jaune", "verrou de l'angle")
        for k in range(7, 11): q.angle("87620", 3, 3, ZCOL + H * k, nom="angle du fût")
        for k, p in enumerate(("2420", "2420", "14719")): q.angle(p, 3, 3, ZCOL + 11 * H + .4 * k, nom="corniche")
        (m.note("Le pion à bague bloque l'angle contre le panneau.") if q.sx * q.sy > 0 and q.sx > 0 else None); m.etape()


def plateforme(m):
    """Cadre octogonal de la plateforme, une couche à z = 40, posé sur des consoles à z = 39. Les douze trous de PLATEFORME restent libres pour la couronne du pivot."""
    m.sous("plateforme", "La plateforme", sur=["fut", "habillage"])
    for s in (1, -1): [m.pose("39793", "jaune", (0, r * s, 38), DEB_Y, "console") for r in (3, 4)]; [m.pion("3", (x, 3 * s, 38), "y") for x in (1, -1)]; [m.pion("2", (x, 4 * s, 39.5), "z") for x in (1, -1)]; [m.pion("2", (3 * s, y, 38.5), "z") for y in (1, -1)]
    m.note("Quatre pions dépassent du haut des deux panneaux : ils tiennent le cadre droit."); m.etape()
    for s in (1, -1):
        [m.poutre(n, (x * s, -(n // 2), 39), "y", "z", "jaune", "longeron") for x, n in ((3, 7), (4, 5), (5, 7))]
        for t in (1, -1): m.poutre(5, (2 * s, 2 * t, 39), (0, t, 0), "z", "jaune", "console")
        m.pion("2", (4 * s, 0, 39.5), "z")
    for q in coins(m): [m.pion("2", q.pt(u, v, 39.5), "z") for u, v in ((2, 3), (2, 4), (2, 5), (3, 3), (5, 3), (4, 1), (4, 2), (5, 2))]
    for s in (1, -1):
        m.poutre(7, (-3, 4 * s, ZPF), "x", "z", "jaune", "plancher"); m.poutre(5, (-2, 5 * s, ZPF), "x", "z", "jaune", "plancher"); [m.poutre(5, (2 * t, 3 * s, ZPF), (t, 0, 0), "z", "jaune", "plancher") for t in (1, -1)]
        for y in range(-2, 3): m.poutre(2, (4 * s, y, ZPF), (s, 0, 0), "z", "jaune", "plancher")
    m.note("Montez ce cadre à part, à l'envers sur la table : le plancher, les pions, puis les poutres de dessous. Retournez-le et posez-le d'un bloc."); m.etape()


def garde(m):
    """Bord octogonal et garde-corps : poteaux aux points (±6, ±3) et (±2, ±6), à 5 tenons l'un de l'autre en diagonale (triangle 3-4-5)."""
    m.sous("portique_garde", "Le garde-corps", sur="plateforme")
    for q in coins(m):
        m.axe(4, q.pt(6, 3, 43.5), "-z", "gris_fonce", "poteau", arret=True); m.axe(5, q.pt(2, 6, 43.5), "-z", "brun_rouge", "poteau", arret=True); m.bague(q.pt(6, 3, 41), "z", c="jaune"); [m.bague(q.pt(2, 6, z), "z", c="jaune") for z in (40, 41)]
    m.etape()
    for s in (1, -1): m.fine(7, (6 * s, -3, 41.75), "y", "z", "jaune", "lisse"); m.fine(5, (-2, 6 * s, 41.75), "x", "z", "jaune", "lisse")
    for q in coins(m): m.fine(6, q.pt(6, 3, 42.25), q.pt(-4, 3, 0), "z", "jaune", "lisse")
    m.etape()
    for q in coins(m): m.bague(q.pt(6, 3, 43), "z", c="jaune"); m.bague(q.pt(2, 6, 43), "z", c="jaune")
    m.etape()


def portique(azimut=0., avance=.5, crochet=.5):
    m = Modele("portique"); voie(m)
    for q, n in zip(coins(m), ("gv", "gr", "dv", "dr")): bogie(m, q, n)
    for s in (1, -1): flanc(m, s)
    etoile(m); epaules(m); fut(m); toit(m); habillage(m); plateforme(m); garde(m); m.infos = {}; return m


if __name__ == "__main__":
    from controle import *
    m = portique(); rapport(m, 25, mob=False); montage(m)

"""Le château du Grand Éléphant : les balcons sculptés des deux flancs, leurs portes à pignon, la terrasse du dos et sa grande voile.
Repère général (x vers l'avant, y vers la gauche, z vers le haut, en tenons). Sur les balcons, v = |y| ; le flanc droit est l'image du flanc gauche dans un miroir.
Trois morceaux séparés, qui se posent et se retirent : la terrasse s'enfonce sur la plateforme du corps (z = 34) ; chaque balcon tient par six pions dans les poutres verticales du corps (x = 4, 9, 14)."""
import functools, math, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from modele import *
from volume import dedans
from pieces import boite
SOL_B = 58.25                                                            # dessus du plancher des balcons, en plaques (z = 23,3) : les trous des deux rangs de briques percées tombent alors à z = 22 et 24
XV, ZV, PENTE = 6., 44.7, math.degrees(math.asin(.25))                   # voile : milieu, hauteur des articulations du haut, angle entre deux lés (triangle 1-2-2 : aucun trou forcé)
BOIS, CLAIR, OMBRE, FER = "nougat", "beige", "orange_fonce", "noir"      # bois doré, bois clair des moulures, bois foncé, fer forgé
AZUR, CIEL = 322, 212                                                    # filets turquoise, bleu des lucarnes
COIN = {"30357": 0, "79491": 0}                                          # quarts de tour qui mettent l'arrondi vers (+x, +y) ; 1 pour les autres pièces de coin
TOURNE = {(1, 1): 0, (-1, 1): 1, (-1, -1): 2, (1, -1): 3}


def fin(m, note=""):
    """Ferme l'étape en cours, avec son explication."""
    if note: m.note(note)
    m.etape()


@functools.lru_cache(None)
def miroir(p, r):
    """Quarts de tour qui donnent l'image de la pièce p (posée avec r quarts de tour) dans le miroir y → -y."""
    from scipy.spatial import cKDTree
    a, b = boite(p); P = (dedans(p, .5, 2) - (a + b) / 2) @ B.T / U; T = lambda k: P @ np.round(rot("z", 90 * k)).T; M = cKDTree(T(r) * [1, -1, 1]); return min(range(4), key=lambda k: (M.query(T(k))[0].mean().round(3), (k - r) % 4))


class Flanc:
    """Pose sur un flanc : s = +1 à gauche, -1 à droite. x et v : coin bas, d : hauteur en plaques au-dessus du plancher."""
    def __init__(self, m, s): self.m, self.s = m, s
    def __call__(self, p, c, x, v, d, r=0, nom=""):
        if self.s < 0: a, b = boite(p); r2 = miroir(p, r); l = (b - a)[2 if r % 2 == 0 else 0] / U; return self.m.brique(p, c, x, -v - l, SOL_B + d, r2, nom)
        return self.m.brique(p, c, x, v, SOL_B + d, r, nom)
    def coin(self, p, c, x, v, d, cote): return self(p, c, x, v, d, COIN.get(p, 1) + TOURNE[cote, 1])
    def dehors(self, p, c, x, v, z, tour=0):
        """Pièce plate couchée sur des tenons de côté, face vers l'extérieur ; x, z : son centre, v : la face qui la porte."""
        s = self.s; m = np.stack([dire("x"), np.array([0, 0, -s * 1.]), np.array([0, s * 1., 0])], 1); return self.m.pose(p, c, (x, s * (v + PL), z), m @ rot("z", 90 * tour))
    def tete(self, x, v, d, sens, bec):
        """Tête sculptée sur le tenon de côté d'une brique posée en d : une dent pointée vers l'extérieur (bec d'oiseau) ou vers le bas (trompe d'éléphant)."""
        h = dire("x") * sens; zl = np.array([0, -self.s * 1., 0]) if bec else dire("z"); R = np.stack([np.cross(zl, h), zl, h], 1); p = np.array([x, self.s * v, (SOL_B + d + 3) * PL - .5]) + h * PL
        self.m.pose("49668", CLAIR, p, R, "tête sculptée"); self.m.pose("98138", CLAIR, p + h * PL, R, "tête sculptée")


# --- balcon -------------------------------------------------------------------------------------------------------------------------------
def balcon(f):
    """Fond mouluré, plancher et garde-corps. Couches de bas en haut, chacune en retrait d'un tenon ou à l'aplomb de la suivante."""
    m = f.m; n = "g" if f.s > 0 else "d"; m.sous("balcon_" + n, "Balcon " + ("gauche" if f.s > 0 else "droit"))
    for x, l in ((1, "3710"), (5, "3034"), (13, "3710")): f(l, FER, x, 9.5 if l == "3034" else 10.5, -12)
    for x, c in ((1, -1), (15, 1)): f.coin("79491", "rouge", x, 10.5, -11, c)
    for x, l in ((3, "3034"), (11, "3020")): f(l, "rouge", x, 10.5, -11)
    fin(m, "Le balcon se monte en partant du dessous, comme un bateau : noir, filet rouge, puis les moulures.")
    for x, c in ((1, -1), (15, 1)): f.coin("85080", BOIS, x, 10.5, -10, c)
    for x in (3, 7, 11): f("3010", BOIS, x, 11.5, -10)
    m.etape()
    for x, c in ((0, -1), (15, 1)): f.coin("30357", BOIS, x, 10.5, -7, c)
    for x, l in ((3, "3035"), (11, "3031")): f(l, BOIS, x, 9.5, -7)
    m.etape()
    for x, c in ((0, -1), (15, 1)): f.coin("30357", OMBRE, x, 10.5, -6, c)
    for x in (3, 9): f("3032", OMBRE, x, 9.5, -6)
    m.etape()
    f("32018", FER, 2, 9.5, -5, nom="brique d'accroche")
    for x, v in ((1, 10.5), (5, 11.5), (9, 11.5), (13, 10.5)): f("3001", FER, x, v, -5)
    fin(m, "La longue brique percée est du côté du corps : ses trous recevront les pions.")
    for x, c in ((-1, -1), (15, 1)): f.coin("30565", "vert_fonce", x, 10.5, -2, c)
    for x, l in ((3, "3035"), (11, "3031")): f(l, "vert_fonce", x, 9.5, -2)
    for x, l in ((3, "3460"), (11, "3710")): f(l, "vert_fonce", x, 13.5, -2)
    m.etape()
    for x, c in ((-1, -1), (15, 1)): f.coin("30565", BOIS, x, 10.5, -1, c)
    for x, l in ((3, "3031"), (7, "3035")): f(l, BOIS, x, 10.5, -1)
    for x, l in ((2, "3666"), (8, "3460")): f(l, BOIS, x, 9.5, -1)
    fin(m, "Cette couche recouvre les joints de la couche verte : elle rend le plancher solide.")
    for x, c in ((-1, -1), (15, 1)): f.coin("48092", BOIS, x, 10.5, -5, c)
    for x in (3, 9): f("3004", BOIS, x, 13.5, -5)
    for x in (5, 11): f("30414", BOIS, x, 13.5, -5, 2)
    fin(m, "Retourner le balcon : cette moulure s'enfonce par-dessous, tenons de côté vers l'extérieur.")
    f.dehors("87079", FER, 13, 14.5, 22.5)
    for x, p, tg, td in ((5.5, "25269", 2, 3), (6.5, "24246", 2, 0), (7.5, "24246", 2, 0), (8.5, "25269", 1, 0)): f.dehors(p, AZUR, x, 14.5, 22., tg if f.s > 0 else td)      # guirlande : arrondis vers le bas
    f("32018", FER, 2, 9.5, 0, nom="brique d'accroche")
    for x in (4, 9, 14):
        for z in (22, 24): m.pion("2", (x, f.s * 9.5, z), nom="attache au corps")
    fin(m, "Six pions dépassent vers le corps : ils entrent dans ses trois poutres verticales.")
    for x, c in ((-1, -1), (15, 1)): f.coin("30056", FER, x, 10.5, 0, c)
    for x in (3, 7, 11): f("30055", FER, x, 13.5, 0)
    for x, l in ((3, "2431"), (9, "3069b"), (11, "3069b")): f(l, "brun_rouge", x, 12.5, 0)
    fin(m, "Les emplacements sans plaque lisse sont ceux des passagers.")


# --- façade -------------------------------------------------------------------------------------------------------------------------------
def pente(f, c, x, v, d, vers): f("3040b", c, x, v, d, 1 if vers > 0 else 3)


def pignon(f, x, v, d, larg, c, centre, sommet):
    """Triangle de briques en pente, large de larg à la base. centre : couleur du motif en gradins ; sommet : pièce et couleur du haut."""
    for k in range(larg // 2 - 1):
        l = larg - 2 * k; pente(f, c, x + k, v, d + 3 * k, -1); pente(f, c, x + k + l - 2, v, d + 3 * k, 1)
        if l > 4: f({4: "3010", 2: "3004"}[l - 4], centre, x + k + 2, v, d + 3 * k)
    f(sommet[0], sommet[1], x + larg // 2 - 1, v, d + 3 * (larg // 2 - 1), 1 if sommet[0] == "3044b" else 0)


def bulbe(f, x, v, d, anneaux):
    """Petit bulbe : pièces rondes empilées, de bas en haut."""
    for p, c, h in anneaux: f(p, c, x, v, d); d += h


def porte(f, x, larg, h, grande):
    """Une porte-fenêtre sous son pignon. x, larg : le corps de la porte ; h : hauteur de la corniche, en plaques."""
    m = f.m; X = (x, x + larg - 1)
    f("87079" if grande else "3068b", "brun_rouge", x + 1, 10.5, 0)
    for a in X:
        f("3023b", CLAIR, a, 10.5, 0, 1)
        for k in range((h - 1) // 3): f("3004", BOIS, a, 10.5, 1 + 3 * k, 1)
        if (h - 1) % 3: f("3023b", BOIS, a, 10.5, h - 1, 1)
    fin(m, "Les montants dorés de la porte.")
    for k in range((h - 3) // 3): f("3009" if grande else "3010", FER, x, 9.5, 3 + 3 * k)
    if not grande: [f("3710", FER, x, 9.5, k) for k in (h - 2, h - 1)]
    fin(m, "Le fond noir figure le salon.")
    for a, sens in ((x - 1, -1), (x + larg, 1)):                       # piliers : une petite tête sculptée tournée vers le dehors, puis un bulbe
        f("3005", BOIS, a, 10.5, 0); f("87087", BOIS, a if sens > 0 else a - .2, 10.5, 3, sens % 4); f.tete(a + (sens > 0), 11, 3, sens, not grande and sens > 0)
        bulbe(f, a, 10.5, 6, (("3024", AZUR, 1), *((("3062b", "rouge", 3),) if grande else (("6141", "blanc", 1),)), ("6141", "vert_fonce", 1), ("6141", "rouge", 1), ("6141", "blanc", 1), ("4589", CLAIR, 3)))
        fin(m, "Un pilier : une tête sculptée tournée vers le dehors, puis un bulbe de pièces rondes." if sens < 0 else "")
    if grande: [f("3010", "bleu_sable", 6, 9.5, 3 + 3 * k) for k in range(4)]; f("4477", CLAIR, 6, 9.5, 15, nom="linteau"); fin(m, "Le mur bleu sépare les deux portes. Le long linteau le relie au fond de la grande porte.")
    f("6141", "trans_jaune", x + larg // 2 - 1, 11.5, h - 1, nom="lanterne"); f("3832" if grande else "3034", CLAIR, x - 2, 10.5, h); f("3666" if grande else "3710", CLAIR, x, 9.5, h)
    fin(m, "La corniche coiffe les montants et les bulbes ; la lanterne pend dessous.")
    pignon(f, x - 1, 11.5, h + 1, larg + 2, "rouge", CLAIR, ("3044b", "rouge")); fin(m, "Pignon rouge et son motif clair en gradins.")
    f("3795" if grande else "3020", CLAIR, x, 9.5, h + 1); [f("3024", CLAIR, a, 10.5, h + 1) for a in (x - 1, x + larg)]; pignon(f, x - 1, 10.5, h + 2, larg + 2, CLAIR, CLAIR, ("3004", "vert_fonce")); fin(m, "Même triangle, une plaque plus haut : c'est la moulure claire qui borde le rouge.")
    f("3009" if grande else "3010", FER, x, 9.5, h + 2); pignon(f, x, 9.5, h + 5, larg, "bleu_sable", FER, ("3004", "bleu_sable")); fin(m, "Le toit bleu, contre le corps.")
    for a in (x - 2, x + larg + 1): bulbe(f, a, 10.5, h + 1, (("6141", "vert_fonce", 1), ("3062b", "rouge", 3), ("33291", "blanc", 1), ("15470", "or_perle", 2)) if grande else (("6141", "vert_fonce", 1), ("6141", "rouge", 1), ("33291", "blanc", 1), ("4589", CLAIR, 3)))
    d = h + 2 + 3 * (larg // 2) + 3; f("15573", "vert_fonce", x + larg // 2 - 1, 10.5, d); bulbe(f, x + larg / 2 - .5, 10.5, d + 1, (("33291", "blanc", 1), ("4589", "bleu", 3), ("98138", "jaune", 1)) if grande else (("33291", "rouge", 1), ("33291", "blanc", 1), ("4589", CLAIR, 3)))
    m.etape()


def facade(f):
    m = f.m; n = "g" if f.s > 0 else "d"; m.sous("facade_" + n, "Portes et lucarnes, côté " + ("gauche" if f.s > 0 else "droit"), sur="balcon_" + n)
    porte(f, 2, 4, 14, False); porte(f, 10, 6, 16, True)
    for x, n in ((6, 1), (7, 2), (8, 1)):
        for k in range(n): f("3005", CLAIR, x, 9.5, 16 + 3 * k)
        f("4070" if x < 8 else "3005", CLAIR, x, 9.5, 16 + 3 * n, 2); f("35464", CIEL, x, 9.5, 19 + 3 * n); x < 8 and f.dehors("98138", "bleu_sable", x + .5, 10.3, (SOL_B + 19 + 3 * n) * PL - .5)
    fin(m, "Trois lucarnes à toit bleu entre les deux pignons.")


# --- terrasse -----------------------------------------------------------------------------------------------------------------------------
def terrasse(m):
    """Le pont du dos : trois couches de plaques croisées, x de -3 à 17, |y| < 8, coins arrondis ; un petit balcon rond à chaque bout."""
    m.sous("terrasse", "Terrasse du dos"); P = m.brique; Q = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    for x in (-6, 10): P("3034", FER, x, -1, 85, 0, "console du balcon rond")
    P("3795", FER, 5, -3, 85, 1, "pied")
    for y in (-7, 3): P("3030", FER, 2, y, 85)
    for sx, sy in Q: P("30565", FER, {-1: -2, 1: 12}[sx], {-1: -7, 1: 3}[sy], 85, 1 + TOURNE[sx, sy])
    fin(m, "Le dessous est noir. Le pied et les deux consoles sont les seules pièces qui s'enfoncent sur le dos de l'éléphant : la terrasse se retire en tirant dessus.")
    for sx, sy in Q: P("6003", CLAIR, {-1: -3, 1: 11}[sx], {-1: -8, 1: 2}[sy], 86, 1 + TOURNE[sx, sy])
    for y in (-8, 0): P("41539", CLAIR, 3, y, 86)
    for x in (-3, 11): P("3032", CLAIR, x, -2, 86)
    P("3021", FER, -6, -1, 86, 0, "console du balcon rond"); m.etape()
    for sx, sy in Q: P("30565", BOIS, {-1: -3, 1: 13}[sx], {-1: -8, 1: 4}[sy], 87, 1 + TOURNE[sx, sy])
    for y, x1, x2 in ((-8, 1, 9), (4, 5, 1)): P("3035", BOIS, x1, y, 87); P("3031", BOIS, x2, y, 87)
    for x in (-3, 13): P("3035", BOIS, x, -4, 87, 1)
    for x in (1, 5, 9): P("3035", "brun_rouge", x, -4, 87, 1)
    fin(m, "Le plancher recouvre tous les joints de la couche du dessous.")
    P("3020", FER, -5, -2, 87, 1, "console du balcon rond"); P("3023b", FER, -6, -1, 87, 1, "console du balcon rond"); [P("3023b", FER, 17, -1, z, 1, "console du balcon rond") for z in (86, 87)]
    for x in (-7, 13): P("11213", BOIS, x, -3, 88, 0, "balcon rond")
    fin(m, "Deux petits balcons ronds dépassent en porte-à-faux : un vers la tête, un plus grand vers la machine.")
    for x, sx in ((-7, -1), (16, 1)):
        for y, sy in ((0, 1), (-3, -1)): P("41823", FER, x, y, 89, 1 + TOURNE[sx, sy])
    for sx, sy in Q: P("30056", FER, {-1: -3, 1: 13}[sx], {-1: -8, 1: 4}[sy], 88, 1 + TOURNE[sx, sy])
    for y in (-8, 7):
        for x in (1, 5, 9): P("30055", FER, x, y, 88)
    fin(m, "Le garde-corps de fer fait le tour ; il s'ouvre sur les deux balcons ronds.")
    for q in (0, 180):                                                    # deux embases de mât, puis quatre bornes de haubans
        with m.dans(T4(rot("z", q), (XV, 0, 0))):
            for z in (88, 89): P("3021", FER, 0, 0, z, 1, "embase du mât")
            for y in (0, 2):
                P("32000", FER, 0, y, 90, 0, "embase du mât"); [P("3023b", FER, 0, y, z, 0, "embase du mât") for z in (93, 94)]; P("32000", FER, 0, y, 95, 0, "embase du mât"); P("3069b", FER, 0, y, 98)
        fin(m, "Une embase de mât : deux paires de briques percées, séparées par deux plaques." if not q else "")
    for q in (0, 180):
        with m.dans(T4(rot("z", q), (XV, 0, 0))): m.poutre(9, (1.5, 1.5, 36.7), "z", "y", FER, "mât"); [m.pion("3", (1.5, 1.5, z), "y", FER) for z in (36.7, 38.7)]
    fin(m, "Chaque mât est pris entre deux paires de briques percées et tenu par deux pions.")
    for x in (4, 7):
        for y in (-7, 5): P("3004", BOIS, x, y, 88, 1, "borne de hauban"); P("32000", FER, x, y, 91, 1, "borne de hauban"); P("3069b", FER, x, y, 94, 1)
    m.etape()
    for x, y in ((0, 3), (4, 3), (9, 3), (0, -5), (4, -5), (9, -5), (9, -3), (9, -1), (9, 1)): P("87079", "brun_rouge", x, y, 88)
    fin(m, "Quelques lames de parquet.")


# --- voile --------------------------------------------------------------------------------------------------------------------------------
def equerre(m, a, sens):
    d = dire("x") * sens; m.pose("32140", FER, a, np.stack([dire("-z"), d, np.cross(dire("-z"), d)], 1), "poutre faîtière")


def toile(m, Y, x0):
    """Un lé de toile, deux tenons de large, bombé vers le haut ; Y : demi-longueur."""
    z = .5 / PL
    for y, r in ((-Y, 0), (Y - 8, 2)): m.brique("42918", CLAIR, x0, y, z + 1, r, "toile")
    m.brique({4: "3020", 6: "3795", 8: "3034"}[2 * (Y - 6)], CLAIR, x0, 6 - Y, z + 1, 1, "toile"); m.brique({2: "3022", 4: "3020", 6: "3795"}[2 * (Y - 7)], CLAIR, x0, 7 - Y, z + 2, 1, "toile")
    if Y > 8: m.brique({2: "3068b", 4: "87079"}[2 * (Y - 8)], CLAIR, x0, 8 - Y, z + 3, 1, "toile")


def arceau(m, Y, x0):
    """Un arceau noir : brique percée dessous, plaques lisses dessus. Celui du bout tient aussi la pointe de la voile."""
    z = .5 / PL; n = 8 if Y == 10 else 6
    for s in (1, -1): m.brique({8: "3702", 6: "3894"}[n], FER, x0, Y + 1 - n if s > 0 else -Y - 1, z - 3, 1, "arceau"); m.brique("24246", FER, x0, Y if s > 0 else -Y - 1, z, 2 if s > 0 else 0, "bout d'arceau")
    if Y > 8:
        y = -Y
        for l in {10: (8, 4, 8), 9: (6, 6, 6)}[Y]: m.brique({8: "4162", 6: "6636", 4: "2431"}[l], FER, x0, y, z + 1, 1, "arceau"); y += l
        return
    m.brique("3544", CLAIR, x0 + 1, -8, z, 0, "pointe de la voile"); m.brique("3545", CLAIR, x0 + 1, 0, z, 2, "pointe de la voile")
    for y, p in ((-8, "3068b"), (-6, "87079"), (-2, "87079"), (2, "87079"), (6, "3068b")): m.brique(p, FER, x0, y, z + 1, 1, "arceau")


def pan(m):
    """Une demi-voile : trois lés articulés, chacun baissé d'un cran de plus. Une poutre de 3 ferme chaque pli en triangle : l'angle est fixe."""
    M = T4(None, (1.5, 0, 0)); A = np.array([math.sin(math.radians(PENTE)), 0, -math.cos(math.radians(PENTE))])
    for k, Y in ((1, 10), (2, 9), (3, 8)):
        M = M @ T4(rot("y", PENTE)); lane = -1.5 if k % 2 else -.5; z = .5 / PL
        with m.dans(M):
            equerre(m, (0, lane, 0), 1); m.pion("ap", (0, -1, 0), "-y" if k % 2 else "y"); m.poutre(3, A + [0, -2.5, 0], np.array([2., 0, 0]) - A, "y", FER, "entretoise")
            if k == 2: m.pion("2", A + [0, -2, 0])
            if k == 3: m.pion("3", A + [0, -1.5, 0])
            for y in ((-1, 0) if k % 2 else (-2, 0)): m.brique("32000", FER, .5, y, z - 3)
            m.pion("3", (2, -1.5, 0)); m.pion("3", (1, -.5, 0)); fin(m, "Une petite poutre de trois trous ferme le pli : l'angle entre deux bandes de toile est fixe." if k == 1 else "")
            if Y == 9: L = [("3460", .5, -9), ("4477", .5, -1), ("3832", 1.5, -9), ("3034", 1.5, 1)]
            else: L = [(p, x, y) for y in (-Y, 0) for p, x in ((("4477", .5), ("3832", 1.5)) if Y == 10 else (("3460", .5), ("3034", 1.5)))]
            for p, x, y in L: m.brique(p, CLAIR, x, y, z, 1, "toile")
            m.etape(); toile(m, Y, .5); arceau(m, Y, 2.5); fin(m, "La pointe de la voile est prise sous les plaques noires du dernier arceau." if k == 3 else "")
        M = M @ T4(None, (3, 0, 0))


def hauban(m, s, haut):
    """Une barre fine entre une borne du pont et le deuxième trou d'un arceau du milieu ; s : côté ; haut : pose seulement le pion du haut."""
    h, b = np.array([.5, s * 9, 0]), np.array([.5, s * 6.5, 37.1 - ZV]); d = unit(h - b)
    if haut: m.pion("2", h + [.5, 0, 0], "x"); return
    for a, u in ((b, d), (h, -d)):
        m.pose("32013", FER, a, np.stack([dire("x"), -u, np.cross(dire("x"), -u)], 1), "attache de hauban")
        if u is d: m.pion("2", a + [.5, 0, 0], "x"); m.axe(7, b + d * .5, d, FER, "hauban")


def voile(m):
    """La grande voile en éventail : sept lés de toile, huit arceaux, deux pointes, deux mâts et quatre haubans."""
    m.sous("voile", "Grande voile", sur="terrasse")
    def haubans(haut):
        for q in (0, 180):
            with m.dans(T4(rot("z", q))): hauban(m, 1, haut); hauban(m, -1, haut)
    with m.dans(T4(None, (XV, 0, ZV))):
        haubans(False); fin(m, "Les quatre haubans se dressent sur leurs bornes. Leur longueur tombe juste : triangle de 7,6 sur 2,5 sur 8.")
        for q in (0, 180):
            with m.dans(T4(rot("z", q))): m.pion("ap", (1.5, 1, 0), "-y"); equerre(m, (-1.5, -.5, 0), 1); m.brique("32000", FER, -1, -2, .5 / PL - 3); m.pion("3", (.5, -.5, 0))
        for y in (-10, 0): m.brique("3030", CLAIR, -2, y, .5 / PL, 1, "toile")
        fin(m, "Deux équerres se croisent entre les mâts : elles portent le milieu de la voile.")
        toile(m, 10, -1); m.etape(); arceau(m, 10, 1); arceau(m, 10, -2); fin(m, "La bande de toile du milieu, la plus haute, est horizontale.")
        haubans(True); fin(m, "Un pion par hauban, poussé depuis l'extérieur à travers l'arceau.")
        for q in (0, 180):
            with m.dans(T4(rot("z", q))): pan(m)
        for q in (0, 180):
            with m.dans(T4(rot("z", q))): m.axe(5, (1.5, 2, -1), "-y", "beige_fonce", arret=True); m.bague((1.5, -1.5, -1)); m.bague((1.5, .5, -1))
        fin(m, "Deux axes à tête traversent le mât et l'équerre voisine.")


# --- passagers ----------------------------------------------------------------------------------------------------------------------------
RX = lambda a: np.array([[1, 0, 0], [0, math.cos(math.radians(a)), -math.sin(math.radians(a))], [0, math.sin(math.radians(a)), math.cos(math.radians(a))]])
BRAS = {s: np.array([[.9855, s * .1699, 0], [-s * .1699, .9855, 0], [0, 0, 1]]) for s in (1, -1)}
MAIN = {s: np.array([[.942, -s * .335, .0072], [s * .2404, .6906, -.6821], [s * .2336, .6409, .7312]]) for s in (1, -1)}
PASSAGERS = dict(                                                         # x, y, dessus du sol, cap (0 = vers l'avant), torse, jambes, visage, coiffure, bras gauche et droit (0 = tendus devant, 90 = levés)
    g=((8, 13, SOL_B * PL, 90, "bleu", "gris_fonce", "3626cp01", ("62810", "brun_rouge"), -40, 100), (14, 13, SOL_B * PL, 90, "blanc", "bleu", "3626bp02", ("85974", "noir"), 95, -45)),
    d=((8, -13, SOL_B * PL, -90, "vert", "beige", "3626cp01", ("4485b", "rouge"), 100, -40), (14, -13, SOL_B * PL, -90, "rouge", "noir", "3626cp01", ("92081", "brun_fonce"), -45, -40)),
    t=((-3.5, 0, 89 * PL, 180, "orange", "bleu_fonce", "3626bp03", None, 60, -45), (13.5, 4, 88 * PL, 0, "vert_fonce", "gris_fonce", "3626cp01", ("4485b", "bleu"), -45, 85),
       (13.5, -4, 88 * PL, 0, "rouge_fonce", "beige", "3626bp02", ("85974", "brun_rouge"), -45, -45), (3, 5.5, 88 * PL, 90, "bleu_azur", "noir", "3626cp01", ("92081", "noir"), 60, -45)))


def passager(m, x, y, z, cap, torse, jambes, visage, coiffe, bg, bd):
    """Une figurine debout, posée sur deux tenons."""
    n = "passager"; R = rot("z", cap) @ np.stack([dire("y"), dire("-x"), dire("z")], 1); P = lambda p, c, v, A=np.eye(3): m.pose(p, c, (x, y, z) + R @ (B @ np.asarray(v, float) / U), R @ B @ A @ np.linalg.inv(B), n)
    for p in ("3817c", "3816c"): P(p, jambes, (0, -28, 0))
    P("3815b", jambes, (0, -40, 0)); P("973", torse, (0, -72, 0))
    for p, s, a in (("3819", 1, bg), ("3818", -1, bd)): e = np.array([s * 15.552, -63, 0]); T = BRAS[s] @ RX(a); P(p, torse, e, T); P("3820", "jaune", e + T @ BRAS[s].T @ [s * 8, 17, -10], T @ BRAS[s].T @ MAIN[s])
    P(visage, "jaune", (0, -100, 0)); coiffe and P(*coiffe, (0, -100, 0)); m.etape()


def passagers(m, ou, sur, titre):
    m.sous("passagers_" + ou, titre, sur=sur)
    for q in PASSAGERS[ou]: passager(m, *q)


def chateau(phi=0., **p):
    """Tout le château. Rien ne bouge tout seul : la terrasse et les balcons se retirent d'un bloc."""
    m = Modele("chateau")
    for s, n, c in ((1, "g", "gauche"), (-1, "d", "droit")): f = Flanc(m, s); balcon(f); facade(f); passagers(m, n, "facade_" + n, "Passagers du balcon " + c)
    terrasse(m); voile(m); passagers(m, "t", "voile", "Passagers de la terrasse"); return m


if __name__ == "__main__":
    from controle import montage, rapport; import rendu
    m = chateau(); rapport(m, 14, mob=False); montage(m); rendu.planche(m.P, DON + "/brouillons/chateau/chateau.png", vues=((90, 5), (55, 25), (90, -30), (150, 30)), larg=1000, haut=900)

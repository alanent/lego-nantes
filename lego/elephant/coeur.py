"""Le cœur du Grand Éléphant : caisson du corps, train d'engrenages et quatre pattes à hanche, genou et cheville.
Repère : x vers l'avant (hanche arrière en x = 0, hanche avant en x = 16), y vers la gauche, z vers le haut ; tout en tenons ; sol en z = SOL.
Couches en |y| : 2 longerons, 3 cadres de flanc, 4 grandes roues et cuisse intérieure, 5 bielle de genou, tige et tibia, 6 bielle de hanche, renvoi et tibia, 7 cuisse extérieure et son balancier.
phi : angle du mécanisme en degrés ; un tour = un pas complet de chaque patte."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modele import *
SOL, HZ, HX = .3, 21., (0., 16.)                                         # sol (pneus de 43,2 mm, essieux en z = 3), hauteur des hanches, hanches arrière et avant
CX, CZ, RM = 3., 6., math.hypot(1.5, .5)                                 # la manivelle vue de la hanche ; rayon du trou de la roue de 40 dents qui sert de maneton
CUISSE, TIBIA, BAL, LA, LB, REN, TIGE = 9., 9., 5., 4., 8., 5., 2.      # cuisse, tibia, balancier, bielle de hanche, bielle de genou, bras du renvoi, levier de la tige
ALLURE = {("ar", 1): 0., ("av", 1): 90., ("ar", -1): 180., ("av", -1): 270.}   # ordre des pas : arrière gauche, avant gauche, arrière droite, avant droite
ZA = 27.                                                                 # hauteur de la ligne d'arbres
XR, PIG = (3., 7., 11., 15., 19.), ("3649", "3648b", "3649", "3648b", "3649")


def balancier(px, pz, l, L, br):
    """Direction (degrés) d'un bras de longueur l tenu par une bielle L dont l'autre bout est en (px, pz)."""
    d = math.hypot(px, pz); return math.degrees(math.atan2(pz, px) + br * math.acos((l * l + d * d - L * L) / (2 * l * d)))


def angles(phi):
    """Angle de manivelle → (psi du maneton, theta de la cuisse, sigma du tibia) en degrés ; theta et sigma se comptent vers l'avant depuis la verticale."""
    psi = -phi; px, pz = CX + RM * math.cos(math.radians(psi)), CZ + RM * math.sin(math.radians(psi)); return psi, balancier(px, pz, BAL, LA, 1) - 90, balancier(px, pz, REN, LB, -1)


R_xz = lambda deg: rot("y", -deg)                                         # tourne de deg dans le plan x–z, de x vers z
repere = lambda deg, x, z: T4(R_xz(deg), (x, 0, z))
TROU = math.degrees(math.atan2(.5, 1.5))                                 # place du trou (1,5 ; 0,5) sur la roue de 40 dents


def roue_a(m, p, a, psi, axe="y", c="gris", nom=""):
    """Engrenage dont l'axe est y et dont une dent (x LDraw) pointe à psi degrés dans le plan x–z."""
    d = dire(axe); u = R_xz(psi) @ np.array([1., 0, 0]); return m.pose(p, c, a, np.stack([u, d, -np.cross(d, u)], 1), nom)


def engrene_avec(z1, psi1, vers, z2):
    """psi de la roue 2 pour que ses dents tombent dans les creux de la roue 1 ; vers : direction (degrés) du centre 1 au centre 2."""
    p1, p2 = 360 / z1, 360 / z2; return (vers + 180 - p2 * (.5 - (vers - psi1) / p1)) % 360


def train(phi, s):
    """Orientation (psi) des cinq roues d'un côté."""
    a = -(phi + ALLURE["ar", s]) - TROU; r = [a]
    for z1, z2 in ((40, 24), (24, 40), (40, 24), (24, 40)): r.append(engrene_avec(z1, r[-1], 0., z2))
    r[2] = r[0] + (0 if s > 0 else 180); r[4] = -(phi + ALLURE["av", s]) - TROU; return r      # même denture (modulo 9 degrés), mais l'arbre commun aux deux flancs impose le quart de tour


def pose_patte(ou, s, phi):
    """Repères mobiles d'une patte : dictionnaire hanche, genou, cheville (points), th, si (degrés), cuisse, tibia (matrices 4x4 : origine à l'articulation du haut, z le long du membre vers le haut)."""
    x0 = HX[ou == "av"]; psi, th, si = angles(phi + ALLURE[ou, s]); P = lambda deg, l: np.array([l * math.sin(math.radians(deg)), 0, -l * math.cos(math.radians(deg))]); H = np.array([x0, 0, HZ]); G = H + P(th, CUISSE)
    return dict(hanche=H, genou=G, cheville=G + P(si, TIBIA), th=th, si=si, psi=psi, maneton=H + [CX + RM * math.cos(math.radians(psi)), 0, CZ + RM * math.sin(math.radians(psi))], cuisse=repere(th, x0, HZ), tibia=repere(si, G[0], G[2]))


def patte(m, ou, s, phi):
    """Une patte complète. ou : « ar » ou « av » ; s : +1 à gauche, -1 à droite."""
    q = pose_patte(ou, s, phi); H, pin = q["hanche"], q["maneton"]; Y = lambda y: np.array([0, s * y, 0.]); ext = "y" if s > 0 else "-y"
    m.sous(f"patte_{ou}_{'g' if s > 0 else 'd'}", f"Patte {'avant' if ou == 'av' else 'arrière'} {'gauche' if s > 0 else 'droite'}", sur="engrenages")
    with m.dans(q["tibia"]):
        m.poutre(9, Y(5) + [0, 0, -9], "z", "y", "noir", "tibia"); m.pose("32526", "noir", Y(6) + [0, 0, -4], np.stack([dire("-x"), dire("z"), dire("y")], 1), "genou coudé"); m.poutre(5, Y(6) + [0, 0, -9], "z", "y", "noir", "tibia"); [m.pion("2", Y(5.5) + [0, 0, -k]) for k in (2, 4, 6, 8)]
    m.etape()
    with m.dans(q["cuisse"]):
        m.poutre(11, Y(4) + [0, 0, -9], "z", "y", "noir", "cuisse intérieure"); m.poutre(15, Y(7) + [0, 0, -9], "z", "y", "noir", "cuisse et balancier"); m.axe(4, Y(3.5) + [0, 0, -9], ext, "noir", "axe du genou"); m.bague(Y(5) + [0, 0, -9])
    m.etape()
    with m.dans(repere(q["si"], H[0], H[2])): m.poutre(9, Y(6) + [-3, 0, 0], "x", "y", "gris", "renvoi du genou")
    a = H + R_xz(q["si"]) @ np.array([-TIGE, 0, 0]); d = unit(q["genou"] - H); m.poutre(11, a + Y(5) - d, d, "y", "gris", "tige du genou"); m.pion("2l", a + Y(5.5)); m.pion("2l", a + d * CUISSE + Y(5.5)); m.etape()
    t = H + R_xz(q["th"]) @ np.array([0, 0, BAL]); r = H + R_xz(q["si"]) @ np.array([REN, 0, 0])
    m.poutre(9, r + Y(5), pin - r, "y", "rouge", "bielle du genou"); m.pion("2l", r + Y(5.5)); m.poutre(5, t + Y(6), pin - t, "y", "rouge", "bielle de la hanche"); m.pion("2l", t + Y(6.5)); m.pion("3l", pin + Y(5), nom="maneton"); m.etape()
    m.axe(8, H + Y(0), ext, "gris_fonce", "axe de la hanche", arret=True); m.bague(H + Y(1)); m.bague(H + Y(5)); m.etape(); return q


FL = np.stack([dire("x"), dire("z"), dire("-y")], 1)                    # cadre debout dans un flanc (plan x–z)
CO = np.stack([dire("y"), dire("x"), dire("-z")], 1)                    # cadre couché (plan x–y)
TR = np.stack([dire("y"), dire("z"), dire("x")], 1)                     # cadre en travers (plan y–z)
XF = (-3., 5., 13., 21.)                                                 # centres des quatre travées


def chassis(m):
    """Caisson : deux flancs (quatre cadres 5 x 7, longerons en haut et en bas), quatre cadres couchés, deux cadres d'about."""
    m.sous("chassis", "Caisson du corps")
    for s in (1, -1):
        for x in XF: m.pose("64179", "noir", (x, s * 3, 24), FL, "cadre de flanc")
        for x in HX: m.poutre(3, (x, s * 3, 21), "x", nom="palier de hanche")
        for x, z, n in ((-5, 27, 15), (11, 27, 15), (-5, 21, 9), (4, 21, 15), (19, 21, 7), (-3, 25, 15), (13, 25, 9)): m.poutre(n, (x, s * 2, z), "x", nom="longeron")
        for x, z in [(x, 21) for x in (-5, -1, 1, 2, 3, 7, 11, 15, 17, 18, 19, 23)] + [(x, 27) for x in (-5, -1, 23)] + [(x, 25) for x in (-1, 3, 7, 11, 15, 19)]: m.pion("2", (x, s * 2.5, z))
        m.note("Un flanc : posez les quatre cadres à plat, puis les longerons qui les relient. Les joints des longerons sont décalés exprès, le caisson ne doit plier nulle part." if s > 0 else "Le second flanc est le miroir du premier."); m.etape()
    for x in XF:
        m.pose("64179", "noir", (x, 0, 23), CO, "cadre couché")
        for s in (1, -1): [m.pion("2", (x + d, s * 2.5, 23)) for d in (-2, 2)]
    m.note("Les quatre cadres couchés réunissent les deux flancs."); m.etape()
    for x in (-6, 24):
        m.pose("39794", "noir", (x, 0, 25), TR, "cadre d'about")
        for s in (1, -1): [m.pion("3", (x, s * 3, z), "x") for z in (22, 24, 26)]
    m.etape()


def palier(m, x, sens, ks=(1, 3)):
    """Palier de l'arbre central en (x, 0, 27) : un moyeu à deux tourillons tenu par deux équerres boulonnées aux longerons, aux trous x + k sens (ceux que les pions du caisson laissent libres)."""
    m.pose("27940", "gris", (x, 0, ZA), np.stack([dire("y"), dire("z"), dire("x")], 1), "palier")
    for s in (1, -1):
        m.pose("32140", "noir", (x, s, ZA), np.stack([dire("z"), dire("x") * sens, np.cross(dire("z"), dire("x") * sens)], 1), "équerre du palier"); [m.pion("2", (x + k * sens, s * 1.5, ZA)) for k in ks]


def engrenages(m, phi):
    """Cinq roues par flanc. L'arbre d'entrée (y = 0, z = 27) vient de l'arrière et fait trois tours par pas ; l'arbre de tête part vers l'avant et en fait 5/3."""
    m.sous("engrenages", "Train d'engrenages", sur="chassis")
    for s in (1, -1):
        P = train(phi, s); d = "y" if s > 0 else "-y"
        for k in range(5): roue_a(m, PIG[k], (XR[k], s * 4, ZA), P[k], d, "gris" if k % 2 == 0 else "gris_fonce")
        for k in (0, 1, 3): m.axe(3, (XR[k], s * 4.5, ZA), "y" if s < 0 else "-y", "brun_rouge", arret=True, phase=s * P[k])
        m.etape()
    P = train(phi, 1); m.axe(9, (11, -4.5, ZA), "y", "gris", "arbre central", phase=-P[2]); m.axe(9, (19, -4.5, ZA), "y", "gris", "arbre avant", phase=-P[4])
    roue_a(m, "32498", (11, 1, ZA), P[2], "y", "gris", "couronne d'entrée"); roue_a(m, "3713", (11, -1, ZA), P[2]); roue_a(m, "69779", (19, 1, ZA), P[4], "y", "beige", "prise de mouvement de la tête"); roue_a(m, "3713", (19, -1, ZA), P[4]); m.etape()
    palier(m, -4, 1, (1, 2)); palier(m, 7, -1); palier(m, 22, 1, (2, 3)); m.etape()
    for x, a, n, z1, p1, bg in ((8.5, -7, 16, 36, P[2], 6), (20.5, 20, 8, 20, P[4], 23)):              # arbres longs : pignon de 12 calé sur la couronne
        t = arbre_x(z1, p1, -1 if x < 11 else 1); m.axe(n, (a, 0, ZA), "x", "noir", "arbre d'entrée" if x < 11 else "arbre de tête", phase=t); m.pose("69778", "gris", (x, 0, ZA), np.stack([rot("x", t) @ dire("y"), dire("x"), rot("x", t) @ dire("-z")], 1), "pignon"); m.pose("3713", "gris", (bg, 0, ZA), np.stack([rot("x", t) @ dire("y"), dire("x"), rot("x", t) @ dire("-z")], 1))
    m.etape()


def arbre_x(z1, psi1, cote):
    """Rotation (degrés autour de +x, comptés depuis +y) de l'arbre longitudinal à pignon de 12 pris sur une roue de z1 dents à y = 1 ; cote : -1 si le pignon est derrière la roue."""
    return (15. + cote * (psi1 - (180. if cote < 0 else 0.)) * z1 / 12)


def coeur(phi=0.):
    m = Modele("coeur"); chassis(m); engrenages(m, phi); m.infos = {(ou, s): patte(m, ou, s, phi) for ou in ("ar", "av") for s in (1, -1)}; return m


if __name__ == "__main__":
    from controle import *; import rendu
    m = coeur(float(sys.argv[1]) if len(sys.argv) > 1 else 20.); r = rapport(m, 14); montage(m); os.makedirs(DON + "/vues", exist_ok=True); rendu.planche(m.P, DON + "/vues/coeur.png", vues=((-90, 0), (-50, 18), (0, 0), (0, 89)), larg=900, haut=800)

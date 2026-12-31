"""Grue Titan jaune : cotes communes, repères mobiles, treillis de la flèche, trajet des ficelles, masses.
Repère : x vers la flèche (partie tournante à azimut 0) et le long des rails (partie fixe), y vers la gauche, z vers le haut ; tout en tenons ; table en z = 0 ; axe de rotation = verticale de (0, 0).
Échelle : 2 tenons par mètre. Couche |y| = k : la pièce va de k - 0,5 à k + 0,5."""
import math, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.dirname(os.path.abspath(__file__))),) if p not in sys.path]
from modele import *
JAUNE, NOIR, GRIS, GRIS_F = 14, 0, 71, 72

# --- partie fixe : rails, bogies, jambes, fût
ZR, ZG = 1.3, 2.                                                         # dessus du rail (trois plaques posées à z = 0,1) ; axe des galets 42610, rayon 0,7
YR, XB, XG = 7., 8., (2., 4., 6., 10., 12., 14.)                        # rails à y = ±7 ; pied de jambe et pivot du bogie à x = ±8 ; six galets par bogie (|x|)
ZET, ZPY = 14., 24.                                                      # étoile de poutres ; haut de la pyramide des jambes
COEUR = [(2., 1.), (2., -1.), (-2., 1.), (-2., -1.)]                     # quatre colonnes du fût, trous d'axe x à toutes les hauteurs entières de ZC0 à ZC1 ; vide intérieur |x|, |y| < 1,5
ZC0, ZC1 = 14., 38.
ZPF = 40.                                                                # cadre de la plateforme : couche unique, trous VERTICAUX aux points ci-dessous
PLATEFORME = [(sx * a, sy * b) for a, b in ((3., 4.), (4., 3.)) for sx in (1, -1) for sy in (1, -1)] + [(5., 0.), (-5., 0.), (0., 5.), (0., -5.)]

# --- pivot : mât fixe, couronne, anneau de guidage, sole tournante, butée haute
ZM0, ZM1 = 26., 60.                                                      # mât fixe 3 x 3 : premier et dernier trou de ses quatre colonnes (x = ±1, y = ±1, trous d'axe x)
ZDENT, ZANN = 41., 42.                                                   # couronne fixe de 60 dents intérieures (4 x 78442) ; anneau jaune fixe (77107) posé dessus
GUIDES = [(3., 0.), (-3., 0.), (0., 3.)]; PIGNON = (0., -3.)            # quatre pignons de 12 à axe vertical roulent dans la couronne et guident le bas de la tour ; celui de y = -3 est moteur
ZSO = 46.                                                                # centre des quatre cadres 64179 debout de la sole tournante (z de 42,5 à 49,5)
ZOR, XOR = 51., 1.                                                       # vis d'orientation : axe y, à x = XOR, sur un pignon de 8 porté par l'axe du pignon de 12
RMAT, RCOL = 2.45, 2.1                                                   # rayon permis au mât fixe entre z = 42,5 et 53 ; à la hauteur des pignons (z de 40,4 à 41,6)
CEINTURE = 43.                                                           # poutre de 7 (x de -3 à 3) en |y| = 4 qui ferme la sole, trous d'axe y
SOLE = [(sx * 3., z, 3) for sx in (1, -1) for z in (44., 46., 48.)] + [(sx * 2., z, 2) for sx in (1, -1) for z in (45., 47., 49.)]      # pions qui dépassent dans la couche |y| = 4 pour recevoir les murs : (x, z, longueur du pion)
ZPIN = (29., 37.)                                                        # pions de 3 (centre à |x| = 2, y = ±1) qui lient le mât au fût ; leur bout extérieur (|x| = 3) porte le panneau du fût centré à z = 33
ZB1, ZB2, ZBUT, ZTR = 64., 61., 65., 66.                                 # deux paliers du pivot (39793), butée (deux poulies 4185a), traverse de la tour

# --- tour tournante
YM = 4.; ZT0, ZT1 = 44., 75.                                             # couche des deux murs ; première et dernière rangée de trous
XPOTEAU = (-4., -3., 2., 3.)                                             # poteaux de jonction en |y| = 3, dernier trou à z = ZF

# --- flèche
YF, ZF, ZH, XAV, XAR = 4., 76., 88., 72., -48.                           # membrures en |y| = 4 ; axe de la membrure basse et de la partie plate du haut ; bouts
XSA, XSR = 4., -6.                                                       # sommets : la membrure haute est plate entre les deux, puis descend
PA, PR = .1444, .1440                                                    # pentes avant et arrière (tangente), choisies pour que montants et diagonales aient des longueurs entières
DIAGONALE_C = [(3, -2), (-5, 0)]                                          # panneau central : (x en haut à z = 88, x en bas à z = 76), longueur 13 (triangle 5-12-13), ferme gauche puis ferme droite
CONTREPOIDS = (-45., 4)                                                  # centre, et nombre conseillé de briques lestées 73090b (réglable de 2 à 6)
CADRES = [5. + 15 * k for k in range(-3, 5)]                             # centres des cadres à treillis 79767 (dessous) ; trous d'axe y en |y| = 2 à x = centre + (-7, -6, 0, 6, 7)
#            (rang s du trou sur la membrure haute, x du trou sur la membrure basse, longueur entre trous) ; s = 0 au sommet
MONTANTS_AV = [(0, 4, 12), (7, 11, 11), (14, 18, 10), (21, 25, 9), (28, 32, 8), (35, 39, 7), (42, 46, 6), (49, 53, 5), (56, 60, 4), (65, 67, 3)]
DIAGONALES_AV = [(3, 10, 12), (8, 17, 12), (16, 22, 10), (23, 29, 9), (29, 37, 9), (37, 45, 8), (43, 52, 8), (50, 57, 6), (57, 65, 6)]
MONTANTS_AR = [(0, -6, 12), (7, -13, 11), (14, -20, 10), (21, -27, 9), (28, -34, 8), (35, -41, 7), (42, -48, 6)]
DIAGONALES_AR = [(3, -12, 12), (8, -19, 12), (16, -24, 10), (23, -31, 9), (29, -39, 9), (38, -46, 7)]

# --- treuils, chariot, ficelles
XSALLE = (-17.5, -4.6); ZSALLE = (62.5, 73.5)
ZCO, YCO = 74.5, 1.38                                                    # ficelles sous la flèche : hauteur, et écart des deux brins du chariot (gorge de la poulie 4185a : rayon 1,38)
XSOR, XANC, XPOU = -7., 67.5, 70.                                        # sortie des ficelles de la salle ; point fixe du levage ; poulie de bout (axe vertical)
XC0, XC1, ACH, ZCH = 10., 63., 2.5, 73.15                                # chariot : centre de 10 à 63 ; demi-écart et hauteur de ses deux poulies ; sa grille est décalée de 0,15 en hauteur
ZCR0, ZCR1 = 6., 66.                                                     # axe de la poulie du moufle, crochet en bas et en haut


def phases(azimut):
    """Calage des dents de l'orientation, dans le repère tournant : (angle de l'axe du pignon autour de +z, angle de la vis 32905 autour de +y), en degrés. Valable pour le pignon de 12 et le pignon de 8 posés par m.roue(…, "z", phase) et la vis posée en (1, -3,5, 51) par m.roue("32905", …, "y", phase)."""
    return -5. * azimut, 135. + 40. * azimut


def tourne(azimut): return T4(rot("z", azimut))                          # partie tournante → repère général
def x_chariot(avance): return XC0 + (XC1 - XC0) * avance
def z_moufle(crochet): return ZCR0 + (ZCR1 - ZCR0) * crochet


def haut(s, sens=1):
    """Trou de rang s de la membrure haute : (x, z). sens : +1 devant, -1 derrière ; s = 0 au sommet."""
    t = math.atan(PA if sens > 0 else PR); return (XSA if sens > 0 else XSR) + sens * s * math.cos(t), ZH - s * math.sin(t)


def pente(sens=1): t = math.atan(PA if sens > 0 else PR); return np.array([sens * math.cos(t), 0, -math.sin(t)])      # direction de la membrure haute, en descendant


def cordes(avance=.5, crochet=.5):
    """Trajet des deux ficelles, partie tournante à azimut 0 : liste de dict(nom, points). Le chariot les met dans m.infos["cordes"], l'assembleur les tourne."""
    x, z = x_chariot(avance), z_moufle(crochet); g = YCO; b = [(x + s * (ACH - g), 0., ZCH) for s in (-1, 1)]; arc = [(x + g * math.cos(t), 0., z + g * math.sin(t)) for t in np.linspace(-math.pi, 0, 9)]
    q = lambda s: [(x + s * ACH - s * g * math.sin(t) * (1 if s > 0 else 1), 0., ZCH + g * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)]
    av, ar = q(-1), q(1)[::-1]; bout = [(XPOU + g * math.sin(t), -g * math.cos(t), ZCO) for t in np.linspace(0, math.pi, 9)]
    return [dict(nom="levage", points=[(XSOR, 0., ZCO), *av, *arc, *ar, (XANC, 0., ZCO)]), dict(nom="chariot, brin arrière", points=[(XSOR, g, ZCO), (x - 4., g, ZCO)]), dict(nom="chariot, brin avant", points=[(XSOR, -g, ZCO), *bout, (x + 4., g, ZCO)])]


def longueur(points): P = np.array(points); return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


# --- masses : volume de la pièce x 1,05 g/cm3, sauf les pièces lestées, pesées (BrickLink, voir recherche_titan.json)
PESEES = {"73090b": 53.3, "80428": 41.2}


def masse(poses):
    """Masse (g) et centre de gravité (tenons) d'une liste de pièces."""
    from volume import volume
    M = 0.; G = np.zeros(3)
    for q in poses:
        o, s = volume(q.p); v = s < 0; g = PESEES.get(q.p, v.sum() * .064e-3 * 1.05); c = np.argwhere(v).mean(0) + o; M += g; G += g * (q.M[:3, :3] @ c + q.M[:3, 3])
    return M, G / max(M, 1e-9)


# --- réserves : ("b", x0, x1, y0, y1, z0, z1) boîte, y en |y| des deux côtés (7e terme « g » ou « d » : un seul côté) ; ("c", r0, r1, z0, z1) anneau autour de l'axe
RESERVES = dict(
    portique=[("b", -18, 18, 0, 10.5, 0, 25), ("c", 0, 6.6, 14, 39.5), ("c", 2.9, 7.4, 38.5, 40.5), ("c", 5.5, 7.4, 39.5, 45.5)],
    pivot=[("b", -1.5, 1.5, 0, 1.5, 25.5, 64.5), ("b", -3.5, 3.5, .5, 1.5, 28.5, 37.5), ("c", 2.2, 5.5, 38.9, 42.5), ("b", -3.5, 3.5, 0, 4.5, 42.5, 49.5), ("c", 2.4, 3.8, 42.5, 53.6), ("c", 0, RMAT, 42.5, 53), ("c", 0, 3.3, 53, 64.5), ("c", 0, 1.6, 64.4, 65.5), ("c", 0, .5, 60, 69), ("b", -3.6, 3.6, 2.5, 4.5, 50.3, 51.7, "d"), ("b", -3.6, 3.6, 4.5, 9.5, 48.4, 53.6, "d")],
    tour=[("b", -3.5, 3.5, 3.5, 4.5, 43.5, 46), ("b", -4.5, -3.5, 0, 3.5, 43.5, 75.5), ("b", 3.5, 4.5, 0, 3.5, 43.5, 75.5), ("b", -4.5, 4.5, 3.5, 5.5, 46, 75.5), ("b", -4.5, 4.5, 0, 5.5, 65.5, 73.9), ("b", 4.4, 9, 0, 3, 63.5, 72.5), ("b", -4.5, 3.5, 2.5, 3.5, 54, 76.5)],
    treuils=[("b", -18.5, -4.5, 0, 6.5, 62, 75.4), ("b", -4.5, -2.5, 2.5, 3.5, 63.5, 66.5), ("b", -4.5, -.5, 4.5, 5.5, 63, 73), ("b", -17.5, -5, 4.5, 5.5, 71.5, 76.5), ("b", -16, -5, 6.5, 9.5, 62, 75), ("b", -22, -18, 0, 5, 62, 72)],
    fleche=[("b", -49.5, 73.5, 0, 5.6, 75.5, 91), ("b", -49.5, -40, 0, 5.6, 71.5, 82), ("b", 66, 74.5, 0, 5.6, 72.8, 80)],
    chariot=[("b", XC0 - 5, XC1 + 5, 0, 6.6, 71, 75.45), ("b", XC0 - 5, XC1 + 5, 3.5, 6.6, 71, 78), ("b", XC0 - 5, XC1 + 5, 0, 6, 0, 73)])

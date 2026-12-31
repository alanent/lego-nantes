"""Le pivot de la grue Titan jaune. Moitié fixe : mât 3 x 3 planté dans le fût, couronne de 60 dents, tête du mât avec ses deux paliers.
Moitié tournante : butée du haut, qui porte toute la tour comme une cloche ; sole du bas, que quatre pignons guident dans la couronne ; vis et manivelle d'orientation.
Repère général (voir cotes.py) ; la moitié tournante est posée dans le repère tourné de l'azimut. Une manivelle fait 40 tours par tour de grue."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cotes import *
FX = np.stack([dire("x"), dire("z"), dire("-y")], 1)                     # cadre debout dans le plan x–z
FY = np.stack([dire("y"), dire("z"), dire("x")], 1)                      # cadre debout dans le plan y–z
AMES = (28., 33., 38., 43., 48., 53., 58.)                               # centres des pièces en H de l'âme ; leurs pions sont à - 2 et + 2
COLONNES = {-1: ((26, 7), (33, 15), (48, 13)), 1: ((26, 9), (35, 15), (50, 11))}      # (premier trou, longueur) : aucun joint au niveau de la couronne, jamais deux joints à la même hauteur
ZJOUE, ZPJ = 58., (58., 59., ZB2, ZB1)                                   # joues de la tête : premier trou, rangs de leurs pions (deux dans le mât, deux dans les paliers)
ZCALE = 44.                                                              # rang de la bague dans l'ouverture de chaque cadre de la sole
GALERIE = 57.                                                            # rang des poutres qui évoquent la galerie du vrai mât


def mat(m):
    """Mât fixe : quatre colonnes de poutres reliées par une âme de sept pièces en H, puis sa mise en place dans le fût."""
    col = lambda x: [m.poutre(n, (x, y, z), "z", "x", "jaune", "colonne") for y in (1, -1) for z, n in COLONNES[x]]
    m.sous("pivot_mat", "Mât fixe"); col(-1); m.note("Le mât se monte couché sur la table. Posez ces six poutres bout à bout, trous vers le haut : deux files identiques, avec les petites poutres du côté du pied."); m.etape()
    for L in (AMES[:2], AMES[2:4], AMES[4:6], AMES[6:]):
        for c in L: m.pose("14720", "jaune", (0, 0, c), FY, "âme"); [m.pion("3", (0, y, c + k), "x") for y in (1, -1) for k in (-2, 2)]
        m.etape("Les pions longs traversent les pièces en H et dépassent d'un tenon : ils attendent les poutres de l'autre face." if L[0] == AMES[0] else None)
    col(1); m.note("Fermez le mât. Les joints ne tombent pas en face de ceux du dessous : c'est ce qui le rend raide.")
    m.sous("mat", "Mise en place du mât", sur=["fut", "pivot_mat"]); [m.pion("3", (x, y, z), "x") for x, y in COEUR for z in ZPIN]; m.note("Descendez le mât dans le fût jusqu'à ce qu'il touche la traverse, puis enfoncez les huit pions longs par l'extérieur : un tenon doit rester dehors, il portera les panneaux.")


def couronne(m):
    """Couronne de 60 dents intérieures en quatre quarts, et son anneau jaune, sur le cadre de la plateforme."""
    m.sous("couronne", "Couronne et anneau", sur=["fut", "plateforme", "mat"]); [m.pion("2", (x, y, 40.5), "z") for x, y in PLATEFORME[:8]]
    for k in range(4):
        with m.dans(T4(rot("z", 90 * k))): m.pose("78442", "gris", (0, 0, ZDENT), rot((-1, 1, 0), 180) if k % 2 else np.eye(3), "quart de couronne")
    m.note("Retournez un quart sur deux : leurs bouts, épais d'un demi-tenon, se recouvrent. Les dents doivent se suivre sans trou."); m.etape()
    m.pose("77107", "jaune", (0, 0, ZANN), np.eye(3), "anneau"); [m.axe(3, (x, 0, 42.5), "-z", "brun_rouge", arret=True) for x in (5, -5)]; [m.axe(2, (0, y, 41.5), "-z", "noir") for y in (5, -5)]
    m.note("Les deux axes à tête s'enfilent par le dessous de la plateforme : leur tête tient la couronne et l'anneau. Les deux axes courts verrouillent les deux autres joints.")


def sole(m, dp, h=0.):
    """Sole tournante : quatre cadres debout autour du mât, quatre axes verticaux à pignon de 12. Trois guident ; celui de droite entraîne, et se lève de h = 1 tenon pour la mise en girouette."""
    m.sous("pivot_sole", "Sole tournante")
    for sx in (1, -1):
        m.pose("64179", "jaune", (sx * 3, 0, ZSO), FY, "cadre de face")
        for s in (1, -1): m.poutre(7, (sx * 3, s * 3, 43), "z", "y", "jaune", "poteau d'angle"); [m.pion("3", (x, s * 3, z), "y") for x, z, n in SOLE if n == 3 and x * sx > 0]
        m.note("Les pions longs dépassent vers l'extérieur : ils attendent les murs de la tour." if sx > 0 else "Le même, en face."); m.etape()
    for s in (1, -1): m.pose("64179", "jaune", (0, s * 3, ZSO), FX, "cadre de côté"); m.poutre(7, (-3, s * 4, CEINTURE), "x", "y", "jaune", "ceinture"); [m.pion("2", (x, s * 3.5, CEINTURE), "y") for x in (-3, -2, 2, 3)]; m.etape()
    m.notes[("pivot_sole", 3)] = "La ceinture ferme la sole en bas. L'ensemble joue encore un peu : ce sont les murs de la tour qui le bloqueront."
    for x, y in GUIDES:
        m.roue("69778", (x, y, ZDENT), "z", dp, "gris", "pignon de guidage"); [m.roue("3713", (x, y, z), "z", dp, "gris") for z in (ZANN, ZCALE)]; m.axe(9, (x, y, 40.5), "z", "gris", "axe de guidage", phase=dp)
    m.note("Trois axes gris de 9. De bas en haut : pignon, bague, cadre, bague dans l'ouverture du cadre. Le pignon ne doit ni monter ni descendre, mais tourner sans effort."); m.etape()
    x, y = PIGNON; m.roue("69778", (x, y, ZDENT + h), "z", dp, "gris", "pignon moteur"); m.roue("3713", (x, y, ZCALE), "z", dp, "gris", "bague de frein"); [m.pose("18654", "gris_fonce", (x, y, ZCALE + k), nom="entretoise") for k in (1, 2, 3, 4)]; m.roue("3713", (x, y, 50 + h), "z", dp, "gris", "bague d'arrêt"); m.axe(12, (x, y, 40.5 + h), "z", "noir", "axe moteur", phase=dp)
    m.note("L'axe moteur est l'axe noir de 12. Pas de bague sous le cadre : il doit pouvoir monter d'un tenon. Dans l'ouverture, une bague puis quatre poutres d'un seul trou : la bague serre l'axe et le tient en haut ou en bas.")
    m.sous("sole", "Mise en place de la sole", sur=["mat", "couronne", "pivot_sole"]); [m.pion("2", (x, s * 3.5, z), "y") for s in (1, -1) for x, z, n in SOLE if n == 2]
    m.note("Enfilez la sole par le haut du mât. Faites entrer les quatre pignons dans la couronne en tournant un peu, puis posez la ceinture sur l'anneau. Ajoutez les douze pions noirs qui recevront les murs."); m.etape()
    m.roue("10928", (x, y, ZOR + h), "z", dp, "gris", "pignon de la vis"); u = rot("z", dp) @ dire("x"); m.pose("32013", "rouge", (x, y, 53 + h), np.stack([u, dire("z"), np.cross(u, dire("z"))], 1), "poignée de girouette")
    m.note("Mise en girouette : tirez la poignée rouge d'un tenon vers le haut. Le pignon sort de la couronne et la flèche tourne librement, comme la vraie grue à l'arrêt. Pour reprendre, poussez la poignée vers le bas en tournant un peu la flèche. Ne poussez jamais la flèche à la main quand la poignée est en bas.")


def tete(m, M):
    """Tête du mât : deux paliers, leurs joues et la tôle (fixes), axe vertical et butée (tournants, repère M)."""
    m.sous("pivot_paliers", "Tête du mât")
    [m.pose("39793", "jaune", (0, 0, z), np.eye(3), "palier") for z in (ZB2, ZB1)]; [m.pion("2", (1.5, y, z), "x") for y in (1, -1) for z in ZPJ]; [m.poutre(7, (2, y, ZJOUE), "z", "x", "jaune", "joue") for y in (1, -1)]
    m.note("Les quatre pions du bas restent en attente : ils entreront dans le haut du mât.")
    m.sous("pivot_axe", "Axe du pivot", sur="pivot_paliers")
    with m.dans(M): m.bague((0, 0, 62), "z"); m.axe(8, (0, 0, 68.5), "-z", "gris_fonce", "axe du pivot", arret=True)
    m.note("Tenez la bague entre les deux paliers et enfilez l'axe par le dessous, tête en bas. L'axe doit tourner très librement, sans pouvoir monter ni tomber.")
    m.sous("paliers", "Pose de la tête sur le mât", sur=["mat", "pivot_axe"]); [m.pion("2", (-1.5, y, z), "x") for y in (1, -1) for z in ZPJ]; [m.poutre(7, (-2, y, ZJOUE), "z", "x", "jaune", "joue") for y in (1, -1)]
    m.note("Poussez la tête contre l'avant du mât : ses quatre pions entrent dans les colonnes. Fermez ensuite l'arrière avec les deux autres joues.")
    tole(m)
    m.sous("butee", "Butée", sur="paliers")
    with m.dans(M): [m.roue("4185a", (0, 0, z), "z", 0, "gris", "butée") for z in (64.75, 65.25)]
    m.note("Deux poulies l'une contre l'autre, posées sur le palier du haut. Toute la partie tournante pèse sur elles : rien d'autre ne la porte.")


def tole(m):
    """Tôle et galerie du vrai mât, sur les deux faces que l'on voit par les baies de la tour. Posées après la sole, dont les pignons ne passeraient plus."""
    for s in (1, -1):
        n = dire((s, 0, 0)); R = np.stack([dire("z"), np.cross(n, dire("z")), n], 1); m.etape()
        [m.pose("4274", "gris_fonce", (s * 1.5, y, z), base(n, "z"), "demi-pion à tenon") for y in (1, -1) for z in (53, 54)]; m.pose("11212", "jaune", (s * 1.9, 0, 54), R, "fond de tôle"); [m.pose("2431", "jaune", (s * 2.3, y, 54.5), R, "tôle du mât") for y in (-1, 0, 1)]
        [m.pion("2", (s * 1.5, y, GALERIE), "x") for y in (1, -1)]; m.poutre(5, (s * 2, -2, GALERIE), "y", "x", "jaune", "galerie")
        m.note("Le vrai mât est un cône de tôle ceinturé d'une galerie. Trois tuiles et une poutre l'évoquent, face à la baie avant de la tour." if s > 0 else "Les mêmes pièces, face à la baie arrière.")


def commande(m, dv):
    """Vis sans fin sur le pignon de 8, tenue par deux poutres hors du mur droit, et sa manivelle."""
    m.sous("commande", "Commande d'orientation", sur=["sole", "tour_murs"]); m.roue("32905", (XOR, -3.5, ZOR), "y", dv, "gris", "vis"); [m.pion("3", (x, -5, ZOR), "y") for x in (-3, -2, 3)]; [m.poutre(7, (-3, y, ZOR), "x", "y", "jaune", "palier de la vis") for y in (-5, -6)]
    m.note("Posez d'abord la vis dans la fenêtre du mur, contre le pignon de 8 : après les deux poutres, elle ne passe plus."); m.etape()
    u = rot("y", dv - 90) @ dire("z"); m.axe(6, (XOR, -3, ZOR), "-y", "noir", "axe de la vis", phase=-dv); m.roue("3713", (XOR, -7, ZOR), "y", dv, "gris"); m.pose("33299a", "rouge", (XOR, -8, ZOR), np.stack([np.cross(u, dire("y")), u, dire("y")], 1), "manivelle")
    m.note("L'axe entre par l'extérieur, à travers les deux poutres, jusqu'au bout de la vis. Quarante tours de manivelle font un tour de grue. La vis tient la flèche en place toute seule.")


def pivot(azimut=0., avance=.5, crochet=.5, leve=0.):
    """Le pivot entier, en coordonnées générales. leve = 1 : grue mise en girouette, axe moteur tiré vers le haut (avance et crochet ne servent pas ici)."""
    m = Modele("pivot"); M = tourne(azimut); dp, dv = phases(azimut); m.infos = dict(tournant={"pivot_sole", "sole", "pivot_axe", "butee", "commande"}); mat(m); couronne(m)
    with m.dans(M): sole(m, dp, leve)
    tete(m, M)
    with m.dans(M): commande(m, dv)
    return m

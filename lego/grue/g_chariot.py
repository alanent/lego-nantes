"""Chariot, moufle, crochet et charge de la Titan jaune, et trajet des ficelles.
Repère : comme cotes.py, partie tournante à azimut 0. Le chariot est centré en x = x_chariot(avance), sa grille est relevée de 0,15 et décalée de 0,25 vers la droite.
Couches du chariot en |y| : 0 poulies, 3 appuis des poulies, 4 cadre (sous la membrure), 5,25 joues et galets. Les joues laissent 0,25 tenon (2 mm) entre elles et la membrure, de chaque côté.
Le chariot pend à ses quatre galets ; deux entretoises et quatre équerres à trous alternés ferment le cadre, et rien ne passe entre les deux poulies, où descendent les brins."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cotes import *
ZB, ZGA = 73., 77.                                                       # dans la grille du chariot : cadre et poulies ; axe des galets
LX, JX, DY = 4.5, 3.5, .25                                               # demi-longueur du cadre, demi-empattement des galets, décalage de la grille en y
XCHARGE, ZBARRE, ELINGUE = 26., 5.1, 6.                                   # milieu de la charge posée ; ses barres de levage au-dessus de son fond ; hauteur des élingues tendues
NOEUD = (LX, 2. - DY, ZB + 1.15)                                         # nœuds de la ficelle du chariot, vus du centre du chariot : gorge des deux pions à butée


def equerre(m, p, coin, long, court, c, nom=""):
    """Équerre 3 x 5 (32526, ou 2477 à trous alternés) : coin = trou de l'angle, sens de la branche de 5 et de celle de 3."""
    l, k = dire(long), dire(court); return m.pose(p, c, np.asarray(coin, float) + 4 * l, np.stack([k, -l, np.cross(k, -l)], 1), nom)


def cadre(m):
    """Le cadre sous la flèche : deux poulies sur leurs axes, quatre équerres, deux entretoises."""
    m.sous("chariot_cadre", "Chariot roulant : le cadre")
    m.poutre(7, (-3.5, -3, ZB), "x", "y", "jaune", "appui des poulies, à droite"); m.fine(7, (-2.5, 3.25, ZB), "x", "y", "jaune", "appui des poulies, à gauche")
    for s in (-1, 1): m.axe(7, (s * ACH, -3.5, ZB), "y", "gris", "axe de poulie"); [m.bague((s * ACH, y, ZB), "y") for y in (DY - .75, DY + .75)]; m.roue("4185a", (s * ACH, DY, ZB), "y", 0, "gris", "poulie du chariot")
    m.note("Chaque poulie est serrée entre deux bagues, au milieu du chariot. Son axe tourne dans les deux poutres : il ne faut rien serrer contre elles."); m.etape()
    for sy in (-1, 1): [equerre(m, "2477", (sx * LX, sy * 4, ZB), "x" if sx < 0 else "-x", "y" if sy < 0 else "-y", "jaune", "angle du cadre") for sx in (-1, 1)]
    for x in (-3.5, -1.5, 1.5): m.pion("3", (x, -4, ZB), "y")
    m.pion("2", (3.5, -4.5, ZB), "y")
    for x in (-3.5, -1.5, 1.5, 3.5): m.pion("3", (x, 4.5, ZB), "y")
    m.note("Les équerres ont des trous alternés : tournez-les pour que les trous de côté tombent en face des poutres. Les pions dépassent dehors, ils attendent les joues. Côté gauche, une poutre mince fait l'appui et les pions dépassent plus."); m.etape()
    for sx in (-1, 1): m.poutre(9, (sx * LX, -4, ZB - 1), "y", "z", "jaune", "entretoise"); [m.pion("2", (sx * LX, y, ZB - .5), "z") for y in (-4, -2, 4)]; m.pion("3b", (sx * LX, 2, ZB), "-z", "noir", "attache de la ficelle")
    m.note("Les deux pions à butée servent d'attaches : la ficelle du chariot se noue dans leur gorge. Brin arrière (0,85 m) derrière, brin avant (1,4 m) devant, celui-ci après avoir fait le tour de la poulie du bout de la flèche."); return m


def joues(m):
    """Les quatre joues, leurs galets et la retenue sous la membrure ; elles se posent en dernier, sur la flèche."""
    m.sous("chariot_joues", "Chariot roulant : les joues et les galets", sur="chariot_cadre")
    m.note("À faire sur la flèche : tenez le cadre sous les membrures basses, puis enfoncez chaque joue par le côté, galets au-dessus de la membrure et pions beiges dessous.")
    for x in (.5, -4.5): m.fine(5, (x, 4.75, ZB), "x", "y", "jaune", "cale")
    for sy, y in ((-1, -5.), (1, 5.5)):
        d = "y" if sy < 0 else "-y"
        for sx in (-1, 1): equerre(m, "32526", (sx * JX, y, ZB), "z", "x" if sx < 0 else "-x", "jaune", "joue"); m.pion("2l", (sx * JX, y - sy * .5, ZGA), "y", nom="axe du galet"); m.pion("apl", (sx * JX, y - sy * .5, ZB + 2), d, nom="retenue"); m.roue("42610", (sx * JX, y - sy, ZGA), "y", 0, "noir", "galet")
        m.note("Les cales minces de ce côté donnent 2 mm de jeu de part et d'autre des membrures : le chariot doit rouler tout seul quand on penche la flèche." if sy > 0 else "Les galets tournent librement sur leurs pions gris."); m.etape()
    return m


def moufle(m):
    """Moufle à une poulie, dessiné avec l'axe de sa poulie à l'origine ; crochet double qui tourne dessous et descend à 5,5 tenons sous cet axe."""
    m.sous("chariot_moufle", "Moufle et crochet"); C_ = np.stack([dire("x"), dire("-z"), dire("y")], 1); te = lambda x, y, z, s, nom: m.pose("60484", "jaune", (x, y, z), np.stack([dire("x"), dire("z") * s, dire("-y") * s], 1), nom)      # té 3 x 3 : pied en (x, y, z), barre deux trous plus loin dans le sens s
    m.pose("3167", "noir", (0, 0, -3), C_, "corps du moufle"); m.pion("3l", (0, 0, -4), "-z", nom="tige du crochet"); m.pose("3167", "noir", (0, 0, -5), C_, "crochet double")
    m.note("Le crochet tourne librement autour du pion beige, qui est sans friction. Les élingues se glissent dans les deux creux, de chaque côté de la tige."); m.etape()
    for x in (-1, 1): m.pion("3", (x, 0, -2), "y"); m.pion(*(("3", (-1, -1, -3)) if x < 0 else ("2", (1, -1.5, -3))), "y")
    te(0, -1, 0, -1, "flasque"); m.poutre(3, (-1, -1, -3), "x", "y", "jaune", "bas de flasque"); m.axe(3, (0, -1.5, 0), "y", "gris", "axe de la poulie"); m.roue("4185a", (0, 0, 0), "y", 0, "gris", "poulie du moufle"); m.etape()
    te(0, 1, 0, -1, "flasque"); m.poutre(3, (-1, 1, -3), "x", "y", "jaune", "bas de flasque")
    m.pion("2", (-1, 1.5, -3), "y"); m.pion("3", (1, 1, -3), "y")
    te(0, -1, 3, -1, "tête du moufle"); m.pion("3", (0, 0, 2), "y", nom="garde de la ficelle"); te(0, 1, 3, -1, "tête du moufle")
    m.note("La ficelle de levage (2,2 m) fera le tour de cette poulie par-dessous. Le pion bleu du haut l'empêche de sauter quand elle est molle : passez-la avant de poser les plaques noires."); m.etape()
    for s in (1, -1):
        for x in (-1, 0, 1): m.pion("2", (x, s * 1.5, 1), "y")
        m.pose("14720", "noir", (0, s * 2, -1), np.stack([dire("x"), dire("z"), dire("-y")], 1), "plaque du moufle")
    m.note("Les deux plaques cachent les bouts de l'axe : il ne peut plus sortir. Attention : chariot près de la tour et crochet bas, le moufle peut heurter le portique quand la grue tourne. Remontez le crochet avant de tourner."); return m


def bloc(m):
    """La charge : un tronçon de coque de 10 x 6 x 6 tenons (5 m de long en vrai), posé en (0, 0, 0) par le milieu de son fond ; deux barres le traversent pour les élingues. Il cache une brique lestée."""
    m.sous("chariot_charge", "Bloc de navire à lever"); F, G, S = "rouge_fonce", "gris", "gris_fonce"; b = lambda p, c, x, y, z, r=0, nom="": m.brique(p, c, x - 5, y, z, r, nom)
    for x in range(0, 10, 2): b("3747b", F, x, -3, 0, 0, "bouchain"); b("3747b", F, x, 0, 0, 2, "bouchain")
    b("3033", F, 0, -3, 3, 0, "double fond"); m.note("Le fond du bloc : deux rangées de pentes inversées, réunies par une grande plaque."); m.etape()
    for y, d in ((-3, 0), (2, 1)): b("3009", F, 4 * d, y, 4, 0, "bordé"); b("3010", F, 6 - 6 * d, y, 4, 0, "bordé")
    for x in (1, 8): b("3010", G, x, -2, 4, 1, "cloison")
    b("73090b", "noir", 2, -1, 4, 0, "brique lestée"); m.note("La brique lestée (53 g) se cache entre les deux cloisons : chargé, le bloc tend bien la ficelle."); m.etape()
    for x in (0, 2, 7, 9): b("54200", S, x, -2, 4, 2, "gousset"); b("54200", S, x, 1, 4, 0, "gousset")
    for x in (1, 8): b("3009", G, x, -3, 7, 1, "cloison")
    m.etape()
    for y in (-3, 2): b("3005", G, 0, y, 7, 0, "bordé"); b("3009", G, 2, y, 7, 0, "bordé"); b("3005", G, 9, y, 7, 0, "bordé")
    b("3033", S, 0, -3, 10, 0, "pont intermédiaire"); m.note("Les cloisons traversent les deux côtés et les verrouillent, puis le pont intermédiaire couvre tout."); m.etape()
    for y in (-3, 2): b("3701", G, 0, y, 11, 0, "bordé percé"); b("3004", G, 4, y, 11, 0, "bordé"); b("3701", G, 6, y, 11, 0, "bordé percé")
    for x in (3, 6): b("3010", G, x, -2, 11, 1, "barrot")
    m.etape()
    for x in (0, 4, 5, 9): b("54200", S, x, -2, 11, 2, "gousset"); b("54200", S, x, 1, 11, 0, "gousset")
    m.etape()
    for x in (-3, 3): m.axe(9, (x, -4.5, 11 * PL + .7), "y", "gris", "barre de levage"); [m.bague((x, s * 3.75, 11 * PL + .7), "y", demi=True) for s in (-1, 1)]
    m.note("Les deux barres dépassent de chaque côté. Une élingue de 25 cm se noue à chacune, entre la coque et la petite bague."); m.etape()
    for y in (-3, 1): b("3832", S, 0, y, 14, 0, "pont")
    for x in (3, 6): b("3023b", S, x, -1, 14, 1, "traverse de l'écoutille")
    return m


def chariot(azimut=0., avance=.5, crochet=.5, charge="posée"):
    """charge : « posée » sur la table au bout des rails (elle n'y tourne pas avec la grue), « pendue » au crochet par ses deux élingues, ou « » pour ne pas la dessiner."""
    m = Modele("chariot"); x, z = x_chariot(avance), z_moufle(crochet)
    with m.dans(T4(None, (x, -DY, .15))): cadre(m); joues(m)
    with m.dans(T4(None, (x, 0, z))): moufle(m)
    C = cordes(avance, crochet)
    for c, s in ((C[1], -1), (C[2], 1)): c["points"] = c["points"][:-1] + [(x + s * NOEUD[0], NOEUD[1], NOEUD[2])]
    zc = z - 4.5 - ELINGUE - ZBARRE                                      # dessous de la charge quand elle pend : creux du crochet, hauteur des élingues, barres
    if charge == "pendue": C += [dict(nom=f"élingue {n}", points=[(x + 3 * s, -3.25, zc + ZBARRE), (x + .45 * s, -.5, z - 4.4), (x + .45 * s, .5, z - 4.4), (x + 3 * s, 3.25, zc + ZBARRE)]) for n, s in (("arrière", -1), ("avant", 1))]
    if charge:
        with m.dans(T4(None, (x, 0, zc)) if charge == "pendue" else tourne(-azimut) @ T4(None, (XCHARGE, 0, 0))): bloc(m)
    m.infos = dict(cordes=C); return m


if __name__ == "__main__":
    from controle import *; import rendu
    m = chariot(0., *[float(v) for v in sys.argv[1:3]]); r = rapport(m, 14); montage(m); os.makedirs(DON + "/vues", exist_ok=True); rendu.planche(m.P, DON + "/vues/grue_chariot.png", larg=900, haut=800)

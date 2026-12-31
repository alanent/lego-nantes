"""Les treuils de la grue Titan jaune : la salle des machines en surplomb derrière la tour, et ses deux vrais treuils à main.
Levage : tambour sur un axe y en (XH, ZH_), pignon de 8 sous une vis sans fin qui tient la charge, multiplicateur 24 sur 8, manivelle à l'arrière.
Chariot : deux tambours sur un même axe y en (XT, ZT), enroulés en sens contraires, manivelle directe à gauche.
Couches en |y| : 3 poteaux, 4 parois, 5 nervures, éclisses et suspentes. Le dessous monte vers l'arrière selon un triangle 3-4-5.
Dessinée à azimut 0. avance et crochet tournent les tambours, la vis, les pignons et les manivelles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cotes import *
XH, ZH_, YV = -11., 68., -3.                                              # axe du tambour de levage ; couche du pignon et de la vis, côté droit, juste derrière la fenêtre qui s'ouvre
XT, ZT = -7., 67.                                                        # axe des deux tambours du chariot
ZP = 74.                                                                 # axe des trois poulies de sortie (x = XSOR), à 0,1 tenon près de la hauteur des ficelles
RT, RP = 1., .6                                                          # rayon des tambours, rayon de la gorge des poulies 56902
XA, XBI = -17., -13.                                                     # couche de la paroi arrière ; bas du biseau : il va de (XA, 66) à (XBI, 63)
YM2, XMA = -1., -20.1                                                    # second arbre du levage, à deux tenons de la vis ; bras de sa manivelle
S_, N_ = np.array([.8, 0, -.6]), np.array([.6, 0, .8])                   # sens du biseau en descendant ; sa normale vers l'intérieur
PANNEAU = lambda s: np.stack([dire("x"), dire("z") * -s, dire("y") * s], 1)      # panneau debout, face lisse vers l'extérieur du côté s
ALT = np.stack([dire("x"), dire("z"), dire("-y")], 1)                    # poutre 2391 debout : trous d'axe x au milieu et à ±2, d'axe y à ±1 et ±3


def angles(avance, crochet):
    """Angles en degrés : tambour du levage (autour de +y), vis (autour de +x), manivelle du levage (autour de +x), tambours et manivelle du chariot (autour de +y)."""
    t = math.degrees((ZCR1 - ZCR0) * 2 * crochet / RT); v = 135. - 8 * t; return t, v, 7. - v / 3, 180. + math.degrees((XC1 - XC0) * avance / RT)


def flanc(m, s):
    """Un flanc de la salle, monté à plat sur la table. s : +1 à gauche, -1 à droite (le côté qui s'ouvre)."""
    G = s > 0; P = lambda x, z, y=4.: (x, s * y, z); pin = lambda L, y=3.5, t="2": [m.pion(t, P(x, z, y), "y") for x, z in L]; pou = lambda n, x, z, d="x", y=4, nom="paroi": m.poutre(n, P(x, z, y), d, "y", "jaune", nom)
    m.sous("treuils_gauche" if G else "treuils_droite", "Salle des machines, flanc gauche" if G else "Salle des machines, flanc droit"); m.pose("6629", "jaune", P(XBI, 63), np.stack([N_, -S_, dire("-y")], 1), "bord du biseau")
    for x, z, n in ((-12, 63, 7), (-12, 64, 7), (-14, 65, 9), (-15, 66, 3), (-12, 66, 7), (-16, 67, 11), (XA, 71, 13), (XA, 72, 13), (XA, 73, 13)): pou(n, x, z)
    pou(7, -5, 64, "z"); m.note(("" if G else "Commencez par ce flanc. ") + "Posez les poutres à plat, face extérieure contre la table. La pièce coudée donne la pente du dessous."); m.etape()
    pin([(-15, 66), (-7, 66), (-6, 66), (-5, 66), (-7, 64), (-5, 64), (-5, 67), (-5, 69), (-5, 70), (-5, 71), (-7, 71), (-15, 72), (-5, 73), (-7, 73)]); m.etape()
    pin([(-9, 63), (-9, 64), (-5, 72), (-7, 72)], 4, "3"); pin([(XH, 66), (XH, 67), (XH, 71), (XH, 72)]) if G else pin([(-9, 66), (-13, 66), (-9, 72), (-13, 72)], 4, "3"); pin([(-7, 63), (-11, 63), (-15, 73), (-14, 73), (-12, 73), (-10, 73)])
    m.note("Les pions bleus, longs, dépassent des deux côtés. Les pions noirs du haut et du bas attendent le toit et le fond."); m.etape()
    m.pose("2391", "jaune", P(-15, 69, 3), ALT, "poteau arrière"); pou(9, XT, ZT, "z", 3, "poteau des poulies"); pou(7, -5, 67, "z", 3, "poteau avant"); pou(7, -9, 64, "x", 3, "éclisse vers la tour"); pou(5, -7, 66, "x", 3, "éclisse vers la tour")
    if G: pou(7, XH, 66, "z", 3, "palier gauche du levage"); pin([(x, z) for x in (-15, XT) for z in (68, 70)])
    else: [m.pose("2391", "jaune", P(x, 69, 3), ALT, "palier de la vis") for x in (XH - 2, XH + 2)]
    if G: m.pose("15458", "gris_fonce", P(XH, 69), PANNEAU(s), "fenêtres")
    m.note("Les poutres à trous alternés ont un trou sur deux tourné d'un quart de tour : leur trou du milieu regarde vers l'avant et l'arrière."); m.etape()
    pin([(-13, 65), (-13, 67), (-9, 65), (-9, 67), (-13, 71), (-13, 73), (XA, 67), (-16, 67), (-15, 67), (-6, 63), (-6, 65), (-6, 67)] + ([(-13, 66), (-9, 66)] if G else []), 4.5); m.etape()
    if G: pin([(-13, 72), (-9, 71)], 4.5); pou(11, -13, 63, "z", 5, "nervure"); pou(9, -9, 63, "z", 5, "nervure")
    else: [pou(n, x, z, "z", 5, "nervure") for x, z, n in ((-13, 63, 5), (-9, 63, 5), (-13, 71, 3))]
    pou(5, -6, 63, "z", 5, "nervure"); pou(3, XA, 67, "x", 5, "gousset"); m.note("Les nervures relient les rangées par l'extérieur." + (" Deux d'entre elles passent devant les fenêtres." if G else ""))


def fond(m):
    """Le dessous et le toit, enfilés sur les pions du flanc droit : fond plat, biseau à deux bords ronds, deux panneaux de toit."""
    m.sous("treuils_fond", "Salle des machines, dessous et toit", sur="treuils_droite"); PL_ = lambda b, h: np.stack([dire("y"), b, h], 1)
    for x in (-10, -7): m.pose("71709", "jaune", (x, 0, 63), PL_(dire("x"), dire("-z")), "fond")
    m.poutre(7, (-12, -3, 63), "y", "x", "jaune", "fond"); m.poutre(9, (-5, -4, 63), "y", "x", "jaune", "fond, bord avant"); [m.pion("2", (x, y, 63), "x") for x in (-11.5, -8.5, -5.5) for y in (1, -1)]
    m.note("Assemblez d'abord ces pièces entre elles, puis enfilez l'ensemble sur les pions du flanc droit, face lisse dehors."); m.etape()
    E_ = np.array([XA, 0, 66.]); Y = lambda y: np.array([0, y, 0.])
    m.pose("71709", "jaune", E_ + 2 * S_, PL_(S_, -N_), "biseau"); m.poutre(7, E_ + 4 * S_ + Y(-3), "y", S_, "jaune", "biseau"); [m.pion("2", E_ + 3.5 * S_ + Y(y), S_) for y in (1, -1)]; [m.pion("2", E_ + t * S_ + Y(s * 3.5), "y") for t in (1, 3) for s in (1, -1)]; m.etape()
    for x, z, n, f in ((XA, 66, 9, 0.), (XBI, 63, 11, math.degrees(math.atan2(.6, .8)))):
        [m.pose("75535", "jaune", (x, y, z), base("y", "z"), "bord rond") for y in (-2, 0, 2)]; [m.roue("32123b", (x, s * 3.25, z), "y", f, "jaune") for s in (1, -1)]; m.axe(n, (x, -n / 2, z), "y", "gris", "axe du bord rond", phase=f)
    m.note("Les deux arêtes du biseau sont des tubes ronds enfilés sur un axe. Serrez les demi-bagues contre les tubes."); m.etape()
    for x in (-14, -11): m.pose("71709", "jaune", (x, 0, 73), PL_(dire("-x"), dire("z")), "toit")
    m.note("Le toit s'arrête avant les poulies : les trois ficelles passent par là.")


def arriere(m, k):
    """La paroi arrière, montée à part : sept rangées de poutres sur deux poteaux, et la manivelle du levage avec la grande roue du multiplicateur."""
    m.sous("treuils_arriere", "Salle des machines, paroi arrière")
    for z in range(67, 74): n = 9 if z == 70 else 7; m.poutre(n, (XA, -(n - 1) / 2, z), "y", "x", "gris_fonce" if z in (68, 69) else "jaune", "paroi arrière")
    m.note("Les deux poutres grises sont les fenêtres. La poutre de 9 se met juste au-dessus."); m.etape()
    [m.pion("2", (-16.5, s * 3, z), "x") for s in (1, -1) for z in (68, 70, 72, 73)]; m.pion("2", (-16.5, 3, 69), "x"); [m.pion("2", (-16.5, y, 73), "x") for y in (1, -1)]; m.etape(); [m.pion("3", (-16, y, z), "x") for y, z in ((2, 69), (-2, 69), (3, 67), (-3, 67), (3, 71), (-3, 71))]; m.note("Quatre pions longs, près des coins, dépasseront vers l'avant : ils entreront dans les flancs."); m.etape()
    [m.poutre(7, (-16, s * 3, 67), "z", "x", "jaune", "poteau de la paroi arrière") for s in (1, -1)]; m.poutre(5, (-16, -2, 73), "y", "x", "jaune", "bord du toit"); [m.poutre(5, (x, -2, 69), "y", "x", "jaune", "palier de la manivelle") for x in (-16, -15)]; m.etape()
    m.roue("32123b", (-14.25, YM2, ZH_ + 1), "x", k, "jaune"); m.roue("3648b", (XA - 1, YM2, ZH_ + 1), "x", k, "gris_fonce", "roue du multiplicateur"); m.roue("3713", (XA - 2, YM2, ZH_ + 1), "x", k, "gris"); m.axe(7, (-20.8, YM2, ZH_ + 1), "x", "gris", "axe de la manivelle", phase=k)
    manivelle(m, (XMA + .25, YM2, ZH_ + 1), "x", -1, k); m.roue("32123b", (XMA - .25, YM2, ZH_ + 1), "x", k, "jaune"); m.note("Manivelle du levage. L'axe doit tourner sans effort dans ses trois poutres.")


def tambour(m, x, z, y0, p, a, sens=1):
    """Tambour lisse enfilé sur un axe y : pièces rondes de 2 x 2 à partir de y0, tenons vers sens. Rend la position de son bout."""
    for q in p: m.pose(q, "gris", (x, y0 + sens * (1.2 if q == "3941" else .4), z), rot("y", a) @ np.stack([dire("x"), np.cross((0, sens, 0), dire("x")), (0, sens, 0)], 1), "tambour"); y0 += sens * (1.2 if q == "3941" else .4)
    return y0


def treuil_levage(m, t, v):
    """Tambour du levage, pignon et vis, montés dans le flanc droit avant de fermer la salle."""
    m.sous("treuils_levage", "Treuil de levage", sur=["treuils_droite", "treuils_fond"])
    [m.pion("2", (x, -2.5, ZH_), "y") for x in (XH - 2, XH + 2)]; m.poutre(5, (XH - 2, -2, ZH_), "x", "y", "jaune", "palier droit du levage"); m.etape()
    for x, p in ((-9.75, "32123b"), (XH, "32905"), (-12.25, "32123b")): m.roue(p, (x, YV, ZH_ + 1), "x", v, "jaune" if p == "32123b" else "gris", "vis" if p == "32905" else "")
    m.axe(11, (-19, YV, ZH_ + 1), "x", "gris", "arbre de la vis", phase=v); m.note("Enfilez l'axe par l'arrière, à travers les trois poutres à trous alternés, en passant la vis entre ses deux demi-bagues. C'est elle qui tient la charge : sans jeu en long, mais sans serrer."); m.etape()
    m.roue("10928", (XH, YV, ZH_), "y", t, "gris", "pignon de la vis"); m.roue("32123b", (XH, -1.25, ZH_), "y", t, "jaune"); m.roue("4185a", (XH, -.75, ZH_), "y", t, "gris_fonce", "joue")
    y = tambour(m, XH, ZH_, -.5, ("3941", "4032b", "4032b", "15535"), t); m.roue("4185a", (XH, y + .25, ZH_), "y", t, "gris_fonce", "joue"); m.axe(7, (XH, -3.5, ZH_), "y", "gris", "axe du levage", phase=t)
    m.note("Coincez le bout de la ficelle de levage (2,2 m) entre la brique ronde et la première plaque, puis glissez tout sur l'axe. Le pignon va de l'autre côté du palier, sous la vis. La ficelle part de l'avant du tambour.")


def treuil_chariot(m, a):
    """Les deux tambours du chariot sur leur axe, montés à part puis enfilés dans le flanc droit."""
    m.sous("treuils_chariot", "Treuil du chariot"); m.axe(12, (XT, -4.3, ZT), "y", "noir", "axe du chariot", phase=a); m.roue("4185a", (XT, 0, ZT), "y", a, "gris_fonce", "joue du milieu")
    for s in (1, -1): y = tambour(m, XT, ZT, s * .25, ("3941", "15535"), a, s); m.roue("4185a", (XT, y + s * .25, ZT), "y", a, "gris_fonce", "joue")
    m.note("Deux ficelles : 0,85 m sur le tambour de gauche (brin arrière), 1,4 m sur celui de droite (brin avant). Coincez chaque bout entre la brique et la tuile rondes, puis enroulez-les en sens contraires : à gauche la ficelle part de l'arrière du tambour, à droite elle part de l'avant. Quand l'un tire, l'autre donne. Enfilez le bout court de l'axe dans le flanc droit.")


def manivelle(m, c, axe, sens, f):
    """Bras de deux tenons et poignée qui tourne. c : milieu du bras sur l'arbre ; axe : « x » ou « y » ; sens : +1 ou -1, vers l'extérieur ; f : angle de l'arbre autour de +axe."""
    e = dire(axe) * sens; u = rot(axe, f) @ dire("z"); w = np.cross(e, u); q = np.asarray(c, float) + 2 * u
    m.pose("6632", "jaune", c, np.stack([-w, u, e], 1), "bras de manivelle"); m.pose("3749", "beige", q + .25 * e, base(-e, u), "pivot de la poignée"); m.pose("32123b", "jaune", q - .5 * e, np.stack([w, e, u], 1)); m.pose("75535", "rouge", q + 1.25 * e, base(e, u), "poignée")


def ferme(m, v, a):
    """Fermeture : manivelle du chariot, petit pignon du multiplicateur, poulies de sortie, fenêtre qui s'ouvre."""
    m.sous("treuils_fermeture", "Salle des machines, fermeture", sur=["treuils_droite", "treuils_fond", "treuils_levage", "treuils_chariot", "treuils_gauche", "treuils_arriere"])
    m.roue("32123b", (XT, 4.75, ZT), "y", a, "jaune"); m.roue("32123b", (XT, 6.25, ZT), "y", a, "jaune"); manivelle(m, (XT, 6.75, ZT), "y", 1, a); m.roue("32123b", (XT, 7.25, ZT), "y", a, "jaune")
    m.note("Pressez d'abord le flanc gauche sur les pions du fond et du toit et sur les deux axes, puis poussez la paroi arrière sur l'arbre de la vis. Montez la manivelle du chariot et poussez la première demi-bague contre la paroi : ce frottement retient le chariot. En poussant le haut de la manivelle vers la flèche, on l'envoie vers le bout."); m.etape()
    m.roue("10928", (XA - 1, YV, ZH_ + 1), "x", v, "gris", "pignon du multiplicateur"); m.roue("32123b", (XA - 1.75, YV, ZH_ + 1), "x", v, "jaune")
    m.note("Le petit pignon se glisse au bout de l'arbre de la vis, dans les dents de la grande roue. Vue de l'arrière, la manivelle tournée comme une montre lève le crochet ; un tour fait trois tours de vis."); m.etape()
    for y in (-1.5, 0, 1.5): m.roue("56902", (XSOR, y, ZP), "y", 0, "gris", "poulie de sortie")
    [m.roue("32123b", (XSOR, y, ZP), "y", 0, "jaune") for y in (-2.25, -.75, .75, 2.25)]; m.axe(8, (XSOR, -4, ZP), "y", "noir", "axe des poulies"); m.note("Les trois poulies tournent librement, chacune pour soi : ne serrez pas les demi-bagues. Passez chaque ficelle derrière sa poulie, puis par-dessus, vers l'avant."); m.etape()
    [m.pion("2l", (x, -3.5, 68), "y") for x in (-15, -7)]; m.pose("15458", "gris_fonce", (-11, -4, 69), PANNEAU(-1), "fenêtre qui s'ouvre"); [m.pion("3b", (x, -4, 70), "y") for x in (-15, -7)]
    m.note("Pour voir les rouages, tirez les deux pions à collerette : la fenêtre vient avec.")


def attaches(m):
    """Liaisons, à poser en dernier par l'extérieur : à la tour par huit pions à collerette et deux éclisses, à la flèche par quatre suspentes."""
    m.sous("treuils_attaches", "Accrochage de la salle des machines", sur=["treuils_droite", "treuils_fond", "treuils_gauche", "tour_murs", "fleche_fermes"])
    for s in (1, -1): [m.pion("3b", (x, s * 4, z), "-y" if s > 0 else "y", "jaune") for x in (-4, -3) for z in (64, 66)]
    m.note("Glissez les quatre éclisses de la salle entre les murs de la tour, puis enfoncez huit pions à collerette par l'extérieur."); m.etape()
    for s in (1, -1):
        [m.pion("2", (x, s * 4.5, 72), "y") for x in (-6, -4, -3, -2, -1)]; m.poutre(7, (-7, s * 5, 72), "x", "y", "jaune", "éclisse du haut")
        for x in (-9, -16): [m.pion("2", (x, s * 4.5, z), "y") for z in (72, 73, 76) if (s, x, z) != (-1, -9, 72)]; m.poutre(5, (x, s * 5, 72), "z", "y", "jaune", "suspente")
        m.note("Les deux suspentes de ce côté accrochent la salle à la flèche et soulagent les pions de la tour."); m.etape()


def cordes_salle(avance, crochet):
    """Les trois brins, du tambour à la sortie de la salle : chacun quitte le tambour par une tangente, contourne l'arrière de sa poulie et sort vers l'avant."""
    tours = lambda l: l / (2 * math.pi * RT); lev, cha, tot = tours((ZCR1 - ZCR0) * 2 * crochet), tours((XC1 - XC0) * avance), tours(XC1 - XC0); o = np.array([XSOR, ZP]); cer = lambda c, r, t: c + r * np.array([math.cos(t), math.sin(t)]); R = []
    for nom, c, y0, y1, k in (("levage, salle", (XH, ZH_), -.4 + .11 * (2 + lev), 0., 1), ("chariot arrière, salle", (XT, ZT), .35 + .125 * (2 + tot - cha), 1.5, -1), ("chariot avant, salle", (XT, ZT), -.35 - .125 * (2 + cha), -1.5, 1)):      # k : +1, la ficelle quitte l'avant du tambour ; -1, l'arrière. Deux tours restent toujours enroulés
        c = np.array(c); w = o - c; f = math.atan2(w[1], w[0]) - k * math.acos((RT + k * RP) / np.linalg.norm(w)); g = f + math.pi if k > 0 else f
        L = [(*cer(c, RT, f - k * u), y0) for u in np.linspace(math.pi / 2, 0, 6)] + [(*cer(o, RP, u), y1) for u in np.linspace(g, math.pi / 2, 7)][:-1] + [(XSOR, ZCO, YCO * np.sign(y1))]; R.append(dict(nom=nom, points=[(float(x), float(y), float(z)) for x, z, y in L]))
    return R


def treuils(azimut=0., avance=.5, crochet=.5):
    m = Modele("treuils"); t, v, k, a = angles(avance, crochet); flanc(m, -1); fond(m); treuil_levage(m, t, v); treuil_chariot(m, a); flanc(m, 1); arriere(m, k); ferme(m, v, a); attaches(m)
    m.infos = dict(cordes=cordes_salle(avance, crochet)); return m

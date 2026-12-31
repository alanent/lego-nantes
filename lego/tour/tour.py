"""La Tour LU de Nantes au 1/100 (1 m = 1,25 tenon), en étages qui se séparent.
Principe : des étoiles à six branches (plaque hexagonale 69984 et six bras) portent douze files de tenons tournés vers l'extérieur ; des planches lisses y font un cylindre à douze pans, comme les douves d'un tonneau.
Les six grands pans (0°, 60°…) regardent les baies du dôme, les six petits (30°, 90°…) portent les pilastres et les côtes. Hauteurs en plaques, sol à 0, trottoir à 5, façade à loggia vers +x."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modele import *
SOL = 5                                                                  # dessus du trottoir, en plaques
CLAIR, PIERRE, CREME, MAUVE, GRANIT, OS, ROUGE, VERRE = 212, 15, 19, 31, 72, 71, 320, 0        # fût, pierre claire, pierre crème, panneaux du tambour, base, ossature, brique, vitres sombres
N3 = 1.5 * math.sqrt(3)                                                  # distance à l'axe des traverses posées entre deux bras, sur le troisième tenon
GP, PP = [60 * k for k in range(6)], [30 + 60 * k for k in range(6)]     # directions des grands et des petits pans
C = lambda i: 4.1 + .4 * i                                               # dessous de la couche i de l'habillage (la couche 0 n'existe que sur les petits pans)
DEB, COU, OVE = base("z", "-y"), base("y", "z"), base("-y", "-z")          # pièce plaquée contre un pan : debout, couchée, couchée tête en bas
ARC = {-1: base("y", "z"), 0: base("-z", "y")}                             # quarts de rond, à gauche et à droite d'une baie
ici = lambda m, deg: m.dans(T4(rot("z", deg)))


def coin(m, p, c, x, y, z, R):
    """Comme m.brique, pour une pièce tournée par R : coin bas (x, y) en tenons, z en plaques."""
    a, b = boite(p); S = np.array([[i, k, -j] for i in (a[0], b[0]) for j in (min(b[1], b[1]), max(a[1], 0)) for k in (a[2], b[2])]) @ np.asarray(R).T / U; return m.pose(p, c, np.array([x, y, z * PL]) - S.min(0), R)


def pan(m, p, c, i, z, y=None, R=None):
    """Plaque ou tuile contre le pan courant, couche i, bas à z ; centrée si y manque ; debout si plus longue que haute."""
    a, b = boite(p); l, t = b[0] - a[0], b[2] - a[2]; R = (DEB if l > 60 or l == t else COU) if R is None else R; w = (t if R is DEB else l) / U; return coin(m, p, c, C(i), -w / 2 if y is None else y, z, R)


def etoile(m, h, sauf=(), c="nougat"):
    """Plaque hexagonale à la hauteur h et ses bras au-dessus."""
    with ici(m, 90): m.pose("69984", c, (0, 0, (h + 1) * PL))
    for a in GP:
        if a not in sauf:
            with ici(m, a): m.brique("77845", 72, .5, -.5, h + 1)


def couronne(m, h, sauf=(), plus=0, c=OS):
    """Six traverses posées de bras en bras sur deux niveaux, puis les briques à tenons de côté des petits pans."""
    for i, a in enumerate(PP):
        with ici(m, a): m.brique("77845", c, N3 - .5, -2, h + 2 + i % 2, 1)
    m.etape()
    for i, a in enumerate(PP):
        if a in sauf: continue
        with ici(m, a):
            for z in range(h + 3 + i % 2, h + 5 + plus): m.brique("3022", c, N3 - .5, -1, z)
    m.etape()
    for a in PP:
        if a not in sauf:
            with ici(m, a): m.brique("22885", c, N3 + .5, -1, h + 5 + plus, 1)


def poteaux(m, h, sauf=(), haut=True):
    """Six poteaux au bout des bras de l'étoile h, tenons vers l'extérieur ; un seul tourne le dos, pour laisser la place à la console du balcon."""
    for a in GP:
        if a in sauf: continue
        with ici(m, a):
            m.brique("87087", OS, 3.5, -.5, h + 2, 1)
            dos = (a, h) == (0, 10)
            if haut: m.brique("32952", OS, 3.3 if dos else 3.5, -.5, h + 5, 3 if dos else 1); m.brique("3024", OS, 3.5, -.5, h + 10)


def socle(m):
    """Socle carré de 16 tenons, trottoir de tuiles, et l'étoile du pied emboîtée au centre."""
    m.sous("socle", "Le socle et le trottoir").etape("Une grande plaque et quatre petits appuis pour l'étoile du pied.")
    m.brique("91405", 72, -8, -8, 0)
    for s in (1, -1):
        for x in (2, 4): m.brique("87580", OS, x * s - 1, -1, 1); m.brique("3024", OS, x * s - .5, -.5, 2)
        m.brique("3024", OS, 4 * s - .5, -.5, 3)
    m.etape("Le tour du socle. Les tenons de côté, devant, recevront la plaque de nom.")
    m.brique("30414", 72, 7, -2, 1, 1); m.brique("3010", 72, 6, -2, 1, 1)
    for s in (0, 1): m.brique("2456", 72, 6, -8 + 10 * s, 1, 1); m.brique("3007", 72, -8, -8 + 8 * s, 1, 1)
    for s in (0, 1):
        for x in (-6, 0): m.brique("2456", 72, x, -8 + 14 * s, 1)
    m.etape("Les appuis des dalles.")
    for r in range(4):
        with ici(m, 90 * r):
            m.brique("3010", 72, 5, -2, 1, 1); m.brique("3003", 72, 4, 2, 1); m.brique("3003", 72, 2, 4, 1); m.brique("3005", 72, 3, 3, 1)
    m.etape("Le trottoir, en commençant par les angles.")
    for r in range(4):
        with ici(m, 90 * r): m.brique("1751", OS, 4, 4, 4)
    for r in range(4):
        with ici(m, 90 * r): m.brique("87079", OS, 6, -4, 4, 1); m.brique("87079", OS, 6, 0, 4, 1)
    m.etape("Les petites dalles, puis la plaque de nom, laissée sans texte.")
    for r in range(4):
        with ici(m, 90 * r):
            m.brique("2431", OS, 5, -2, 4, 1); m.brique("3068b", OS, 4, 2, 4); m.brique("3068b", OS, 2, 4, 4); m.brique("3070b", OS, 3, 3, 4)
    coin(m, "2431", "or_perle", 8, -2, 1.5, COU)
    m.etape("L'étoile du pied : la plaque hexagonale, puis les six bras.")
    etoile(m, 3)


def fut(m):
    """Le fût bleu clair, de la base grise au bandeau crème ; la face avant reste ouverte au-dessus du balcon."""
    m.sous("fut", "Le fût bleu", sur="socle").etape("Six poteaux au bout des bras.")
    for a in GP:
        with ici(m, a): m.brique("32952", OS, 3.5, -.5, SOL, 1); m.brique("3024", OS, 3.5, -.5, 10)
    B = [a for a in PP if a not in (30, 330)]; dv = (30, 330)
    for h in (10, 20, 30):
        m.etape({10: "Une deuxième étoile coiffe les poteaux. Les traverses se posent en deux tours : trois en bas, trois en haut.", 20: "Troisième étoile. Devant, le bras est plus long : il portera le balcon.", 30: "Quatrième étoile, plus courte devant : son bras tiendra le dos de la loggia."}[h]); etoile(m, h, () if h == 10 else (0,))
        if h == 20: m.brique("3666", CREME, 1.5, -.5, 21); m.brique("4287a", CREME, 4.5, -.5, 18, 1)
        if h == 30: m.brique("77850", 72, .5, -.5, 31)
        m.etape(); couronne(m, h, () if h == 10 else dv); m.etape(); poteaux(m, h, () if h == 10 else (0,))
        if h == 30: m.brique("3024", OS, 2.5, -.5, 34)
    m.etape("Les planches des petits pans, dans toute la hauteur.")
    for a in PP:
        with ici(m, a):
            pan(m, "3795", CLAIR, 0, SOL)
            if a in B: pan(m, "3034", CLAIR, 0, 20)
    m.etape()
    for a in PP:
        with ici(m, a): pan(m, "69729", CLAIR, 1, SOL + 2.5)
    m.etape()
    for a in B:
        with ici(m, a): pan(m, "69729", CLAIR, 1, SOL + 17.5)
    m.etape("Les grands pans, tuile par tuile. De part et d'autre de la loggia, une longue tuile laisse la place du pilier rayé.")
    for z in (7.5, 12.5):
        for a in GP:
            with ici(m, a): pan(m, "26603", CLAIR, 1, z, R=COU)
    m.etape()
    for z in (17.5, 22.5, 27.5, 32.5):
        for a in (120, 180, 240): 
            with ici(m, a): pan(m, "26603", CLAIR, 1, z, R=COU)
    m.etape()
    for a, y in ((60, -.5), (300, -1.5)):
        with ici(m, a): pan(m, "26603", CLAIR, 1, 17.5, R=COU); pan(m, "69729", CLAIR, 1, 22.5, y)
    m.etape("La base en pierre grise, une double épaisseur au ras du trottoir.")
    for a in PP:
        with ici(m, a): pan(m, "3023b", GRANIT, 1, SOL, R=COU); pan(m, "3069b", GRANIT, 2, SOL, R=COU)
    m.etape()
    for a in GP:
        with ici(m, a): pan(m, "3623", GRANIT, 1, SOL, R=COU); pan(m, "63864", GRANIT, 2, SOL, R=COU)
    m.etape("Le bandeau de pierre qui ferme le fût.")
    for a in B:
        with ici(m, a): pan(m, "3023b", CREME, 1, 37.5, R=COU); pan(m, "3069b", CREME, 2, 37.5, R=COU)
    m.etape()
    for a in (120, 180, 240):
        with ici(m, a): pan(m, "3623", CREME, 1, 37.5, R=COU); pan(m, "63864", CREME, 2, 37.5, R=COU)
    for a, y in ((60, -.5), (300, -1.5)):
        with ici(m, a): pan(m, "3023b", CREME, 1, 37.5, y, COU); pan(m, "3069b", CREME, 2, 37.5, y, COU)


def loggia(m):
    """La loggia à trois baies et son balcon, sur la grille droite : elle se pose sur le long bras de l'avant."""
    m.sous("loggia", "La loggia et son balcon").etape("Le dessous du balcon : une console en escalier. Les plaques à un seul tenon décalent la suite d'un demi-tenon.")
    for x in (3.5, 5.5): m.brique("3021", CREME, x, -1.5, 22, 1)
    m.brique("87580", CREME, 3.5, -.5, 23); m.brique("3069b", CREME, 3.5, -1.5, 23); m.brique("87580", CREME, 5.5, -1.5, 23); m.brique("3069b", CREME, 5.5, .5, 23)
    for y in (-1.5, .5): m.brique("3665b", CREME, 4.5, y, 19, 1); m.brique("3024", CREME, 4.5, y, 18)
    m.etape("Le plancher du balcon.")
    m.brique("3023b", CREME, 4, -1, 24, 1); m.brique("3795", CREME, 5, -3, 24, 1)
    for s in (0, 1): m.brique("3021", CREME, 3, 1 - 5 * s, 24, 1); m.brique("3022", CREME, 3, 2 - 6 * s, 23)
    m.brique("3020", CREME, 4, -2, 25, 1); m.brique("2420", CREME, 4, 2, 25); m.brique("2420", CREME, 4, -4, 25, 3)
    m.brique("2431", CREME, 5, -2, 26, 1)
    for y in (-4, 3): m.brique("3070b", CREME, 4, y, 26)
    m.etape("La balustrade.")
    for y in range(-3, 3): m.brique("3005" if y in (-3, 2) else "3062b", CREME if y in (-3, 2) else PIERRE, 6, y, 25)
    for y in (-3, 2):
        for z in (26, 27): m.brique("3024", PIERRE, 5, y, z)
        m.brique("3070b", PIERRE, 5, y, 28)
    m.brique("6636", CREME, 6, -3, 28, 1)
    m.etape("Les deux piliers de brique rouge et la porte-fenêtre.")
    
    for z in (26, 27, 31, 35): m.brique("3023b", 15, 4, -1, z, 1)
    for z in (28, 32):
        for y in (-1, 0): m.brique("3005", VERRE, 4, y, z)
    for y in (-2, 1):
        m.brique("3024", PIERRE, 4, y, 26)
        for z in (27, 30, 33): m.brique("3005", ROUGE, 4, y, z)
    for y, w in ((-3, -4), (2, 3)):
        m.etape("Une fenêtre étroite et un pilier rayé." + (" La même chose de l'autre côté." if y > 0 else ""))
        for i, z in enumerate((25, 26, 29, 30, 33, 34)): m.brique("3005" if i % 2 else "3024", VERRE if i % 2 else 15, 3, y, z)
        for i in range(12): m.brique("3024", PIERRE if i == 0 else 15 if i % 2 else ROUGE, 3, w, 25 + i)
    m.etape("Le linteau, puis l'arc. La plaque carrée du dos s'accroche au bras court du fût.")
    m.brique("3022", PIERRE, 2, -1, 35); m.brique("3020", PIERRE, 3, -2, 36, 1); m.brique("3004", VERRE, 3, -1, 37, 1); m.brique("98138", VERRE, 4, -1, 37); m.brique("98138", VERRE, 4, 0, 37); m.brique("3659", PIERRE, 4, -2, 37, 1)
    for s in (1, -1):
        for z in (37, 38): m.brique("3023b", PIERRE, 3, 3 * s - 1, z, 1)
        m.brique("3070b", PIERRE, 3, 3.5 * s - .5, 39); m.brique("3024", PIERRE, 3, 2.5 * s - .5, 39)
    m.etape("Le dessus de la loggia, lisse : le tambour s'y pose sans s'y accrocher.")
    for s in (1, -1): m.brique("3068b", PIERRE, 3, 2 * s - 1, 40)
    m.brique("3069b", PIERRE, 4, -1, 40, 1)


def rayons(m, a):
    """Un panneau du tambour : devant, trois gerbes droites ; sur les côtés, des rayons couchés qui s'écartent de la façade."""
    if a in (0, 180):
        for z in (47.5, 52.5):
            for y in (-1.5, -.5, .5): pan(m, "2412b", 15, 2, z, y, DEB)
        return
    s = 1 if a < 180 else -1
    for z in (47.5, 52.5): pan(m, "2412b", 15, 2, z, -s - .5, DEB)
    for z in (47.5, 52.5):
        for k, c in enumerate((MAUVE, 15)): m.pose("35787", c, (C(2) + .4, .5 * s, (z + 2.5) * PL), rot("x", {(1, 0): 0, (1, 1): 180, (-1, 0): 90, (-1, 1): 270}[s, k]) @ COU)


def renommee(m):
    """L'arc bleu étoilé et la Renommée : deux ailes, une statuette couchée et sa longue trompette dorée."""
    m.etape("L'arc bleu nuit étoilé, sur deux petits appuis décalés."); pan(m, "3021", PIERRE, 1, 42.5, R=COU); pan(m, "15573", PIERRE, 2, 42.5, -.5, COU); pan(m, "15573", PIERRE, 2, 45, -1.5, COU); pan(m, "18646", 272, 3, 40, -3, OVE)
    for y, z in ((-2.5, 40), (-1.5, 42.5), (-.5, 45), (2.5, 40)): pan(m, "11609", 297, 4, z, y - .65, COU)
    m.etape("La Renommée : la statuette couchée, l'aile dressée, l'aile couchée, puis la trompette.")
    au_mur, vers_gauche = base("-z", "y"), base("z", "-x")
    m.pose("47905", 15, (C(4) + 1.2, 1.5, 41.25 * PL), au_mur); m.pose("4589", 15, (C(4) + .7, 3.2, 41.25 * PL), base("z", "x")); m.pose("90398", 15, (C(4) + .7, 1, 41.25 * PL), vers_gauche)
    pan(m, "41770a", 15, 4, 42.5, 0, OVE); pan(m, "43723a", 15, 5, 45, 1, DEB)
    m.pose("87087", 15, (C(5) + 1.2, 1.5, 43.75 * PL), au_mur); m.pose("3957a", 297, (C(5) + .7, .6, 43.75 * PL), vers_gauche)


def tambour(m):
    """Le tambour mauve à rayons crème et la corniche : même ossature, qui s'emboîte sur les six poteaux du fût."""
    m.sous("tambour", "Le tambour mauve et la corniche"); etoile(m, 40); m.etape(); couronne(m, 40); m.etape(); poteaux(m, 40)
    m.etape("La sixième étoile."); etoile(m, 50); m.etape(); couronne(m, 50); m.etape(); poteaux(m, 50)
    m.etape("La dernière étoile du tambour ; ses six petits poteaux recevront le dôme."); etoile(m, 60); poteaux(m, 60, (), False)
    m.etape("Les planches des petits pans.")
    for a in PP:
        with ici(m, a):
            if a in (30, 330): pan(m, "3795", PIERRE, 0, 42.5); pan(m, "3021", PIERRE, 0, 57.5, R=DEB)
            else: pan(m, "3795", PIERRE, 0, 40); pan(m, "3020", PIERRE, 0, 55)
    m.etape("Les six pilastres sur leurs consoles.")
    for a in PP:
        with ici(m, a): pan(m, "3069b" if a in (30, 330) else "3068b", MAUVE, 1, 42.5 if a in (30, 330) else 40); pan(m, "3023b", CREME, 1, 45, R=COU)
    m.etape()
    for a in PP:
        with ici(m, a): pan(m, "3020", CREME, 1, 47.5); pan(m, "3021", PIERRE, 1, 57.5, R=DEB)
    m.etape()
    for a in PP:
        with ici(m, a): pan(m, "85984", CREME, 2, 45, R=COU); pan(m, "87079", CREME, 2, 47.5)
    m.etape("Les panneaux mauves : lisses en bas, tuiles rayées crème en haut.")
    for a in GP:
        with ici(m, a):
            if a: pan(m, "26603", MAUVE, 1, 40, R=COU); pan(m, "63864", MAUVE, 1, 45, R=COU)
    m.etape()
    for a in GP:
        with ici(m, a):
            for z in (47.5, 52.5): pan(m, "3021", MAUVE, 1, z, R=COU)
    for a in GP:
        m.etape()
        with ici(m, a): rayons(m, a)
    renommee(m)
    m.etape("La corniche : une plaque par grand pan, puis un rang d'oves, la frise et le bord gris.")
    for a in GP:
        with ici(m, a): pan(m, "11212", PIERRE, 1, 57.5)
    m.etape()
    for a in GP:
        with ici(m, a):
            pan(m, "3623", PIERRE, 2, 57.5, R=COU); pan(m, "63864", PIERRE, 2, 60, R=COU)
    m.etape()
    for a in GP:
        with ici(m, a): pan(m, "3623", PIERRE, 2, 62.5, R=COU); pan(m, "63864", 379, 3, 62.5, R=COU)
    m.etape()
    for a in GP:
        with ici(m, a):
            for y in (-1.5, -.5, .5): pan(m, "24246", CREME, 3, 57.5, y, COU)
    m.etape("Au-dessus des pilastres, des blocs de pierre et un losange gris-bleu.")
    for a in PP:
        with ici(m, a):
            for z in (57.5, 60, 62.5): pan(m, "3023b", PIERRE, 2, z, R=COU)
    m.etape()
    for a in PP:
        with ici(m, a):
            for z in (57.5, 62.5): pan(m, "3069b", PIERRE, 3, z, R=COU)
    m.etape()
    for a in PP:
        with ici(m, a): pan(m, "15573", PIERRE, 3, 60, R=COU); m.pose("3070b", 379, (C(4) + .4, 0, 61.25 * PL), rot("x", 45) @ COU)


def dome(m):
    """Le dôme en ogive : six côtes, six baies sombres à monogramme doré, six oiseaux. Il se pose sur les six poteaux du tambour et s'enlève d'un bloc."""
    m.sous("dome", "Le dôme"); etoile(m, 64, (), VERRE); m.etape(); couronne(m, 64, (), 1, VERRE)
    m.etape("Un second rang de briques à tenons de côté."); 
    for a in PP:
        with ici(m, a): m.brique("22885", VERRE, N3 + .5, -1, 75, 1)
    m.etape("Au fond de chaque baie, une colonne noire ; devant, le court poteau de la balustrade.")
    for a in GP:
        with ici(m, a): m.brique("3062b", VERRE, 2.5, -.5, 68); m.brique("3024", VERRE, 2.5, -.5, 71); m.brique("87087", VERRE, 2.5, -.5, 72, 1)
    m.etape()
    for a in GP:
        with ici(m, a): m.brique("32952", VERRE, 2.5, -.5, 75, 1); m.brique("32952", VERRE, 3.5, -.5, 66, 1)
    m.etape("Les six côtes : le pied d'abord.")
    for a in PP:
        with ici(m, a): pan(m, "3020", PIERRE, 0, 65); pan(m, "3022", PIERRE, 1, 65)
    m.etape()
    for a in PP:
        with ici(m, a): pan(m, "3068b", PIERRE, 2, 65); pan(m, "3069b", PIERRE, 1, 70, R=COU)
    m.etape("Puis leur galbe, le bout mince en haut.")
    for a in PP:
        with ici(m, a):
            for y in (-1, 0): coin(m, "50950", PIERRE, C(0), y, 72.5, OVE)
    m.etape("Les vitres sombres des six baies.")
    for a in GP:
        with ici(m, a): coin(m, "3023b", VERRE, 3.5, -.5, 75, DEB); coin(m, "3021", VERRE, 3.9, -1, 73.75, DEB)
    for p, c, z, R, note in (("2412b", 297, 73.75, {-1: DEB, 0: DEB}, "Le monogramme doré, suggéré par deux petites grilles."), ("25269", PIERRE, 78.75, ARC, "Deux quarts de rond dessinent la pointe de l'arc : le côté rond regarde vers le bas et le milieu.")):
        m.etape(note)
        for a in GP:
            with ici(m, a):
                for y in (-1, 0): coin(m, p, c, 4.3, y, z, R[y])
    m.etape("Les balustrades.")
    for a in GP:
        with ici(m, a): pan(m, "3021", CREME, 1, 66, R=COU)
    m.etape()
    for a in GP:
        with ici(m, a):
            for y in (-1.5, -.5, .5): pan(m, "2412b", PIERRE, 2, 66, y, DEB)
    m.etape("Le haut du dôme : une couronne de six traverses, liée aux côtes.")
    for i, a in enumerate(PP):
        with ici(m, a): m.brique("3022" if i % 2 else "3023b", PIERRE, N3 + (-.5 if i % 2 else .5), -1, 80, 0 if i % 2 else 1)
    for i in (0, 2, 4, 1, 3, 5):
        with ici(m, PP[i]): m.brique("77845", 15, N3 - .5, -2, 80 + i % 2, 1)
    m.etape()
    for i, a in enumerate(PP):
        with ici(m, a): m.brique("3023b" if i % 2 else "3022", PIERRE, N3 + (.5 if i % 2 else -.5), -1, 81, 1 if i % 2 else 0); m.brique("3023b", PIERRE, N3 + .5, -1, 82, 1); m.brique("15573", PIERRE, N3 + .5, -1, 83, 1)
    m.etape("Six bras courts, six capots arrondis au-dessus des baies.")
    for a in GP:
        with ici(m, a): m.brique("77850", PIERRE, .5, -.5, 82); m.brique("6141", PIERRE, .5, -.5, 83); m.brique("11477", PIERRE, 2.5, -.5, 82, 1)
    m.etape("La dernière plaque hexagonale ferme le dôme. Les tuiles rouges sont les blocs du pied du col.")
    with ici(m, 90): m.pose("69984", 84, (0, 0, 85 * PL))
    m.brique("3623", PIERRE, -1.5, -.5, 85)
    for a in GP:
        with ici(m, a): m.brique("3070b", 4, 1.5, -.5, 85)
    m.etape("Les six oiseaux, tournés vers l'extérieur.")
    for a in PP:
        with ici(m, a): m.pose("92084", 84, (N3 + 1, 0, 84 * PL), base("y", "-x"))


def couronnement(m):
    """Le col à consoles brun doré, la galerie ronde et le lanternon à quatre baies ; posé sur trois tenons, calé par les six tuiles rouges."""
    m.sous("couronnement", "Le col, la galerie et le lanternon").etape("Le pied du col, puis quatre consoles galbées en moulinet et quatre plus courtes, accrochées sous la galerie.")
    m.brique("60474", CREME, -2, -2, 86); m.brique("92947", 84, -1, -1, 87)
    for a in range(4):
        with ici(m, 90 * a): m.brique("5850", 84, 0, 0, 90, 3)
    m.etape("La galerie."); m.brique("11213", CREME, -3, -3, 96); m.brique("11213", PIERRE, -3, -3, 97)
    for a in range(4):
        with ici(m, 90 * a): m.brique("3665b", 84, 1, -1, 93, 1)
    for a in range(4):
        with ici(m, 90 * a): m.brique("2412b", 15, 2, -1, 98, 1)
    m.etape("Le lanternon : un cœur transparent, quatre baies en arc et quatre colonnes rondes.")
    for z in (98, 101): m.brique("3941", 41, -1, -1, z)
    for a in range(4):
        with ici(m, 90 * a): m.brique("90195", PIERRE, 1, -1, 98, 1)
    m.etape()
    for z in (98, 101):
        for x in (-2, 1):
            for y in (-2, 1): m.brique("3062b", PIERRE, x, y, z)
    m.etape("La petite corniche."); m.brique("60474", CREME, -2, -2, 104)


def sommet(m):
    """Le petit dôme bleu, la boîte à biscuits et l'aiguille."""
    m.sous("sommet", "Le petit dôme, la boîte à biscuits et l'aiguille").etape("Le petit dôme bleu : quatre quartiers autour d'une brique ronde.")
    for z in (105, 106): m.brique("60474", 322, -2, -2, z)
    m.brique("3941", 322, -1, -1, 107)
    for a in range(4):
        with ici(m, 90 * a): m.brique("5924", 322, 0, 0, 107, 1)
    m.brique("4032b", 322, -1, -1, 110)
    m.etape("La boîte à biscuits : quatre briques bleu nuit, chacune tournée vers une face."); m.brique("3022", 308, -1, -1, 111)
    for a in range(4):
        with ici(m, 90 * a): m.brique("32952", 272, 0, 0, 112, 1)
    m.brique("3022", 308, -1, -1, 117)
    m.etape("Les quatre hublots cerclés de rouge, puis les pointes des angles.")
    for a in range(4):
        with ici(m, 90 * a): coin(m, "18674", 4, 1, -1, 112, COU); coin(m, "98138", 323, 1.4, -.5, 113.25, COU)
    for a in range(4):
        with ici(m, 90 * a): m.brique("49668", 308, 0, 0, 118, 1)
    m.etape("Le petit toit gris et l'aiguille."); m.brique("4032b", 71, -1, -1, 119); m.brique("98100", 71, -1, -1, 120); m.brique("4589", 71, -.5, -.5, 123); m.pose("3957a", 71, (0, 0, 127 * PL))


def tour():
    m = Modele("Tour LU"); socle(m); fut(m); loggia(m); tambour(m); dome(m); couronnement(m); sommet(m); return m


def images(m):
    """Les vues de contrôle, à côté de celles de l'éléphant."""
    import rendu; V = DON + "/vues/tour"; os.makedirs(DON + "/vues", exist_ok=True); tranche = lambda a, b: [q for q in m.P if a * PL <= sum(e[2] for e in q.boite()) / 2 <= b * PL]
    for nom, P, vue, l, h in (("", m.P, ((0, 4), (35, 14)), 800, 1300), ("_face", m.P, ((0, 4),), 1000, 1500), ("_trois_quarts", m.P, ((35, 16),), 1000, 1500), ("_dessus", m.P, ((0, 89),), 1100, 1100), ("_dome", tranche(57, 140), ((0, 8), (30, 25)), 900, 1200), ("_loggia", tranche(17, 64), ((0, 6), (-35, 18)), 900, 1000)): rendu.planche(P, V + nom + ".png", vues=vue, larg=l, haut=h)


if __name__ == "__main__":
    from controle import *
    m = tour(); rapport(m); montage(m); images(m); print(f"  hauteur {max(q.boite()[1][2] for q in m.P) * .8:.1f} cm avec le socle ; sous-ensembles : " + ", ".join(f"{t} {sum(q.s == s for q in m.P)}" for s, t in m.titres.items()))

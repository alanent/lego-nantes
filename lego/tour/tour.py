"""La Tour LU de Nantes au 1/100 (1 m = 1,25 tenon), en étages qui se séparent.
Principe : des étoiles à six branches (plaque hexagonale 69984 et six bras) portent douze files de tenons tournés vers l'extérieur ; des planches lisses y font un cylindre à douze pans, comme les douves d'un tonneau.
Les six grands pans (0°, 60°…) regardent les baies du dôme, les six petits (30°, 90°…) portent les pilastres et les côtes. Hauteurs en plaques, sol à 0, trottoir à 5, façade à loggia vers +x."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modele import *
SOL = 5                                                                  # dessus du trottoir, en plaques
CLAIR, PIERRE, MAUVE, GRANIT, OS, ROUGE = 212, 19, 31, 72, 71, 320                   # fût, pierre, panneaux du tambour, ossature cachée, brique
N3 = 1.5 * math.sqrt(3)                                                  # distance à l'axe des traverses posées entre deux bras, sur le troisième tenon
GP, PP = [60 * k for k in range(6)], [30 + 60 * k for k in range(6)]     # directions des grands et des petits pans
C = lambda i: 4.1 + .4 * i                                               # dessous de la couche i de l'habillage (la couche 0 n'existe que sur les petits pans)
DEB, COU, OVE = base("z", "-y"), base("y", "z"), base("-y", "-z")          # pièce plaquée contre un pan : debout, couchée, couchée tête en bas
ici = lambda m, deg: m.dans(T4(rot("z", deg)))


def coin(m, p, c, x, y, z, R):
    """Comme m.brique, pour une pièce tournée par R : coin bas (x, y) en tenons, z en plaques."""
    a, b = boite(p); S = np.array([[i, k, -j] for i in (a[0], b[0]) for j in (min(b[1], b[1]), max(a[1], 0)) for k in (a[2], b[2])]) @ np.asarray(R).T / U; return m.pose(p, c, np.array([x, y, z * PL]) - S.min(0), R)


def pan(m, p, c, i, z, y=None, R=None):
    """Plaque ou tuile contre le pan courant, couche i, bas à z ; centrée si y manque ; debout si plus longue que haute."""
    a, b = boite(p); l, t = b[0] - a[0], b[2] - a[2]; R = (DEB if l > 60 or l == t else COU) if R is None else R; w = (t if R is DEB else l) / U; return coin(m, p, c, C(i), -w / 2 if y is None else y, z, R)


def etoile(m, h, sauf=()):
    """Plaque hexagonale à la hauteur h et ses bras au-dessus."""
    with ici(m, 90): m.pose("69984", "nougat", (0, 0, (h + 1) * PL))
    for a in GP:
        if a not in sauf:
            with ici(m, a): m.brique("77845", 72, .5, -.5, h + 1)


def couronne(m, h, sauf=()):
    """Six traverses posées de bras en bras sur deux niveaux, puis les briques à tenons de côté des petits pans."""
    for i, a in enumerate(PP):
        with ici(m, a): m.brique("77845", OS, N3 - .5, -2, h + 2 + i % 2, 1)
    m.etape()
    for i, a in enumerate(PP):
        if a in sauf: continue
        with ici(m, a):
            for z in range(h + 3 + i % 2, h + 5): m.brique("3022", OS, N3 - .5, -1, z)
    m.etape()
    for a in PP:
        if a not in sauf:
            with ici(m, a): m.brique("22885", OS, N3 + .5, -1, h + 5, 1)


def poteaux(m, h, sauf=(), haut=True):
    """Six poteaux au bout des bras de l'étoile h, tenons vers l'extérieur."""
    for a in GP:
        if a in sauf: continue
        with ici(m, a):
            m.brique("87087", OS, 3.5, -.5, h + 2, 1)
            if haut: m.brique("32952", OS, 3.5, -.5, h + 5, 1); m.brique("3024", OS, 3.5, -.5, h + 10)


def socle(m):
    """Socle carré de 16 tenons, trottoir de tuiles, et l'étoile du pied emboîtée au centre."""
    m.sous("socle", "Le socle et le trottoir").etape("Une grande plaque ; au milieu, deux plaques carrées et deux petits appuis pour l'étoile du pied.")
    m.brique("91405", 72, -8, -8, 0)
    for z in (1, 2): m.brique("3022", OS, -1, -1, z)
    for s in (1, -1):
        m.brique("87580", OS, 4 * s - 1, -1, 1)
        for z in (2, 3): m.brique("3024", OS, 4 * s - .5, -.5, z)
    m.etape("Le tour du socle. Les tenons de côté, devant, recevront la plaque de nom.")
    m.brique("30414", 72, 7, -2, 1, 1); m.brique("3010", 72, 6, -2, 1, 1)
    for s in (0, 1): m.brique("2456", 72, 6, -8 + 10 * s, 1, 1); m.brique("3007", 72, -8, -8 + 8 * s, 1, 1)
    for s in (0, 1):
        for x in (-6, 0): m.brique("2456", 72, x, -8 + 14 * s, 1)
    m.etape("Les appuis des dalles.")
    for r in range(4):
        with ici(m, 90 * r):
            m.brique("3010", 72, 5, -2, 1, 1); m.brique("3003", 72, 4, 2, 1); m.brique("3003", 72, 2, 4, 1); m.brique("3005", 72, 3, 3, 1)
    m.etape("Le trottoir, en commençant par les angles, puis la plaque de nom, laissée sans texte.")
    for r in range(4):
        with ici(m, 90 * r): m.brique("1751", OS, 4, 4, 4)
    for r in range(4):
        with ici(m, 90 * r):
            m.brique("87079", OS, 6, -4, 4, 1); m.brique("87079", OS, 6, 0, 4, 1); m.brique("2431", OS, 5, -2, 4, 1); m.brique("3068b", OS, 4, 2, 4); m.brique("3068b", OS, 2, 4, 4); m.brique("3070b", OS, 3, 3, 4)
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
        m.etape({10: "Une deuxième étoile coiffe les poteaux. Les traverses se posent en deux tours : trois en bas, trois en haut.", 20: "Troisième étoile. Devant, le bras est plus long : il portera le balcon.", 30: "Quatrième étoile, sans bras devant : c'est la place de la loggia."}[h]); etoile(m, h, () if h == 10 else (0,))
        if h == 20: m.brique("3666", PIERRE, 1.5, -.5, 21); m.brique("4287a", PIERRE, 4.5, -.5, 18, 1)
        m.etape(); couronne(m, h, () if h == 10 else dv); m.etape(); poteaux(m, h, () if h == 10 else (0,))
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
        with ici(m, a): pan(m, "3023b", PIERRE, 1, 37.5, R=COU); pan(m, "3069b", PIERRE, 2, 37.5, R=COU)
    for a in (120, 180, 240):
        with ici(m, a): pan(m, "3623", PIERRE, 1, 37.5, R=COU); pan(m, "63864", PIERRE, 2, 37.5, R=COU)
    for a, y in ((60, -.5), (300, -1.5)):
        with ici(m, a): pan(m, "3023b", PIERRE, 1, 37.5, y, COU); pan(m, "3069b", PIERRE, 2, 37.5, y, COU)


def loggia(m):
    """La loggia à trois baies et son balcon, sur la grille droite : elle se pose sur le long bras de l'avant."""
    m.sous("loggia", "La loggia et son balcon").etape("Le dessous du balcon : une console en escalier. Les plaques à un seul tenon décalent la suite d'un demi-tenon.")
    for x in (3.5, 5.5): m.brique("3021", PIERRE, x, -1.5, 22, 1)
    m.brique("87580", PIERRE, 3.5, -.5, 23); m.brique("3069b", PIERRE, 3.5, -1.5, 23); m.brique("87580", PIERRE, 5.5, -1.5, 23); m.brique("3069b", PIERRE, 5.5, .5, 23)
    for y in (-1.5, .5): m.brique("3665b", PIERRE, 4.5, y, 19, 1); m.brique("3024", PIERRE, 4.5, y, 18)
    m.etape("Le plancher du balcon.")
    m.brique("3023b", PIERRE, 4, -1, 24, 1); m.brique("3795", PIERRE, 5, -3, 24, 1)
    for s in (0, 1): m.brique("3021", PIERRE, 3, 1 - 5 * s, 24, 1); m.brique("3022", PIERRE, 3, 2 - 6 * s, 23)
    m.brique("3020", PIERRE, 4, -2, 25, 1); m.brique("2420", PIERRE, 4, 2, 25, 0); m.brique("2420", PIERRE, 4, -4, 25, 1)
    m.brique("2431", PIERRE, 5, -2, 26, 1)
    for y in (-4, 3): m.brique("3070b", PIERRE, 4, y, 26)
    m.etape("La balustrade.")
    for y in range(-3, 3): m.brique("3005" if y in (-3, 2) else "3062b", PIERRE, 6, y, 25)
    for y in (-3, 2):
        for z in (26, 27): m.brique("3024", PIERRE, 5, y, z)
        m.brique("3070b", PIERRE, 5, y, 28)
    m.brique("6636", PIERRE, 6, -3, 28, 1)
    m.etape("Les deux piliers de brique rouge et la porte-fenêtre.")
    
    for z in (26, 27, 31, 35): m.brique("3023b", 15, 4, -1, z, 1)
    for z in (28, 32):
        for y in (-1, 0): m.brique("3005", 40, 4, y, z)
    for y in (-2, 1):
        m.brique("3024", PIERRE, 4, y, 26)
        for z in (27, 30, 33): m.brique("3005", ROUGE, 4, y, z)
    for y, w in ((-3, -4), (2, 3)):
        m.etape("Une fenêtre étroite et un pilier rayé." + (" La même chose de l'autre côté." if y > 0 else ""))
        for i, z in enumerate((25, 26, 29, 30, 33, 34)): m.brique("3005" if i % 2 else "3024", 40 if i % 2 else 15, 3, y, z)
        for i in range(12): m.brique("3024", PIERRE if i == 0 else 15 if i % 2 else ROUGE, 3, w, 25 + i)
    m.etape("L'arc et les linteaux lient le tout ; le tenon du milieu tiendra dans le tambour.")
    m.brique("3020", PIERRE, 3, -2, 36, 1); m.brique("3065", 40, 3, -1, 37, 1); m.brique("3659", PIERRE, 4, -2, 37, 1)
    for y in (-4, 2): m.brique("3004", PIERRE, 3, y, 37, 1); m.brique("3022", PIERRE, 3, -3 if y < 0 else 1, 40)
    for y in (-4, 3): m.brique("3070b", PIERRE, 3, y, 40)
    m.brique("87580", PIERRE, 3, -1, 40)


def tambour(m):
    """Le tambour mauve à rayons crème et la corniche : même ossature, qui s'emboîte sur les six poteaux du fût."""
    m.sous("tambour", "Le tambour mauve et la corniche"); etoile(m, 40); m.etape(); couronne(m, 40); m.etape(); poteaux(m, 40)
    m.etape("La sixième étoile."); etoile(m, 50); m.etape(); couronne(m, 50); m.etape(); poteaux(m, 50)
    m.etape("La dernière étoile du tambour, puis le carré de tenons qui recevra le dôme."); etoile(m, 60); poteaux(m, 60, (), False)
    for s in (1, -1): m.brique("3623", OS, 2 * s - 1.5, -.5, 62); m.brique("87580", OS, 1.5 * s - 1, .5 * s - 1, 63)
    m.brique("3020", OS, -2, -1, 64); m.brique("3022", OS, -1, -1, 65)
    m.etape("Les planches des petits pans.")
    for a in PP:
        with ici(m, a):
            if a in (30, 330): pan(m, "3795", PIERRE, 0, 42.5); pan(m, "3021", PIERRE, 0, 57.5, R=DEB)
            else: pan(m, "3795", PIERRE, 0, 40); pan(m, "3020", PIERRE, 0, 55)
    m.etape("Les six pilastres sur leurs consoles.")
    for a in PP:
        with ici(m, a): pan(m, "3069b" if a in (30, 330) else "3068b", MAUVE, 1, 42.5 if a in (30, 330) else 40); pan(m, "3023b", PIERRE, 1, 45, R=COU); pan(m, "3020", PIERRE, 1, 47.5); pan(m, "3021", PIERRE, 1, 57.5, R=DEB)
    m.etape()
    for a in PP:
        with ici(m, a): pan(m, "85984", PIERRE, 2, 45, R=COU); pan(m, "87079", PIERRE, 2, 47.5)
    m.etape("Les panneaux mauves : lisses en bas, tuiles rayées crème en haut.")
    for a in GP:
        with ici(m, a):
            if a: pan(m, "26603", MAUVE, 1, 40, R=COU); pan(m, "63864", MAUVE, 1, 45, R=COU)
            for z in (47.5, 52.5): pan(m, "3021", MAUVE, 1, z, R=COU)
    for a in GP:
        m.etape()
        with ici(m, a):
            for z in (47.5, 52.5):
                for y in (-1.5, -.5, .5): pan(m, "2412b", PIERRE, 2, z, y, DEB)
    m.etape("La corniche : une plaque par grand pan, puis un rang d'oves, la frise et le bord gris.")
    for a in GP:
        with ici(m, a): pan(m, "11212", PIERRE, 1, 57.5)
    m.etape()
    for a in GP:
        with ici(m, a):
            pan(m, "3623", PIERRE, 2, 57.5, R=COU); pan(m, "63864", PIERRE, 2, 60, R=COU); pan(m, "3623", PIERRE, 2, 62.5, R=COU); pan(m, "63864", 379, 3, 62.5, R=COU)
    m.etape()
    for a in GP:
        with ici(m, a):
            for y in (-1.5, -.5, .5): pan(m, "24246", PIERRE, 3, 57.5, y, COU)
    m.etape("Au-dessus des pilastres, des blocs de pierre et un losange gris-bleu.")
    for a in PP:
        with ici(m, a):
            for z in (57.5, 60, 62.5): pan(m, "15573", PIERRE, 2, z, R=COU)
            for z in (57.5, 62.5): pan(m, "63864", PIERRE, 3, z, R=COU)
            m.pose("3070b", 379, (C(3) + .4, 0, 61.25 * PL), rot("x", 45) @ COU)


def tour():
    m = Modele("Tour LU"); socle(m); fut(m); loggia(m); tambour(m); return m


if __name__ == "__main__":
    from controle import *; import rendu
    m = tour(); rapport(m); montage(m); os.makedirs(DON + "/vues", exist_ok=True)
    rendu.planche(m.P, "/private/tmp/claude-502/s/869927200361/scratchpad/t.png", vues=((0, 5), (35, 20), (0, 89)), larg=560, haut=900)

"""Les coques de bois des quatre pattes : cuisse, tibia avec sa manchette, pied articulé à la cheville."""
import os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from modele import *
from coeur import pose_patte, repere
APPUI = 42.                                                              # angle (degrés) entre tibia et pied où le tibia touche le dos des orteils
RECUL = -.5                                                              # la cheville passe au milieu d'une brique percée : tout le pied est décalé d'un demi-tenon vers l'arrière


def pose_pied(ou, s, phi):
    """Repère du pied : origine à la cheville, z vers le haut. Le pied pend à plat par son poids ; quand le tibia se couche tout à fait, il pousse le dos des orteils et la pointe du pied s'abaisse un peu."""
    q = pose_patte(ou, s, phi); return repere(min(0., q["si"] + APPUI), q["cheville"][0], q["cheville"][2])


class Coque:
    """Pose des pièces dans le repère d'une coque ; les points s'écrivent (x, |y|, z), le même dessin sert à gauche et à droite."""
    def __init__(self, m, s, dx=0.): self.m, self.s, self.dx = m, s, dx
    def v(self, q): return np.array([q[0] + self.dx, self.s * q[1], q[2]], float)
    def dir(self, d): return np.array({"dehors": (0, self.s, 0), "dedans": (0, -self.s, 0), "devant": (1, 0, 0), "derriere": (-1, 0, 0), "haut": (0, 0, 1), "bas": (0, 0, -1)}[d], float)
    def colle(self, p, c, q, haut, avant, bas=None, nom=""):
        """Pièce p dont la base est en q, tenons vers « haut », bout bas ou petite aile vers « avant ». bas : hauteur de l'origine au-dessus de la base, quand la pièce n'est pas centrée."""
        h, a = self.dir(haut), self.dir(avant); A, B_ = (v / U for v in boite(p)); d = 0 if bas is not None else (A[2] + B_[2]) / 2; bas = B_[1] if bas is None else bas; return self.m.pose(p, c, self.v(q) + h * bas + a * d, np.stack([np.cross(h, a), -a, h], 1), nom)
    def coin(self, p, c, x, y, z, sx, sy):
        """Pièce en quart de rond : (x, y) est le centre de l'arrondi, sx et sy disent vers où il s'ouvre (avant, dehors), z est son dessous."""
        ex, ez, ix, iz = COINS[p]; a = next(a for a in map(np.array, ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))) if np.allclose(ex * a + ez * np.cross((0, 0, 1), a), (sx, self.s * sy, 0))); b = np.cross((0, 0, 1), a)
        return self.m.pose(p, c, self.v((x, y, z + boite(p)[1][1] / U)) - ix * a - iz * b, np.stack([a, b, (0, 0, 1)], 1))
    def rangs(self, q, haut, bouts, z, C):
        """Lames de quatre tenons superposées depuis z vers le haut ; deux lettres : lame en deux morceaux, aux deux teintes."""
        for n, c in enumerate(C):
            if len(c) == 1: self.colle("93273", BOIS[c], (*q, z + n), haut, bouts[0])
            else: [self.colle("11477", BOIS[t], (q[0] + d, q[1], z + n), haut, b) for t, d, b in zip(c, (1, -1), bouts)]
    def dome(self, q, c, c2):
        """Haut arrondi d'une coque, posé à partir de la hauteur q[2] : trois tenons de haut, et une fente sombre au milieu comme sur l'original."""
        self.colle("93604", BOIS[c], (q[0], q[1], q[2] + .5), "dehors", "haut", .4); self.colle("3069b", BOIS[c2], (q[0], q[1] + .4, q[2] + .5), "dehors", "haut")
    def cheville(self, z, y, sens): return self.m.pose("4274", "gris_fonce", self.v((0, y, z)), base(self.dir(sens), (0, 0, 1)), "demi-pion à tenon")


COINS = {"5852": (1, -1, -1, 1), "5906": (-1, -1, .5, .5), "3063b": (1, -1, -.5, .5), "30357": (1, 1, -.5, -.5), "26601": (1, -1, -1, 1), "7904": (1, -1, -1, 1), "27925": (1, -1, -.5, .5)}   # quarts de rond : vers où ils s'ouvrent et où est leur centre, en LDraw
BOIS = dict(b=19, n=84, g=28, r=70, x=0)                                # beige, nougat moyen, beige foncé, brun-rouge, noir


def cuisse(m, s):
    """Coque de la cuisse : cinq demi-pions sur la poutre extérieure, une âme, deux grandes équerres, puis les lames."""
    k = Coque(m, s); m.etape("Enfoncer les cinq demi-pions dans la poutre extérieure de la cuisse, tenon vers l'extérieur, puis la plaque noire et les équerres.")
    for z in (-8, -7, -6, -5, -4): k.cheville(z, 7.5, "dehors")
    k.colle("3795", "noir", (0, 7.5, -6), "dehors", "devant")
    for x, z, a in ((1.5, -8, "devant"), (1.5, -6, "devant"), (-1.5, -6, "derriere"), (-1.5, -4, "derriere")): k.colle("44728", 19, (x, 7.5, z), "dehors", a, .4)
    k.colle("3031", 19, (0, 7.9, -6), "dehors", "devant"); k.colle("3710", 19, (0, 7.9, -3.5), "dehors", "haut"); m.etape("Les lames du flanc et le haut arrondi.")
    k.rangs((0, 8.3), "dehors", ("devant", "derriere"), -7.5, ("nb", "b")); k.dome((0, 8.3, -6), "b", "n"); k.colle("63864", 19, (.5, 7.9, -8.5), "dehors", "haut"); m.etape("La face avant. La plaque brune, au dos, relie les quatre lames.")
    k.colle("3020", 19, (2.2, 5.9, -7), "devant", "haut"); k.colle("3710", 70, (1.8, 4.4, -7), "devant", "dehors")
    for z, x, c in ((-8.5, 2.2, "n"), (-7.5, 2.6, "b"), (-6.5, 2.6, "b"), (-5.5, 2.2, "g")): k.colle("93273", BOIS[c], (x, 5.9, z), "devant", "dehors")
    m.etape("La face arrière, une lame à la fois.")
    for n, c in enumerate("bgnb"): k.colle("61678", BOIS[c], (-2.2, 5.9, -6.5 + n), "derriere", "dehors")
    m.etape()


def tibia(m, s):
    """Coque du tibia et manchette : un tube fermé, tenu par deux demi-pions de chaque côté."""
    k = Coque(m, s)
    for y, d in ((6.5, "dehors"), (4.5, "dedans")):
        m.etape("Côté " + ("extérieur" if d == "dehors" else "intérieur") + " : deux demi-pions, la plaque noire, puis six équerres dont les petites ailes regardent vers l'avant et vers l'arrière.")
        for z in (-3, -5): k.cheville(z, y, d)
        k.colle("3795", "noir", (0, y, -4), d, "devant")
        for z in (-2, -4, -6):
            for x, a in ((1.5, "devant"), (-1.5, "derriere")): k.colle("99780", 19, (x, y, z), d, a, .4)
    m.etape("Le flanc. La tuile noire marque le joint entre le tibia et sa manchette."); k.colle("3031", 19, (0, 6.9, -3), "dehors", "devant"); k.colle("3020", 19, (0, 6.9, -6), "dehors", "haut")
    k.dome((0, 7.3, -4), "b", "n"); k.colle("11477", 19, (-1, 7.3, -4.5), "dehors", "derriere"); k.colle("3069b", 0, (1, 7.3, -4.5), "dehors", "haut"); k.rangs((0, 7.3), "dehors", ("devant", "derriere"), -6.5, ("b", "bn")); m.etape("La face intérieure, en tuiles plates.")
    for n, c in enumerate("bgbxnb"): k.colle("2431", BOIS[c], (0, 4.1, -1.5 - n), "dedans", "haut")
    for x, a, C in ((2.2, "devant", "BnbxgB"), (-2.2, "derriere", "Gbnbbg")):   # majuscule ou x : tuile plate, pour laisser passer la cuisse en haut et le pied en bas
        m.etape("La face " + ("avant" if a == "devant" else "arrière") + ", de haut en bas. Les lames relient les deux côtés : le tube se referme.")
        for n, c in enumerate(C): plat = c in "BGx"; k.colle("2431" if plat else "93273", BOIS[c.lower()], (x, 5.5, -1.5 - n), a, "haut" if plat else "dehors")
    m.etape()


def cheville(m, s):
    """Cheville : deux pions lisses, un par poutre du tibia, et les deux briques percées qui porteront le pied."""
    k = Coque(m, s); m.etape("Deux pions gris, sans frottement : le pied doit se balancer librement. Ne pas les remplacer par des pions noirs.")
    for y in (4.5, 6.5): m.pion("2l", k.v((0, y, 0)), nom="cheville lisse")
    for y in (4, 7): k.colle("3700", 28, (0, y, -.7), "haut", "dehors")
    m.etape()


def pied(m, s):
    """Pied : une cuvette ovale. Semelle et talon pleins, qui font contrepoids aux orteils creux ; ongles clairs."""
    k = Coque(m, s, RECUL); B = lambda p, c, x, y, z, a="devant", b=None: k.colle(p, c, (x, y, z), "haut", a, b)
    m.etape("La semelle : trois plaques côte à côte, puis la première couche qui les relie.")
    B("3666", 28, .5, 6, -2.3, "dehors"); [B("18980", 28, .5, 6 + 1.5 * d, -2.3, "dehors" if d > 0 else "dedans") for d in (1, -1)]
    k.coin("30357", 28, .5, 5.5, -1.9, -1, 1); k.coin("26601", 28, -.5, 5.5, -1.9, -1, -1); [B("35480", 28, 3.5, y, -1.9, "dehors") for y in (5, 6, 7)]; B("3021", 28, 1.5, 7, -1.9); B("3021", 28, 1, 4.5, -1.9, "dehors"); m.etape("Deux couches pleines au talon. Ce poids équilibre les orteils : ne pas l'alléger.")
    k.coin("30357", 28, .5, 6.5, -1.5, -1, -1); k.coin("26601", 28, -.5, 6.5, -1.5, -1, 1); B("3022", 28, .5, 7.5, -1.5); B("3623", 28, 1, 5, -1.5)
    k.coin("30357", 28, .5, 5.5, -1.1, -1, 1); k.coin("26601", 28, -.5, 5.5, -1.1, -1, -1); B("3022", 28, .5, 4.5, -1.1); B("3623", 28, 1, 7, -1.1); m.etape("Les orteils, creux, et les trois ongles.")
    for p, z in (("3623", -1.5), ("3623", -1.1), ("63864", -.7)): B(p, 28, 2, 6, z)
    [k.coin("5906", 28, 1.5, 6 + .5 * d, -1.5, 1, d) for d in (1, -1)]; B("5907", 28, 2.5, 6, -1.5); [B("54200", 19, 4, y, -1.5) for y in (5, 6, 7)]; m.etape("Le mur du talon.")
    [k.coin("3063b", 28, -.5, 6 + .5 * d, -.7, -1, d) for d in (1, -1)]; B("3004", 28, -1.5, 6, -.7, "dehors"); B("3004", 28, .5, 8, -.7, "dehors"); m.etape()


def fermeture(m, s):
    """Le bord de la cuvette, en tuiles : elles serrent les briques de cheville sur le pied."""
    k = Coque(m, s, RECUL); m.etape("Présenter le pied sous la cheville : les deux briques percées se clipsent dans la cuvette. Fermer avec les tuiles, puis vérifier que le pied se balance.")
    [k.coin("27925", 28, -.5, 6 + .5 * d, .5, -1, d) for d in (1, -1)]
    for p, x, y in (("3069b", -1.5, 6), ("3069b", .5, 4), ("3068b", .5, 7.5)): k.colle(p, 28, (x, y, .5), "haut", "dehors")
    m.etape()


def peau_pattes(phi=0., **p):
    m = Modele("peau_pattes")
    for ou in ("ar", "av"):
        for s in (1, -1):
            q = pose_patte(ou, s, phi); c = f"{ou}_{'g' if s > 0 else 'd'}"; t = f"{'avant' if ou == 'av' else 'arrière'} {'gauche' if s > 0 else 'droite'}"
            m.sous("cuisse_" + c, "Coque de la cuisse " + t, sur="patte_" + c)
            with m.dans(q["cuisse"]): cuisse(m, s)
            m.sous("tibia_" + c, "Coque du tibia " + t, sur="patte_" + c)
            with m.dans(q["tibia"]): tibia(m, s)
            m.sous("cheville_" + c, "Cheville " + t, sur="patte_" + c)
            with m.dans(pose_pied(ou, s, phi)): cheville(m, s)
            m.sous("pied_" + c, "Pied " + t)
            with m.dans(pose_pied(ou, s, phi)): pied(m, s)
            m.sous("fermeture_" + c, "Pose du pied " + t, sur=["patte_" + c, "cheville_" + c, "pied_" + c])
            with m.dans(pose_pied(ou, s, phi)): fermeture(m, s)
    return m

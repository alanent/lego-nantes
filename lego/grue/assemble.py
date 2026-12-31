"""La grue entière. Chaque module est un fichier g_<nom>.py qui définit <nom>(azimut=0., avance=.5, crochet=.5) et rend un Modele en coordonnées générales ; la partie tournante (tour, treuils, fleche, chariot) est dessinée à azimut 0 et tournée ici, le pivot tourne lui-même sa moitié mobile.
Usage : assemble.py portique,pivot [azimut avance crochet] : contrôle complet ; dernier module de la liste : sa réserve, son montage, son image ; puis masses et équilibre."""
import importlib.util, os, sys
import numpy as np
sys.path[:0] = [p for p in (os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if p not in sys.path]
from cotes import *
from volume import dedans
MODULES = ("portique", "pivot", "tour", "treuils", "fleche", "chariot"); TOURNANTS = ("tour", "treuils", "fleche", "chariot"); POSEE = "chariot_charge"            # charge posée sur la table : hors de l'équilibre


def module(n, azimut=0., avance=.5, crochet=.5, sortie=print):
    """Un module dessiné dans son repère, ou None s'il n'est pas encore écrit."""
    if n not in MODULES: raise SystemExit(f"module inconnu : {n} (modules : {', '.join(MODULES)})")
    if importlib.util.find_spec("g_" + n) is None: sortie(f"module absent : {n} (g_{n}.py n'existe pas encore)"); return None
    m = getattr(importlib.import_module("g_" + n), n)(azimut=azimut, avance=avance, crochet=crochet); m.infos = getattr(m, "infos", None) or {}; return m


def construit(noms, azimut=0., avance=.5, crochet=.5, sortie=print):
    """Assemble les modules demandés. infos : cordes en coordonnées générales, et module d'origine de chaque sous-ensemble."""
    m = Modele("grue"); m.infos = dict(cordes=[], module={}); M = tourne(azimut)
    for n in noms:
        a = module(n, azimut, avance, crochet, sortie)
        if a is None: continue
        T = M if n in TOURNANTS else np.eye(4); m.ajoute(a, T)
        for s in {q.s for q in a.P}: m.infos["module"][s] = n
        for c in a.infos.get("cordes", []): m.infos["cordes"].append(dict(c, points=[tuple((T @ np.append(p, 1.))[:3]) for p in c["points"]]))
        m.infos.update({k: v for k, v in a.infos.items() if k not in ("cordes", "module")})
    return m


def hors_reserve(m, nom, montre=12, sortie=print, tol=.12):
    """Pièces d'un module (à azimut 0) qui débordent de sa réserve."""
    R = []
    for q in m.P:
        P = dedans(q.p, .4, 2) @ q.M[:3, :3].T + q.M[:3, 3]; ok = np.zeros(len(P), bool); r = np.hypot(P[:, 0], P[:, 1])
        for b in RESERVES[nom]:
            if b[0] == "c": ok |= (r > b[1] - (tol if b[1] else 1)) & (r < b[2] + tol) & (P[:, 2] > b[3] - tol) & (P[:, 2] < b[4] + tol); continue
            y = np.abs(P[:, 1]) if len(b) < 8 else P[:, 1] * (1 if b[7] == "g" else -1); ok |= (P[:, 0] > b[1] - tol) & (P[:, 0] < b[2] + tol) & (y > b[3] - tol) & (y < b[4] + tol) & (P[:, 2] > b[5] - tol) & (P[:, 2] < b[6] + tol)
        if (~ok).mean() > .02: R.append((q, P[~ok]))
    sortie(f"  réserve de {nom} : {len(R)} pièce(s) qui débordent")
    for q, P in R[:montre]: sortie(f"     {q.p} ({q.s}, ét. {q.e} {q.nom}) déborde vers ({', '.join(f'{v:.1f}' for v in P.mean(0))})")
    return R


def bilan(charge=200., sortie=print):
    """Masses des modules présents, équilibre autour du pivot et stabilité sur les rails dans la pire direction (flèche en travers de la voie), pour deux cas extrêmes : chariot rentré à vide, chariot en bout avec la charge (en grammes)."""
    F, T, C = [], [], {}
    for n in MODULES:
        a = module(n, 0., 0., .5, lambda *_: None)
        if a is None: continue
        a = a.filtre(lambda q: q.s != POSEE) if n == "chariot" else a; mob = getattr(a, "infos", {}).get("tournant", ()) if n == "pivot" else ()
        for nom_, L, D in ((n, [q for q in a.P if q.s not in mob], T if n in TOURNANTS else F), (n + " (moitié tournante)", [q for q in a.P if q.s in mob], T)):
            if L: M, G = masse(L); D.append((M, G)); sortie(f"  {nom_:26s} {len(L):5d} pièces {M:7.0f} g, centre ({', '.join(f'{v:.1f}' for v in G)})")
        if n == "chariot": C = {0: masse(a.P), 1: masse([q for q in module(n, 0., 1., .5).P if q.s != POSEE])}
    if not T: return None
    MT, MF = sum(M for M, _ in T), sum(M for M, _ in F); rentre = sum(M * G[0] for M, G in T); sorti = rentre + (C[1][0] * C[1][1][0] - C[0][0] * C[0][1][0] if C else 0.) + charge * XC1; h = ZB1 - ZDENT
    sortie(f"  tournant {MT:.0f} g, fixe {MF:.0f} g ; il manque {(rentre + sorti) / 2 / -CONTREPOIDS[0]:.0f} g de contrepoids à x = {CONTREPOIDS[0]:.0f} pour que les deux cas s'opposent (négatif : trop lourd)")
    for t, mo, q in (("chariot rentré, à vide", rentre, 0.), (f"chariot en bout, {charge:.0f} g", sorti, charge)): sortie(f"  {t} : moment {mo:.0f} g.tenon ({mo * 7.85e-3:.1f} N.cm), effort sur les pignons de guidage {abs(mo) / h * 9.81e-3:.1f} N, sécurité au basculement {(MT + MF + q) * YR / max(abs(mo), 1.):.1f}")
    return dict(tournant=MT, fixe=MF, rentre=rentre, sorti=sorti)


if __name__ == "__main__":
    from controle import montage, rapport
    from modele import DON
    import rendu
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    noms = sys.argv[1].split(","); az, av, cr = [float(sys.argv[k]) if len(sys.argv) > k else d for k, d in ((2, 0.), (3, .5), (4, .5))]; m = construit(noms, az, av, cr)
    if not m.P: raise SystemExit("aucune pièce : rien à contrôler")
    rapport(m, 25, mob=len(m.P) < 900); d = construit(noms[-1:], 0., av, cr, lambda *_: None)
    if d.P: hors_reserve(d, noms[-1]); s = {q.s for q in d.P}; montage(m.filtre(lambda q: q.s in s or q.s in {b for a in s for b in m.sur.get(a, [])}))
    for c in m.infos["cordes"]: print(f"  ficelle « {c['nom']} » : {longueur(c['points']) * .8:.0f} cm visibles")
    bilan()
    os.makedirs(DON + "/vues", exist_ok=True); f = DON + f"/vues/grue_{noms[-1]}.png"; rendu.planche(m.P, f, larg=900, haut=800); print("image :", f)

"""Pièces LEGO : lecture de la bibliothèque LDraw (data/lego/ldraw/complete.zip), triangles, arêtes et primitives de chaque pièce.
Repère LDraw : x à droite, y vers le bas, z vers le fond ; 1 tenon = 20 LDU = 8 mm, 1 plaque = 8 LDU, 1 brique = 24 LDU."""
import functools, json, os, zipfile
import numpy as np
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DON = os.path.join(RACINE, "data", "lego"); CACHE = os.path.join(DON, "cache"); os.makedirs(CACHE, exist_ok=True)
_z = None


def _zip():
    global _z
    if _z is None:
        f = zipfile.ZipFile(os.path.join(DON, "ldraw", "complete.zip")); _z = (f, {n.lower()[6:]: n for n in f.namelist()})
    return _z


@functools.lru_cache(None)
def texte(nom):
    """Lignes d'un fichier LDraw, cherché comme le font les logiciels : parts, p, puis tel quel."""
    f, N = _zip(); nom = nom.lower().replace("\\", "/")
    for d in ("parts/", "p/", ""):
        if d + nom in N: return f.read(N[d + nom]).decode("utf8", "replace").splitlines()
    raise KeyError(nom)


def titre(p):
    t = texte(p + ".dat")[0][2:].strip()
    return t


def cible(p):
    """Suit les « ~Moved to » : le numéro en vigueur."""
    t = titre(p)
    return cible(t.split()[-1].replace(".dat", "")) if t.startswith("~Moved to") else p


def _lire(nom, prof=0):
    """Triangles (n,3,3), couleur par triangle, arêtes (n,2,3), arêtes de silhouette (n,4,3), primitives [(nom, 4x4)]."""
    T, Ct, A, Q, P = [], [], [], [], []; inv = False
    for l in texte(nom):
        a = l.split()
        if not a: continue
        if a[0] == "0":
            if "BFC" in a and "INVERTNEXT" in a: inv = True
            continue
        if a[0] == "1":
            c = int(a[1], 0) if not a[1].startswith("#") else 16; v = list(map(float, a[2:14])); M = np.eye(4); M[:3, 3] = v[:3]; M[:3, :3] = np.array(v[3:]).reshape(3, 3); s = " ".join(a[14:]).lower().replace("\\", "/")
            t, ct, e, q, p = lire(s); R, o = M[:3, :3].T, M[:3, 3]
            if len(t): T.append(t @ R + o); Ct.append(np.where(ct == 16, c, ct))
            if len(e): A.append(e @ R + o)
            if len(q): Q.append(q @ R + o)
            P.append((s[:-4], M)); P += [(n, M @ m) for n, m in p]
        elif a[0] == "2": A.append(np.array(a[2:8], float).reshape(1, 2, 3))
        elif a[0] == "3": T.append(np.array(a[2:11], float).reshape(1, 3, 3)); Ct.append(np.array([int(a[1], 0)]))
        elif a[0] == "4": q = np.array(a[2:14], float).reshape(4, 3); T.append(np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])); Ct.append(np.array([int(a[1], 0)] * 2))
        elif a[0] == "5": Q.append(np.array(a[2:14], float).reshape(1, 4, 3))
    f = lambda L, s: np.concatenate(L) if L else np.zeros((0,) + s)
    return f(T, (3, 3)), f(Ct, ()).astype(int), f(A, (2, 3)), f(Q, (4, 3)), P


lire = functools.lru_cache(4000)(_lire)


@functools.lru_cache(None)
def piece(p):
    """Géométrie d'une pièce : dictionnaire T, C, A, Q (float32) et prims (noms, matrices), gardée sur disque."""
    f = os.path.join(CACHE, p.replace("/", "_") + ".npz")
    if os.path.exists(f):
        d = np.load(f, allow_pickle=False); return dict(T=d["T"], C=d["C"], A=d["A"], Q=d["Q"], prims=list(zip(map(str, d["N"]), d["M"])))
    t, c, a, q, P = lire(p + ".dat"); P = P or [("rien", np.eye(4))]
    np.savez_compressed(f, T=t.astype("f4"), C=c, A=a.astype("f4"), Q=q.astype("f4"), N=np.array([n for n, _ in P]), M=np.array([m for _, m in P])); return piece(p)


def boite(p):
    t = piece(p)["T"].reshape(-1, 3); return t.min(0), t.max(0)


@functools.lru_cache(None)
def index():
    """Numéro → titre anglais de toutes les pièces ; l'index est fabriqué au premier appel."""
    f = os.path.join(DON, "ldraw", "index.json")
    if not os.path.exists(f): z, N = _zip(); json.dump({n[6:-4]: z.open(v).readline().decode("utf8", "replace").lstrip("\ufeff")[2:].strip() for n, v in N.items() if n.startswith("parts/") and n.count("/") == 1 and n.endswith(".dat")}, open(f, "w"))
    return json.load(open(f))

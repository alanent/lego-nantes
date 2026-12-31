"""Le plein et le vide de chaque pièce : champ de distance signé (LDU, négatif dans la matière) sur une grille de 1 LDU.
Le dedans est voté sur trois axes : un tenon LDraw est ouvert dessous, un seul axe se tromperait."""
import functools, os
import numpy as np, numba as nb
from scipy import ndimage
from pieces import CACHE, piece
MARGE = 3


@nb.njit(cache=True)
def _croise(T, u0, v0, nu, nv, ax):
    """Croisements des triangles avec les colonnes parallèles à l'axe ax : (colonne, cote)."""
    U, V = (ax + 1) % 3, (ax + 2) % 3; K = np.zeros(1, np.int64); Z = np.zeros(1)
    for passe in range(2):
        k = 0
        for t in range(len(T)):
            a, b, c = T[t, 0], T[t, 1], T[t, 2]
            d = (b[U] - a[U]) * (c[V] - a[V]) - (b[V] - a[V]) * (c[U] - a[U])
            if abs(d) < 1e-9: continue
            i0 = max(0, int(np.floor(min(a[U], b[U], c[U]) - u0))); i1 = min(nu - 1, int(np.ceil(max(a[U], b[U], c[U]) - u0)))
            j0 = max(0, int(np.floor(min(a[V], b[V], c[V]) - v0))); j1 = min(nv - 1, int(np.ceil(max(a[V], b[V], c[V]) - v0)))
            for i in range(i0, i1 + 1):
                p = u0 + i
                for j in range(j0, j1 + 1):
                    q = v0 + j; w1 = ((p - a[U]) * (c[V] - a[V]) - (q - a[V]) * (c[U] - a[U])) / d; w2 = ((b[U] - a[U]) * (q - a[V]) - (b[V] - a[V]) * (p - a[U])) / d
                    if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                        if passe: K[k] = i * nv + j; Z[k] = a[ax] + w1 * (b[ax] - a[ax]) + w2 * (c[ax] - a[ax])
                        k += 1
        if not passe: K = np.zeros(k, np.int64); Z = np.zeros(k)
    return K, Z


@nb.njit(cache=True)
def _remplit(K, Z, w0, nw, n):
    """Parité le long de chaque colonne ; 0 dehors, 1 dedans, 2 colonne douteuse. Les faces doublées (même cote) ne comptent qu'une fois."""
    G = np.zeros((n, nw), np.uint8); i = 0
    while i < len(K):
        j = i
        while j < len(K) and K[j] == K[i]: j += 1
        z = Z[i:j]; q = [z[0]]
        for m in range(1, len(z)):
            if z[m] - q[-1] > 1e-3: q.append(z[m])
        if len(q) % 2: G[K[i], :] = 2
        else:
            for m in range(0, len(q), 2):
                for k in range(max(0, int(np.ceil(q[m] - w0))), min(nw - 1, int(np.floor(q[m + 1] - w0))) + 1): G[K[i], k] = 1
        i = j
    return G


@functools.lru_cache(None)
def volume(p):
    """(origine, champ int8 en dixièmes de LDU, bornes) dans le repère LDraw de la pièce."""
    f = os.path.join(CACHE, "vol_" + p.replace("/", "_") + ".npz")
    if os.path.exists(f): d = np.load(f); return d["o"], d["s"]
    T = piece(p)["T"].astype(float); a, b = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); o = np.floor(a) - MARGE + np.array([.4931, .5077, .4873]); n = (np.ceil(b) - np.floor(a) + 2 * MARGE).astype(int); vote = np.zeros(n, np.int8); val = np.zeros(n, np.int8)
    for ax in range(3):
        U, V = (ax + 1) % 3, (ax + 2) % 3; K, Z = _croise(T, o[U], o[V], n[U], n[V], ax); r = np.lexsort((Z, K)); G = _remplit(K[r], Z[r], o[ax], n[ax], n[U] * n[V]).reshape(n[U], n[V], n[ax]); G = np.moveaxis(G, (0, 1, 2), (U, V, ax)); vote += G == 1; val += G != 2
    d = vote * 2 > val; s = np.where(d, -ndimage.distance_transform_edt(d) + .5, ndimage.distance_transform_edt(~d) - .5); s = np.clip(np.round(s * 10), -120, 120).astype(np.int8)
    np.savez_compressed(f, o=o, s=s); return o, s


@nb.njit(cache=True)
def lit(s, o, P):
    """Distance signée (LDU) aux points P (n,3), au plus proche ; loin de la grille : 12."""
    r = np.full(len(P), 12.)
    for i in range(len(P)):
        a, b, c = int(np.round(P[i, 0] - o[0])), int(np.round(P[i, 1] - o[1])), int(np.round(P[i, 2] - o[2]))
        if 0 <= a < s.shape[0] and 0 <= b < s.shape[1] and 0 <= c < s.shape[2]: r[i] = s[a, b, c] * .1
    return r


@nb.njit(cache=True)
def _l(s, o, x, y, z):
    a, b, c = int(np.round(x - o[0])), int(np.round(y - o[1])), int(np.round(z - o[2])); return s[a, b, c] * .1 if 0 <= a < s.shape[0] and 0 <= b < s.shape[1] and 0 <= c < s.shape[2] else 12.


@nb.njit(cache=True)
def tenon_pris(s, o, a, d):
    """Tenon de base a et d'axe d : serré par la matière de l'autre pièce ? (anneau de 7 LDU à mi-hauteur, pas de vide de plus d'un demi-tour)"""
    p = a + d * 2.
    if _l(s, o, p[0], p[1], p[2]) < -1: return False
    k = np.array([0., 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); v = np.array([d[1] * k[2] - d[2] * k[1], d[2] * k[0] - d[0] * k[2], d[0] * k[1] - d[1] * k[0]]); v /= np.sqrt((v * v).sum()); w = np.array([d[1] * v[2] - d[2] * v[1], d[2] * v[0] - d[0] * v[2], d[0] * v[1] - d[1] * v[0]])
    f = np.zeros(32, np.bool_)
    for i in range(32): t = i * np.pi / 16; q = p + 7. * (np.cos(t) * v + np.sin(t) * w); f[i] = _l(s, o, q[0], q[1], q[2]) < 0
    if not f.any(): return False
    vide = 0; pire = 0
    for i in range(64):
        if f[i % 32]: vide = 0
        else: vide += 1; pire = max(pire, vide)
    return pire <= 16


@functools.lru_cache(None)
def dedans(p, creux=1., pas=2):
    """Points de la matière à plus de « creux » LDU de la surface, un sur « pas » dans chaque sens."""
    o, s = volume(p); g = np.argwhere(s[::pas, ::pas, ::pas] < -creux * 10) * pas; return (g + o).astype(np.float32)


if __name__ == "__main__":
    import sys, time
    from pieces import titre
    for p in sys.argv[1:]:
        t = time.time(); o, s = volume(p); print(p, titre(p), s.shape, f"plein {(s < 0).sum() * .064 / 1000:.2f} cm3", len(dedans(p)), f"{time.time() - t:.2f} s")

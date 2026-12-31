"""Images d'un modèle LEGO : tampon de profondeur, arêtes noires comme sur une notice, ombres douces en option. Aucun logiciel 3D requis."""
import functools, math, os
import numpy as np, numba as nb
from PIL import Image
from scipy import ndimage
from modele import B, U
from pieces import CACHE, piece, texte


@functools.lru_cache(None)
def palette():
    P = {}
    for l in texte("LDConfig.ldr"):
        a = l.split()
        if len(a) > 8 and a[1] == "!COLOUR":
            d = dict(zip(a[3::2], a[4::2])) if False else {a[k]: a[k + 1] for k in range(3, len(a) - 1)}; h = d["VALUE"].lstrip("#"); e = d["EDGE"].lstrip("#"); f = lambda h: tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)); P[int(d["CODE"])] = (f(h), f(e) if len(e) == 6 else (30, 30, 30), int(d.get("ALPHA", 255)), a[2].replace("_", " "), "CHROME" in a or "METAL" in a or "PEARLESCENT" in a)
    return P


@nb.njit(cache=True)
def _normales(T, seuil):
    n = len(T); N = np.zeros((n, 3))
    for i in range(n):
        a, b = T[i, 1] - T[i, 0], T[i, 2] - T[i, 0]; N[i, 0] = a[1] * b[2] - a[2] * b[1]; N[i, 1] = a[2] * b[0] - a[0] * b[2]; N[i, 2] = a[0] * b[1] - a[1] * b[0]
    return N


def normales(p):
    """Normale par sommet, lissée entre facettes proches (cylindres) ; le signe n'est pas garanti : l'ombrage prend celui qui regarde l'œil."""
    f = os.path.join(CACHE, "nor_" + p.replace("/", "_") + ".npy")
    if os.path.exists(f): return np.load(f)
    T = piece(p)["T"].astype(float); N = _normales(T, 0.); aire = np.linalg.norm(N, axis=1, keepdims=True); N /= np.maximum(aire, 1e-9); K = np.round(T.reshape(-1, 3) * 20).astype(np.int64); _, g = np.unique(K, axis=0, return_inverse=True); g = g.ravel(); o = np.argsort(g); deb = np.searchsorted(g[o], np.arange(g.max() + 2)); R = np.repeat(N, 3, 0); t = np.repeat(np.arange(len(T)), 3)
    for k in range(len(deb) - 1):
        q = o[deb[k]:deb[k + 1]]; n = N[t[q]]; c = n @ n.T; m = np.abs(c) > .74; w = (m * np.sign(c) * aire[t[q], 0][None]) @ n; R[q] = w / np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9)
    R = R.reshape(-1, 3, 3).astype("f4"); np.save(f, R); return R


@nb.njit(cache=True)
def _tri(Zb, Ib, Nb, V, N, idx):
    """Triangles projetés (x, y en pixels, z croissant vers l'œil) dans le tampon : profondeur, indice de pièce, normale."""
    H, W = Zb.shape
    for t in range(len(V)):
        a, b, c = V[t, 0], V[t, 1], V[t, 2]; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        x0 = max(0, int(np.ceil(min(a[0], b[0], c[0]) - .5))); x1 = min(W - 1, int(np.floor(max(a[0], b[0], c[0]) - .5))); y0 = max(0, int(np.ceil(min(a[1], b[1], c[1]) - .5))); y1 = min(H - 1, int(np.floor(max(a[1], b[1], c[1]) - .5)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                p, q = x + .5, y + .5; w1 = ((p - a[0]) * (c[1] - a[1]) - (q - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (q - a[1]) - (b[1] - a[1]) * (p - a[0])) / d
                if w1 < -1e-9 or w2 < -1e-9 or w1 + w2 > 1 + 1e-9: continue
                z = a[2] + w1 * (b[2] - a[2]) + w2 * (c[2] - a[2])
                if z > Zb[y, x]:
                    Zb[y, x] = z; Ib[y, x] = idx
                    for k in range(3): Nb[y, x, k] = N[t, 0, k] + w1 * (N[t, 1, k] - N[t, 0, k]) + w2 * (N[t, 2, k] - N[t, 0, k])


@nb.njit(cache=True)
def _trait(Zl, Lb, S, biais, r, idx):
    """Arêtes : segments projetés, avec leur propre profondeur ; ceux que la matière cache sont écartés au moment de l'image."""
    H, W = Zl.shape
    for t in range(len(S)):
        a, b = S[t, 0], S[t, 1]; n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for k in range(n + 1):
            f = k / n; x = a[0] + f * (b[0] - a[0]); y = a[1] + f * (b[1] - a[1]); z = a[2] + f * (b[2] - a[2]) + biais; i0, j0 = int(np.floor(x - r + .5)), int(np.floor(y - r + .5)); i1, j1 = int(np.floor(x + r - .5)), int(np.floor(y + r - .5))
            for j in range(max(0, j0), min(H - 1, j1) + 1):
                for i in range(max(0, i0), min(W - 1, i1) + 1):
                    if z > Zl[j, i]: Zl[j, i] = z; Lb[j, i] = idx


class Vue:
    """Caméra orthographique : az (degrés, 0 = on regarde vers +x… l'œil est du côté az), el (hauteur de l'œil)."""
    def __init__(self, az=-35, el=25, larg=1200, haut=900, sur=3, marge=.05):
        a, e = math.radians(az), math.radians(el); o = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); d = np.array([-math.sin(a), math.cos(a), 0]); self.R = np.stack([d, np.cross(o, d), o]); self.W, self.H, self.sur, self.marge = larg, haut, sur, marge; self.k = None
    def cadre(self, poses, D=None, k=None):
        """Règle l'échelle (pixels par tenon) et le centre sur ces pièces ; k impose l'échelle."""
        C = []
        for n, q in enumerate(poses): a, b = q.boite(); c = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]); C.append(c if D is None else c @ D[n][:3, :3].T + D[n][:3, 3])
        C = np.concatenate(C) @ self.R.T; a, b = C[:, :2].min(0), C[:, :2].max(0); self.c = (a + b) / 2; self.k = k or min(self.W * (1 - 2 * self.marge) / max(b[0] - a[0], .1), self.H * (1 - 2 * self.marge) / max(b[1] - a[1], .1)); return self
    def proj(self, X):
        Y = X @ self.R.T; k = self.k * self.sur; return np.stack([(Y[..., 0] - self.c[0]) * k + self.W * self.sur / 2, self.H * self.sur / 2 - (Y[..., 1] - self.c[1]) * k, Y[..., 2]], -1)


class Tampon:
    """Image en cours : on peut y ajouter des pièces étape après étape sans tout redessiner."""
    def __init__(self, vue): h, w = vue.H * vue.sur, vue.W * vue.sur; self.v = vue; self.Z = np.full((h, w), -1e9, "f4"); self.I = np.full((h, w), -1, "i4"); self.N = np.zeros((h, w, 3), "f4"); self.L = np.full((h, w), -1, "i4"); self.Zl = np.full((h, w), -1e9, "f4"); self.tr = []; self.C = []; self.num = []
    def copie(self): t = Tampon.__new__(Tampon); t.v = self.v; t.Z, t.I, t.N, t.L, t.Zl = self.Z.copy(), self.I.copy(), self.N.copy(), self.L.copy(), self.Zl.copy(); t.tr = list(self.tr); t.C = list(self.C); t.num = list(self.num); return t
    def ajoute(self, poses, D=None, num=None, trait=1.):
        P = palette()
        for n, q in enumerate(poses):
            i = len(self.C); self.C.append(q.c); self.num.append(num if num is not None else 0)
            if P.get(q.c, P[16])[2] < 255: self.tr.append((i, q, None if D is None else D[n])); continue
            self._une(self.Z, self.I, self.N, i, q, None if D is None else D[n], trait)
        return self
    def ficelles(self, cordes, c=72, gros=.13):
        """Ficelles : suites de points en tenons, dessinées comme des rubans ronds cachés par les pièces placées devant."""
        i = len(self.C); self.C.append(c); self.num.append(0); r = max(1., gros * self.v.k * self.v.sur / 2); n = int(math.ceil(r)); D = [(u, v) for u in range(-n, n + 1) for v in range(-n, n + 1) if u * u + v * v <= r * r + .3]; h, w = self.Z.shape
        for P in cordes:
            Y = self.v.proj(np.asarray(P, float))
            for a, b in zip(Y[:-1], Y[1:]):
                T = np.linspace(0, 1, int(np.abs((b - a)[:2]).max() * 1.5) + 2)[:, None]; X = a + (b - a) * T; x, y = np.round(X[:, 0]).astype(int), np.round(X[:, 1]).astype(int)
                for u, v in D: p, q = x + u, y + v; g = (p >= 0) & (p < w) & (q >= 0) & (q < h); p, q, z = p[g], q[g], X[g, 2] + gros; g = z > self.Z[q, p]; p, q = p[g], q[g]; self.Z[q, p] = z[g]; self.I[q, p] = i; self.N[q, p] = (u / (r + 1), -v / (r + 1), 1.)
        return self
    def _une(self, Z, I, N, i, q, D, trait):
        d = piece(q.p); M = q.M if D is None else D @ q.M; X = d["T"] @ M[:3, :3].T + M[:3, 3]; n = normales(q.p) @ (M[:3, :3].T * U) @ self.v.R.T; _tri(Z, I, N, self.v.proj(X).astype(float), n.astype(float), i); r = max(1, .5 * self.v.sur * trait); S = d["A"] @ M[:3, :3].T + M[:3, 3]
        _trait(self.Zl, self.L, self.v.proj(S).astype(float), .03, r, i)
        if len(d["Q"]):
            Y = self.v.proj(d["Q"] @ M[:3, :3].T + M[:3, 3]); a, b = Y[:, 0, :2], Y[:, 1, :2]; c = b - a; f = lambda p: c[:, 0] * (p[:, 1] - a[:, 1]) - c[:, 1] * (p[:, 0] - a[:, 0]); m = f(Y[:, 2, :2]) * f(Y[:, 3, :2]) > 0
            if m.any(): _trait(self.Zl, self.L, Y[m][:, :2].astype(float), .03, r, i)
    def image(self, fond=(255, 255, 255), neuf=None, pale=0., ombre=0., fini=True, alpha=False):
        """Couleurs, lumière, arêtes. neuf : numéro des pièces à entourer ; pale : éclaircit les autres ; ombre : force de l'occultation ambiante."""
        P = palette(); n = len(self.C); trait_ = np.where(self.Zl >= self.Z, self.L, -1); col = np.array([P.get(c, P[16])[0] for c in self.C] + [fond], float) / 255; bord = np.array([P.get(c, P[16])[1] for c in self.C] + [fond], float) / 255; lum = col @ [.3, .59, .11]; bord = np.where(lum[:, None] < .16, .42, np.where(lum[:, None] < .4, col * .35, col * .42)); num = np.array(self.num + [-1]); N = self.N; L = np.array([-.35, .55, .76]); L /= np.linalg.norm(L)
        def eclaire(N):
            s = np.sign(N[..., 2:3]); s[s == 0] = 1; m = N * s / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6); return m
        m = eclaire(N); dif = np.clip(m @ L, 0, 1); bri = np.clip(m @ (L + [0, 0, 1]) / np.linalg.norm(L + [0, 0, 1]), 0, 1) ** 40; pied = (self.I >= 0)[..., None]; A = col[self.I] * np.where(pied, (.56 + .50 * dif)[..., None], 1) + np.where(pied, .12 * bri[..., None], 0)
        if ombre:
            Z = np.where(self.I >= 0, self.Z, np.nan); q = self.v.sur * self.v.k; occ = np.zeros(Z.shape); base_ = np.where(np.isnan(Z), -50, Z)
            for r in (.5, 1.2, 3.):
                f = ndimage.gaussian_filter(np.clip(base_, base_.max() - 60, None), max(1., .35 * r * q), truncate=2.5); occ += np.clip((f - base_) / (r * 2.4), 0, .4)
            A = np.where(pied, A * (1 - ombre * np.clip(occ, 0, 1))[..., None], A)
        A = np.where((trait_ >= 0)[..., None], bord[trait_], A)
        if pale: v = (num[self.I] != neuf) & (self.I >= 0) if neuf is not None else self.I >= 0; A = np.where(v[..., None], A * (1 - pale) + pale, A)
        if self.tr:                                                      # une couche transparente devant le reste
            Z, I, N2 = self.Z.copy(), np.full_like(self.I, -1), np.zeros_like(self.N); L0, Zl0 = self.L, self.Zl; self.L = np.full_like(L0, -1); self.Zl = np.full_like(Zl0, -1e9)
            for i, q, D in self.tr: self._une(Z, I, N2, i, q, D, .7)
            g = I >= 0; al = np.array([P.get(c, P[16])[2] / 255 for c in self.C] + [0.]); m = eclaire(N2); d2 = np.clip(m @ L, 0, 1); a = (.35 + .5 * al[I])[..., None]; A = np.where(g[..., None], A * (1 - a) + a * col[I] * (.62 + .45 * d2)[..., None], A); q = np.where(self.Zl >= Z, self.L, -1); A = np.where((q >= 0)[..., None], .5 * A + .5 * bord[q], A); self.L, self.Zl = L0, Zl0; plein = np.where(g, I, self.I)
        else: plein = self.I
        if neuf is not None:                                             # liseré autour des pièces neuves
            g = num[plein] == neuf; r = max(2, int(1.3 * self.v.sur)); e = ndimage.binary_dilation(g, iterations=r) & ~g; A = np.where(e[..., None], np.array([.93, .30, .05]), A)
        s = self.v.sur; h, w = A.shape[0] // s, A.shape[1] // s; A = np.clip(A, 0, 1).reshape(h, s, w, s, 3).mean((1, 3)); im = (A * 255 + .5).astype("u1")
        if alpha: a = ((plein >= 0) | (trait_ >= 0)).reshape(h, s, w, s).mean((1, 3)); f = np.array(fond) / 255; q = np.maximum(a, 1e-3)[..., None]; im = np.dstack([(np.clip((A - f * (1 - a[..., None])) / q, 0, 1) * 255 + .5).astype("u1"), (a * 255 + .5).astype("u1")])
        return Image.fromarray(im)


def image(poses, az=-35, el=25, larg=1200, haut=900, sur=2, k=None, D=None, cordes=(), **o):
    v = Vue(az, el, larg, haut, sur).cadre(poses, D, k); t = Tampon(v).ajoute(poses, D); return (t.ficelles(cordes) if cordes else t).image(**o)


def planche(poses, f, vues=((-35, 25), (0, 0), (-90, 0), (0, 89)), larg=700, haut=600, **o):
    """Plusieurs vues côte à côte dans un fichier : pratique pour relire un modèle."""
    I = [image(poses, a, e, larg, haut, **o) for a, e in vues]; n = min(len(I), 4); m = math.ceil(len(I) / n); S = Image.new("RGB", (larg * n, haut * m), "white")
    for k, i in enumerate(I): S.paste(i, (k % n * larg, k // n * haut))
    S.save(f, quality=90); return f

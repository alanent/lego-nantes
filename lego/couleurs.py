"""Couleurs dans lesquelles chaque pièce a vraiment été moulée, d'après les tables publiques de Rebrickable (data/lego/rebrickable)."""
import csv, functools, gzip, os, re
from pieces import DON, index
D = os.path.join(DON, "rebrickable")


@functools.lru_cache(None)
def tables():
    L = lambda f: csv.reader(gzip.open(os.path.join(D, f + ".csv.gz"), "rt", encoding="utf8")); E, S, V = {}, {}, {}
    for k, (e, p, c, *_) in enumerate(L("elements")):
        if k: E.setdefault(p, set()).add(int(c))
    N = {r[0]: r[1] for k, r in enumerate(L("parts")) if k}; C = {int(r[0]): (r[1], r[2], r[3]) for k, r in enumerate(L("colors")) if k}
    for k, (t, a, b) in enumerate(L("part_relationships")):
        if k and t in "MA": S.setdefault(b, set()).add(a); S.setdefault(a, set()).add(b)      # M : autre moule, A : autre version
    return E, N, C, S


# Les numéros Rebrickable des couleurs suivent ceux de LDraw, à quelques exceptions près
VERS_RB = {}
SANS_MOTIF = {"973": "3814"}                                             # le torse nu porte un autre numéro chez Rebrickable


def famille(p):
    """Le numéro et ses variantes de moule (3040b ↔ 3040…)."""
    p = SANS_MOTIF.get(p, p); E, N, C, S = tables(); q = {p, re.sub(r"[a-z]\d*$", "", p)}; f = set()
    for x in list(q): q |= S.get(x, set())
    for x in q:
        if x in N: f.add(x)
        for s in "abcd":
            if x + s in N: f.add(x + s)
    return f


def couleurs(p):
    E, *_ = tables(); return set().union(*(E.get(x, set()) for x in famille(p)), set())


def existe(p, c): return c in couleurs(p)


if __name__ == "__main__":
    import sys
    E, N, C, S = tables()
    if sys.argv[1] == "cherche":                                          # cherche <motif> [couleurs…] : pièces dont le nom colle et qui existent dans ces couleurs
        cs = [int(x) for x in sys.argv[3:]]
        for p, t in sorted(index().items(), key=lambda x: x[1]):
            if re.search(sys.argv[2], t, re.I) and t[0] not in "~=_" and "Pattern" not in t and "Sticker" not in t:
                c = couleurs(p)
                if c and (not cs or c & set(cs)): print(p, "|", t, "|", sorted(c & set(cs)) if cs else len(c))
    else:
        for p in sys.argv[1:]: print(p, index().get(p), [f"{c} {C[c][0]}" for c in sorted(couleurs(p))])

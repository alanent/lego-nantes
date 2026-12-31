"""Notice de montage en PDF : une case par étape (pièces à prendre, image, note), puis l'inventaire illustré.
Usage : notice.py tour | elephant | grue   (options : --etapes n pour un essai court, --proc n)"""
import collections, csv, hashlib, html, importlib, json, math, multiprocessing, os, re, subprocess, sys
import numpy as np
from PIL import Image
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), d) for d in ("", "elephant", "tour")]
from modele import DON
from pieces import RACINE, titre
from rendu import Tampon, Vue, image
SORTIE = os.path.join(RACINE, "out", "lego"); VUES = [(-35, 25), (35, 25), (-145, 25), (145, 25), (-35, -28), (145, -28), (-90, 6), (90, 6), (0, 6), (180, 6)]; LX, LY = 940, 860
NOMS_COULEUR = {0: "noir", 1: "bleu", 2: "vert", 4: "rouge", 6: "brun", 14: "jaune", 15: "blanc", 19: "beige", 25: "orange", 28: "beige foncé", 29: "rose vif", 31: "lavande", 30: "lavande moyen", 70: "brun-rouge", 71: "gris clair", 72: "gris foncé", 73: "bleu moyen", 78: "chair", 80: "argent métallisé", 82: "or métallisé", 84: "nougat moyen", 85: "violet foncé", 92: "nougat", 179: "argent mat", 212: "bleu clair vif", 226: "jaune clair", 191: "orange clair", 256: "noir caoutchouc", 272: "bleu foncé", 288: "vert foncé", 297: "or perlé", 308: "brun foncé", 320: "rouge foncé", 321: "azur foncé", 322: "azur moyen", 323: "aqua clair", 326: "vert olive", 330: "vert olive", 353: "corail", 378: "vert sable", 379: "bleu sable", 484: "orange foncé", 40: "noir transparent", 41: "bleu transparent", 43: "bleu clair transparent", 46: "jaune transparent", 47: "transparent", 57: "orange transparent", 36: "rouge transparent", 34: "vert transparent", 135: "gris clair perlé", 148: "gris foncé perlé", 134: "cuivre", 118: "aqua", 10: "vert vif", 27: "citron vert", 26: "magenta", 5: "rose foncé", 13: "rose", 17: "vert clair", 320: "rouge foncé", 335: "rouge sable", 373: "violet sable", 450: "nougat ambré", 462: "orange moyen", 3: "turquoise foncé", 11: "turquoise clair", 7: "gris clair ancien", 8: "gris foncé ancien", 383: "argent chromé", 334: "or chromé", 142: "or pâle perlé"}
MOTS = [(r"^=|^_|^~", ""), (r"Technic Beam\s+(\d+) x 0\.5.*Axle.*", r"Poutre mince \1 à trous en croix"), (r"Technic Beam\s+(\d+) x 0\.5.*", r"Poutre mince \1"), (r"Technic Beam\s+(\d+) x\s+(\d+) with Open Center.*", r"Cadre Technic \1 x \2"), (r"Technic Beam\s+(\d+) x\s+(\d+) (?:Liftarm )?Bent 90.*", r"Poutre coudée \1 x \2"), (r"Technic Beam\s+(\d+)$", r"Poutre \1"), (r"Technic Beam", "Poutre"),
        (r"Technic Axle\s+(\d+) with Stop.*", r"Axe \1 à butée"), (r"Technic Axle\s+([\d.]+)( Notched)?$", r"Axe \1"), (r"Technic Axle\s+3L with Middle Perpendicular Pin Hole", "Axe 3 à trou central"), (r"Technic Axle Pin with Friction.*", "Axe-pion à friction"), (r"Technic Axle Pin.*", "Axe-pion lisse"), (r"Technic Pin Long with Friction.*", "Pion long à friction"), (r"Technic Pin Long.*", "Pion long lisse"), (r"Technic Pin with Friction.*", "Pion à friction"), (r"Technic Pin 1/2.*", "Demi-pion"), (r"Technic Pin$", "Pion lisse"),
        (r"Technic Bush with Two Flanges.*", "Bague"), (r"Technic Bush 1/2.*", "Demi-bague"), (r"Technic Gear\s+(\d+) Tooth Double Bevel.*", r"Roue dentée biseautée \1 dents"), (r"Technic Gear\s+(\d+) Tooth.*", r"Roue dentée \1 dents"), (r"Technic Worm.*", "Vis sans fin"), (r"Technic Universal Joint.*Complete.*", "Cardan"), (r"Technic Universal Joint", "Cardan,"), (r"Technic Turntable", "Couronne pivotante"), (r"Technic Brick", "Brique Technic"), (r"Technic Plate", "Plaque Technic"), (r"Technic ", "Technic, "),
        (r"^Plate", "Plaque"), (r"^Tile", "Tuile"), (r"^Brick", "Brique"), (r"^Slope Brick Curved", "Brique en pente courbe"), (r"^Slope Brick", "Brique en pente"), (r"^Panel", "Panneau"), (r"^Wedge", "Biseau"), (r"^Hinge", "Charnière"), (r"^Bracket", "Équerre"), (r"^Minifig", "Figurine :"), (r"^Tyre", "Pneu"), (r"^Wheel Rim", "Jante"), (r"^Bar", "Barre"), (r"^Cone", "Cône"), (r"^Dish", "Coupole"), (r"^Cylinder", "Cylindre"), (r"^Fence", "Barrière"), (r"^Arch", "Arche"), (r"^Support", "Support"), (r"^Animal", "Animal :"), (r"^Plant", "Plante :"), (r"^Door", "Porte"), (r"^Window", "Fenêtre"), (r"^Glass", "Vitre"),
        (r" Round Corner", " d'angle arrondi"), (r"\bRound\b", "ronde"), (r" with Groove", ""), (r" with Axle Hole", " à trou en croix"), (r" with Axlehole", " à trou en croix"), (r" with Stud on\s+1 Side", " à un tenon de côté"), (r" with Studs on\s+(\d) Sides", r" à tenons sur \1 côtés"), (r" with Hole", " à trou"), (r" with Holes", " à trous"), (r" with Hollow Stud", " à tenon creux"), (r" with Clip", " à pince"), (r" with Handle", " à poignée"), (r" without Centre Studs", " sans tenons au milieu"), (r" with\s+(\d+) Studs?", r" à \1 tenon(s)"), (r"\bCorner\b", "d'angle"), (r"\bCurved\b", "courbe"), (r"\bInverted\b", "inversée"), (r"\bDouble\b", "double"), (r"\band\b", "et"), (r"\bwith\b", "avec"), (r"\s+", " ")]
BASE_PALE = .55


def francais(p):
    from noms import NOMS
    if p in NOMS: return NOMS[p]
    t = titre(p)
    for a, b in MOTS: t = re.sub(a, b, t)
    return t.strip()


def nom_couleur(c):
    from couleurs import tables
    return NOMS_COULEUR.get(c) or tables()[2].get(c, (str(c),))[0]


def dessous(m, s, vu=()):
    """Sous-ensembles déjà montés sous s, de proche en proche."""
    return {b for a in m.sur.get(s, []) if a not in vu for b in {a} | dessous(m, a, (*vu, s))}


def range_ordre(m):
    """Remet les sous-ensembles dans un ordre où tout ce qui sert d'appui vient avant."""
    S = []
    def pose(s, vu=()):
        if s in S or s in vu: return
        for b in m.sur.get(s, []): pose(b, (*vu, s))
        S.append(s)
    for q in m.P: pose(q.s)
    m.P.sort(key=lambda q: (S.index(q.s), q.e)); return m


def charge(quoi, phi):
    if quoi == "coeur": return importlib.import_module("coeur").coeur(phi)
    if quoi == "tour": return importlib.import_module("tour").tour()
    if quoi == "grue": sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "grue")); a = importlib.import_module("assemble"); return range_ordre(a.construit(a.MODULES, 0., .6, .5))
    return importlib.import_module("assemble").construit(importlib.import_module("assemble").MODULES, phi)


# ---- images
def vignette(p, c, d):
    """Petite image d'une pièce seule, à l'échelle commune (les grandes sont réduites)."""
    f = os.path.join(d, f"p_{p}_{c}.png")
    if not os.path.exists(f):
        from modele import Modele; m = Modele(); q = m.pose(p, c, (0, 0, 0)); a, b = q.boite(); t = max(b - a); az, el = (-35, 25) if (b - a)[2] > .3 or t < 3 else (-35, 38); v = Vue(az, el, 10, 10, 3).cadre([q]); k = min(26., 150 / max(t, .5)); C = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]) @ v.R.T; w, h = (np.ptp(C[:, :2], 0) * k + 8).astype(int); image([q], az, el, int(w), int(h), 3, k=k, alpha=True).save(f)
    return f


def _boite(P): a, b = zip(*[q.boite() for q in P]); return np.min(a, 0), np.max(b, 0)


def _dans(q, bo, marge):
    a, b = q.boite(); return (a < bo[1] + marge).all() and (b > bo[0] - marge).all()


def _vue_etape(neuves, avant, cadre, vues):
    """Choisit la vue où les pièces neuves se voient le mieux ; garde la vue courante (la première) si elle suffit."""
    notes = []
    for az, el in vues:
        v = Vue(az, el, 230, 200, 1).cadre(cadre); n = len(neuves); a = np.array([(Tampon(v).ajoute([q]).I >= 0).sum() for q in neuves]); tout = Tampon(v).ajoute(neuves).ajoute(avant); I = np.where(tout.I < n, tout.I, -1); b = np.bincount(I[I >= 0], minlength=n)[:n]
        op = a > 0; vis = np.minimum(1, b[op] / np.maximum(a[op], 1) / .85) if op.any() else np.ones(1); notes.append(.6 * vis.mean() + .4 * vis.min() - (.2 if abs(el) < 10 else 0) - (.08 if el < 0 else 0))
        if len(notes) == 1 and notes[0] > .7: return vues[0], notes[0]
    k = int(np.argmax(np.array(notes) + np.array([.1] + [0.] * (len(vues) - 1)))); return vues[k], notes[k]


def _sous_ensemble(a):
    """Toutes les images d'un sous-ensemble. Rend la liste des étapes (numéro, image, vue, zoom, visibilité)."""
    quoi, phi, s, d, maxi = a; m = charge(quoi, phi); Q = [q for q in m.P if q.s == s]; base = [q for q in m.P if q.s in dessous(m, s)]; bo = _boite(Q); taille = max(bo[1] - bo[0]); base = [q for q in base if _dans(q, bo, max(2., .25 * taille))]; R = []; vue = VUES[0]
    for n, e in enumerate(sorted({q.e for q in Q})):
        if maxi and n >= maxi: break
        neuves = [q for q in Q if q.e == e]; faites = [q for q in Q if q.e < e]; bn = _boite(neuves); tn = max(bn[1] - bn[0]); zoom = tn < .3 * taille and taille > 12
        if zoom: c = (bn[0] + bn[1]) / 2; r = max(.22 * taille, tn * .8, 5.); cadre = [q for q in neuves + faites if _dans(q, (c - r * .5, c + r * .5), 0)] or neuves; fond = [q for q in faites + base if _dans(q, (c - r, c + r), r)]
        else: cadre = neuves + faites; fond = faites + base
        vue, note = _vue_etape(neuves, fond, cadre, [vue] + [v for v in VUES if v != vue]); v = Vue(*vue, LX, LY, 2).cadre(cadre); v.k = min(v.k * .95, 60.)
        t = Tampon(v).ajoute(fond, num=0).ajoute(neuves, num=1); f = os.path.join(d, f"{s}_{e:03d}.jpg"); t.image(neuf=1, pale=BASE_PALE if base else .32).save(f, quality=84); R.append((e, os.path.basename(f), vue, bool(zoom), round(float(note), 2)))
    f = os.path.join(d, f"{s}_fini.jpg"); image(Q, *VUES[0], 900, 640, 2, ombre=.35).save(f, quality=86); return s, R


# ---- mise en page
CSS = """@page{size:A4 landscape;margin:0}*{box-sizing:border-box;margin:0;padding:0}body{font-family:'Avenir Next','Helvetica Neue',Arial,sans-serif;color:#23282d;font-size:10pt;-webkit-print-color-adjust:exact}
.p{width:297mm;height:209.6mm;padding:10mm 12mm 9mm;page-break-after:always;position:relative;overflow:hidden}.pied{position:absolute;left:12mm;right:12mm;bottom:5mm;display:flex;justify-content:space-between;font-size:7.5pt;color:#7d858c}
h1{font-size:34pt;line-height:1.05;font-weight:700}h2{font-size:19pt;font-weight:700;color:var(--a);margin-bottom:3mm}h3{font-size:11.5pt;margin:3mm 0 1mm;color:var(--a)}p{margin-bottom:2mm;line-height:1.42}li{margin:0 0 1.2mm 5mm;line-height:1.38}
.g{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:4mm;height:180mm}.e{border:.35mm solid #d9dde0;border-radius:2.5mm;position:relative;overflow:hidden}.e img.v{position:absolute;right:0;top:0;height:100%;width:72%;object-fit:contain;object-position:center}.g .e:nth-child(3):last-child{grid-column:1/3}.n{position:absolute;right:2mm;bottom:1.5mm;font-size:23pt;line-height:1;font-weight:700;color:var(--a);background:#ffffffd9;border-radius:2mm;padding:1mm 1.6mm}
.l{position:absolute;left:2.5mm;top:2.5mm;width:27%;max-height:78%;background:#eef3f6;border:.3mm solid #c3ced5;border-radius:2mm;padding:1.6mm 2mm;display:flex;flex-wrap:wrap;gap:1.4mm 2mm;align-items:flex-end;align-content:flex-start}.l div{text-align:center;font-size:7.6pt;font-weight:600}.l img{display:block;margin:0 auto .4mm;max-width:14.5mm;max-height:11mm}.l.n2{width:29%;gap:1mm 1.6mm;max-height:none}.l.n2 div{font-size:7pt;width:calc((100% - 3.4mm)/3)}.l.n2 img{max-width:10.5mm;max-height:8mm}.l.n3{width:33%;gap:.8mm 1.4mm;max-height:none}.l.n3 div{font-size:6.8pt;width:calc((100% - 4.4mm)/4)}.l.n3 img{max-width:9.4mm;max-height:7mm}.t{position:absolute;left:3mm;bottom:2.5mm;max-width:78%;font-size:8.6pt;line-height:1.28;background:#ffffffe6;padding:.8mm 1.5mm;border-left:1mm solid var(--a)}.r{position:absolute;right:3mm;top:3mm;font-size:8pt;font-weight:600;color:#fff;background:var(--a);border-radius:3mm;padding:.6mm 2.4mm}
.i{display:grid;grid-template-columns:repeat(9,1fr);gap:1.6mm 2mm}.i div{border:.25mm solid #dfe3e6;border-radius:1.5mm;height:23.6mm;padding:.8mm;text-align:center;font-size:5.9pt;line-height:1.15;overflow:hidden}.i img{height:9.6mm;max-width:100%;object-fit:contain;display:block;margin:0 auto .6mm}.i b{font-size:8.6pt;color:var(--a)}.c2{display:grid;grid-template-columns:1fr 1fr;gap:12mm;font-size:11.6pt}.c2 h2{font-size:24pt}.c2 h3{font-size:13.5pt;margin:4.5mm 0 1.2mm}.c2 li{margin-bottom:1.8mm}.c2.serre{font-size:10.4pt}.c2.serre h2{margin-bottom:1mm}.c2.serre h3{font-size:12pt;margin:2.8mm 0 .7mm}.c2.serre li{margin-bottom:1.2mm}.s{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}.s div{border:.3mm solid #d9dde0;border-radius:2mm;padding:1.5mm;font-size:8pt;text-align:center}.s img{width:100%;height:27mm;object-fit:contain}.s div{height:41mm;overflow:hidden;line-height:1.25}"""


def page(corps, pied, n): return f'<section class="p">{corps}<div class="pied"><span>{pied}</span><span>{n}</span></div></section>'


def compose(quoi, m, R, d, T):
    """Assemble la notice : T (textes) contient titre, sous, accent, pages (HTML d'introduction), fin (HTML), couverture (image)."""
    P = []; pied = T["pied"]; e = html.escape; nb = len(m.P); add = lambda c: P.append(page(c, pied, len(P) + 1))
    P.append(f'<section class="p" style="padding:0;background:{T["fond"]}"><img src="{T["couverture"]}" style="position:absolute;right:0;top:0;height:100%;width:{T.get("largeur", "78%")};object-fit:contain;object-position:right center"><div style="position:absolute;left:14mm;top:18mm;width:100mm"><div style="font-size:9.5pt;letter-spacing:.12em;text-transform:uppercase;color:{T["accent"]};font-weight:700;margin-bottom:4mm">Nantes en briques</div><h1>{T["titre"]}</h1><p style="font-size:13pt;margin-top:5mm;color:#4b545b">{T["sous"]}</p></div><div style="position:absolute;left:14mm;bottom:14mm;font-size:11pt;line-height:1.6">{T["chiffres"].format(nb=f"{nb:,}".replace(",", " "), ref=len(m.inventaire()))}</div></section>')
    for t in T["pages"]: add(t)
    ordre = list(dict.fromkeys(q.s for q in m.P)); L = [(s, m.titres.get(s, s), sum(q.s == s for q in m.P), len({q.e for q in m.P if q.s == s})) for s in ordre]
    for k in range(0, len(L), 16): add(f'<h2>{"Les sous-ensembles, dans l’ordre du montage" if not k else "Les sous-ensembles (suite)"}</h2><div class="s">' + "".join(f'<div><img src="{s}_fini.jpg"><b>{k + n + 1}. {e(t)}</b><br>{q} pièces, {c} étape{"s" if c > 1 else ""}</div>' for n, (s, t, q, c) in enumerate(L[k:k + 16])) + "</div>")
    for n, (s, t, q, c) in enumerate(L):
        E = R[s]; ou = [m.titres.get(b, b) for b in m.sur.get(s, [])]; ou = ou if len(", ".join(ou)) < 95 else ["numéros " + ", ".join(str(x) for x in sorted(ordre.index(b) + 1 for b in m.sur[s]))]; cases = []; prec = tuple(E[0][2]) if E else None
        for j, (et, f, vue, zoom, _) in enumerate(E):
            inv = collections.Counter((x.p, x.c) for x in m.P if x.s == s and x.e == et); note = m.notes.get((s, et), ""); pcs = "".join(f'<div><img src="{os.path.basename(vignette(p, k, d))}">{v}x{" " + longueur(p) if longueur(p) else ""}</div>' for (p, k), v in sorted(inv.items(), key=lambda a: a[0])); tour = "Tournez le modèle" if tuple(vue) != prec else ""; prec = tuple(vue)
            cases.append(f'<div class="e"><img class="v" src="{f}"><div class="l{" n3" if len(inv) > 12 else " n2" if len(inv) > 6 else ""}">{pcs}</div>' + (f'<div class="r">{tour}</div>' if tour else "") + (f'<div class="t">{e(note)}</div>' if note else "") + f'<div class="n">{j + 1}</div></div>')
        for k in range(0, len(cases), 4): forme = ["1fr/1fr", "1fr/1fr 1fr", "1fr 1fr/1fr 1fr", "1fr 1fr/1fr 1fr"][len(cases[k:k + 4]) - 1]; add(f'<h2 style="font-size:13pt;margin-bottom:2mm">{n + 1}. {e(t)}<span style="font-weight:400;color:#7d858c;font-size:9pt"> · {q} pièces · {("à monter sur : " + e(", ".join(ou)).lower()) if ou else "à monter à part"}</span></h2><div class="g" style="grid-template:{forme}">' + "".join(cases[k:k + 4]) + "</div>")
    for t in T["fin"]: add(t)
    inv = sorted(m.inventaire().items(), key=lambda a: (nom_couleur(a[0][1]), francais(a[0][0]), a[0][0]))
    for k in range(0, len(inv), 63): add(f'<h2 style="font-size:14pt">Inventaire{" (suite)" if k else f" : {nb:,} pièces".replace(",", " ")}</h2><div class="i">' + "".join(f'<div><img src="{os.path.basename(vignette(p, c, d))}"><b>{v}x</b> {p}<br>{e(francais(p))[:52]}<br><i>{e(nom_couleur(c))}</i></div>' for (p, c), v in inv[k:k + 63]) + "</div>")
    f = os.path.join(d, "notice.html"); open(f, "w").write(f'<!doctype html><html lang="fr"><meta charset="utf-8"><title>{re.sub("<[^>]+>", " ", T["titre"])}</title><style>:root{{--a:{T["accent"]}}}{CSS}</style><body>{"".join(P)}</body></html>'); return f, len(P)


def longueur(p):
    """Longueur affichée sous les axes et les poutres, comme dans une vraie notice."""
    t = titre(p); g = re.match(r"Technic (?:Axle|Beam)\s+(\d+)(?:$| with Stop| x 0\.5| Notched)", t); return f"({g.group(1)})" if g else ""


def pdf(f, sortie):
    os.makedirs(os.path.dirname(sortie), exist_ok=True); subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files", "--user-data-dir=" + os.path.join(DON, "chrome"), "--print-to-pdf=" + sortie, "file://" + f.replace(" ", "%20")], check=True, capture_output=True, timeout=600)


def inventaire_csv(m, f):
    """Inventaire lisible par Rebrickable (Part, Color, Quantity) : numéro de moule pour lequel cette couleur est attestée. Colonnes en français à côté."""
    from couleurs import famille, tables
    E, N, C, S = tables()
    with open(f, "w", newline="") as h:
        w = csv.writer(h); w.writerow(["Part", "Color", "Quantity", "Numero LDraw", "Designation", "Couleur"])
        for (p, c), n in sorted(m.inventaire().items()): q = p if c in E.get(p, ()) else next((x for x in sorted(famille(p), key=len) if c in E.get(x, ())), p); w.writerow([q, c, n, p, francais(p), nom_couleur(c)])


if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, v: type(v)(a[a.index(k) + 1]) if k in a else v; quoi = a[0]; phi = opt("--phi", 341.565); maxi = opt("--etapes", 0); proc = opt("--proc", 3); d = os.path.join(DON, "notice_" + quoi); os.makedirs(d, exist_ok=True); from textes import TEXTES
    m = charge(quoi, phi); ordre = list(dict.fromkeys(q.s for q in m.P))
    if "--pages" in a: R = json.load(open(d + "/etapes.json"))                  # refait la mise en page seule, avec les images déjà dessinées
    else:
        with multiprocessing.get_context("spawn").Pool(proc) as p: R = dict(p.imap_unordered(_sous_ensemble, [(quoi, phi, s, d, maxi) for s in sorted(ordre, key=lambda s: -sum(q.s == s for q in m.P))], chunksize=1))
    json.dump(R, open(d + "/etapes.json", "w")); T = TEXTES[quoi](m, d); f, n = compose(quoi, m, R, d, T); s = os.path.join(SORTIE, T["fichier"]); pdf(f, s); print(f"{s} : {n} pages, {os.path.getsize(s) / 1e6:.1f} Mo ; {sum(len(r) for r in R.values())} étapes ; peu visibles : {[(k, e[0], e[4]) for k, r in R.items() for e in r if e[4] < .3][:20]}")

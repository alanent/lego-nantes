"""Prépare le dossier du dépôt public lego-nantes dans out/lego-nantes : code, pages, images, notices, inventaires et fichiers 3D. Rien n'est envoyé.
Les photos étudiées et les bibliothèques téléchargées n'y vont jamais."""
import glob, os, re, shutil, sys
from pieces import DON, RACINE
S = os.path.join(RACINE, "out", "lego-nantes"); L = os.path.join(RACINE, "lego"); O = os.path.join(RACINE, "out", "lego")
CODE = ["*.py", "GUIDE.md", "elephant/*.py", "tour/*.py", "grue/*.py", "grue/GUIDE.md"]
INTERDIT = re.compile(r"/Users/|[\w.-]+@[\w-]+\.(?:com|fr|org|net)\b|gh[pousr]_[A-Za-z0-9]{20}|sk-[A-Za-z0-9]{20}")


def depot():
    os.makedirs(S, exist_ok=True)
    for x in os.listdir(S):
        if x != ".git": p = os.path.join(S, x); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    pose = lambda f, d: (os.makedirs(os.path.dirname(os.path.join(S, d)), exist_ok=True), shutil.copy(f, os.path.join(S, d)))
    for g in CODE: [pose(f, "lego/" + os.path.relpath(f, L)) for f in glob.glob(os.path.join(L, g)) if not os.path.basename(f).startswith(".")]
    for f in ("README.md", "LICENSE", "SOURCES.md", "requirements.txt"): pose(os.path.join(L, f), f)
    open(os.path.join(S, ".gitignore"), "w").write("__pycache__/\n.DS_Store\n.venv/\ndata/\nout/\n")
    for f, d in (("elephant.png", "images/elephant.png"), ("tour.png", "images/tour.png"), ("grue.png", "images/grue.png"), ("grue-tourne.gif", "images/grue-tourne.gif"), ("marche-elephant.gif", "images/marche.gif")):
        if os.path.exists(os.path.join(O, f)): pose(os.path.join(O, f), d)
    for m, e in (("notices", "*-notice.pdf"), ("inventaires", "*.csv"), ("3d", "*.ldr")): [pose(f, f"{m}/{os.path.basename(f)}") for f in glob.glob(os.path.join(O, e))]
    F = [f for f in glob.glob(S + "/**/*", recursive=True) if os.path.isfile(f)]; mal = [f for f in F if f.endswith((".py", ".md", ".txt", ".csv", ".ldr")) and INTERDIT.search(open(f, encoding="utf8").read()) and not f.endswith("depot.py")]
    liens = [l for l in re.findall(r"\]\(([^)h][^)]*)\)", open(S + "/README.md").read()) if not os.path.exists(os.path.join(S, l))]
    print(f"{len(F)} fichiers, {sum(map(os.path.getsize, F)) / 1e6:.1f} Mo dans {S}"); print("à retirer :", mal or "rien"); print("liens cassés du README :", liens or "aucun"); return not mal and not liens


if __name__ == "__main__": sys.exit(not depot())

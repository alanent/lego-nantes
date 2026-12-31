"""Planches de relecture d'une notice : neuf pages par image. Usage : relecture.py elephant [première page] [dernière page] [colonnes]"""
import concurrent.futures, os, re, subprocess, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data/lego")


def planche(quoi, k, S, tete, col, sortie, r):
    """Une image de col x col pages, prise par Chrome dans la page HTML de la notice."""
    d = f"{D}/notice_{quoi}"; f = f"{d}/_relecture_{k}.html"; l, h = 1123, 793; z = 2400 / (col * l)
    corps = "".join(f'<div style="position:absolute;left:{(i % col) * l}px;top:{(i // col) * h}px;width:{l}px;height:{h}px;overflow:hidden;outline:3px solid #333">{s}</div>' for i, s in enumerate(S))
    open(f, "w").write(tete + f'<div style="position:absolute;left:0;top:0;transform-origin:0 0;transform:scale({z})">{corps}</div></body></html>')
    g = f"{sortie}/{quoi}_{k:03d}.png"; subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", f"--user-data-dir={D}/chrome_r{r}", f"--window-size=2400,{int(2400 * h / l)}", "--screenshot=" + g, "file://" + f.replace(" ", "%20")], check=True, capture_output=True, timeout=120); os.remove(f); return g


if __name__ == "__main__":
    quoi = sys.argv[1]; a = [int(x) for x in sys.argv[2:]] + [1, 9999, 3][len(sys.argv) - 2:]; t = open(f"{D}/notice_{quoi}/notice.html").read(); i = t.index("<section"); tete = t[:i]; S = re.findall(r"<section.*?</section>", t, re.S)[a[0] - 1:a[1]]; n = a[2] ** 2; sortie = f"{D}/relecture"; os.makedirs(sortie, exist_ok=True); L = [(a[0] + k, S[k:k + n]) for k in range(0, len(S), n)]
    # trois Chrome à la fois, chacun son profil
    def un(r):
        R = []
        for j, (k, s) in enumerate(L):
            if j % 3 == r: R.append(planche(quoi, k, s, tete, a[2], sortie, r))
        return R
    with concurrent.futures.ThreadPoolExecutor(3) as p: print(*sorted(sum(p.map(un, range(3)), [])), sep="\n")

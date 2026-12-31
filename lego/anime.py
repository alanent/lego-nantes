"""Animation de la marche : images calculées sur un tour, assemblées en vidéo et en GIF. Usage : anime.py coeur | elephant [n images] [az] [el]"""
import math, multiprocessing, os, subprocess, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), d) for d in ("", "elephant")]
from modele import DON
from rendu import Tampon, Vue


def _image(a):
    quoi, k, n, az, el, cadre, d = a; from assemble import MODULES, construit
    phi = 360 * k / n; pose = {} if quoi == "coeur" else dict(hoche=2 + 4 * math.sin(math.radians(phi)), courbe=.35 + .2 * math.sin(math.radians(phi + 60)), gueule=.5 + .5 * math.sin(math.radians(phi)))
    m = construit(("coeur",) if quoi == "coeur" else MODULES, phi, **pose); v = Vue(az, el, 960, 720, 2); v.k, v.c = cadre; Tampon(v).ajoute(m.P).image(ombre=.35).save(f"{d}/{k:03d}.png")


if __name__ == "__main__":
    a = sys.argv[1:]; quoi = a[0]; n = int(a[1]) if len(a) > 1 else 36; az, el = float(a[2]) if len(a) > 2 else -50, float(a[3]) if len(a) > 3 else 14; d = DON + "/anime_" + quoi; os.makedirs(d, exist_ok=True); from assemble import MODULES, construit
    P = [q for f in range(0, 360, 60) for q in construit(("coeur",) if quoi == "coeur" else MODULES, f).P]; v = Vue(az, el, 960, 720, 2).cadre(P)
    with multiprocessing.get_context("spawn").Pool(3) as p: p.map(_image, [(quoi, k, n, az, el, (v.k, v.c), d) for k in range(n)], chunksize=3)
    s = os.path.join(os.path.dirname(DON), "..", "out", "lego", f"marche-{quoi}"); base = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-stream_loop", "3", "-i", d + "/%03d.png"]
    subprocess.run(base + ["-pix_fmt", "yuv420p", "-crf", "21", s + ".mp4"], check=True); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", d + "/%03d.png", "-vf", "scale=720:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer:bayer_scale=3", s + ".gif"], check=True); print(s, os.path.getsize(s + ".mp4") // 1000, "ko", os.path.getsize(s + ".gif") // 1000, "ko")

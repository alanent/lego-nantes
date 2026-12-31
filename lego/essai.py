from modele import *; from controle import *
m = Modele("essai")                                                      # deux poutres, trois pions, un axe et deux engrenages
m.poutre(7, (0, 0, 0)); m.poutre(7, (0, 2, 0)); m.poutre(5, (0, 1, 0), "z"); m.pion("3", (0, 1, 0)); m.axe(5, (2, -1.5, 0)); m.roue("3648b", (2, -1, 0), phase=0); m.axe(5, (5, -1.5, 0)); m.roue("3648b", (5, -1, 0), phase=7.5)
m.pion("2", (6, .5, 0)); m.pion("2", (6, 1.5, 0)); m.poutre(3, (6, 1, 0), "z")
m.brique("3001", "rouge", 10, 0, 0); m.brique("3001", "bleu", 11, 0, 3); m.brique("3001", "jaune", 12, 1, 5, 1)
r = rapport(m); print(r["G"]); [print(l["sorte"], l["m"], l["i"], l["j"], l["l"], l["p"].round(2), l.get("n")) for l in r["L"]]; print(r["H"]); N = mobilite(r["E"], r["G"], r["A"], r["F"], r["H"]); print(N.shape)
import time, rendu; t = time.time(); rendu.planche(m.P, "/private/tmp/claude-502/s/869927200361/scratchpad/essai.png", vues=((-35, 25), (35, 25), (-90, 0), (0, 89)), ombre=.5); print(time.time() - t); t = time.time(); rendu.planche(m.P, "/private/tmp/claude-502/s/869927200361/scratchpad/essai.png", ombre=.5); print(time.time() - t)

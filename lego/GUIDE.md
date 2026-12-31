# Guide de conception (moteur, règles, interfaces)

## Repère et unités
Tout est en TENONS (1 tenon = 8 mm = 20 LDU). x vers l'avant, y vers la gauche, z vers le haut. Une plaque = 0,4 tenon de haut, une brique = 1,2. Éléphant à environ 3,6 tenons par mètre réel (1/35) : z = 0,3 + 3,6 × hauteur en mètres.

## Le moteur (`lego/modele.py`, à lire avant tout)
Python : `.venv/bin/python` à la racine du dépôt. `from modele import *`.
- `m = Modele("nom")` ; `m.sous("id", "Titre français", sur="autre_id")` ouvre un sous-ensemble (sans `sur` il se monte à part sur la table ; avec `sur` il se construit en place sur un sous-ensemble déjà monté) ; `m.etape("note facultative")` ouvre l'étape suivante.
- `m.poutre(n, a, d, axe, c)` poutre Technic de n trous (2,3,5,7,9,11,13,15) : a = centre du PREMIER trou, d = sens de la longueur, axe = axe des trous (« x », « -y », ou un vecteur). `m.fine(...)` poutre demi-épaisseur.
- `m.axe(n, a, d, c, arret=False, phase=0)` axe de longueur n partant de a (n : 2 à 12, 16, 32 ; arret : 3, 4, 5, 8, tête du côté de l'arrivée). `phase` tourne la croix autour de d.
- `m.pion(t, a, d)` : a = MILIEU du pion. « 2 » friction, « 2l » lisse (articulations), « 3 » et « 3l » 3 tenons, « ap »/« apl » axe+pion (axe côté +d), « 3a », « 3b », « 2a1p », « 3p ».
- `m.roue(p, a, axe, phase, c)` pièce d'axe LDraw z (engrenages, bagues). `m.bague(a, axe, demi)`.
- `m.brique(p, c, x, y, z, r)` pièce à tenons : coin bas (x, y) en tenons, dessous z en PLAQUES, r quarts de tour.
- `m.pose(p, c, pos, R)` pose brute. R : matrice dont les colonnes sont les directions du modèle pour (x LDraw, z LDraw, « haut » = −y LDraw). `with m.dans(M):` pose dans un repère local 4×4 (`T4(R, t)`, `rot(axe, deg)`).
- `COUL` : noms français des couleurs ; tout code LDraw entier est accepté.
- `controle.trous(p)` donne les trous d'une pièce (rond/croix, axe LDraw, centre, longueur) ; `pieces.boite(p)` sa boîte en LDU ; `pieces.index()` : dictionnaire numéro → titre anglais (25 000 pièces) à fouiller par expression régulière ; `couleurs.py cherche "<regex>" [couleurs]` ou `couleurs.py <numéros>` : couleurs réellement produites.
- `controle.rapport(m)` : collisions sur la vraie forme, axes que rien ne retient, couleurs introuvables, morceaux séparés, mouvements libres. `controle.montage(m)` : chaque pièce se glisse-t-elle à sa place dans l'ordre des étapes ?
- `rendu.planche(m.P, fichier, vues=((az, el), …), larg, haut)` : images (az = -35, el = 25 : œil devant à droite, au-dessus ; az = -90 : côté droit ; 0 : de face ; el = 89 : dessus). REGARDER ses images avec l'outil Read, souvent.

Faits mesurés : poutre large de 0,9 tenon. Cadre 5×7 (64179) : trous d'axe y LDraw en (±2 ; z ±1, ±3), d'axe x en (±2 ; z −2, 0, 2), d'axe z en (x −1, 0, 1 ; z ±3). Cadre 7×11 (39794) : axe y en (±3 ; z ±1, ±3, ±5) et (±1 ; ±5), axe x en (±3 ; z 0, ±2, ±4), axe z en (0, ±2 ; ±5). 32140 : trou en croix à l'origine puis ronds (0, 1…3) et (1, 3). 32526 : ronds (0, 0…4), (1, 4), (2, 4). 40 dents 3649 : trous ronds à (±1,5 ; ±0,5), (±0,5 ; ±1,5), croix au centre et à (±1 ; 0). Engrenages actuels : 8 = 10928, 12 = 69778, 16 = 94925, 20 = 69779, 24 = 3648b, 36 = 32498, 40 = 3649, vis = 32905.

## Règles de construction (obligatoires)
1. Entraxe de deux engrenages = (Z1 + Z2) / 16. Renvoi à 90° entre doubles coniques : centre du pignon à (rayon de l'autre + 0,25) de l'axe de l'autre, rayon = Z / 16. Vis 32905 : Z/16 + 0,5. Les dents doivent être calées (le rapport signale celles qui se chevauchent) ; voir `roue_a`, `engrene_avec`, `arbre_x` dans `elephant/coeur.py`.
2. Un axe : deux appuis au moins, arrêté des deux côtés. Pions lisses aux articulations, à friction ailleurs. Pas d'embiellage aligné.
3. Tenons et Technic : 5 plaques = 2 tenons de haut. Trou d'une brique Technic : 0,7 tenon au-dessus de son dessous. Le demi-pion à tenon 4274 fixe une plaque de chant sur une poutre.
4. Un trou ne reçoit qu'un pion par tenon de profondeur : deux pions de 2 bout à bout dans la même poutre sont impossibles (le rapport le signale, `m.pions_longs()` les remplace par un pion de 3). Interdits : plaque glissée entre deux tenons, pièce forcée, plusieurs tenons dans des trous Technic, pièce tenue par rien, pièce flottante.
5. Pentes : préférer les triangles 3-4-5 (36,87° et 53,13°) pour que tout tombe juste ; sinon articulations (charnières, pions).
6. Uniquement des pièces et des couleurs réellement produites ; préférer les pièces courantes et actuelles.
7. Étapes de 4 à 14 pièces, dans un ordre où tout se glisse à la main. Une note en français simple là où il y a un piège (sens, calage, jeu à laisser), sans jargon.
8. Rien ne doit toucher le cœur ni un autre module, à aucun angle.
9. Style du code : comme `coeur.py` (français, court, constantes nommées, docstring par fonction, boucles et symétries plutôt que listes recopiées).

## Vérifier un module de l'éléphant
Depuis `lego/elephant/` :
- `../../.venv/bin/python assemble.py coeur,<module> 20` → contrôle complet, réserve, montage, image `data/lego/vues/<module>.png` ;
- `../../.venv/bin/python cycle.py coeur,<module> 12` → collisions et emboîtements sur un tour (24 à la fin).
Terminé quand : 0 collision, 0 pièce hors réserve, 0 morceau séparé, 0 pièce coincée ou détachée, 0 couleur introuvable, cycle propre, et l'image ressemble à l'original.

## Le cœur (`elephant/coeur.py`, ne pas modifier)
Sol z = 0,3. Hanches en (0, 21) et (16, 21). phi croissant = marche avant. Caisson |y| ≤ 3,5, x de −6,5 à 25,4, z de 19,5 à 30,5 :
- longerons (trous d'axe y) à |y| = 2 : z = 27 (x −5…9 et 11…25), z = 25 (x −3…11 et 13…21), z = 21 (x −5…3, 4…18, 19…25) ;
- cadres de flanc 5×7 à |y| = 3, centres x = −3, 5, 13, 21, z = 24 : trous VERTICAUX libres au sommet et en bas en (x = centre −1, 0, +1 ; |y| = 3 ; z = 27 et 21), donc une poutre d'axe z peut se poser à z = 28 ; paliers de hanche en x 0…2 et 16…18 à z = 21 ;
- cadres couchés 5×7 à z = 23, mêmes centres ; cadres d'about 7×11 à x = −6 et x = 24, centre z = 25 (trous d'axe x : y = ±3, z = 20…30 pairs, et y = ±1, z = 20 et 30 ; trous d'axe y à travers |y| = 3 : z = 21…29 impairs). Des pions de 3 y dépassent d'un tenon : vers l'arrière (couche x = −7) et vers l'avant (couche x = 25) à y = ±3, z = 22, 24, 26 ;
- arbre d'entrée : axe y = 0, z = 27, dépasse jusqu'à x = −7 ; il fait +3 tours autour de +x par tour de phi (un pas) ; arbre de tête : y = 0, z = 27, dépasse jusqu'à x = 28, −5/3 tour autour de +x par tour de phi ; calage de leur croix : voir `arbre_x` et `engrenages` ;
- `pose_patte(ou, s, phi)` rend les repères mobiles de chaque patte (`cuisse`, `tibia`, points hanche, genou, cheville).
Pattes (|y| de 3,5 à 8) et engrenages balayent : lancer `balayage.py` (cartes) ou `np.load(data/lego/balayage.npz)`. Toujours libre : x de 7,4 à 10,9 pour z de 15,5 à 24,2 et |y| quelconque (fenêtre des balcons), tout |y| ≤ 3,4 sous z = 19,4, tout z ≥ 30,6.

## Interfaces entre modules
Les réserves sont dans `assemble.py` (RESERVES). Points communs :
- **Plateforme** (corps → château) : tenons apparents, dessus à z = 34,0 (85 plaques), rectangle x −2…12, y −3…3 au moins. Le château y pose sa terrasse.
- **Attaches des balcons** (corps → château) : de chaque côté, poutres verticales solides dans la couche |y| = 9, trous d'axe y en x = 4, 9 et 14, z = 22…26 (5 trous), face extérieure nue à |y| = 9,45. Elles tiennent par les nervures et par un bras qui passe la fenêtre x 7,4…10,9.
- **Tête** : pivot de hochement = axe y en (28, 0, 27), au centre d'un cardan sur l'arbre de tête. Paramètre `hoche` (degrés, + = lève, de −8 à +12). La tête est dessinée à hoche = 0 puis tournée. Le support de cou part des pions de la couche x = 25.
- **Trompe** (tête → trompe) : deux poutres verticales de la tête à y = ±2, x = 31, trous d'axe y z = 23…27 ; le socle de la trompe se glisse entre elles (|y| ≤ 1,5) et deux axes de 5 (|y| ≤ 2,5) les traversent en z = 23 et z = 27 ; ces axes appartiennent à la trompe. Module dessiné à hoche = 0. Paramètre `courbe` 0…1.
- **Machine arrière** : tient l'arrière du caisson (pions x = −7, trous latéraux du cadre d'about), prolonge l'arbre d'entrée, porte sur ses roues. **Avant** : tient l'avant du caisson par-dessous (cadre d'about x = 24, longerons z = 21) et porte sur le train avant orientable. Pneus de 43,2 × 14 mm (56898 sur jante 56904), rayon 2,7, essieux à z = 3.
- La queue passe à gauche de l'arbre (y de 0,9 à 3,4).
Un module qui bouge lit `phi` ; les autres l'ignorent. Signature : `def <nom>(phi=0., **p)`.

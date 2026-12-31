# Grue Titan jaune : schéma d'ensemble et interfaces

À lire après `lego/GUIDE.md` (moteur et règles de construction). Les nombres vivent dans `cotes.py` : les importer, ne pas les recopier.

## Repère
Tout en tenons, 2 tenons par mètre. x le long des rails et vers la flèche à azimut 0, y à gauche, z en haut, table en z = 0. L'axe de rotation est la verticale de (0, 0). « Couche |y| = 4 » veut dire : pièce de 3,5 à 4,5. État représenté : jaune, après 1974.

## Schéma
| Hauteur | Partie fixe | Partie tournante |
|---|---|---|
| 0 à 14 | rails, bogies, jambes, deux trémies de lest | |
| 14 à 24 | étoile, pyramide | |
| 24 à 40 | fût octogonal, cadre de plateforme (z = 40) | |
| 41, 42 | couronne de 60 dents, anneau jaune | quatre pignons de 12 qui roulent dedans |
| 43 à 50 | mât 3 x 3 | sole tournante (quatre cadres 5 x 7 debout) |
| 44 à 64 | mât | murs de la tour, baies en ogive, commande à z = 51 |
| 61 à 67 | deux paliers en haut du mât | butée (z = 65), traverse de la tour (z = 66) |
| 62 à 76 | | salle des machines derrière, cabine devant |
| 76 à 88 | | flèche, x de -48 à 72 |

Toute la partie tournante pend à la butée du haut, comme une cloche. Le bas ne porte rien : il est seulement guidé. C'est le principe décrit pour la grue grise et déduit des photos pour la jaune.

## Pourquoi ce pivot
Un anneau de crémaillères 24121 fait 21 tenons de large, le double de la vraie plateforme, et ses galets décollent dès que la charge dépasse l'équilibre. Avec le pivot haut et le guidage bas, le moment de renversement devient deux efforts horizontaux écartés de 23 tenons : 3,9 N au pire, et rien ne peut se soulever. Un plateau tournant de 60 dents en bas a été essayé et écarté : son trou (rayon 1,5) ne laisse pas passer le mât.

## Interfaces
Le propriétaire des pions est entre crochets.

1. **Fût et mât** (portique, pivot). Quatre colonnes du fût en (±2, ±1), trous d'axe x à chaque hauteur entière de 14 à 38. Le vide |x| < 1,5, |y| < 1,5 est libre au-dessus de z = 25,5 ; une traverse du fût, dessus à z = 25,5, sert d'appui au mât. Le mât descend dans ce vide. Pions de 3 [pivot], centre (±2, ±1), z = 29 et 37, enfilés de l'extérieur. Leur bout, en |x| = 3, porte ensuite un panneau 15458 debout centré à z = 33 (portique, sous-ensemble `habillage`, monté sur `fut` et `mat`).
2. **Cadre de plateforme et couronne** (portique, pivot). Une couche à z = 40, trous verticaux en (±3, ±4), (±4, ±3), (±5, 0), (0, ±5). Pions de 2 verticaux [pivot] aux huit premiers points (milieu z = 40,5), axes 24316 en (±5, 0) à travers la couronne et l'anneau, axes de 2 en (0, ±5). Rien de fixe au-dessus de z = 40,5 à moins de 5,9 de l'axe, sauf couronne, anneau et mât.
3. **Sole et murs** (pivot, tour). Des pions [pivot] dépassent dans la couche |y| = 4 : pions de 3 en x = ±3, z = 44, 46, 48 ; pions de 2 en x = ±2, z = 45, 47, 49. Les murs s'enfilent dessus par le côté. La ceinture du pivot occupe |y| = 4, z = 43, x de -3 à 3 : les murs commencent à z = 44.
4. **Commande d'orientation** (pivot, tour). Côté droit (y négatif) : trous d'axe y du mur en (-3, -4, 51), (-2, -4, 51), (3, -4, 51), qui reçoivent des pions de 3 [pivot] ; fenêtre du mur vide de x = -0,55 à 2,55 et de z = 50,3 à 51,7 (en pratique, pas de colonne à x = -1, 0, 1, 2 entre z = 50,5 et 53,5). La vis est en (1, -3,5, 51), la manivelle sort à droite.
5. **Pivot haut** (pivot, tour). Axe vertical 55013 en (0, 0), de z = 60,5 à 68,5, tête en bas ; il tourne avec la tour. Dessus de la butée à z = 65,5. La tour pose là une traverse avec un trou vertical en (0, 0, 66), puis une bague à z = 67 [tour]. Toute la masse passe par cette traverse : elle doit être liée aux deux murs par au moins quatre pions de chaque côté.
6. **Tour et flèche**. Les murs de la tour s'arrêtent à z = 75 (dessus 75,45), la membrure basse est juste au-dessus, à z = 76. Poteaux de la tour en |y| = 3, x = -4, -3, 2, 3, de z = 68 au moins à z = 76 ; ils entrent entre la membrure (|y| = 4) et le cadre du dessous (|y| ≤ 2,5). Pions 32054 [fleche] enfilés de l'extérieur en (x, ±4, 76). La flèche laisse la couche |y| = 3 libre à ces quatre x, sous z = 76,5.
7. **Tour et salle des machines**. Trous d'axe y dans les murs de la tour en x = -4 et -3, z = 64 et 66 (éclisses intérieures en |y| = 3) ; x = -4, -3, -2, -1, z = 72 (éclisse extérieure en |y| = 5). Éclisses et pions [treuils]. La tour laisse vides ces deux couches à ces endroits.
8. **Flèche et salle des machines**. Suspentes extérieures verticales en |y| = 5, x = -9 et -16, de z = 72 à 76, pions d'axe y vers la membrure (x, ±4, 76) [treuils]. La flèche n'y met pas d'éclisse extérieure et laisse les trous x = -9 et -16 de la membrure sans pion.
9. **Flèche et chariot**. Les galets roulent sur le dessus de la membrure basse (|y| = 4, z = 76,45) pour x de 5 à 68. La couche |y| = 5 est vide sous z = 78,3 et le dessous l'est sous z = 75,5, sauf au bout (x > 66). Les barres du treillis sont en |y| = 3.
10. **Ficelles**. Couloir vide de tout, sauf poulies : |y| ≤ 2, z de 73,9 à 75,3, de x = -7 au bout, à travers le haut de la tour. Levage à y = 0, brin arrière du chariot à y = +1,38, brin avant à y = -1,38. Trajet complet : `cotes.cordes(avance, crochet)`.

## Orientation
Vis 32905, pignon de 8, puis pignon de 12 dans la couronne de 60 : 40 tours de manivelle par tour de grue. Calage : `cotes.phases(azimut)`. La vis tient la grue en place. Mise en girouette : soulever d'un tenon l'axe du pignon moteur, qui sort de la couronne ; la grue tourne alors librement. Le faire avant de pousser la flèche à la main.

## Treillis de la flèche
`MONTANTS_AV`, `DIAGONALES_AV`, `MONTANTS_AR`, `DIAGONALES_AR` donnent pour chaque barre (rang du trou en haut, x du trou en bas, longueur). `haut(s, sens)` donne le point du haut. L'écart entre la longueur vraie et la longueur entière est de 0,05 tenon au plus (0,4 mm). Couches : membrures 4, barres 3, cadres 79767 entre les fermes (|y| ≤ 2,5).

## Masses et équilibre
Estimations, à remplacer par les vraies avec `assemble.py` (fonction `bilan`) : portique 900 g plus 430 g de lest (huit briques 73090b de 53,3 g), mât et couronne 100 g, sole 50 g, tour 280 g, treuils 300 g, flèche 640 g, contrepoids 270 g (quatre briques lestées et leur bac), chariot et moufle 80 g. Budget maximal : ces valeurs plus 15 %.

| Cas | Moment autour de l'axe | Effort sur les guides | Sécurité au basculement |
|---|---|---|---|
| chariot rentré, à vide | -9 050 g.tenon (71 N.cm) | 3,9 N | 2,4 |
| chariot en bout, à vide | -4 800 g.tenon | 2,0 N | 4,4 |
| chariot en bout, 200 g | +7 800 g.tenon (61 N.cm) | 3,3 N | 2,9 |
| chariot en bout, 400 g | +20 400 g.tenon | 8,7 N | 1,2 : interdit |

Sécurité comptée flèche en travers de la voie, pire direction (appui à 7 tenons de l'axe). Charge annoncée : 200 g au plus. Couple à vaincre sur l'orientation : environ 5 N.cm, soit moins de 1 N.cm à la manivelle.

## Contrat des modules
Fichier `g_<nom>.py`, fonction `<nom>(azimut=0., avance=.5, crochet=.5)`, première ligne `from cotes import *` après avoir ajouté le dossier au chemin (voir `cotes.py`). Le pivot tourne lui-même sa moitié mobile avec `m.dans(tourne(azimut))` et nomme ces sous-ensembles dans `m.infos["tournant"]`. Le chariot met `cordes(avance, crochet)` dans `m.infos["cordes"]`.
Noms de sous-ensembles cités par d'autres modules (`sur=`) : `fut`, `plateforme`, `habillage` (portique) ; `mat`, `couronne`, `paliers`, `butee`, `sole`, `commande` (pivot) ; `tour_murs`, `tour_traverse` (tour) ; `fleche_fermes` (fleche). Chaque autre nom commence par celui du module.
Essai : `../../.venv/bin/python assemble.py portique,pivot [azimut avance crochet]`. Tester la partie tournante à 0, 45 et 200 degrés.

## Ce que le moteur ne voit pas
La couronne 78442 et ses pignons (dents comparées à part), le roulement des galets, la butée, les ficelles, et une bague posée au ras du bout d'un axe : laisser l'axe dépasser. Il signalera donc la partie tournante, le chariot, les bogies et les rails comme morceaux séparés : c'est normal.

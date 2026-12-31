# Nantes en briques

Des monuments et des machines de Nantes à construire en vraies pièces LEGO®.

**Projet en cours.** La tour LU est prête : [notice de montage](notices/tour-lu-notice.pdf), [liste des pièces](inventaires/tour-lu-pieces.csv) et [fichier 3D](3d/tour-lu.ldr). Ceux de l'éléphant et de la grue arriveront ici dès que chaque modèle sera terminé.

![Le Grand Éléphant](images/elephant.png)

| Modèle | État | Pièces | Ce qui bouge |
|---|---|---|---|
| **Le Grand Éléphant** des Machines de l'île | tête et trompe en cours de retouche ; notice à venir | environ 3 700 | les quatre pattes marchent quand il roule ; tête, trompe, mâchoire, oreilles, queue, train avant |
| **La tour LU** | terminée : [notice](notices/tour-lu-notice.pdf), 36 pages, 101 étapes | 1 008 | rien, mais les étages se séparent |
| **La grue Titan jaune** | en construction : [aperçu](#la-grue-titan-en-construction) | environ 2 500 | roulement, orientation, chariot, levage |
| **Le héron mécanique**, en deux tailles | à l'étude | environ 500, puis 5 000 à 10 000 | battement des ailes, cou, tête |

## La tour LU

<img src="images/tour.png" alt="La tour LU" width="360">

44 centimètres de haut avec son socle, à l'échelle 1/100 environ. Les proportions suivent le relevé laser de l'IGN, et le décor suit des photos. L'arrière, que ces photos ne montrent pas, répète les côtés.

Avant de tout acheter, montez une étoile du fût avec ses douze planches : d'après le calcul, leurs coins se gênent de 0,4 millimètre. Le jeu des vraies pièces devrait l'absorber, mais c'est le point à vérifier.

## La grue Titan, en construction

![Aperçu de la grue Titan](images/grue-apercu.png)

Aperçu du 31 décembre 2026 : environ 2 500 pièces, 73 centimètres de haut et presque un mètre de long. Elle roule sur ses rails, tourne sur son mât, avance son chariot et lève son crochet, avec de vraies ficelles. À côté, un morceau de coque de navire à soulever.

Les contrôles d'ensemble restent à faire : ne commandez pas encore de pièces d'après cette image.

## À savoir avant d'acheter des pièces

**Ces modèles ont été dessinés et contrôlés sur ordinateur. Aucun n'a encore été monté avec de vraies pièces.** Les contrôles portent sur :

- la forme réelle de chaque pièce : aucune ne doit en traverser une autre, à aucun moment de la marche ;
- les emboîtements : tout tient à quelque chose, rien ne flotte ;
- les engrenages : bons écartements, dents calées ;
- les couleurs : chaque pièce a déjà été produite dans la couleur choisie ;
- l'ordre de montage : chaque pièce peut se glisser à sa place à son étape.

Ils ne disent rien de l'usure, des frottements ni de la solidité sous charge. Si vous montez un modèle, vos remarques sont les bienvenues dans les « issues ».

## Comment marche l'éléphant

Le vrai avance sur des roues, et un automate place ses pattes à l'aide de vérins. Le modèle fait la même chose avec des engrenages : la roue arrière gauche entraîne un arbre, qui entraîne dix grandes roues dentées, qui lèvent et avancent les pattes dans l'ordre. On le pousse, ou on tourne la manivelle à l'arrière, et il marche. Un petit levier rouge débraye les roues pour le faire marcher sur place.

![L'éléphant en marche](images/marche.gif)

## Refaire les calculs

Le code est en Python 3.12. Il lit deux jeux de données publics, à télécharger soi-même :

1. la bibliothèque de pièces LDraw, `complete.zip` ([library.ldraw.org](https://library.ldraw.org/library/updates/complete.zip)), à placer dans `data/lego/ldraw/` ;
2. quatre tables de Rebrickable, `parts`, `colors`, `elements` et `part_relationships` au format `.csv.gz` ([rebrickable.com/downloads](https://rebrickable.com/downloads/)), à placer dans `data/lego/rebrickable/`.

Ensuite :

```bash
pip install -r requirements.txt
```

```bash
python lego/elephant/assemble.py coeur,peau_pattes,corps
```

```bash
python lego/elephant/cycle.py coeur,peau_pattes 24
```

La première commande installe les bibliothèques, la deuxième contrôle un ensemble de modules, la troisième le fait marcher sur un tour complet. Le fonctionnement du moteur est décrit dans [lego/GUIDE.md](lego/GUIDE.md). La fabrication des notices demande Google Chrome sur un Mac, et l'animation demande ffmpeg.

## Sources et droits

Le code de calcul est sous licence MIT. **Les modèles, les notices et les images sont réservés** : vous pouvez les télécharger et les construire pour vous, mais pas les vendre ni les republier sans accord écrit. Le détail est dans [LICENSE](LICENSE), et les sources dans [SOURCES.md](SOURCES.md).

LEGO® est une marque du groupe LEGO, qui n'a ni commandé, ni autorisé, ni relu ces modèles. Ce projet d'amateur n'a pas non plus de lien avec Les Machines de l'île, la compagnie La Machine, la marque LU ou Le Lieu Unique.

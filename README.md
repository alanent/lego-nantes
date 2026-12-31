# Nantes en briques

Des monuments et des machines de Nantes à construire en vraies pièces LEGO®.

**Projet en cours.** Les notices de montage, les listes de pièces et les fichiers 3D arriveront ici dès que chaque modèle sera terminé. Pour l'instant, le dépôt contient le code qui dessine et contrôle les modèles.

![Le Grand Éléphant](images/elephant.png)

| Modèle | État | Pièces | Ce qui bouge |
|---|---|---|---|
| **Le Grand Éléphant** des Machines de l'île | mécanisme, corps et pattes finis ; tête et trompe en cours | environ 3 700 | les quatre pattes marchent quand il roule ; tête, trompe, mâchoire, oreilles, queue, train avant |
| **La tour LU** | en construction | à venir | le dôme se retire |
| **La grue Titan jaune** | en conception | à venir | roulement, orientation, chariot, levage |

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

![Le mécanisme de la marche](images/marche.gif)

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

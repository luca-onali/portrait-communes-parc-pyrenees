# Portrait des communes du Parc national des Pyrénées

UE902-1 — Webmapping

Ce travail présente une carte interactive des communes ayant une partie de leur territoire dans le cœur ou l'aire d'adhésion du Parc national des Pyrénées. Elle permet de consulter leur population municipale et la part de leur territoire située dans le cœur du Parc.

## 1. Choix

### Sélection des communes

Les données initiales comprennent 1 014 communes des Pyrénées-Atlantiques et des Hautes-Pyrénées, disponibles selon deux tracés : un tracé généralisé destiné à la cartographie et un tracé à pleine précision.

J'ai utilisé les géométries à pleine précision pour les calculs de surface et les géométries généralisées pour l'affichage cartographique.

Les calculs ont été réalisés en Lambert-93 (EPSG:2154), afin de travailler avec des surfaces exprimées en mètres carrés.

J'ai construit une géométrie correspondant à l'union du cœur et de l'aire d'adhésion du Parc, puis calculé son intersection avec chaque commune.

J'ai retenu les communes dont la superficie située dans l'ensemble du Parc est strictement supérieure à 1 000 m². Ce seuil permet d'écarter les intersections très faibles, potentiellement liées aux différences de précision entre les sources. Le nombre de communes retenues est identique pour les seuils de 1 000 et 10 000 m².

La sélection finale comprend 69 communes.

### Part du territoire communal dans le cœur

La part du territoire communal située dans le cœur est calculée en divisant la superficie de l'intersection entre la commune et le cœur par la superficie totale de la commune, puis en multipliant le résultat par 100.

Cette donnée étant un taux, j'ai choisi une représentation choroplèthe avec un dégradé de vert. Plus la couleur est foncée, plus la part du territoire communal située dans le cœur est importante.

Les intersections avec le cœur inférieures ou égales à 100 m² sont assimilées à zéro pour la représentation cartographique uniquement. La valeur initialement calculée est conservée dans les attributs.

J'ai distingué la classe 0 % des cinq classes de valeurs significativement positives, car la distribution comporte beaucoup de valeurs nulles.

Les bornes retenues sont 0, 10, 20, 30, 45 et 61 %.

### Population communale

La population est un effectif. Elle est donc représentée par des cercles orange dont la surface est proportionnelle au nombre d'habitants.

Le rayon de chaque cercle est calculé en multipliant la racine carrée de la population par un coefficient de 0,30.

Les points sont obtenus avec la méthode `representative_point()` de GeoPandas, afin de placer les symboles à l'intérieur des polygones communaux affichés.

La couleur orange permet de distinguer les cercles des aplats verts.

### Construction de la carte

La carte utilise MapLibre GL JS et un fond Plan IGN. Les communes, les points de population, le cœur et l'aire d'adhésion sont regroupés dans un fichier PMTiles contenant quatre couches vectorielles.

Le fichier a été produit avec GeoPandas et GDAL (`ogr2ogr`), conformément à la méthode de la séance 4.

L'interface permet de consulter les informations communales au clic ou au toucher, de masquer les différentes couches et de filtrer les communes par département.

La présentation a été adaptée aux écrans de téléphone.

## 2. Contrôles

### Comparaison des tracés communaux

Avec un seuil de sélection de 1 000 m² :

- Tracé généralisé : 111 communes.
- Tracé précis : 69 communes.
- Communes présentes uniquement dans la sélection généralisée : 42.
- Communes présentes uniquement dans la sélection précise : 0.

Cette différence justifie l'utilisation des géométries à pleine précision pour les calculs.

### Choix du seuil d'intersection avec le Parc

| Seuil de surface dans le Parc | Communes retenues |
|---|---:|
| Supérieur à 0 m² | 107 |
| Supérieur à 1 m² | 94 |
| Supérieur à 100 m² | 79 |
| Supérieur à 1 000 m² | 69 |
| Supérieur à 10 000 m² | 69 |

Le nombre de communes se stabilise à 69 à partir du seuil de 1 000 m², parmi les seuils testés.

### Contrôles géométriques et statistiques

- Nombre de communes retenues : 69.
- Hautes-Pyrénées : 51 communes.
- Pyrénées-Atlantiques : 18 communes.
- Codes INSEE distincts : 69.
- Géométries communales invalides : 0.
- Valeurs manquantes : 0.
- Parts du territoire dans le cœur comprises entre 0 et 100 %.
- Surface du cœur non couverte par les géométries communales précises : environ 0,762 km².
- Superposition entre le cœur et l'aire d'adhésion : environ 0,0138 km².

La plus faible intersection positive avec le cœur correspond à Saint-Lary-Soulan, avec environ 6,17 m². La deuxième plus faible intersection est celle de Betpouey, avec environ 408 942 m². Cet écart justifie le seuil cartographique de 100 m².

Quinze communes présentent une intersection positive avec le cœur, dont quatorze dépassent 100 m².

La part maximale du territoire communal située dans le cœur est observée à Urdos, avec 60,78 %.

### Distribution des classes cartographiques

| Part du territoire dans le cœur | Nombre de communes |
|---|---:|
| 0 % cartographique | 55 |
| ]0 ; 10] % | 2 |
| ]10 ; 20] % | 3 |
| ]20 ; 30] % | 2 |
| ]30 ; 45] % | 3 |
| ]45 ; 61] % | 4 |
| **Total** | **69** |

### Contrôles de population

Les données correspondent à la population municipale de l'INSEE au 1er janvier 2022.

| Indicateur | Valeur |
|---|---:|
| Population totale des communes retenues | 31 164 |
| Population moyenne | 451,65 |
| Population médiane | 186 |
| Population minimale — Viey | 19 |
| Population maximale — Bagnères-de-Bigorre | 7 060 |

### Contrôle des points représentatifs

Les 69 points représentatifs ont été contrôlés spatialement avec la méthode `within()`.

- Points situés dans leur commune cartographiée : 69.
- Points situés hors de leur commune cartographiée : 0.

### Contrôle du tuilage

| Niveau de zoom | Communes conservées | Points conservés |
|---|---:|---:|
| 6 | 69/69 | 69/69 |
| 7 | 69/69 | 69/69 |
| 8 | 69/69 | 69/69 |
| 9 | 69/69 | 69/69 |
| 10 | 69/69 | 69/69 |
| 11 | 69/69 | 69/69 |
| 12 | 69/69 | 69/69 |
| 13 | 69/69 | 69/69 |
| 14 | 69/69 | 69/69 |

Toutes les communes et tous leurs points représentatifs sont conservés aux neuf niveaux de zoom contrôlés. Les codes INSEE présents dans les tuiles correspondent à ceux des données d'origine.

Le GeoPackage produit pèse 736 Kio et le fichier PMTiles 827,5 Kio.

Le script `traitement_communes.py` a été relancé depuis les données originales du TP et s'est exécuté sans erreur.

### Reproductibilité

Les données originales sont disponibles dans l'archive du TP :

https://nicolaslagarrigue.fr/sigma/data/902-1-tp-communes.zip

Pour reproduire le traitement, placer le dossier `donnees` de cette archive à côté du script `traitement_communes.py`.

Le traitement nécessite Python, GeoPandas, Pandas, NumPy et GDAL avec la prise en charge du format PMTiles.

Depuis le dossier du projet, exécuter :

`python3 traitement_communes.py`

Le script génère notamment le fichier `communes_parc_complet.pmtiles` utilisé par la carte.

### Sources et crédits

- Limites communales généralisées : IGN, ADMIN EXPRESS COG CARTO PE, édition 2026.
- Limites communales précises : IGN, ADMIN EXPRESS COG, édition 2026.
- Population : INSEE, population municipale 2022, reprise d'ADMIN EXPRESS.
- Cœur et aire d'adhésion : DREAL Nouvelle-Aquitaine, WFS SIGENA, couche n_enp_pn_s_r75, validation du 15 septembre 2024.
- Fond cartographique : Plan IGN © IGN.
- Données thématiques sous Licence Ouverte 2.0 (Etalab).

## 3. Limites

La population représentée correspond à l'ensemble de chaque commune et non au nombre d'habitants vivant à l'intérieur du Parc national. Il ne serait donc pas correct d'interpréter les 31 164 habitants comme la population résidant dans le Parc.

Les points représentatifs servent uniquement à positionner les symboles. Ils ne correspondent pas nécessairement aux centres des villages ni à la localisation réelle des habitants.

Les limites communales affichées sont généralisées. Elles peuvent donc présenter des écarts visibles avec les limites utilisées pour les calculs de surface.

Les seuils de 1 000 m² pour la sélection et de 100 m² pour la représentation cartographique du cœur constituent des choix méthodologiques et non des seuils réglementaires officiels.

Les petites différences de couverture et les superpositions entre les géométries montrent que les différentes sources ne coïncident pas parfaitement.

Enfin, la classification des pourcentages en plusieurs intervalles simplifie l'information. Deux communes appartenant à la même classe peuvent présenter des valeurs différentes.

## 4. Journal de bord

1. J'ai commencé par explorer les couches disponibles, leurs attributs, leurs projections et leurs géométries.
2. J'ai reprojeté les limites du Parc en Lambert-93 pour calculer les surfaces.
3. La comparaison des tracés précis et généralisés a révélé des différences importantes dans la sélection des communes.
4. J'ai testé plusieurs seuils d'intersection avant de retenir celui de 1 000 m².
5. J'ai analysé la distribution des taux et distingué les valeurs nulles ou non significatives des valeurs positives significatives.
6. J'ai créé des points représentatifs et vérifié qu'ils se trouvaient tous dans leur commune cartographiée.
7. J'ai regroupé les quatre couches dans un GeoPackage, puis utilisé GDAL pour produire un fichier PMTiles.
8. Lors de l'ajout des cercles proportionnels, une erreur JavaScript a interrompu le fonctionnement des cases à cocher. J'ai identifié le problème grâce à la console et rétabli les identifiants HTML nécessaires.
9. J'ai adapté le panneau d'information aux téléphones et testé la carte dans la vue adaptative du navigateur.
10. J'ai regroupé les traitements Python dans un seul script et vérifié qu'il permettait de reproduire les données cartographiques depuis les fichiers d'origine.